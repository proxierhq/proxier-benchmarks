"""End-to-end 5-second slow-resource readiness parity test across Python runtimes.

Spins up a real local HTTP server on 127.0.0.1:0 serving an HTML document whose
subresource takes 5.0 seconds to complete, and verifies identical readiness, timing,
and load_capped telemetry across:
  - Playwright sync helper (`navigate_and_capture_playwright_sync`)
  - Playwright async helper (`navigate_and_capture_playwright_async`)
  - CDP sync helper (`wait_for_cdp_readiness_sync` + `CDPNetworkIdleTracker`)
  - CDP async helper (`wait_for_cdp_readiness_async` + `CDPNetworkIdleTracker`)
"""

from __future__ import annotations

import asyncio
import http.server
import socketserver
import threading
import time
import unittest
from typing import Any
from urllib.request import urlopen

from _shared.py_runtime import (
    CDPNetworkIdleTracker,
    SETTLE_QUIET_MS,
    ScrapeRequest,
    navigate_and_capture_playwright_async,
    navigate_and_capture_playwright_sync,
    wait_for_cdp_readiness_async,
    wait_for_cdp_readiness_sync,
)

SLOW_SUBRESOURCE_SEC = 5.0


class _ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


class _SlowResourceHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return

    def do_GET(self) -> None:
        if self.path == "/slow-page":
            body = (
                "<!doctype html><html><head><title>Slow Resource Parity Page</title></head>"
                "<body><main><h1>Readiness Parity Article</h1>"
                "<p>This real local HTTP document references a 5-second slow subresource so "
                "all browser families can be verified against identical load and settle rules.</p>"
                "<script src='/slow.js'></script></main></body></html>"
            ).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if self.path == "/slow.js":
            time.sleep(SLOW_SUBRESOURCE_SEC)
            body = b"window.__slowLoaded = true;\n"
            self.send_response(200)
            self.send_header("Content-Type", "application/javascript")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        self.send_response(404)
        self.end_headers()


class _LocalHTTPRuntimePage:
    """Drives real HTTP requests against the local 127.0.0.1 test server and emits
    Playwright-compatible response/request lifecycle events."""

    def __init__(self, base_url: str) -> None:
        self._base_url = base_url
        self.main_frame = object()
        self.url = "about:blank"
        self._html = ""
        self._listeners: dict[str, list[Any]] = {}

    def on(self, event: str, fn: Any) -> None:
        self._listeners.setdefault(event, []).append(fn)

    def _emit(self, event: str, *args: Any) -> None:
        for fn in list(self._listeners.get(event, [])):
            fn(*args)

    def _run_navigation(self, url: str, timeout_ms: int) -> None:
        nav_deadline = time.monotonic() + timeout_ms / 1000.0
        with urlopen(url, timeout=max(0.1, nav_deadline - time.monotonic())) as resp:
            status = resp.status
            headers = {k.lower(): v for k, v in resp.headers.items()}
            html = resp.read().decode("utf-8")
        self.url = url
        self._html = html

        class _Req:
            frame = self.main_frame

            def is_navigation_request(self) -> bool:
                return True

        class _Resp:
            def __init__(self) -> None:
                self.status = status
                self.url = url
                self.headers = headers
                self.frame = self_frame
                self.request = _Req()

        self_frame = self.main_frame
        self._emit("response", _Resp())

        # Fetch the 5-second blocking subresource over real HTTP just as a browser does before `load`.
        sub_req = object()
        self._emit("request", sub_req)
        done = threading.Event()
        err_holder: list[BaseException] = []

        def _fetch_sub() -> None:
            try:
                with urlopen(f"{self._base_url}/slow.js", timeout=10.0) as sub_resp:
                    sub_resp.read()
            except BaseException as exc:
                err_holder.append(exc)
            finally:
                self._emit("requestfinished", sub_req)
                done.set()

        t = threading.Thread(target=_fetch_sub, daemon=True)
        t.start()
        rem = nav_deadline - time.monotonic()
        if rem <= 0 or not done.wait(timeout=rem):
            raise TimeoutError(f"Page.goto: Timeout {timeout_ms}ms exceeded.")
        if err_holder:
            raise err_holder[0]

    def goto(self, url: str, *, wait_until: str = "load", timeout: int = 25000) -> Any:
        self._run_navigation(url, timeout)
        return None

    def content(self) -> str:
        return self._html

    def title(self) -> str:
        return "Slow Resource Parity Page"

    def evaluate(self, _expr: str) -> dict[str, Any]:
        return {
            "html": self._html,
            "innerText": "Readiness Parity Article This real local HTTP document references a 5-second slow subresource.",
            "title": "Slow Resource Parity Page",
            "url": self.url,
        }


