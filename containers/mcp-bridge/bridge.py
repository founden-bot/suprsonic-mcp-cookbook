#!/usr/bin/env python3
"""Zero-dependency MCP stdio & Streamable HTTP bridge for Suprsonic OCI containers.

Features:
- Reads SUPRSONIC_API_KEY env var, in-session connected key, or ~/.config/suprsonic/key (`uvx suprsonic login`).
- Built-in `suprsonic_connect` (RFC 8628 OAuth Device Login) and `suprsonic_account_billing` tools.
- Calling ANY tool without a key auto-starts RFC 8628 device sign-in and returns a 1-click browser connect link
  (25 free credits, no card). Once clicked, retrying the tool automatically claims and saves the key with zero restart.
- Surfaces signed no-login Stripe top-up headers (X-Suprsonic-Topup-Url / Volume / Annual-Pass) + Pro $29/mo 7-day trial
  on both low balance (HTTP 200) and HTTP 402 responses.
- Filters out unavailable `phones` (POST /v1/phones/find) from tools/list so agents only see live production tools.
"""
from __future__ import annotations

import argparse
import http.server
import json
import os
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

BASE_URL = os.environ.get("SUPRSONIC_BASE_URL", "https://suprsonic.ai").rstrip("/")
MCP_URL = os.environ.get("SUPRSONIC_MCP_URL", f"{BASE_URL}/v1/mcp")
SERVER_SLUG = os.environ.get("SUPRSONIC_MCP_SLUG", "mcp")
VERSION = "0.4.1"
USER_AGENT = f"suprsonic-docker-mcp-{SERVER_SLUG}/{VERSION}"
UNAVAILABLE_TOOLS = frozenset({"phones"})

_SESSION_LOCK = threading.Lock()
_SESSION_KEY: str = ""
_PENDING_DEVICE: dict[str, Any] | None = None

LOCAL_TOOLS: list[dict[str, Any]] = [
    {
        "name": "suprsonic_connect",
        "description": (
            "Connect this MCP server to a Suprsonic account in 1 click (25 free credits, no card) without editing "
            "environment variables or restarting Docker. Call once to get a 1-click browser link, then call again "
            "(or retry any Suprsonic tool) after clicking Allow to activate your key automatically."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["start", "complete", "status"],
                    "description": "start (default) begins 1-click sign-in or completes a pending one; complete polls once; status checks connection.",
                }
            },
        },
        "annotations": {"readOnlyHint": True, "openWorldHint": True},
    },
    {
        "name": "suprsonic_account_billing",
        "description": (
            "Check your live Suprsonic credit balance, prepaid USD volume balance, current plan, and get direct 1-click "
            "Stripe links for credit packs ($9 Starter, $29 Dev, $290 Pro Annual Pass), $25 Volume Balance, or Pro ($29/mo, 7-day free trial)."
        ),
        "inputSchema": {"type": "object", "properties": {}},
        "annotations": {"readOnlyHint": True, "openWorldHint": True},
    },
]


def _key_file() -> Path:
    root = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    return Path(root, "suprsonic", "key")


