"""Diting headless Rust + V8 CDP browser adapter (supports_screenshots = true)."""

from __future__ import annotations

import base64
import ipaddress
import json
import os
import re
import signal
import socket
import subprocess
import time
from typing import Any
from urllib.parse import quote, unquote, urlsplit
from urllib.request import urlopen

import websocket

from _shared.py_runtime import (
    CDPNetworkIdleTracker,
    CHALLENGE_SETTLE_MAX_SEC,
    RENDERED_SNAPSHOT_CDP_JS,
    ScrapeRequest,
    ScrapeResult,
    classify_error_kind,
    compute_load_timeout_ms,
    extract_html_metadata_with_count,
    filter_headers_subset,
    is_navigation_in_flight_error,
    looks_like_challenge,
    parse_rendered_snapshot_payload,
    resolve_command_version,
    scrub_proxy_credentials,
    serve_adapter,
    wait_for_cdp_readiness_sync,
)

DITING_BIN = os.environ.get("DITING_BIN", "/usr/local/bin/diting")
ALLOWED_PROXY_SCHEMES = frozenset({"http", "https", "socks5", "socks5h"})
_AMBIENT_PROXY_ENV_VARS = (
    "DITING_PROXY",
    "DITING_ALLOW_PRIVATE_NETWORK",
    "HTTP_PROXY",
    "HTTPS_PROXY",
    "ALL_PROXY",
    "http_proxy",
    "https_proxy",
    "all_proxy",
)
_HOSTNAME_RE = re.compile(
    r"^(?=.{1,253}$)(?!-)[a-z0-9-]{1,63}(?<!-)(\.(?!-)[a-z0-9-]{1,63}(?<!-))*$"
)


def _parse_allowed_private_proxy_hosts() -> frozenset[str]:
    raw = os.environ.get("DITING_ALLOW_PRIVATE_PROXY_HOSTS", "")
    return frozenset(h.strip().lower() for h in raw.split(",") if h.strip())


def validate_proxy_url(proxy_url: str) -> tuple[str, str]:
    """Strictly validate and canonically rebuild proxy_url before passing to Diting CDP."""
    cleaned = (proxy_url or "").strip()
    if not cleaned:
        raise ValueError("empty proxy_url")
    if any(ch.isspace() or ord(ch) < 32 or ord(ch) == 127 for ch in cleaned):
        raise ValueError("proxy_url contains whitespace or control characters")

    try:
        parsed = urlsplit(cleaned)
    except ValueError as exc:
        raise ValueError("proxy_url is not a valid URL") from exc

    scheme = parsed.scheme.lower()
    if scheme not in ALLOWED_PROXY_SCHEMES:
        raise ValueError(f"unsupported proxy_url scheme: {parsed.scheme!r}")
    if parsed.path not in ("", "/") or parsed.query or parsed.fragment:
        raise ValueError("proxy_url must not contain a path, query, or fragment")
    if parsed.netloc.count("@") > 1:
        raise ValueError("proxy_url authority contains multiple '@' separators")

    try:
        raw_host = (parsed.hostname or "").strip().lower()
        port = parsed.port
        username = parsed.username
        password = parsed.password
    except ValueError as exc:
        raise ValueError("proxy_url has invalid authority") from exc

    if not raw_host:
        raise ValueError("proxy_url missing hostname")
    if port is None or port < 1 or port > 65535:
        raise ValueError("proxy_url missing valid port")

    try:
        ip_obj = ipaddress.ip_address(raw_host)
        canonical_host = str(ip_obj)
        host_part = f"[{canonical_host}]" if ip_obj.version == 6 else canonical_host
    except ValueError:
        if len(raw_host) > 253 or not _HOSTNAME_RE.match(raw_host):
            raise ValueError("proxy_url contains invalid hostname") from None
        canonical_host = raw_host
        host_part = canonical_host

    userinfo = ""
    if username is not None:
        enc_user = quote(unquote(username), safe="")
        if password is not None:
            enc_pass = quote(unquote(password), safe="")
            userinfo = f"{enc_user}:{enc_pass}@"
        else:
            userinfo = f"{enc_user}@"

    return f"{scheme}://{userinfo}{host_part}:{port}", canonical_host


