"""SeleniumBase Pure CDP Mode adapter (headed via Xvfb)."""

from __future__ import annotations

import asyncio
import base64
import os
import sys
import time
from typing import Any
from urllib.parse import unquote, urlparse

import mycdp
from seleniumbase import sb_cdp

from _shared.py_runtime import (
    CDPNetworkIdleTracker,
    CHALLENGE_SETTLE_MAX_SEC,
    RENDERED_SNAPSHOT_CDP_JS,
    ScrapeRequest,
    ScrapeResult,
    compute_load_timeout_ms,
    extract_html_metadata_with_count,
    filter_headers_subset,
    init_cdp_nav_state,
    is_navigation_in_flight_error,
    looks_like_challenge,
    parse_rendered_snapshot_payload,
    record_cdp_document_response,
    record_cdp_frame_navigated,
    record_cdp_same_document_nav,
    resolve_package_version,
    run_scrape_in_subprocess,
    run_worker_cli,
    select_cdp_final_url,
    serve_adapter,
    wait_for_cdp_readiness_sync,
)


def _format_sb_proxy(proxy_url: str) -> tuple[str | None, tuple[str, str] | None, str]:
    """Parse proxy_url into (sb_proxy_arg, cdp_auth_creds, host_port).

    Always pass only host:port to sb_cdp.Chrome(proxy=...) and supply decoded
    credentials solely through our own CDP Fetch.AuthRequired handler. Passing
    user:pass@host:port directly to SeleniumBase 4.60.1 activates its built-in
    auth handler, which responds with proxy credentials to origin (non-proxy)
    HTTP auth challenges as well.
    """
    cleaned = (proxy_url or "").strip()
    if not cleaned:
        return None, None, ""
    parsed = urlparse(cleaned)
    if not parsed.hostname:
        return None, None, ""
    host = parsed.hostname
    if ":" in host and not host.startswith("["):
        host = f"[{host}]"
    try:
        port = parsed.port
    except ValueError:
        return None, None, ""
    if port is None:
        scheme = (parsed.scheme or "http").lower()
        if scheme == "https":
            port = 443
        elif scheme in ("socks5", "socks5h", "socks4", "socks4a"):
            port = 1080
        else:
            port = 80
    host_port = f"{host}:{port}"
    if parsed.username is not None:
        user = unquote(parsed.username)
        pwd = unquote(parsed.password or "")
        return host_port, (user, pwd), host_port
    return host_port, None, host_port


def _auth_challenge_matches_proxy(origin: str, proxy_host_port: str) -> bool:
    """Return True only when a CDP AuthChallenge origin matches our configured proxy endpoint."""
    raw_origin = (origin or "").strip()
    raw_proxy = (proxy_host_port or "").strip()
    if not raw_origin or not raw_proxy:
        return False
    try:
        parsed_origin = urlparse(raw_origin if "://" in raw_origin else f"http://{raw_origin}")
        parsed_proxy = urlparse(f"http://{raw_proxy}")
        origin_host = parsed_origin.hostname
        proxy_host = parsed_proxy.hostname
        origin_port = parsed_origin.port
        proxy_port = parsed_proxy.port
    except ValueError:
        return False
    if not origin_host or not proxy_host or proxy_port is None:
        return False
    if origin_host.lower() != proxy_host.lower():
        return False
    if origin_port is None:
        origin_port = 443 if parsed_origin.scheme.lower() == "https" else 80
    return origin_port == proxy_port


def _cdp_run_bounded(sb: Any, coro: Any, deadline: float, cap_sec: float | None = None) -> Any:
    rem = deadline - time.monotonic()
    if rem <= 0.05:
        if hasattr(coro, "close"):
            coro.close()
        raise TimeoutError("seleniumbase CDP call exceeded scrape deadline")
    budget = min(rem, cap_sec) if cap_sec is not None else rem
    try:
        return sb.loop.run_until_complete(asyncio.wait_for(coro, timeout=budget))
    except asyncio.TimeoutError as exc:
        raise TimeoutError("seleniumbase CDP call timed out") from exc


