import assert from "node:assert/strict";
import { EventEmitter } from "node:events";
import test from "node:test";
import { createAdapterServer } from "../_shared/node_runtime.mjs";
import { createLightpandaScrapeFn, resolveTimeoutMs } from "./app.mjs";

function makeFakeChild() {
  const child = new EventEmitter();
  child.exitCode = null;
  child.killed = false;
  child.signals = [];
  child.kill = (sig) => {
    child.killed = true;
    child.signals.push(sig);
    if (child.exitCode === null) {
      child.exitCode = 0;
      queueMicrotask(() => child.emit("exit", 0, sig));
    }
  };
  return child;
}

test("lightpanda preserves positive caller timeouts below 5000ms", async () => {
  assert.equal(resolveTimeoutMs(500), 500);
  assert.equal(resolveTimeoutMs(1200), 1200);
  assert.equal(resolveTimeoutMs(0), 60000);
  assert.equal(resolveTimeoutMs(-10), 60000);

  let seenConnectOpts = null;
  let seenGotoOpts = null;
  let disconnected = false;
  const child = makeFakeChild();

  const scrape = createLightpandaScrapeFn({
    spawnImpl: () => child,
    pickFreePortImpl: async () => 19999,
    waitForPortImpl: async () => {},
    connectImpl: async (opts) => {
      seenConnectOpts = opts;
      return {
        createBrowserContext: async () => ({
          newPage: async () => ({
            goto: async (url, gotoOpts) => {
              seenGotoOpts = gotoOpts;
              return { status: () => 200, headers: () => ({ "content-type": "text/html" }) };
            },
            content: async () => "<html><title>Fast</title><body>Hello</body></html>",
            title: async () => "Fast",
            url: () => "https://example.com/",
          }),
        }),
        disconnect: async () => {
          disconnected = true;
        },
      };
    },
    deadlineGraceMs: 100,
  });

  const res = await scrape({ url: "https://example.com/", timeout_ms: 500 });
  assert.equal(res.http_status, 200);
  assert.equal(seenConnectOpts.protocolTimeout, 500);
  assert.ok(seenGotoOpts.timeout > 0 && seenGotoOpts.timeout <= 500, `expected bounded goto timeout <= 500, got ${seenGotoOpts.timeout}`);
  assert.equal(disconnected, true);
  assert.ok(child.signals.includes("SIGTERM"));

  // Verify sub-500ms timeout (e.g. 100ms) is never inflated to a 500ms floor.
  seenGotoOpts = null;
  const res100 = await scrape({ url: "https://example.com/", timeout_ms: 100 });
  assert.equal(res100.http_status, 200);
  assert.ok(seenGotoOpts.timeout > 0 && seenGotoOpts.timeout <= 100, `expected bounded goto timeout <= 100, got ${seenGotoOpts.timeout}`);
});

test("lightpanda late-resolving connect after timeout disconnects without issuing page commands", async () => {
  let resolveConnect;
  let disconnectCalls = 0;
  let contextCalls = 0;
  const child = makeFakeChild();

  const scrape = createLightpandaScrapeFn({
    spawnImpl: () => child,
    pickFreePortImpl: async () => 19998,
    waitForPortImpl: async () => {},
    connectImpl: () =>
      new Promise((resolve) => {
        resolveConnect = resolve;
      }),
    deadlineGraceMs: 10,
  });

  await assert.rejects(
    () => scrape({ url: "https://example.com/", timeout_ms: 40 }),
    /lightpanda scrape exceeded timeout_ms=40/,
  );

  // Now simulate puppeteer.connect() resolving late during/after teardown.
  resolveConnect({
    createBrowserContext: async () => {
      contextCalls += 1;
      throw new Error("should never be called after timeout");
    },
    disconnect: async () => {
      disconnectCalls += 1;
    },
  });

  // Give microtasks time to flush.
  await new Promise((r) => setTimeout(r, 25));
  assert.equal(disconnectCalls, 1);
  assert.equal(contextCalls, 0);
});