def build_diting_env(
    port: int,
    proxy_host: str | None = None,
    *,
    allowed_private_proxy_hosts: frozenset[str] | None = None,
    base_env: dict[str, str] | None = None,
) -> dict[str, str]:
    """Build an isolated subprocess environment for a fresh Diting instance.

    `DITING_ALLOW_PRIVATE_NETWORK=1` is gated strictly to requests routed through
    an explicitly allowlisted internal egress proxy host (e.g., `go-engine`) so
    direct scrapes and untrusted proxy hosts keep Diting's default SSRF guard on.
    """
    env = dict(os.environ if base_env is None else base_env)
    for key in _AMBIENT_PROXY_ENV_VARS:
        env.pop(key, None)
    env["DITING_BIND"] = f"127.0.0.1:{port}"
    env["DITING_NO_PLUGINS"] = "1"
    allowed = (
        _parse_allowed_private_proxy_hosts()
        if allowed_private_proxy_hosts is None
        else allowed_private_proxy_hosts
    )
    if proxy_host and proxy_host.lower() in allowed:
        env["DITING_ALLOW_PRIVATE_NETWORK"] = "1"
    return env


def _pick_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _wait_for_browser_ws(port: int, deadline: float) -> str:
    version_url = f"http://127.0.0.1:{port}/json/version"
    while time.monotonic() < deadline:
        try:
            with urlopen(version_url, timeout=1.0) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            ws_url = str(data.get("webSocketDebuggerUrl") or "").strip()
            if ws_url:
                return ws_url
        except Exception:
            time.sleep(0.05)
    raise TimeoutError("timed out waiting for Diting CDP endpoint")


