"""Camoufox Firefox anti-detect adapter (headless='virtual', geoip, humanize)."""

from __future__ import annotations

import os
import sys
import time
from typing import Any

from camoufox.sync_api import Camoufox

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
    return any(tok in msg for tok in ("geoip", "proxy", "502", "503", "timed out", "connection"))


def _disable_offline_mmdb_refresh() -> None:
    """Prevent air-gapped runtime GitHub MMDB auto-updates when the baked database exists.

    Camoufox (camoucore in 0.5.11+, camoufox.geolocation in earlier releases) checks
    build_epoch > UPDATE_DAYS (8 days) and attempts to refresh the MMDB from github.com.
    Inside an air-gapped adapter container, we always keep using the baked local MMDB.
    """
    _geo = None
    for mod_path in ("camoucore.geolocation", "camoufox.geolocation"):
        try:
            _geo = __import__(mod_path, fromlist=["get_mmdb_path"])
            break
        except Exception:
            continue
    if _geo is None:
        return
    if getattr(_geo, "_proxier_offline_mmdb_guard", False):
        return

    orig_needs_update = getattr(_geo, "needs_update", None)
    orig_download_mmdb = getattr(_geo, "download_mmdb", None)
    get_mmdb_path = getattr(_geo, "get_mmdb_path", None)
    if not callable(get_mmdb_path):
        return

    def _has_baked_mmdb(config: Any = None) -> bool:
        try:
            v4 = get_mmdb_path("ipv4", config)
            v6 = get_mmdb_path("ipv6", config)
            return bool(v4 is not None and v4.exists() and v6 is not None and v6.exists())
        except Exception:
            return False

    if callable(orig_needs_update):
        def _offline_safe_needs_update(config: Any = None) -> bool:
            if _has_baked_mmdb(config):
                return False
            return bool(orig_needs_update(config))

        _geo.needs_update = _offline_safe_needs_update
        for mod_name, mod in list(sys.modules.items()):
            if (
                mod is not None
                and mod_name.startswith(("camoucore.", "camoufox.", "camoucat."))
                and getattr(mod, "needs_update", None) is orig_needs_update
            ):
                setattr(mod, "needs_update", _offline_safe_needs_update)

    if callable(orig_download_mmdb):
        def _offline_safe_download_mmdb(
            source: Any = None,
            progress_callback: Any = None,
            activate: bool = True,
            *args: Any,
            **kwargs: Any,
        ) -> Any:
            cfg = None
            if source:
                get_by_name = getattr(_geo, "_get_geoip_config_by_name", None)
                if not callable(get_by_name):
                    return orig_download_mmdb(source, progress_callback, activate, *args, **kwargs)
                try:
                    cfg = get_by_name(source)
                except Exception:
                    return orig_download_mmdb(source, progress_callback, activate, *args, **kwargs)
            else:
                try:
                    load_cfg = getattr(_geo, "load_geoip_config", None)
                    if callable(load_cfg):
                        cfg = load_cfg()
                except Exception:
                    return orig_download_mmdb(source, progress_callback, activate, *args, **kwargs)
            if _has_baked_mmdb(cfg):
                return None
            return orig_download_mmdb(source, progress_callback, activate, *args, **kwargs)

        _geo.download_mmdb = _offline_safe_download_mmdb
        for mod_name, mod in list(sys.modules.items()):
            if (
                mod is not None
                and mod_name.startswith(("camoucore.", "camoufox.", "camoucat."))
                and getattr(mod, "download_mmdb", None) is orig_download_mmdb
            ):
                setattr(mod, "download_mmdb", _offline_safe_download_mmdb)

    _geo._proxier_offline_mmdb_guard = True


def _scrape_in_worker(req: ScrapeRequest) -> ScrapeResult:
    proxy_cfg = parse_proxy_url(req.proxy_url)
    launch_kwargs: dict[str, Any] = {
        "headless": "virtual",
        "humanize": True,
    }
    if proxy_cfg:
        _disable_offline_mmdb_refresh()
        launch_kwargs["proxy"] = proxy_cfg
        launch_kwargs["geoip"] = True

    deadline = time.monotonic() + max(0.05, req.timeout_ms / 1000.0)
    last_exc: BaseException | None = None

    for attempt in range(2):
        try:
            with Camoufox(**launch_kwargs) as browser:
                # Call browser.new_page() directly so Camoufox preserves fpgen's
                # matched screen/viewport/locale/timezone fingerprint intact.
                page = browser.new_page()
                rem_ms = int((deadline - time.monotonic()) * 1000)
                if rem_ms <= 0:
                    raise TimeoutError(f"camoufox exceeded timeout_ms={req.timeout_ms}")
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
            if attempt == 0 and proxy_cfg and _is_transient_geoip_error(exc) and remaining > 10.0:
                time.sleep(0.5)
                continue
            raise

    assert last_exc is not None
    raise last_exc


def scrape(req: ScrapeRequest) -> ScrapeResult:
    return run_scrape_in_subprocess(
        os.path.abspath(__file__),
        req,
        adapter_slug="camoufox",
        grace_sec=8.0,
    )


if __name__ == "__main__":
    if "--worker" in sys.argv:
        raise SystemExit(run_worker_cli(_scrape_in_worker))
    serve_adapter("camoufox", scrape, supports_screenshots=True, tool_version=resolve_package_version("camoufox"))