test("lightpanda captures rendered innerText with HTML fallback and settles expanded challenges", async () => {
  const child = makeFakeChild();
  let evalCount = 0;

  const scrape = createLightpandaScrapeFn({
    spawnImpl: () => child,
    pickFreePortImpl: async () => 19997,
    waitForPortImpl: async () => {},
    connectImpl: async () => ({
      createBrowserContext: async () => ({
        newPage: async () => ({
          goto: async () => ({ status: () => 200, headers: () => ({ "content-type": "text/html" }) }),
          evaluate: async () => {
            evalCount += 1;
            if (evalCount === 1) {
              return {
                html: "<html><head><title>Check</title></head><body><p>Verifying the device</p></body></html>",
                innerText: "Verifying the device",
                title: "Check",
                url: "https://example.com/check",
              };
            }
            return {
              html: "<html><head><title>Store</title></head><body><div style='display:none'>Hidden Nav</div><main>Rendered Catalog Item with complete product details and availability.</main></body></html>",
              innerText: "Rendered Catalog Item with complete product details and availability.",
              title: "Store",
              url: "https://example.com/store",
            };
          },
          content: async () => "<html><body>fallback</body></html>",
          title: async () => "Store",
          url: () => "https://example.com/store",
        }),
      }),
      disconnect: async () => {},
    }),
    deadlineGraceMs: 200,
  });

  const res = await scrape({ url: "https://example.com/check", timeout_ms: 4000 });
  assert.equal(res.http_status, 200);
  assert.equal(res.title, "Store");
  assert.equal(res.final_url, "https://example.com/store");
  assert.equal(res.visible_text_sample, "Rendered Catalog Item with complete product details and availability.");
  assert.equal(res.visible_text_is_rendered, true);
  assert.equal(evalCount, 2, `expected exactly one challenge settle re-read, got evalCount=${evalCount}`);
});

test("lightpanda preserves authoritative empty innerText over hidden DOM boilerplate", async () => {
  const child = makeFakeChild();
  const hiddenHtml = '<html><head><title>Blank Shell</title></head><body><div style="display:none">Hidden boilerplate</div></body></html>';

  const scrape = createLightpandaScrapeFn({
    spawnImpl: () => child,
    pickFreePortImpl: async () => 19996,
    waitForPortImpl: async () => {},
    connectImpl: async () => ({
      createBrowserContext: async () => ({
        newPage: async () => ({
          goto: async () => ({ status: () => 200, headers: () => ({ "content-type": "text/html; charset=utf-8" }) }),
          evaluate: async () => ({
            html: hiddenHtml,
            innerText: "",
            title: "Blank Shell",
            url: "https://example.com/empty",
          }),
          content: async () => hiddenHtml,
          title: async () => "Blank Shell",
          url: () => "https://example.com/empty",
        }),
      }),
      disconnect: async () => {},
    }),
    deadlineGraceMs: 200,
  });

  const res = await scrape({ url: "https://example.com/empty", timeout_ms: 500 });
  assert.equal(res.http_status, 200);
  assert.equal(res.visible_text_sample, "");
  assert.equal(res.visible_text_is_rendered, true);
  assert.equal(res.body_bytes, Buffer.byteLength(hiddenHtml, "utf8"));

  // Also verify HTTP /scrape round-trip through createAdapterServer preserves empty visible_text_sample.
  const child2 = makeFakeChild();
  const scrape2 = createLightpandaScrapeFn({
    spawnImpl: () => child2,
    pickFreePortImpl: async () => 19995,
    waitForPortImpl: async () => {},
    connectImpl: async () => ({
      createBrowserContext: async () => ({
        newPage: async () => ({
          goto: async () => ({ status: () => 200, headers: () => ({ "content-type": "text/html; charset=utf-8" }) }),
          evaluate: async () => ({
            html: hiddenHtml,
            innerText: "",
            title: "Blank Shell",
            url: "https://example.com/empty",
          }),
          content: async () => hiddenHtml,
          title: async () => "Blank Shell",
          url: () => "https://example.com/empty",
        }),
      }),
      disconnect: async () => {},
    }),
    deadlineGraceMs: 200,
  });

  const server = createAdapterServer({
    adapterSlug: "lightpanda",
    scrapeFn: scrape2,
    supportsScreenshots: false,
    cgroupPaths: ["/nonexistent"],
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  try {
    const addr = server.address();
    const httpRes = await fetch(`http://127.0.0.1:${addr.port}/scrape`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ url: "https://example.com/empty", timeout_ms: 500 }),
    });
    assert.equal(httpRes.status, 200);
    const body = await httpRes.json();
    assert.equal(body.visible_text_sample, "");
    assert.equal(body.body_bytes, Buffer.byteLength(hiddenHtml, "utf8"));
  } finally {
    await new Promise((resolve) => server.close(resolve));
  }
});