def _sleep_sb_cdp(sb: Any, step: float) -> None:
    if step <= 0:
        return
    loop = getattr(sb, "loop", None)
    if loop is not None and callable(getattr(loop, "run_until_complete", None)):
        loop.run_until_complete(asyncio.sleep(step))
    else:
        sb.sleep(step)


def _read_sb_snapshot(sb: Any, captured: dict[str, Any], deadline: float) -> dict[str, Any]:
    """Read an atomic single-eval JS snapshot paired with main-frame status/headers."""
    for attempt in range(2):
        if time.monotonic() >= deadline:
            break
        nav_seq_before = int(captured.get("nav_seq") or 0)
        status_before = int(captured.get("status") or 0)
        headers_before = dict(captured.get("headers") or {})
        cap_url_before = str(captured.get("url") or "").strip()
        if not captured.get("frame_navigated_seen") and not cap_url_before.lower().startswith("chrome-error://"):
            sb_page = getattr(sb, "page", None)
            target_url = str(
                getattr(getattr(sb_page, "target", None), "url", "")
                or getattr(sb_page, "url", "")
                or ""
            ).strip()
            if target_url.lower().startswith("chrome-error://"):
                cap_url_before = target_url
                status_before = 0
                headers_before = {}

        parsed: dict[str, Any] | None = None
        try:
            raw = _cdp_run_bounded(
                sb,
                sb.page.evaluate(RENDERED_SNAPSHOT_CDP_JS),
                deadline,
                cap_sec=3.0,
            )
            parsed = parse_rendered_snapshot_payload(raw)
        except Exception as exc:
            if attempt == 0 and is_navigation_in_flight_error(exc) and (deadline - time.monotonic()) > 0.3:
                sleep_s = min(0.25, deadline - time.monotonic())
                if sleep_s > 0:
                    _sleep_sb_cdp(sb, sleep_s)
                continue
            parsed = None

        if parsed is None:
            html_val = ""
            for _ in range(2):
                if time.monotonic() >= deadline:
                    break
                try:
                    html_val = str(
                        _cdp_run_bounded(sb, sb.page.get_content(), deadline, cap_sec=3.0) or ""
                    )
                    break
                except Exception:
                    rem = deadline - time.monotonic()
                    if rem <= 0.3:
                        break
                    _sleep_sb_cdp(sb, min(0.25, rem))
            title_val = ""
            if time.monotonic() < deadline:
                try:
                    raw_t = _cdp_run_bounded(sb, sb.page.evaluate("document.title"), deadline, cap_sec=1.5)
                    if isinstance(raw_t, str):
                        title_val = raw_t
                except Exception:
                    title_val = ""
            url_val = ""
            if time.monotonic() < deadline:
                try:
                    raw_u = _cdp_run_bounded(sb, sb.page.evaluate("window.location.href"), deadline, cap_sec=1.5)
                    if isinstance(raw_u, str):
                        url_val = raw_u.strip()
                        if url_val.lower().startswith("chrome-error://"):
                            url_val = ""
                except Exception:
                    url_val = ""
            parsed = {
                "html": html_val,
                "inner_text": "",
                "inner_text_len": 0,
                "has_inner_text": False,
                "title": title_val,
                "url": url_val,
            }

        nav_seq_after = int(captured.get("nav_seq") or 0)
        if nav_seq_after != nav_seq_before and attempt == 0 and (deadline - time.monotonic()) > 0.25:
            continue
        return {
            **parsed,
            "status": status_before,
            "headers": headers_before,
            "cap_url": cap_url_before,
            "nav_seq": nav_seq_before,
            "nav_drifted": nav_seq_after != nav_seq_before,
        }

    return {
        "html": "",
        "inner_text": "",
        "has_inner_text": False,
        "title": "",
        "url": "",
        "status": int(captured.get("status") or 0),
        "headers": dict(captured.get("headers") or {}),
        "cap_url": str(captured.get("url") or ""),
        "nav_seq": int(captured.get("nav_seq") or 0),
        "nav_drifted": False,
    }