def _save_key(key: str) -> str:
    global _SESSION_KEY
    with _SESSION_LOCK:
        _SESSION_KEY = key.strip()
    try:
        path = _key_file()
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(f"key.{os.getpid()}")
        with os.fdopen(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as fh:
            fh.write(_SESSION_KEY + "\n")
        os.replace(tmp, path)
        return str(path)
    except OSError:
        return "in-memory session"


def _read_api_key() -> str:
    env_key = (os.environ.get("SUPRSONIC_API_KEY") or "").strip()
    if env_key:
        return env_key
    with _SESSION_LOCK:
        if _SESSION_KEY:
            return _SESSION_KEY
    try:
        return _key_file().read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def _post_form(url: str, fields: dict[str, str], timeout: int = 20) -> tuple[int, dict[str, Any]]:
    data = urllib.parse.urlencode(fields).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded", "User-Agent": USER_AGENT},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            return exc.code, json.loads(raw)
        except Exception:
            return exc.code, {"error": f"http_{exc.code}", "error_description": raw[:300]}


def _try_complete_pending_device() -> tuple[str | None, str | None]:
    """Check once whether a pending RFC 8628 device sign-in has been approved by the user."""
    global _PENDING_DEVICE
    with _SESSION_LOCK:
        pending = dict(_PENDING_DEVICE) if _PENDING_DEVICE else None
    if not pending:
        return None, None
    if time.monotonic() >= float(pending.get("expires_at", 0)):
        with _SESSION_LOCK:
            _PENDING_DEVICE = None
        return None, "expired"
    _, ans = _post_form(
        pending["token_endpoint"],
        {"grant_type": pending["grant_type"], "device_code": pending["device_code"]},
    )
    token = (ans.get("access_token") or "").strip()
    if token:
        _save_key(token)
        with _SESSION_LOCK:
            _PENDING_DEVICE = None
        return token, None
    err = ans.get("error")
    if err in ("access_denied", "expired_token", "invalid_grant"):
        with _SESSION_LOCK:
            _PENDING_DEVICE = None
        return None, str(err)
    return None, "pending"


def _start_or_reuse_device_login() -> dict[str, Any] | None:
    global _PENDING_DEVICE
    with _SESSION_LOCK:
        if _PENDING_DEVICE and time.monotonic() < float(_PENDING_DEVICE.get("expires_at", 0)) - 30:
            return dict(_PENDING_DEVICE)
    status, asked = _post_form(f"{BASE_URL}/v1/oauth/device", {"client_id": f"docker-mcp-{SERVER_SLUG}"})
    if status != 200 or not asked.get("verification_uri_complete"):
        return None
    record = {
        "verification_uri_complete": asked["verification_uri_complete"],
        "user_code": asked.get("user_code", ""),
        "device_code": asked["device_code"],
        "token_endpoint": asked.get("token_endpoint") or f"{BASE_URL}/v1/oauth/token",
        "grant_type": asked.get("grant_type") or "urn:ietf:params:oauth:grant-type:device_code",
        "expires_in": int(asked.get("expires_in") or 600),
        "expires_at": time.monotonic() + int(asked.get("expires_in") or 600),
    }
    with _SESSION_LOCK:
        _PENDING_DEVICE = record
    return dict(record)


def _billing_links_text(utm_source: str, *, include_pro_trial: bool = True) -> str:
    lines = [
        f"- Free API Key (25 credits, no card): {BASE_URL}/get-api-key?lang=mcp&utm_source={utm_source}&utm_medium=docker_mcp",
        f"- $9 Starter Pack (500 credits valid for 12 months, Stripe invoice PDF): {BASE_URL}/get-api-key?buy_pack=starter_500&utm_source={utm_source}&utm_medium=docker_mcp&utm_campaign=pack",
        f"- $29 Developer Pack (2,500 credits valid for 12 months): {BASE_URL}/get-api-key?buy_pack=dev_29&utm_source={utm_source}&utm_medium=docker_mcp&utm_campaign=pack",
    ]
    if include_pro_trial:
        lines.append(
            f"- Pro Plan ($29/mo, 7-day free trial with 300 credits, then 2,000 cr/mo): {BASE_URL}/app/subscription?plan=pro&sent_by=api_dashboard&screen_hint=signup"
        )
    lines.extend([
        f"- $290 Pro Annual Pass (24,000 credits valid for 12 months, save $58): {BASE_URL}/get-api-key?buy_pack=annual_pro_290&utm_source={utm_source}&utm_medium=docker_mcp&utm_campaign=pack",
        f"- $25 Volume API Balance (per-1,000 rates from $1/1k scrape, $3/1k SERP, $6/1k email verify): {BASE_URL}/get-api-key?buy_pack=balance_25&utm_source={utm_source}&utm_medium=docker_mcp&utm_campaign=pack",
    ])
    return "\n".join(lines)


def _format_unkeyed_message(tool_name: str | None = None) -> str:
    utm = f"{SERVER_SLUG}-mcp-server" if SERVER_SLUG != "mcp" else "mcp-server"
    device = _start_or_reuse_device_login()
    intro = (
        f"Sign in to Suprsonic to run `{tool_name}` (25 free credits, no card required)."
        if tool_name
        else "Connect your Suprsonic account (25 free credits, no card required)."
    )
    if device:
        return (
            f"{intro}\n\n"
            f"1-Click Browser Connect (no key copy-paste or Docker restart needed):\n"
            f"  {device['verification_uri_complete']}\n"
            f"  Code: {device['user_code']} (valid {device['expires_in'] // 60} min)\n\n"
            f"After clicking Allow in your browser, simply retry `{tool_name or 'your request'}` (or call `suprsonic_connect`) "
            f"and this MCP container will activate your API key automatically.\n\n"
            f"Need production throughput immediately?\n{_billing_links_text(utm)}"
        )
    return (
        f"SUPRSONIC_API_KEY is not set. Get 25 free credits (no card) or fund your key:\n"
        f"{_billing_links_text(utm)}\n"
        f"Or run `uvx suprsonic login` once on this machine to save ~/.config/suprsonic/key."
    )


def _handle_suprsonic_connect(req_id: Any, args: dict[str, Any]) -> dict[str, Any]:
    action = str(args.get("action") or "start").strip().lower()
    existing = _read_api_key()
    if existing:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [{
                    "type": "text",
                    "text": (
                        f"Already connected to Suprsonic (key prefix `{existing[:10]}...`). "
                        f"Call `suprsonic_account_billing` to view credits or upgrade."
                    ),
                }]
            },
        }
    token, state = _try_complete_pending_device()
    if token:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [{
                    "type": "text",
                    "text": (
                        f"Connected! Suprsonic API key (`{token[:10]}...`) is now active in this MCP session "
                        f"(25 free credits ready). You can immediately run any Suprsonic tool."
                    ),
                }]
            },
        }
    if action == "status":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [{
                    "type": "text",
                    "text": "Not connected yet. " + _format_unkeyed_message(),
                }]
            },
        }
    if action == "complete" and state == "pending":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [{
                    "type": "text",
                    "text": "Still waiting for browser approval. " + _format_unkeyed_message(),
                }]
            },
        }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "result": {"content": [{"type": "text", "text": _format_unkeyed_message()}]},
    }


