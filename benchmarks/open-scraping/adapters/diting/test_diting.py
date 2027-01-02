"""Unit tests for the Diting adapter: proxy gating, CDP readiness tracking, and result construction."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
import types
import unittest

ADAPTERS_DIR = str(Path(__file__).resolve().parent.parent)
if ADAPTERS_DIR not in sys.path:
    sys.path.insert(0, ADAPTERS_DIR)

from _shared.py_runtime import ScrapeRequest, scrub_proxy_credentials  # noqa: E402


def _load_diting_module() -> types.ModuleType:
    injected_stub = False
    if "websocket" not in sys.modules:
        stub = types.ModuleType("websocket")
        stub.WebSocket = object  # type: ignore[attr-defined]
        stub.WebSocketTimeoutException = TimeoutError  # type: ignore[attr-defined]
        sys.modules["websocket"] = stub
        injected_stub = True
    try:
        mod_path = Path(ADAPTERS_DIR) / "diting" / "app.py"
        spec = importlib.util.spec_from_file_location("proxier_test_diting", mod_path)
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        if injected_stub:
            sys.modules.pop("websocket", None)


class TestDitingAdapter(unittest.TestCase):
    def setUp(self) -> None:
        self.mod = _load_diting_module()

    def test_malformed_proxy_urls_fail_closed_with_scrubbed_credentials(self) -> None:
        for bad in (
            "not-a-url",
            "ftp://proxy.example.com:8080",
            "http://proxy.example.com",
            "http://user:secret@proxy.example.com:99999",
            "http://proxy.example.com:8080/bad\nline",
            "http://a@b@proxy.example.com:8080",
            "http://bad_host!name:8080",
            "http://proxy.example.com:8080/extra?x=1",
        ):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    self.mod.validate_proxy_url(bad)
                res = self.mod.scrape(
                    ScrapeRequest(url="https://example.com", proxy_url=bad, timeout_ms=5000)
                )
                self.assertEqual(res.error_kind, "proxy_error")
                self.assertEqual(res.http_status, 0)
                self.assertNotIn("secret", scrub_proxy_credentials(res.error_message, bad))

    def test_valid_proxy_is_canonically_rebuilt_with_encoded_credentials(self) -> None:
        canonical, host = self.mod.validate_proxy_url("HTTP://user%20name:p%3Ass@GO-ENGINE:8081")
        self.assertEqual(canonical, "http://user%20name:p%3Ass@go-engine:8081")
        self.assertEqual(host, "go-engine")

        ipv6_url, ipv6_host = self.mod.validate_proxy_url("http://u:p@[::1]:8081")
        self.assertEqual(ipv6_url, "http://u:p@[::1]:8081")
        self.assertEqual(ipv6_host, "::1")

    def test_private_network_env_gating_only_allows_allowlisted_proxy_host(self) -> None:
        base = {
            "PATH": "/usr/bin",
            "DITING_ALLOW_PRIVATE_NETWORK": "1",
            "HTTP_PROXY": "http://ambient:8080",
            "DITING_PROXY": "http://ambient:8080",
        }
        direct = self.mod.build_diting_env(
            18089,
            proxy_host=None,
            allowed_private_proxy_hosts=frozenset({"go-engine"}),
            base_env=base,
        )
        self.assertEqual(direct["DITING_BIND"], "127.0.0.1:18089")
        self.assertEqual(direct["DITING_NO_PLUGINS"], "1")
        self.assertNotIn("DITING_ALLOW_PRIVATE_NETWORK", direct)
        self.assertNotIn("HTTP_PROXY", direct)
        self.assertNotIn("DITING_PROXY", direct)

        untrusted = self.mod.build_diting_env(
            18089,
            proxy_host="127.0.0.1",
            allowed_private_proxy_hosts=frozenset({"go-engine"}),
            base_env=base,
        )
        self.assertNotIn("DITING_ALLOW_PRIVATE_NETWORK", untrusted)

        trusted = self.mod.build_diting_env(
            18089,
            proxy_host="go-engine",
            allowed_private_proxy_hosts=frozenset({"go-engine"}),
            base_env=base,
        )
        self.assertEqual(trusted.get("DITING_ALLOW_PRIVATE_NETWORK"), "1")

    def test_cdp_session_tracks_inflight_requests_load_and_main_frame_status(self) -> None:
        sess = self.mod._DitingCDPSession(ws=object())
        sess._handle_event(
            {
                "method": "Network.responseReceived",
                "params": {
                    "frameId": "main",
                    "loaderId": "l1",
                    "type": "Document",
                    "response": {
                        "url": "https://example.com/article",
                        "status": 200,
                        "headers": {"Content-Type": "text/html; charset=utf-8"},
                    },
                },
            }
        )
        sess._handle_event({"method": "Network.requestWillBeSent", "params": {"requestId": "r1"}})
        self.assertEqual(sess.network_tracker.inflight_count, 1)
        sess._handle_event({"method": "Network.loadingFinished", "params": {"requestId": "r1"}})
        self.assertEqual(sess.network_tracker.inflight_count, 0)
        sess._handle_event({"method": "Page.loadEventFired", "params": {}})
        self.assertTrue(sess.load_fired)
        self.assertEqual(sess.main_status, 200)
        self.assertEqual(sess.final_url, "https://example.com/article")

    def test_build_result_preserves_load_capped_screenshot_and_ignores_spoofed_chrome_error(
        self,
    ) -> None:
        req = ScrapeRequest(url="https://example.com/page", timeout_ms=5000, capture_screenshot=True)
        res = self.mod._build_diting_scrape_result(
            {
                "html": "<html><head><title>Diting Test</title></head><body><p>Rendered text</p></body></html>",
                "inner_text": "Rendered text",
                "inner_text_len": 13,
                "has_inner_text": True,
                "title": "Diting Test",
                "url": "chrome-error://chromewebdata/",
                "cdp_url": "https://example.com/page",
                "status": 200,
                "headers": {"Content-Type": "text/html"},
            },
            req,
            screenshot_bytes=b"\x89PNG\r\n\x1a\nfake",
            load_capped=True,
        )
        self.assertEqual(res.http_status, 200)
        self.assertEqual(res.final_url, "https://example.com/page")
        self.assertTrue(res.load_capped)
        self.assertTrue(res.visible_text_is_rendered)
        self.assertEqual(res.screenshot_bytes, b"\x89PNG\r\n\x1a\nfake")


if __name__ == "__main__":
    unittest.main()