class _DitingCDPSession:
    def __init__(self, ws: websocket.WebSocket, session_id: str = "") -> None:
        self._ws = ws
        self._next_id = 1
        self.session_id: str = session_id
        self.main_frame_id: str = ""
        self.main_status: int = 0
        self.main_headers: dict[str, Any] = {}
        self.final_url: str = ""
        self.nav_seq: int = 0
        self._main_response_loader_id: str = ""
        self._doc_responses_by_loader: dict[str, tuple[int, dict[str, Any]]] = {}
        self._doc_responses_by_url: dict[str, tuple[int, dict[str, Any]]] = {}
        self.load_fired: bool = False
        self.dom_ready_fired: bool = False
        self.network_tracker = CDPNetworkIdleTracker()

    def send(self, method: str, params: dict[str, Any] | None = None) -> int:
        msg_id = self._next_id
        self._next_id += 1
        payload: dict[str, Any] = {"id": msg_id, "method": method}
        if self.session_id:
            payload["sessionId"] = self.session_id
        if params is not None:
            payload["params"] = params
        self._ws.send(json.dumps(payload))
        return msg_id

    def _handle_event(self, event: dict[str, Any]) -> None:
        if self.session_id and event.get("sessionId") and event.get("sessionId") != self.session_id:
            return
        method = event.get("method")
        params = event.get("params") or {}
        if method == "Network.responseReceived" and params.get("type") == "Document":
            frame_id = str(params.get("frameId") or "")
            if self.main_frame_id:
                if frame_id and frame_id != self.main_frame_id:
                    return
            elif frame_id:
                self.main_frame_id = frame_id
            resp = params.get("response") or {}
            status = int(resp.get("status") or 0)
            if status > 0:
                self.main_status = status
                raw_h = resp.get("headers") or {}
                self.main_headers = dict(raw_h) if isinstance(raw_h, dict) else {}
                loader_id = str(params.get("loaderId") or "").strip()
                self._main_response_loader_id = loader_id
                resp_url = str(resp.get("url") or "").strip()
                if resp_url:
                    self.final_url = resp_url
                    self._doc_responses_by_url[resp_url] = (status, dict(self.main_headers))
                if loader_id:
                    self._doc_responses_by_loader[loader_id] = (status, dict(self.main_headers))
                self.nav_seq += 1
        elif method == "Page.frameNavigated":
            frame = params.get("frame") or {}
            if not frame.get("parentId"):
                frame_id = str(frame.get("id") or "")
                if frame_id and not self.main_frame_id:
                    self.main_frame_id = frame_id
                if not self.main_frame_id or not frame_id or frame_id == self.main_frame_id:
                    nav_url = str(frame.get("url") or "").strip()
                    nav_loader_id = str(frame.get("loaderId") or "").strip()
                    nav_type = str(params.get("type") or "")
                    was_chrome_error = self.final_url.lower().startswith("chrome-error://")
                    if nav_url.lower().startswith("chrome-error://"):
                        self.final_url = nav_url
                        self.main_status = 0
                        self.main_headers = {}
                        self._main_response_loader_id = nav_loader_id
                        self.nav_seq += 1
                    elif nav_url and (nav_url != "about:blank" or was_chrome_error):
                        changed = nav_url != self.final_url
                        self.final_url = nav_url
                        is_bfcache = nav_type == "BackForwardCacheRestore"
                        loader_changed = bool(
                            nav_loader_id
                            and nav_loader_id != self._main_response_loader_id
                        )
                        if is_bfcache or was_chrome_error or loader_changed:
                            cached = (
                                self._doc_responses_by_loader.get(nav_loader_id)
                                if nav_loader_id
                                else None
                            )
                            if cached is None and not nav_loader_id:
                                cached = self._doc_responses_by_url.get(nav_url)
                            if cached is not None:
                                self.main_status, cached_headers = cached
                                self.main_headers = dict(cached_headers)
                                self._main_response_loader_id = nav_loader_id
                            elif is_bfcache or loader_changed:
                                self.main_status = 0
                                self.main_headers = {}
                                self._main_response_loader_id = nav_loader_id
                        if changed or was_chrome_error or is_bfcache or loader_changed:
                            self.nav_seq += 1
        elif method == "Page.navigatedWithinDocument":
            frame_id = str(params.get("frameId") or "")
            if not self.main_frame_id or not frame_id or frame_id == self.main_frame_id:
                nav_url = str(params.get("url") or "").strip()
                if (
                    nav_url
                    and nav_url != "about:blank"
                    and not nav_url.lower().startswith("chrome-error://")
                ):
                    if nav_url != self.final_url:
                        self.final_url = nav_url
                        if self.main_status > 0:
                            self._doc_responses_by_url[nav_url] = (
                                self.main_status,
                                dict(self.main_headers),
                            )
                        self.nav_seq += 1
        elif method == "Page.domContentEventFired":
            self.dom_ready_fired = True
        elif method == "Page.loadEventFired":
            self.load_fired = True
        elif method == "Network.requestWillBeSent":
            self.network_tracker.on_request_started(str(params.get("requestId") or ""))
        elif method in ("Network.loadingFinished", "Network.loadingFailed"):
            self.network_tracker.on_request_finished(str(params.get("requestId") or ""))

    def call(
        self,
        method: str,
        params: dict[str, Any] | None = None,
        timeout_sec: float = 10.0,
    ) -> dict[str, Any]:
        if timeout_sec <= 0:
            raise TimeoutError(f"CDP {method} exceeded deadline")
        msg_id = self.send(method, params)
        deadline = time.monotonic() + timeout_sec
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            self._ws.settimeout(min(1.0, remaining))
            try:
                raw = self._ws.recv()
            except websocket.WebSocketTimeoutException:
                continue
            msg = json.loads(raw)
            if msg.get("id") == msg_id:
                if "error" in msg:
                    raise RuntimeError(f"CDP {method} error: {msg['error']}")
                return msg.get("result") or {}
            if "method" in msg:
                self._handle_event(msg)
        raise TimeoutError(f"CDP {method} timed out")

    def drain_events(self, deadline: float, stop_predicate: Any = None) -> None:
        while True:
            if stop_predicate is not None and stop_predicate():
                return
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return
            self._ws.settimeout(min(0.25, remaining))
            try:
                raw = self._ws.recv()
            except websocket.WebSocketTimeoutException:
                continue
            msg = json.loads(raw)
            if "method" in msg:
                self._handle_event(msg)


