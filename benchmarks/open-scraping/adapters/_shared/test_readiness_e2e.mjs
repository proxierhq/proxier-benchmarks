/**
 * End-to-end 5-second slow-resource readiness parity test across Node runtimes.
 *
 * Spins up a real local HTTP server on 127.0.0.1:0 serving an HTML page whose
 * subresource takes 5.0 seconds to complete, and verifies identical readiness,
 * timing, and load_capped behavior for both:
 *   - Playwright/Crawlee shared capture (`navigateAndCapturePlaywright`)
 *   - Lightpanda CDP capture (`createLightpandaScrapeFn`)
 */

import assert from "node:assert/strict";
import { EventEmitter } from "node:events";
import http from "node:http";
import test from "node:test";
import {
  SETTLE_QUIET_MS,
  navigateAndCapturePlaywright,
} from "./node_runtime.mjs";
import { createLightpandaScrapeFn } from "../lightpanda/app.mjs";

const SLOW_SUBRESOURCE_MS = 5000;

function startSlowResourceServer() {
  return new Promise((resolve, reject) => {
    const activeTimers = new Set();
    const srv = http.createServer((req, res) => {
      if (req.url === "/slow-page") {
        const body =
          "<!doctype html><html><head><title>Slow Resource Parity Page</title></head>" +
          "<body><main><h1>Readiness Parity Article</h1>" +
          "<p>This real local HTTP document references a 5-second slow subresource so " +
          "Node browser adapters can be verified against identical load and settle rules.</p>" +
          "<script src='/slow.js'></script></main></body></html>";
        res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
        res.end(body);
        return;
      }
      if (req.url === "/slow.js") {
        const timer = setTimeout(() => {
          activeTimers.delete(timer);
          if (!res.destroyed) {
            res.writeHead(200, { "Content-Type": "application/javascript" });
            res.end("window.__slowLoaded = true;\n");
          }
        }, SLOW_SUBRESOURCE_MS);
        activeTimers.add(timer);
        req.on("close", () => {
          clearTimeout(timer);
          activeTimers.delete(timer);
        });
        return;
      }
      res.writeHead(404);
      res.end();
    });
    srv.on("error", reject);
    srv.listen(0, "127.0.0.1", () => {
      const addr = srv.address();
      const closeAll = () => {
        for (const t of activeTimers) clearTimeout(t);
        activeTimers.clear();
        srv.closeAllConnections?.();
        return new Promise((done) => srv.close(done));
      };
      resolve({ server: srv, baseUrl: `http://127.0.0.1:${addr.port}`, closeAll });
    });
  });
}

function makeLocalHTTPPage(baseUrl) {
  const emitter = new EventEmitter();
  const mainFrame = {};
  let currentUrl = "about:blank";
  let currentHtml = "";

  return {
    mainFrame: () => mainFrame,
    on: (ev, fn) => emitter.on(ev, fn),
    url: () => currentUrl,
    content: async () => currentHtml,
    title: async () => "Slow Resource Parity Page",
    evaluate: async () => ({
      html: currentHtml,
      innerText:
        "Readiness Parity Article This real local HTTP document references a 5-second slow subresource.",
      title: "Slow Resource Parity Page",
      url: currentUrl,
    }),
    goto: async (url, { waitUntil = "load", timeout = 25000 } = {}) => {
      const navDeadline = Date.now() + timeout;
      const docResp = await fetch(url);
      currentHtml = await docResp.text();
      currentUrl = url;
      const headers = Object.fromEntries(docResp.headers.entries());
      emitter.emit("response", {
        status: () => docResp.status,
        headers: () => headers,
        url: () => url,
        frame: () => mainFrame,
        request: () => ({ isNavigationRequest: () => true }),
      });

      // Respect waitUntil faithfully so regressing `load` -> `domcontentloaded` fails parity tests.
      if (waitUntil !== "load") {
        return { status: () => docResp.status, headers: () => headers };
      }

      const subReq = { id: "slow-js" };
      emitter.emit("request", subReq);
      const ac = new AbortController();
      const rem = Math.max(1, navDeadline - Date.now());
      const timer = setTimeout(() => ac.abort(), rem);
      try {
        const subResp = await fetch(`${baseUrl}/slow.js`, { signal: ac.signal });
        await subResp.text();
        emitter.emit("requestfinished", subReq);
        emitter.emit("load");
      } catch {
        emitter.emit("requestfailed", subReq);
        const timeoutErr = new Error(`Page.goto: Timeout ${timeout}ms exceeded.`);
        timeoutErr.name = "TimeoutError";
        throw timeoutErr;
      } finally {
        clearTimeout(timer);
      }
      return { status: () => docResp.status, headers: () => headers };
    },
  };
}