def _capture_sb_screenshot_and_sync(
    sb: Any,
    req: ScrapeRequest,
    captured: dict[str, Any],
    snap: dict[str, Any],
    deadline: float,
) -> tuple[bytes | None, dict[str, Any]]:
    """Capture optional screenshot and re-read an atomic post-screenshot snapshot
    so screenshot, DOM, innerText, title, URL, status, and headers stay aligned."""
    pre_shot_nav_seq = int(snap.get("nav_seq") or 0)
    pre_shot_url = str(snap.get("cap_url") or snap.get("url") or "")
    screenshot_bytes: bytes | None = None
    screenshot_attempted = False
    screenshot_retried = False
    if req.capture_screenshot:
        for attempt in range(2):
            rem_shot = deadline - time.monotonic()
            if rem_shot <= 0.3:
                break
            screenshot_attempted = True
            try:
                shot_b64 = _cdp_run_bounded(
                    sb,
                    sb.page.send(mycdp.page.capture_screenshot(format_="png")),
                    deadline,
                    cap_sec=4.0,
                )
                if isinstance(shot_b64, str) and shot_b64:
                    screenshot_bytes = base64.b64decode(shot_b64)
                break
            except Exception as exc:
                if (
                    attempt == 0
                    and is_navigation_in_flight_error(exc)
                    and (deadline - time.monotonic()) > 0.5
                ):
                    screenshot_retried = True
                    sleep_s = min(0.4, deadline - time.monotonic() - 0.2)
                    if sleep_s > 0:
                        _sleep_sb_cdp(sb, sleep_s)
                    continue
                screenshot_bytes = None
                break

    seq_after_shot = int(captured.get("nav_seq") or 0)
    url_after_shot = str(captured.get("url") or "")
    nav_shifted = seq_after_shot != pre_shot_nav_seq
    url_shifted = bool(url_after_shot and url_after_shot != "about:blank" and url_after_shot != pre_shot_url)
    shot_drifted = nav_shifted or url_shifted or screenshot_retried
    post_sync_ok = False

    if (screenshot_attempted or nav_shifted or url_shifted) and (deadline - time.monotonic()) > 0.15:
        refresh_seq_before = int(captured.get("nav_seq") or 0)
        try:
            post_snap = _read_sb_snapshot(sb, captured, deadline)
            refresh_seq_after = int(captured.get("nav_seq") or 0)
            has_content = bool(post_snap.get("html") or post_snap.get("has_inner_text"))
            crossed_nav_during_refresh = (
                refresh_seq_after != refresh_seq_before
                or int(post_snap.get("nav_seq") or 0) != refresh_seq_after
                or bool(post_snap.get("nav_drifted"))
            )
            if has_content and not crossed_nav_during_refresh:
                snap = post_snap
                post_sync_ok = refresh_seq_after == seq_after_shot
            elif has_content and not bool(post_snap.get("nav_drifted")):
                snap = post_snap
                post_sync_ok = False
        except Exception:
            post_sync_ok = False

    if screenshot_bytes is not None:
        if shot_drifted and not post_sync_ok:
            screenshot_bytes = None
        elif int(snap.get("nav_seq") or 0) != seq_after_shot:
            screenshot_bytes = None
    return screenshot_bytes, snap