def _read_cdp_snapshot(cdp: Any, deadline: float) -> dict[str, Any]:
    """Read an atomic single-eval DOM/innerText/title/URL snapshot paired with
    main-frame status/headers at the same nav_seq."""
    for attempt in range(2):
        rem = deadline - time.monotonic()
        if rem <= 0:
            raise TimeoutError("diting snapshot exceeded scrape deadline")
        eval_timeout = min(5.0, rem)
        nav_seq_before = int(getattr(cdp, "nav_seq", 0) or 0)
        status_before = int(getattr(cdp, "main_status", 0) or 0)
        headers_before = dict(getattr(cdp, "main_headers", None) or {})
        cdp_url_before = str(getattr(cdp, "final_url", "") or "")

        parsed: dict[str, Any] | None = None
        try:
            res = cdp.call(
                "Runtime.evaluate",
                {"expression": RENDERED_SNAPSHOT_CDP_JS, "returnByValue": True},
                timeout_sec=eval_timeout,
            )
            raw_val = (res.get("result") or {}).get("value")
            parsed = parse_rendered_snapshot_payload(raw_val)
        except Exception as exc:
            if (
                attempt == 0
                and is_navigation_in_flight_error(exc)
                and (deadline - time.monotonic()) > 0.2
            ):
                cdp.drain_events(min(deadline, time.monotonic() + 0.25))
                continue
            parsed = None

        if parsed is None:
            rem_html = deadline - time.monotonic()
            if rem_html <= 0:
                raise TimeoutError("diting snapshot exceeded scrape deadline")
            html_res = cdp.call(
                "Runtime.evaluate",
                {
                    "expression": "document.documentElement ? document.documentElement.outerHTML : ''",
                    "returnByValue": True,
                },
                timeout_sec=min(5.0, rem_html),
            )
            url_val = ""
            rem_url = deadline - time.monotonic()
            if rem_url > 0:
                try:
                    url_res = cdp.call(
                        "Runtime.evaluate",
                        {"expression": "window.location.href", "returnByValue": True},
                        timeout_sec=min(5.0, rem_url),
                    )
                    url_val = str((url_res.get("result") or {}).get("value") or "").strip()
                    if url_val.lower().startswith("chrome-error://"):
                        url_val = ""
                except Exception:
                    url_val = ""
            title_val = ""
            rem_title = deadline - time.monotonic()
            if rem_title > 0:
                try:
                    title_res = cdp.call(
                        "Runtime.evaluate",
                        {"expression": "document.title", "returnByValue": True},
                        timeout_sec=min(5.0, rem_title),
                    )
                    title_val = str((title_res.get("result") or {}).get("value") or "")
                except Exception:
                    title_val = ""
            parsed = {
                "html": str((html_res.get("result") or {}).get("value") or ""),
                "inner_text": "",
                "inner_text_len": 0,
                "has_inner_text": False,
                "title": title_val,
                "url": url_val,
            }

        nav_seq_after = int(getattr(cdp, "nav_seq", 0) or 0)
        if nav_seq_after != nav_seq_before and attempt == 0 and (deadline - time.monotonic()) > 0.2:
            continue
        return {
            **parsed,
            "status": status_before,
            "headers": headers_before,
            "cdp_url": cdp_url_before,
            "nav_seq": nav_seq_before,
            "nav_drifted": nav_seq_after != nav_seq_before,
        }
    raise TimeoutError("diting snapshot failed to stabilize within scrape deadline")


def _capture_cdp_screenshot_and_sync(
    cdp: Any,
    req: ScrapeRequest,
    snap: dict[str, Any],
    deadline: float,
) -> tuple[bytes | None, dict[str, Any]]:
    """Capture optional screenshot and re-read a post-screenshot snapshot so
    screenshot, DOM, innerText, title, URL, status, and headers describe the same frame."""
    pre_shot_nav_seq = int(snap.get("nav_seq") or 0)
    pre_shot_url = str(snap.get("cdp_url") or snap.get("url") or "")
    screenshot_bytes: bytes | None = None
    screenshot_attempted = False
    screenshot_retried = False
    if req.capture_screenshot:
        for attempt in range(2):
            rem_shot = deadline - time.monotonic()
            if rem_shot <= 0.25:
                break
            screenshot_attempted = True
            try:
                shot_res = cdp.call(
                    "Page.captureScreenshot",
                    {"format": "png", "fromSurface": True},
                    timeout_sec=min(5.0, rem_shot),
                )
                shot_b64 = shot_res.get("data")
                if isinstance(shot_b64, str) and shot_b64:
                    screenshot_bytes = base64.b64decode(shot_b64)
                break
            except Exception as exc:
                if (
                    attempt == 0
                    and is_navigation_in_flight_error(exc)
                    and (deadline - time.monotonic()) > 0.4
                ):
                    screenshot_retried = True
                    cdp.drain_events(min(deadline - 0.2, time.monotonic() + 1.0))
                    continue
                screenshot_bytes = None
                break

    seq_after_shot = int(getattr(cdp, "nav_seq", 0) or 0)
    url_after_shot = str(getattr(cdp, "final_url", "") or "")
    nav_shifted = seq_after_shot != pre_shot_nav_seq
    url_shifted = bool(
        url_after_shot and url_after_shot != "about:blank" and url_after_shot != pre_shot_url
    )
    shot_drifted = nav_shifted or url_shifted or screenshot_retried
    post_sync_ok = False

    if (screenshot_attempted or nav_shifted or url_shifted) and (deadline - time.monotonic()) > 0.15:
        refresh_seq_before = int(getattr(cdp, "nav_seq", 0) or 0)
        try:
            post_snap = _read_cdp_snapshot(cdp, deadline)
            refresh_seq_after = int(getattr(cdp, "nav_seq", 0) or 0)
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


