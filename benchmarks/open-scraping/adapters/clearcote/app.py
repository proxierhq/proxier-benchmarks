"""Clearcote browser adapter (keyless BSD-3 community open build, headed via Xvfb, geoip, seeded persona)."""

from __future__ import annotations

import os
import secrets
import sys
import time
from typing import Any

from clearcote import launch

from _shared.py_runtime import (
    ScrapeRequest,
    ScrapeResult,
    navigate_and_capture_playwright_sync,
    parse_proxy_url,
    resolve_package_version,
    run_scrape_in_subprocess,
    run_worker_cli,
    serve_adapter,
)


def _is_transient_geoip_error(exc: BaseException) -> bool:
    msg = f"{type(exc).__name__} {exc}".lower()
    return any(tok in msg for tok in ("geoip", "exit ip", "region", "proxy", "502", "503", "timed out"))


def _disable_offline_mmdb_refresh() -> None:
    """Keep using Clearcote's baked MMDB offline instead of failing after MMDB_MAX_AGE_DAYS."""
    try:
        from clearcote import geoip as _geo
    except Exception:
        return
    if getattr(_geo, "_proxier_offline_mmdb_guard", False):
        return

    orig_ensure_mmdb = getattr(_geo, "_ensure_mmdb", None)
    geo_cache_root = getattr(_geo, "_geo_cache_root", None)
    if not callable(orig_ensure_mmdb) or not callable(geo_cache_root):
        return

    def _offline_safe_ensure_mmdb(quiet: bool) -> Any:
        try:
            mmdb = os.path.join(geo_cache_root(), "geoip-aio-all.mmdb")
            if os.path.exists(mmdb):
                return mmdb
        except Exception:
            pass
        return orig_ensure_mmdb(quiet)

    _geo._ensure_mmdb = _offline_safe_ensure_mmdb
    _geo._proxier_offline_mmdb_guard = True


def _scrape_in_worker(req: ScrapeRequest) -> ScrapeResult:
    deadline = time.monotonic() + max(0.05, req.timeout_ms / 1000.0)
    proxy_cfg = parse_proxy_url(req.proxy_url)
    launch_kwargs: dict[str, Any] = {
        "fingerprint": secrets.token_hex(8),
        "headless": False,
        "geoip": bool(proxy_cfg),
        "args": ["--no-sandbox", "--disable-dev-shm-usage"],
    }
    if proxy_cfg:
        _disable_offline_mmdb_refresh()
        launch_kwargs["proxy"] = proxy_cfg

    last_exc: BaseException | None = None
    for attempt in range(2):
        browser = None
        try:
            browser = launch(**launch_kwargs)
            # Call browser.new_page() directly so Clearcote preserves its persona-matched
            # viewport, timezone, locale, and fingerprint surface intact.
            page = browser.new_page()
            rem_ms = int((deadline - time.monotonic()) * 1000)
            if rem_ms <= 0:
                raise TimeoutError(f"clearcote exceeded timeout_ms={req.timeout_ms}")
            attempt_req = ScrapeRequest(
                url=req.url,
                proxy_url=req.proxy_url,
                timeout_ms=rem_ms,
                capture_screenshot=req.capture_screenshot,
            )
            return navigate_and_capture_playwright_sync(page, attempt_req, deadline=deadline)
        except Exception as exc:
            last_exc = exc
            remaining = deadline - time.monotonic()
            if attempt == 0 and proxy_cfg and _is_transient_geoip_error(exc) and remaining > 12.0:
                time.sleep(0.5)
                continue
            raise
        finally:
            if browser is not None:
                try:
                    browser.close()
                except Exception:
                    pass

    assert last_exc is not None
    raise last_exc


def scrape(req: ScrapeRequest) -> ScrapeResult:
    return run_scrape_in_subprocess(
        os.path.abspath(__file__),
        req,
        adapter_slug="clearcote",
        grace_sec=8.0,
    )


if __name__ == "__main__":
    if "--worker" in sys.argv:
        raise SystemExit(run_worker_cli(_scrape_in_worker))
    serve_adapter("clearcote", scrape, supports_screenshots=True, tool_version=resolve_package_version("clearcote"))