test("lightpanda enforces LOAD_CAP_MS, runs post-load settle, and classifies load_capped accurately", async () => {
  const { LOAD_CAP_MS } = await import("../_shared/node_runtime.mjs");

  // 1. Caps page.goto timeout at LOAD_CAP_MS even when caller timeout_ms is 60s, and runs
  // post-load network-quiet settle when request listeners are attached.
  let seenGotoTimeout = 0;
  let inflightDone = false;
  const child1 = makeFakeChild();

  const scrape1 = createLightpandaScrapeFn({
    spawnImpl: () => child1,
    pickFreePortImpl: async () => 19994,
    waitForPortImpl: async () => {},
    connectImpl: async () => ({
      createBrowserContext: async () => ({
        newPage: async () => {
          const emitter = new EventEmitter();
          const mainFrame = {};
          return {
            mainFrame: () => mainFrame,
            on: (ev, fn) => emitter.on(ev, fn),
            goto: async (url, opts) => {
              seenGotoTimeout = opts.timeout;
              const reqObj = { id: "sub-1" };
              emitter.emit("response", {
                status: () => 200,
                headers: () => ({ "content-type": "text/html" }),
                url: () => url,
                frame: () => mainFrame,
                request: () => ({ isNavigationRequest: () => true }),
              });
              emitter.emit("load");
              emitter.emit("request", reqObj);
              setTimeout(() => {
                inflightDone = true;
                emitter.emit("requestfinished", reqObj);
              }, 80);
              return { status: () => 200, headers: () => ({ "content-type": "text/html" }) };
            },
            evaluate: async () => ({
              html: "<html><head><title>OK</title></head><body><main>Rendered Lightpanda article content with enough text.</main></body></html>",
              innerText: "Rendered Lightpanda article content with enough text.",
              title: "OK",
              url: "https://example.com/ok",
            }),
            content: async () => "<html><body>ok</body></html>",
            title: async () => "OK",
            url: () => "https://example.com/ok",
          };
        },
      }),
      disconnect: async () => {},
    }),
    deadlineGraceMs: 200,
  });

  const res1 = await scrape1({ url: "https://example.com/ok", timeout_ms: 60000 });
  assert.equal(res1.http_status, 200);
  assert.equal(res1.load_capped, false);
  assert.equal(inflightDone, true, "expected post-load settle to wait for inflight request");
  assert.ok(seenGotoTimeout > 0 && seenGotoTimeout <= LOAD_CAP_MS, `got ${seenGotoTimeout}`);

  // 2. Timeout before load with committed 200 document rescues with load_capped=true and skips settle.
  let lateReqSeenDuringSettle = false;
  const child2 = makeFakeChild();
  const scrape2 = createLightpandaScrapeFn({
    spawnImpl: () => child2,
    pickFreePortImpl: async () => 19993,
    waitForPortImpl: async () => {},
    connectImpl: async () => ({
      createBrowserContext: async () => ({
        newPage: async () => {
          const emitter = new EventEmitter();
          const mainFrame = {};
          return {
            mainFrame: () => mainFrame,
            on: (ev, fn) => emitter.on(ev, fn),
            goto: async (url) => {
              emitter.emit("response", {
                status: () => 200,
                headers: () => ({ "content-type": "text/html" }),
                url: () => url,
                frame: () => mainFrame,
                request: () => ({ isNavigationRequest: () => true }),
              });
              const reqObj = { id: "stuck-1" };
              emitter.emit("request", reqObj);
              setTimeout(() => {
                lateReqSeenDuringSettle = true;
                emitter.emit("requestfinished", reqObj);
              }, 300);
              const err = new Error("Navigation timeout of 25000 ms exceeded");
              err.name = "TimeoutError";
              throw err;
            },
            evaluate: async () => ({
              html: "<html><head><title>Capped</title></head><body><main>Committed partial Lightpanda page content with enough text.</main></body></html>",
              innerText: "Committed partial Lightpanda page content with enough text.",
              title: "Capped",
              url: "https://example.com/capped",
            }),
            content: async () => "<html><body>" + "x".repeat(250) + "</body></html>",
            title: async () => "Capped",
            url: () => "https://example.com/capped",
          };
        },
      }),
      disconnect: async () => {},
    }),
    deadlineGraceMs: 200,
  });

  const res2 = await scrape2({ url: "https://example.com/capped", timeout_ms: 5000 });
  assert.equal(res2.http_status, 200);
  assert.equal(res2.load_capped, true);
  assert.equal(lateReqSeenDuringSettle, false, "settle must be skipped when load_capped=true");

  // 3. 302 redirect stall with >200-char body must NOT be rescued as load_capped=true.
  const child3 = makeFakeChild();
  const scrape3 = createLightpandaScrapeFn({
    spawnImpl: () => child3,
    pickFreePortImpl: async () => 19992,
    waitForPortImpl: async () => {},
    connectImpl: async () => ({
      createBrowserContext: async () => ({
        newPage: async () => {
          const emitter = new EventEmitter();
          const mainFrame = {};
          return {
            mainFrame: () => mainFrame,
            on: (ev, fn) => emitter.on(ev, fn),
            goto: async (url) => {
              emitter.emit("response", {
                status: () => 302,
                headers: () => ({ location: "https://example.com/next" }),
                url: () => url,
                frame: () => mainFrame,
                request: () => ({ isNavigationRequest: () => true }),
              });
              const err = new Error("Navigation timeout exceeded");
              err.name = "TimeoutError";
              throw err;
            },
            content: async () => "<html><body>" + "Redirecting... ".repeat(30) + "</body></html>",
            url: () => "https://example.com/old",
          };
        },
      }),
      disconnect: async () => {},
    }),
    deadlineGraceMs: 200,
  });

  await assert.rejects(
    () => scrape3({ url: "https://example.com/old", timeout_ms: 5000 }),
    /Navigation timeout exceeded/,
  );

  // 4. Late `load` firing during partial DOM extraction after goto timeout must NOT clear load_capped.
  let lateSettleRan = false;
  const child4 = makeFakeChild();
  const scrape4 = createLightpandaScrapeFn({
    spawnImpl: () => child4,
    pickFreePortImpl: async () => 19991,
    waitForPortImpl: async () => {},
    connectImpl: async () => ({
      createBrowserContext: async () => ({
        newPage: async () => {
          const emitter = new EventEmitter();
          const mainFrame = {};
          return {
            mainFrame: () => mainFrame,
            on: (ev, fn) => emitter.on(ev, fn),
            goto: async (url) => {
              emitter.emit("response", {
                status: () => 200,
                headers: () => ({ "content-type": "text/html" }),
                url: () => url,
                frame: () => mainFrame,
                request: () => ({ isNavigationRequest: () => true }),
              });
              const reqObj = { id: "late-1" };
              emitter.emit("request", reqObj);
              setTimeout(() => {
                lateSettleRan = true;
                emitter.emit("requestfinished", reqObj);
              }, 250);
              const err = new Error("Navigation timeout exceeded");
              err.name = "TimeoutError";
              throw err;
            },
            content: async () => {
              // Emit late `load` while safePageContent is awaiting!
              emitter.emit("load");
              return "<html><body>" + "x".repeat(250) + "</body></html>";
            },
            evaluate: async () => ({
              html: "<html><head><title>LateLoad</title></head><body><main>Committed partial Lightpanda page content with enough text.</main></body></html>",
              innerText: "Committed partial Lightpanda page content with enough text.",
              title: "LateLoad",
              url: "https://example.com/late-load",
            }),
            title: async () => "LateLoad",
            url: () => "https://example.com/late-load",
          };
        },
      }),
      disconnect: async () => {},
    }),
    deadlineGraceMs: 200,
  });

  const res4 = await scrape4({ url: "https://example.com/late-load", timeout_ms: 5000 });
  assert.equal(res4.http_status, 200);
  assert.equal(res4.load_capped, true, "late load event during partial capture must not clear load_capped");
  assert.equal(lateSettleRan, false, "settle must stay skipped when load fired after timeout");

  // 5. Non-timeout navigation error containing /timeout-guide in the URL must NOT be rescued.
  const { isTimeoutError } = await import("../_shared/node_runtime.mjs");
  assert.equal(
    isTimeoutError(new Error('net::ERR_ABORTED at "https://example.com/timeout-guide"')),
    false,
  );
  assert.equal(
    isTimeoutError(new Error('net::ERR_ABORTED at "https://example.com/guide(v2)/timeout-guide"')),
    false,
  );
  assert.equal(
    isTimeoutError(new Error("Page.goto: Timeout 25000ms exceeded.")),
    true,
  );

  const child5 = makeFakeChild();
  const scrape5 = createLightpandaScrapeFn({
    spawnImpl: () => child5,
    pickFreePortImpl: async () => 19990,
    waitForPortImpl: async () => {},
    connectImpl: async () => ({
      createBrowserContext: async () => ({
        newPage: async () => {
          const emitter = new EventEmitter();
          const mainFrame = {};
          return {
            mainFrame: () => mainFrame,
            on: (ev, fn) => emitter.on(ev, fn),
            goto: async (url) => {
              emitter.emit("response", {
                status: () => 200,
                headers: () => ({ "content-type": "text/html" }),
                url: () => url,
                frame: () => mainFrame,
                request: () => ({ isNavigationRequest: () => true }),
              });
              throw new Error(`net::ERR_ABORTED navigating to ${url}`);
            },
            content: async () => "<html><body>" + "x".repeat(250) + "</body></html>",
            url: () => "https://example.com/timeout-guide",
          };
        },
      }),
      disconnect: async () => {},
    }),
    deadlineGraceMs: 200,
  });

  await assert.rejects(
    () => scrape5({ url: "https://example.com/timeout-guide", timeout_ms: 5000 }),
    /ERR_ABORTED/,
  );
});