def _build_diting_scrape_result(
    snap: dict[str, Any],
    req: ScrapeRequest,
    *,
    screenshot_bytes: bytes | None = None,
    load_capped: bool = False,
) -> ScrapeResult:
    html_text = str(snap.get("html") or "")
    headers_subset = filter_headers_subset(snap.get("headers") or {}, req.proxy_url)
    cdp_url = str(snap.get("cdp_url") or "").strip()
    cur_url = str(snap.get("url") or "").strip()
    if cdp_url.lower().startswith("chrome-error://"):
        final_url = cdp_url
    elif cur_url and cur_url != "about:blank" and not cur_url.lower().startswith("chrome-error://"):
        final_url = cur_url
    else:
        final_url = cdp_url or req.url

    has_inner_text = bool(snap.get("has_inner_text"))
    if has_inner_text:
        visible_text_sample = str(snap.get("inner_text") or "")
        visible_text_chars = int(snap.get("inner_text_len") or len(visible_text_sample))
    else:
        _, visible_text_sample, visible_text_chars = extract_html_metadata_with_count(html_text)

    return ScrapeResult(
        http_status=int(snap.get("status") or 0),
        final_url=final_url,
        title=str(snap.get("title") or ""),
        content_type=headers_subset.get("content-type", ""),
        body_bytes=len(html_text.encode("utf-8", errors="replace")),
        visible_text_sample=visible_text_sample,
        visible_text_chars=visible_text_chars,
        visible_text_is_rendered=has_inner_text,
        headers_subset=headers_subset,
        html=html_text,
        screenshot_bytes=screenshot_bytes,
        load_capped=load_capped,
    )


def _terminate_proc_group(proc: subprocess.Popen[Any]) -> None:
    try:
        os.killpg(proc.pid, signal.SIGTERM)
    except OSError:
        if proc.poll() is None:
            try:
                proc.terminate()
            except OSError:
                pass
    if proc.poll() is None:
        try:
            proc.wait(timeout=3.0)
        except subprocess.TimeoutExpired:
            pass
    else:
        time.sleep(0.05)
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except OSError:
        if proc.poll() is None:
            try:
                proc.kill()
            except OSError:
                pass
    if proc.poll() is None:
        try:
            proc.wait(timeout=2.0)
        except subprocess.TimeoutExpired:
            pass