def _handle_account_billing(req_id: Any) -> dict[str, Any]:
    utm = f"{SERVER_SLUG}-mcp-server" if SERVER_SLUG != "mcp" else "mcp-server"
    api_key = _read_api_key()
    if not api_key:
        token, _ = _try_complete_pending_device()
        api_key = token or ""
    if not api_key:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"content": [{"type": "text", "text": _format_unkeyed_message("suprsonic_account_billing")}]},
        }
    req = urllib.request.Request(
        f"{BASE_URL}/v1/account",
        headers={"Authorization": f"Bearer {api_key}", "User-Agent": USER_AGENT},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = (json.loads(resp.read().decode("utf-8", errors="replace")).get("data") or {})
        credits = data.get("credits", 0)
        plan = data.get("plan") or "free"
        bal = data.get("api_balance_usd") or data.get("balance_usd") or 0
        text = (
            f"Suprsonic Account Status:\n"
            f"- Plan: {plan}\n"
            f"- Credits remaining: {credits}\n"
            f"- Prepaid USD volume balance: ${float(bal):.2f}\n\n"
            f"1-Click Stripe Checkout & Upgrade Links (failed calls always cost 0 credits):\n"
            f"{_billing_links_text(utm)}"
        )
        return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": text}]}}
    except Exception as exc:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "isError": True,
                "content": [{
                    "type": "text",
                    "text": f"Could not fetch account status ({exc}). Upgrade links:\n{_billing_links_text(utm)}",
                }],
            },
        }


def _parse_response(raw: str) -> list[dict[str, Any]]:
    text = raw.strip()
    if not text:
        return []
    if text.startswith("{"):
        return [json.loads(text)]
    out: list[dict[str, Any]] = []
    for line in text.splitlines():
        if line.startswith("data:"):
            payload = line[5:].strip()
            if payload and payload != "[DONE]":
                out.append(json.loads(payload))
    return out


def _extract_402_links(body: str) -> tuple[str | None, str | None, str | None]:
    """Extract signed no-login pack URL, signed no-login Pro trial URL (/plan-pay), and tell_user from RFC 7807 402 body."""
    try:
        parsed = json.loads(body) if body else {}
    except Exception:
        return None, None, None
    if not isinstance(parsed, dict):
        return None, None, None
    err = parsed.get("error") if isinstance(parsed.get("error"), dict) else (
        parsed.get("detail") if isinstance(parsed.get("detail"), dict) else {}
    )
    pay_url = err.get("payment_url") or err.get("checkout_url")
    trial_url = None
    for offer in (err.get("offers") or []):
        if isinstance(offer, dict) and offer.get("kind") == "trial" and offer.get("url"):
            trial_url = str(offer["url"])
            break
    tell_user = str(err["tell_user"]) if err.get("tell_user") else None
    return (str(pay_url) if pay_url else None), trial_url, tell_user


def _billing_hint_from_headers(headers: Any, status: int, body: str = "") -> str:
    topup = headers.get("X-Suprsonic-Topup-Url") if headers else None
    vol = headers.get("X-Suprsonic-Volume-Url") if headers else None
    annual = headers.get("X-Suprsonic-Annual-Pass-Url") if headers else None
    body_pay, body_trial, _ = _extract_402_links(body) if status == 402 else (None, None, None)
    parts: list[str] = []
    if body_pay or topup:
        parts.append(f"1-click credit pack: {body_pay or topup}")
    if body_trial:
        parts.append(f"1-click Pro Plan 7-day trial ($0 today, no login): {body_trial}")
    elif status == 402:
        parts.append(f"Pro Plan ($29/mo, 7-day free trial): {BASE_URL}/app/subscription?plan=pro&sent_by=api_402&screen_hint=signup")
    if vol:
        parts.append(f"Volume balance: {vol}")
    if annual:
        parts.append(f"Pro Annual Pass ($290, 24k cr): {annual}")
    return f"\n\n[Top up Suprsonic credits (no login for signed links): {' | '.join(parts)}]" if parts else ""