function makeFakeChild() {
  const child = new EventEmitter();
  child.exitCode = null;
  child.killed = false;
  child.kill = () => {
    child.killed = true;
    if (child.exitCode === null) {
      child.exitCode = 0;
      queueMicrotask(() => child.emit("exit", 0, "SIGTERM"));
    }
  };
  return child;
}

test("Node Playwright and Lightpanda enforce identical 5-second slow-resource readiness", async () => {
  const { baseUrl, closeAll } = await startSlowResourceServer();
  const pageUrl = `${baseUrl}/slow-page`;

  try {
    const runPlaywright = async (loadCapMs) => {
      const t0 = Date.now();
      const res = await navigateAndCapturePlaywright(
        makeLocalHTTPPage(baseUrl),
        { url: pageUrl, timeout_ms: 15000 },
        { loadCapMs, maxChallengeSettleMs: 0, allowScreenshot: false },
      );
      return { res, elapsedMs: Date.now() - t0 };
    };

    const runLightpanda = async (loadCapMs) => {
      const t0 = Date.now();
      const scrape = createLightpandaScrapeFn({
        spawnImpl: () => makeFakeChild(),
        pickFreePortImpl: async () => 19980,
        waitForPortImpl: async () => {},
        connectImpl: async () => ({
          createBrowserContext: async () => ({
            newPage: async () => makeLocalHTTPPage(baseUrl),
          }),
          disconnect: async () => {},
        }),
        deadlineGraceMs: 200,
        loadCapMs,
      });
      // Always give 15s total budget so capped Lightpanda has ~13.8s remaining;
      // if Lightpanda erroneously ran settle after load_capped=true, elapsedMs would jump by +500ms..2500ms.
      const res = await scrape({ url: pageUrl, timeout_ms: 15000 });
      return { res, elapsedMs: Date.now() - t0 };
    };

    // Run uncapped and capped checks in parallel so total wall time stays ~5.6s.
    const [pwUncapped, lpUncapped, pwCapped, lpCapped] = await Promise.all([
      runPlaywright(7000),
      runLightpanda(7000),
      runPlaywright(1200),
      runLightpanda(1200),
    ]);

    const minUncappedMs = SLOW_SUBRESOURCE_MS + SETTLE_QUIET_MS - 150;
    for (const [label, run] of [
      ["playwright_uncapped", pwUncapped],
      ["lightpanda_uncapped", lpUncapped],
    ]) {
      assert.equal(run.res.http_status, 200, `${label}: expected HTTP 200`);
      assert.equal(run.res.load_capped, false, `${label}: should not be load_capped`);
      assert.ok(
        run.elapsedMs >= minUncappedMs,
        `${label}: finished too early (${run.elapsedMs}ms < ${minUncappedMs}ms)`,
      );
      assert.ok(
        run.elapsedMs < SLOW_SUBRESOURCE_MS + 2000,
        `${label}: overran settle budget (${run.elapsedMs}ms)`,
      );
    }
    assert.ok(
      Math.abs(pwUncapped.elapsedMs - lpUncapped.elapsedMs) < 750,
      `uncapped parity drift: pw=${pwUncapped.elapsedMs}ms lp=${lpUncapped.elapsedMs}ms`,
    );

    for (const [label, run] of [
      ["playwright_capped", pwCapped],
      ["lightpanda_capped", lpCapped],
    ]) {
      assert.equal(run.res.http_status, 200, `${label}: expected rescued HTTP 200`);
      assert.equal(run.res.load_capped, true, `${label}: expected load_capped=true`);
      assert.ok(run.elapsedMs >= 1050, `${label}: capped too early (${run.elapsedMs}ms)`);
      assert.ok(
        run.elapsedMs < 1550,
        `${label}: must skip 500ms+ post-load settle after load_capped=true (${run.elapsedMs}ms)`,
      );
    }
  } finally {
    await closeAll();
  }
});
