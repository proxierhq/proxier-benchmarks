/**
 * Crawlee adapter (PlaywrightCrawler with BrowserPool fingerprints, headed via Xvfb).
 */

import { Configuration, PlaywrightCrawler, ProxyConfiguration } from "crawlee";
import {
  DEFAULT_TIMEOUT_MS,
  attachMainFrameResponseTracker,
  computeLoadTimeoutMs,
  hasCommittedDocument,
  isTimeoutError,
  navigateAndCapturePlaywright,
  resolvePackageVersion,
  safePageContent,
  serveAdapter,
} from "./_shared/node_runtime.mjs";

async function scrape(req) {
  const timeoutMs = Math.max(5000, Number(req.timeout_ms) || DEFAULT_TIMEOUT_MS);
  const deadlineMs = Date.now() + timeoutMs;
  const timeoutSecs = Math.max(5, Math.ceil(timeoutMs / 1000));
  const initialLoadCapSecs = Math.max(
    1,
    Math.ceil(computeLoadTimeoutMs(deadlineMs, timeoutMs) / 1000),
  );
  const memoryMbytes = Number.parseInt(process.env.CRAWLEE_MEMORY_MBYTES || "3600", 10) || 3600;
  const config = new Configuration({
    persistStorage: false,
    memoryMbytes,
  });

  let captured = null;
  let capturedErr = null;
  let tracker = null;
  let trackedPage = null;
  let loadFired = false;

  const proxyConfiguration = req.proxy_url
    ? new ProxyConfiguration({ proxyUrls: [req.proxy_url] })
    : undefined;

  const crawler = new PlaywrightCrawler({
    configuration: config,
    headless: false,
    maxConcurrency: 1,
    maxRequestRetries: 0,
    retryOnBlocked: false,
    blockedStatusCodes: [],
    navigationTimeoutSecs: initialLoadCapSecs,
    requestHandlerTimeoutSecs: timeoutSecs + 15,
    proxyConfiguration,
    launchContext: {
      launchOptions: {
        args: ["--no-sandbox", "--disable-dev-shm-usage"],
      },
    },
    preNavigationHooks: [
      async ({ page, gotoOptions }) => {
        trackedPage = page;
        loadFired = false;
        tracker = attachMainFrameResponseTracker(page);
        if (typeof page.on === "function") {
          page.on("load", () => {
            loadFired = true;
          });
        }
        await page.setViewportSize({ width: 1280, height: 720 }).catch(() => {});
        const navBudgetMs = computeLoadTimeoutMs(deadlineMs, timeoutMs);
        if (navBudgetMs <= 0) {
          throw new Error("TimeoutError: crawlee-js scrape exceeded timeout_ms before navigation");
        }
        if (gotoOptions && typeof gotoOptions === "object") {
          gotoOptions.waitUntil = "load";
          gotoOptions.timeout = navBudgetMs;
        }
      },
    ],
    async requestHandler({ page, response }) {
      captured = await navigateAndCapturePlaywright(page, req, {
        skipGoto: true,
        initialResponse: response,
        tracker,
        deadlineMs,
        loadCapped: false,
      });
    },
    async failedRequestHandler(ctx, error) {
      // Snapshot load state synchronously before any await so a late `load` event
      // arriving during partial DOM extraction cannot clear load_capped.
      const wasLoadFired = loadFired;
      // In Crawlee 4.0.0, `ctx.response` is a throwing getter when navigation fails
      // before returning a response. Access `page` and `response` defensively so
      // tracker-based partial recovery and original error propagation never crash.
      let activePage = trackedPage;
      let resp = null;
      try {
        if (ctx?.page) activePage = ctx.page;
      } catch {
        // Keep trackedPage fallback.
      }
      try {
        resp = ctx?.response ?? null;
      } catch {
        resp = null;
      }
      if (activePage && tracker && isTimeoutError(error)) {
        let curUrl = "";
        try {
          curUrl = String(activePage.url?.() || "");
        } catch {
          curUrl = "";
        }
        const partialHtml = await safePageContent(activePage, 2, deadlineMs).catch(() => "");
        if (hasCommittedDocument(tracker.status, curUrl, partialHtml)) {
          try {
            captured = await navigateAndCapturePlaywright(activePage, req, {
              skipGoto: true,
              initialResponse: resp,
              tracker,
              deadlineMs,
              loadCapped: !wasLoadFired,
            });
            return;
          } catch {
            // Fall through to report the underlying error.
          }
        }
      }
      capturedErr = error;
    },
  });

  try {
    await crawler.run([req.url]);
  } finally {
    if (typeof crawler.destroy === "function") {
      await crawler.destroy().catch(() => {});
    } else {
      await crawler.teardown().catch(() => {});
    }
  }

  if (captured) {
    return captured;
  }
  if (capturedErr) {
    throw capturedErr;
  }
  throw new Error("crawlee-js completed without capturing a response");
}

serveAdapter({
  adapterSlug: "crawlee-js",
  scrapeFn: scrape,
  supportsScreenshots: true,
  toolVersion: resolvePackageVersion("crawlee"),
});