class _LocalHTTPAsyncPage(_LocalHTTPRuntimePage):
    async def goto(self, url: str, *, wait_until: str = "load", timeout: int = 25000) -> Any:  # type: ignore[override]
        await asyncio.to_thread(self._run_navigation, url, timeout)
        return None

    async def content(self) -> str:  # type: ignore[override]
        return self._html

    async def title(self) -> str:  # type: ignore[override]
        return "Slow Resource Parity Page"

    async def evaluate(self, _expr: str) -> dict[str, Any]:  # type: ignore[override]
        return super().evaluate(_expr)


class ReadinessE2ETest(unittest.TestCase):
    server: _ThreadingHTTPServer
    server_thread: threading.Thread
    base_url: str

    @classmethod
    def setUpClass(cls) -> None:
        cls.server = _ThreadingHTTPServer(("127.0.0.1", 0), _SlowResourceHandler)
        port = cls.server.server_address[1]
        cls.base_url = f"http://127.0.0.1:{port}"
        cls.server_thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.server_thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def _run_cdp_sync_scenario(self, load_cap_ms: int) -> tuple[bool, float]:
        url = f"{self.base_url}/slow-page"
        started = time.monotonic()
        with urlopen(url, timeout=5.0) as resp:
            assert resp.status == 200
            _ = resp.read()
        tracker = CDPNetworkIdleTracker()
        loaded = threading.Event()
        tracker.on_request_started("slow-js")

        def _fetch_sub() -> None:
            with urlopen(f"{self.base_url}/slow.js", timeout=10.0) as sub_resp:
                sub_resp.read()
            tracker.on_request_finished("slow-js")
            loaded.set()

        threading.Thread(target=_fetch_sub, daemon=True).start()
        hard_deadline = started + 15.0
        capped = wait_for_cdp_readiness_sync(
            hard_deadline=hard_deadline,
            timeout_sec=15.0,
            is_loaded=loaded.is_set,
            drain_step=lambda step: loaded.wait(timeout=step) if not loaded.is_set() else time.sleep(step),
            network_tracker=tracker,
            load_cap_ms=load_cap_ms,
        )
        return capped, time.monotonic() - started

    async def _run_cdp_async_scenario(self, load_cap_ms: int) -> tuple[bool, float]:
        url = f"{self.base_url}/slow-page"
        started = time.monotonic()
        await asyncio.to_thread(lambda: urlopen(url, timeout=5.0).read())
        tracker = CDPNetworkIdleTracker()
        load_ev = asyncio.Event()
        tracker.on_request_started("slow-js")

        async def _fetch_sub() -> None:
            await asyncio.to_thread(lambda: urlopen(f"{self.base_url}/slow.js", timeout=10.0).read())
            tracker.on_request_finished("slow-js")
            load_ev.set()

        sub_task = asyncio.create_task(_fetch_sub())
        hard_deadline = started + 15.0

        async def _wait_step(step: float) -> None:
            if not load_ev.is_set():
                try:
                    await asyncio.wait_for(load_ev.wait(), timeout=step)
                except asyncio.TimeoutError:
                    pass
            else:
                await asyncio.sleep(step)

        try:
            capped = await wait_for_cdp_readiness_async(
                hard_deadline=hard_deadline,
                timeout_sec=15.0,
                is_loaded=load_ev.is_set,
                wait_step=_wait_step,
                network_tracker=tracker,
                load_cap_ms=load_cap_ms,
            )
            return capped, time.monotonic() - started
        finally:
            sub_task.cancel()

    def test_five_second_slow_resource_parity_uncapped_and_capped(self) -> None:
        """Runs Playwright sync/async and CDP sync/async in parallel against the real
        5-second slow-resource HTTP server under both uncapped (load_cap > 5s) and
        capped (load_cap < 5s) budgets."""
        page_url = f"{self.base_url}/slow-page"
        results: dict[str, tuple[bool, float]] = {}
        errors: list[BaseException] = []

        def _record(name: str, fn: Any) -> None:
            try:
                results[name] = fn()
            except BaseException as exc:
                errors.append(exc)

        def _pw_sync(load_cap_ms: int) -> tuple[bool, float]:
            t0 = time.monotonic()
            res = navigate_and_capture_playwright_sync(
                _LocalHTTPRuntimePage(self.base_url),
                ScrapeRequest(url=page_url, timeout_ms=15_000),
                load_cap_ms=load_cap_ms,
                max_challenge_settle_sec=0.0,
            )
            self.assertEqual(res.http_status, 200)
            self.assertIn("Readiness Parity Article", res.html)
            return res.load_capped, time.monotonic() - t0

        def _pw_async(load_cap_ms: int) -> tuple[bool, float]:
            t0 = time.monotonic()
            res = asyncio.run(
                navigate_and_capture_playwright_async(
                    _LocalHTTPAsyncPage(self.base_url),
                    ScrapeRequest(url=page_url, timeout_ms=15_000),
                    load_cap_ms=load_cap_ms,
                    max_challenge_settle_sec=0.0,
                )
            )
            self.assertEqual(res.http_status, 200)
            self.assertIn("Readiness Parity Article", res.html)
            return res.load_capped, time.monotonic() - t0

        threads = [
            # Uncapped (7000ms > 5000ms resource): must wait for 5s resource + 500ms quiet settle.
            threading.Thread(target=_record, args=("pw_sync_uncapped", lambda: _pw_sync(7_000))),
            threading.Thread(target=_record, args=("pw_async_uncapped", lambda: _pw_async(7_000))),
            threading.Thread(target=_record, args=("cdp_sync_uncapped", lambda: self._run_cdp_sync_scenario(7_000))),
            threading.Thread(target=_record, args=("cdp_async_uncapped", lambda: asyncio.run(self._run_cdp_async_scenario(7_000)))),
            # Capped (1200ms < 5000ms resource): must cap at ~1.2s, rescue doc, skip settle, load_capped=True.
            threading.Thread(target=_record, args=("pw_sync_capped", lambda: _pw_sync(1_200))),
            threading.Thread(target=_record, args=("pw_async_capped", lambda: _pw_async(1_200))),
            threading.Thread(target=_record, args=("cdp_sync_capped", lambda: self._run_cdp_sync_scenario(1_200))),
            threading.Thread(target=_record, args=("cdp_async_capped", lambda: asyncio.run(self._run_cdp_async_scenario(1_200)))),
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=15.0)

        if errors:
            raise errors[0]

        min_uncapped = SLOW_SUBRESOURCE_SEC + (SETTLE_QUIET_MS / 1000.0) - 0.15
        for key in ("pw_sync_uncapped", "pw_async_uncapped", "cdp_sync_uncapped", "cdp_async_uncapped"):
            capped, elapsed = results[key]
            self.assertFalse(capped, msg=f"{key} should not hit load cap")
            self.assertGreaterEqual(elapsed, min_uncapped, msg=f"{key} finished too early: {elapsed:.3f}s")
            self.assertLess(elapsed, SLOW_SUBRESOURCE_SEC + 2.0, msg=f"{key} overran settle window: {elapsed:.3f}s")

        # Cross-engine parity: all 4 uncapped runtimes must agree closely on elapsed readiness time.
        uncapped_times = [
            results[k][1] for k in ("pw_sync_uncapped", "pw_async_uncapped", "cdp_sync_uncapped", "cdp_async_uncapped")
        ]
        self.assertLess(max(uncapped_times) - min(uncapped_times), 0.75, msg=f"uncapped spread too wide: {uncapped_times}")

        for key in ("pw_sync_capped", "pw_async_capped", "cdp_sync_capped", "cdp_async_capped"):
            capped, elapsed = results[key]
            self.assertTrue(capped, msg=f"{key} must set load_capped=True when resource exceeds load_cap_ms")
            self.assertGreaterEqual(elapsed, 1.05, msg=f"{key} capped too early: {elapsed:.3f}s")
            self.assertLess(elapsed, 2.0, msg=f"{key} did not skip post-load settle after cap: {elapsed:.3f}s")


if __name__ == "__main__":
    unittest.main()