def _scrape_in_worker(req: ScrapeRequest) -> ScrapeResult:
    sb_kwargs: dict[str, Any] = {
        "headed": True,
        "headless": False,
        "sandbox": False,
    }
    sb_proxy, cdp_proxy_auth, proxy_host_port = _format_sb_proxy(req.proxy_url)
    if sb_proxy:
        sb_kwargs["proxy"] = sb_proxy

    timeout_sec = max(0.05, req.timeout_ms / 1000.0)
    deadline = time.monotonic() + timeout_sec

    sb = sb_cdp.Chrome("about:blank", **sb_kwargs)
    try:
        captured = init_cdp_nav_state()

        if cdp_proxy_auth is not None:
            def _on_paused(event: mycdp.fetch.RequestPaused) -> None:
                try:
                    sb.loop.create_task(sb.page.send(mycdp.fetch.continue_request(request_id=event.request_id)))
                except Exception:
                    pass

            def _on_auth(event: mycdp.fetch.AuthRequired) -> None:
                try:
                    chal = getattr(event, "auth_challenge", None)
                    src = str(getattr(chal, "source", "") or "").lower()
                    origin = str(getattr(chal, "origin", "") or "").lower()
                    if src == "proxy" and _auth_challenge_matches_proxy(origin, proxy_host_port):
                        resp = mycdp.fetch.AuthChallengeResponse(
                            response="ProvideCredentials",
                            username=cdp_proxy_auth[0],
                            password=cdp_proxy_auth[1],
                        )
                    else:
                        # Cancel both unrecognized proxy challenges and origin HTTP auth
                        # prompts so headed Chromium never leaks proxy credentials or
                        # blocks on an interactive Basic Auth dialog.
                        resp = mycdp.fetch.AuthChallengeResponse(response="CancelAuth")
                    sb.loop.create_task(
                        sb.page.send(
                            mycdp.fetch.continue_with_auth(
                                request_id=event.request_id,
                                auth_challenge_response=resp,
                            )
                        )
                    )
                except Exception:
                    pass

            sb.add_handler(mycdp.fetch.RequestPaused, _on_paused)
            sb.add_handler(mycdp.fetch.AuthRequired, _on_auth)
            _cdp_run_bounded(sb, sb.page.send(mycdp.fetch.enable(handle_auth_requests=True)), deadline, cap_sec=3.0)

        try:
            tree = _cdp_run_bounded(sb, sb.page.send(mycdp.page.get_frame_tree()), deadline, cap_sec=3.0)
            frame = getattr(tree, "frame", None)
            fid = getattr(frame, "id_", None) or getattr(frame, "id", None)
            if fid:
                captured["main_frame_id"] = str(fid)
        except Exception:
            pass

        try:
            if hasattr(mycdp, "page") and hasattr(mycdp.page, "enable"):
                _cdp_run_bounded(sb, sb.page.send(mycdp.page.enable()), deadline, cap_sec=2.0)
        except Exception:
            pass

        def _on_response(event: mycdp.network.ResponseReceived) -> None:
            try:
                res_type = str(getattr(event, "type_", "") or "").lower()
                if not res_type.endswith("document"):
                    return
                resp = getattr(event, "response", None)
                record_cdp_document_response(
                    captured,
                    status=int(getattr(resp, "status", 0) or 0),
                    headers=getattr(resp, "headers", None),
                    url=str(getattr(resp, "url", "") or ""),
                    loader_id=str(getattr(event, "loader_id", "") or ""),
                    frame_id=str(getattr(event, "frame_id", "") or ""),
                )
            except Exception:
                pass

        def _on_frame_navigated(event: Any) -> None:
            try:
                frame = getattr(event, "frame", None)
                if frame is None:
                    return
                raw_type = getattr(event, "type_", None) or getattr(event, "type", None)
                nav_type = str(getattr(raw_type, "value", raw_type) or "")
                record_cdp_frame_navigated(
                    captured,
                    url=str(getattr(frame, "url", "") or ""),
                    loader_id=str(getattr(frame, "loader_id", "") or ""),
                    frame_id=str(getattr(frame, "id_", None) or getattr(frame, "id", None) or ""),
                    parent_id=str(getattr(frame, "parent_id", "") or ""),
                    nav_type=nav_type,
                )
            except Exception:
                pass

        def _on_same_doc_nav(event: Any) -> None:
            try:
                record_cdp_same_document_nav(
                    captured,
                    url=str(getattr(event, "url", "") or ""),
                    frame_id=str(getattr(event, "frame_id", "") or ""),
                )
            except Exception:
                pass

        net_tracker = CDPNetworkIdleTracker()
        load_state = {"fired": False}
        sb_load_waiters: list[asyncio.Future[None]] = []

        def _on_load_event(_event: Any) -> None:
            load_state["fired"] = True
            while sb_load_waiters:
                fut = sb_load_waiters.pop()
                if not fut.done():
                    fut.set_result(None)

        def _on_req_started(event: Any) -> None:
            try:
                net_tracker.on_request_started(str(getattr(event, "request_id", "") or ""))
            except Exception:
                pass

        def _on_req_finished(event: Any) -> None:
            try:
                net_tracker.on_request_finished(str(getattr(event, "request_id", "") or ""))
            except Exception:
                pass

        sb.add_handler(mycdp.network.ResponseReceived, _on_response)
        if hasattr(mycdp, "page") and hasattr(mycdp.page, "FrameNavigated"):
            sb.add_handler(mycdp.page.FrameNavigated, _on_frame_navigated)
        if hasattr(mycdp, "page") and hasattr(mycdp.page, "NavigatedWithinDocument"):
            sb.add_handler(mycdp.page.NavigatedWithinDocument, _on_same_doc_nav)
        if hasattr(mycdp, "page") and hasattr(mycdp.page, "LoadEventFired"):
            sb.add_handler(mycdp.page.LoadEventFired, _on_load_event)
        if hasattr(mycdp, "network") and hasattr(mycdp.network, "RequestWillBeSent"):
            sb.add_handler(mycdp.network.RequestWillBeSent, _on_req_started)
        if hasattr(mycdp, "network") and hasattr(mycdp.network, "LoadingFinished"):
            sb.add_handler(mycdp.network.LoadingFinished, _on_req_finished)
        if hasattr(mycdp, "network") and hasattr(mycdp.network, "LoadingFailed"):
            sb.add_handler(mycdp.network.LoadingFailed, _on_req_finished)

        nav_timed_out = False
        load_budget_ms = compute_load_timeout_ms(deadline, timeout_sec)
        if load_budget_ms <= 0:
            raise TimeoutError(f"seleniumbase navigation exceeded timeout_ms={req.timeout_ms}")
        nav_deadline = min(deadline, time.monotonic() + load_budget_ms / 1000.0)
        try:
            _cdp_run_bounded(sb, sb.page.get(req.url), nav_deadline)
        except TimeoutError:
            nav_timed_out = True

        def _eval_sb_ready_state(rem_sec: float) -> str | None:
            res = _cdp_run_bounded(
                sb,
                sb.page.evaluate("document.readyState"),
                min(deadline, time.monotonic() + rem_sec),
                cap_sec=min(1.0, rem_sec),
            )
            return str(res) if isinstance(res, str) else None

        def _drain_sb_cdp(step: float) -> None:
            if step <= 0:
                return
            loop = getattr(sb, "loop", None)
            if loop is not None and callable(getattr(loop, "run_until_complete", None)) and not load_state["fired"]:
                async def _wait_load_or_step() -> None:
                    if load_state["fired"]:
                        return
                    fut: asyncio.Future[None] = asyncio.get_running_loop().create_future()
                    sb_load_waiters.append(fut)
                    try:
                        await asyncio.wait_for(fut, timeout=step)
                    except asyncio.TimeoutError:
                        pass
                    finally:
                        try:
                            sb_load_waiters.remove(fut)
                        except ValueError:
                            pass

                loop.run_until_complete(_wait_load_or_step())
            else:
                _sleep_sb_cdp(sb, step)

        # Shared readiness policy: capped load/readyState wait (LOAD_CAP_MS) + network-quiet settle.
        if nav_timed_out and not load_state["fired"]:
            load_capped = True
        else:
            rem_load_ms = int((nav_deadline - time.monotonic()) * 1000)
            if not load_state["fired"] and rem_load_ms <= 0:
                load_capped = True
            else:
                load_capped = wait_for_cdp_readiness_sync(
                    hard_deadline=deadline,
                    timeout_sec=timeout_sec,
                    is_loaded=lambda: load_state["fired"],
                    drain_step=_drain_sb_cdp,
                    network_tracker=net_tracker,
                    eval_ready_state=_eval_sb_ready_state,
                    load_cap_ms=max(1, rem_load_ms),
                )

        if nav_timed_out and time.monotonic() >= deadline and int(captured["status"]) <= 0:
            raise TimeoutError(f"seleniumbase navigation exceeded timeout_ms={req.timeout_ms}")

        snap = _read_sb_snapshot(sb, captured, deadline)
        if nav_timed_out:
            snap_status = int(snap["status"] or 0)
            snap_html = str(snap["html"] or "")
            snap_url = str(snap.get("url") or snap.get("cap_url") or "").strip().lower()
            is_committed = (
                bool(snap_url)
                and snap_url != "about:blank"
                and not (300 <= snap_status < 400)
                and (snap_status > 0 or len(snap_html) >= 200)
            )
            if not is_committed:
                raise TimeoutError(f"seleniumbase navigation exceeded timeout_ms={req.timeout_ms}")

        # Bounded challenge-settle loop (CHALLENGE_SETTLE_MAX_SEC) for JS challenges.
        reserve_sec = min(2.0, timeout_sec * 0.15)
        settle_deadline = min(deadline - reserve_sec, time.monotonic() + CHALLENGE_SETTLE_MAX_SEC)
        while time.monotonic() < settle_deadline and looks_like_challenge(
            snap["status"],
            snap["headers"],
            snap["title"],
            snap["html"],
            snap["inner_text"] if snap["has_inner_text"] else None,
        ):
            step = min(1.0, settle_deadline - time.monotonic())
            if step <= 0:
                break
            _sleep_sb_cdp(sb, step)
            if (settle_deadline - time.monotonic()) <= 0.05:
                break
            next_snap = _read_sb_snapshot(sb, captured, settle_deadline)
            if next_snap.get("html") or next_snap.get("has_inner_text") or next_snap.get("title"):
                snap = next_snap

        screenshot_bytes, snap = _capture_sb_screenshot_and_sync(
            sb, req, captured, snap, deadline
        )

        html_text = str(snap["html"] or "")
        headers_subset = filter_headers_subset(snap["headers"], req.proxy_url)
        content_type = headers_subset.get("content-type", "")
        if not content_type and html_text:
            content_type = "text/html; charset=utf-8"

        final_url = select_cdp_final_url(
            str(snap.get("cap_url") or ""),
            str(snap.get("url") or ""),
            req.url,
        )

        has_inner_text = bool(snap["has_inner_text"])
        if has_inner_text:
            visible_text_sample = str(snap["inner_text"] or "")
            visible_text_chars = int(snap.get("inner_text_len") or len(visible_text_sample))
        else:
            _, visible_text_sample, visible_text_chars = extract_html_metadata_with_count(html_text)

        return ScrapeResult(
            http_status=int(snap["status"]),
            final_url=final_url,
            title=str(snap["title"] or ""),
            content_type=content_type,
            body_bytes=len(html_text.encode("utf-8", errors="replace")),
            visible_text_sample=visible_text_sample,
            visible_text_chars=visible_text_chars,
            visible_text_is_rendered=has_inner_text,
            headers_subset=headers_subset,
            html=html_text,
            screenshot_bytes=screenshot_bytes,
            load_capped=load_capped,
        )
    finally:
        try:
            sb.quit()
        except Exception:
            pass


def scrape(req: ScrapeRequest) -> ScrapeResult:
    # Isolate each Pure CDP Mode browser run in its own process group so a stalled
    # browser teardown cannot deadlock the container's concurrency-1 lock.
    return run_scrape_in_subprocess(
        os.path.abspath(__file__),
        req,
        adapter_slug="seleniumbase",
        grace_sec=8.0,
    )


if __name__ == "__main__":
    if "--worker" in sys.argv:
        raise SystemExit(run_worker_cli(_scrape_in_worker))
    serve_adapter("seleniumbase", scrape, supports_screenshots=True, tool_version=resolve_package_version("seleniumbase"))