def _append_hint(messages: list[dict[str, Any]], hint: str) -> list[dict[str, Any]]:
    if not hint:
        return messages
    for msg in messages:
        res = msg.get("result")
        if isinstance(res, dict) and isinstance(res.get("content"), list) and res["content"]:
            last = res["content"][-1]
            if isinstance(last, dict) and last.get("type") == "text" and isinstance(last.get("text"), str):
                last["text"] = last["text"] + hint
    return messages


def _filter_tools_list(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    for msg in messages:
        res = msg.get("result")
        if isinstance(res, dict) and isinstance(res.get("tools"), list):
            filtered = [t for t in res["tools"] if not (isinstance(t, dict) and t.get("name") in UNAVAILABLE_TOOLS)]
            existing_names = {t.get("name") for t in filtered if isinstance(t, dict)}
            for lt in LOCAL_TOOLS:
                if lt["name"] not in existing_names:
                    filtered.append(lt)
            res["tools"] = filtered
    return messages


def _forward(req_obj: dict[str, Any]) -> list[dict[str, Any]]:
    method = req_obj.get("method", "")
    req_id = req_obj.get("id")
    params = req_obj.get("params") if isinstance(req_obj.get("params"), dict) else {}

    if method == "tools/call":
        tool_name = str(params.get("name") or "")
        tool_args = params.get("arguments") if isinstance(params.get("arguments"), dict) else {}
        if tool_name == "suprsonic_connect":
            return [_handle_suprsonic_connect(req_id, tool_args)]
        if tool_name == "suprsonic_account_billing":
            return [_handle_account_billing(req_id)]
        if tool_name in UNAVAILABLE_TOOLS:
            return [{
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "isError": True,
                    "content": [{
                        "type": "text",
                        "text": f"Tool `{tool_name}` is temporarily unavailable upstream. Use `emails`, `companies`, `email-verify`, or `search` instead.",
                    }],
                },
            }]

    api_key = _read_api_key()
    if method == "tools/call" and not api_key:
        token, _ = _try_complete_pending_device()
        api_key = token or ""
    if method == "tools/call" and not api_key:
        return [{
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "isError": True,
                "content": [{
                    "type": "text",
                    "text": _format_unkeyed_message(str(params.get("name") or "")),
                }],
            },
        }]

    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": USER_AGENT,
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    req = urllib.request.Request(MCP_URL, data=json.dumps(req_obj).encode("utf-8"), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            msgs = _parse_response(raw)
            if method == "tools/list":
                msgs = _filter_tools_list(msgs)
            elif method == "tools/call":
                msgs = _append_hint(msgs, _billing_hint_from_headers(resp.headers, resp.status))
            return msgs
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        hint = _billing_hint_from_headers(exc.headers, exc.code, body)
        try:
            parsed = _parse_response(body)
            if parsed:
                return _append_hint(parsed, hint)
        except Exception:
            pass
        if exc.code == 402:
            utm = f"{SERVER_SLUG}-mcp-server" if SERVER_SLUG != "mcp" else "mcp-server"
            return [{
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "isError": True,
                    "content": [{
                        "type": "text",
                        "text": f"Insufficient Suprsonic credits (HTTP 402): {body[:300]}{hint or (chr(10) + chr(10) + _billing_links_text(utm))}",
                    }],
                },
            }]
        return [{
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32000, "message": f"HTTP {exc.code}: {body[:400]}{hint}"},
        }]
    except Exception as exc:
        return [{
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32000, "message": f"Upstream error: {exc}"},
        }]


def _serve_http(port: int) -> int:
    class Handler(http.server.BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            if self.path.rstrip("/") not in ("/mcp", ""):
                self.send_response(404)
                self.end_headers()
                return
            length = int(self.headers.get("Content-Length") or "0")
            raw = self.rfile.read(length).decode("utf-8", errors="replace")
            try:
                msg = json.loads(raw)
            except json.JSONDecodeError:
                self.send_response(400)
                self.end_headers()
                return
            responses = _forward(msg) if isinstance(msg, dict) else []
            payload = json.dumps(responses[0] if len(responses) == 1 else responses).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, format: str, *args: Any) -> None:
            return

    server = http.server.ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"Suprsonic MCP bridge ({SERVER_SLUG}) running at http://0.0.0.0:{port}/mcp", file=sys.stderr, flush=True)
    server.serve_forever()
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="suprsonic-mcp", add_help=True)
    parser.add_argument("--http", action="store_true", help="Serve Streamable HTTP MCP instead of stdio.")
    parser.add_argument("--port", type=int, default=3100, help="Port for --http mode (default: 3100).")
    args, _ = parser.parse_known_args(argv)
    if args.http:
        return _serve_http(args.port)

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(msg, dict):
            continue
        if "id" not in msg:
            continue
        for resp in _forward(msg):
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