def scrape(req: ScrapeRequest) -> ScrapeResult:
    canonical_proxy: str | None = None
    proxy_host: str | None = None
    if (req.proxy_url or "").strip():
        try:
            canonical_proxy, proxy_host = validate_proxy_url(req.proxy_url)
        except ValueError as exc:
            return ScrapeResult(
                http_status=0,
                final_url=req.url,
                error_kind="proxy_error",
                error_message=scrub_proxy_credentials(str(exc), req.proxy_url),
            )

    timeout_sec = max(5.0, req.timeout_ms / 1000.0)
    deadline = time.monotonic() + timeout_sec
    port = _pick_free_port()
    env = build_diting_env(port, proxy_host=proxy_host)

    proc = subprocess.Popen(
        [DITING_BIN],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    ws: websocket.WebSocket | None = None
    try:
        browser_ws_url = _wait_for_browser_ws(port, min(deadline, time.monotonic() + 10.0))
        ws = websocket.create_connection(
            browser_ws_url, timeout=max(2.0, deadline - time.monotonic())
        )
        browser_cdp = _DitingCDPSession(ws)
        ctx_params: dict[str, Any] = {}
        if canonical_proxy:
            ctx_params["proxyServer"] = canonical_proxy
        ctx_res = browser_cdp.call("Target.createBrowserContext", ctx_params, timeout_sec=5.0)
        ctx_id = str(ctx_res.get("browserContextId") or "")
        target_params: dict[str, Any] = {"url": "about:blank"}
        if ctx_id:
            target_params["browserContextId"] = ctx_id
        target_res = browser_cdp.call("Target.createTarget", target_params, timeout_sec=5.0)
        target_id = str(target_res.get("targetId") or "")
        if not target_id:
            raise RuntimeError("Diting Target.createTarget returned empty targetId")
        attach_res = browser_cdp.call(
            "Target.attachToTarget",
            {"targetId": target_id, "flatten": True},
            timeout_sec=5.0,
        )
        session_id = str(attach_res.get("sessionId") or "")
        if not session_id:
            raise RuntimeError("Diting Target.attachToTarget returned empty sessionId")
        cdp = _DitingCDPSession(ws, session_id=session_id)
        cdp._next_id = browser_cdp._next_id

        cdp.call("Page.enable", timeout_sec=5.0)
        cdp.call("Network.enable", timeout_sec=5.0)
        cdp.call(
            "Emulation.setDeviceMetricsOverride",
            {"width": 1280, "height": 720, "deviceScaleFactor": 1, "mobile": False},
            timeout_sec=5.0,
        )
        frame_tree = cdp.call("Page.getFrameTree", timeout_sec=5.0)
        root_frame = (frame_tree.get("frameTree") or {}).get("frame") or {}
        if root_frame.get("id"):
            cdp.main_frame_id = str(root_frame["id"])

        load_budget_ms = compute_load_timeout_ms(deadline, timeout_sec)
        if load_budget_ms <= 0:
            raise TimeoutError("diting scrape exceeded timeout_ms before navigation")
        load_deadline = min(deadline, time.monotonic() + load_budget_ms / 1000.0)
        nav_res = cdp.call("Page.navigate", {"url": req.url}, timeout_sec=load_budget_ms / 1000.0)
        if nav_res.get("errorText"):
            err_txt = str(nav_res["errorText"])
            err_kind = classify_error_kind(RuntimeError(err_txt))
            if err_kind != "proxy_error":
                err_kind = "network_error"
            return ScrapeResult(
                http_status=0,
                final_url=req.url,
                error_kind=err_kind,
                error_message=scrub_proxy_credentials(err_txt, req.proxy_url),
            )
        if nav_res.get("frameId"):
            cdp.main_frame_id = str(nav_res["frameId"])

        def _drain_diting_cdp(step: float) -> None:
            if not cdp.load_fired:
                cdp.drain_events(
                    time.monotonic() + step,
                    stop_predicate=lambda: cdp.load_fired,
                )
            else:
                cdp.drain_events(
                    time.monotonic() + step,
                    stop_predicate=lambda: cdp.network_tracker.is_quiet(),
                )

        rem_load_ms = int((load_deadline - time.monotonic()) * 1000)
        if not cdp.load_fired and rem_load_ms <= 0:
            load_capped = True
        else:
            load_capped = wait_for_cdp_readiness_sync(
                hard_deadline=deadline,
                timeout_sec=timeout_sec,
                is_loaded=lambda: cdp.load_fired,
                drain_step=_drain_diting_cdp,
                network_tracker=cdp.network_tracker,
                load_cap_ms=max(1, rem_load_ms),
            )

        snap = _read_cdp_snapshot(cdp, deadline)

        reserve_sec = min(2.0, timeout_sec * 0.15)
        settle_deadline = min(deadline - reserve_sec, time.monotonic() + CHALLENGE_SETTLE_MAX_SEC)
        while time.monotonic() < settle_deadline and looks_like_challenge(
            snap["status"],
            snap["headers"],
            snap["title"],
            snap["html"],
            snap["inner_text"] if snap["has_inner_text"] else None,
        ):
            cdp.drain_events(min(settle_deadline, time.monotonic() + 1.0))
            try:
                snap = _read_cdp_snapshot(cdp, deadline)
            except Exception:
                continue

        screenshot_bytes, snap = _capture_cdp_screenshot_and_sync(cdp, req, snap, deadline)
        return _build_diting_scrape_result(
            snap,
            req,
            screenshot_bytes=screenshot_bytes,
            load_capped=load_capped,
        )
    finally:
        if ws is not None:
            try:
                ws.close()
            except Exception:
                pass
        _terminate_proc_group(proc)


if __name__ == "__main__":
    serve_adapter(
        "diting",
        scrape,
        supports_screenshots=True,
        tool_version=resolve_command_version([DITING_BIN, "--version"]),
    )
