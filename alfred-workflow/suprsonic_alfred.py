#!/usr/bin/env python3
"""Suprsonic Alfred 5 Workflow runner (zero external dependencies).

Supports two entry modes:
  suprsonic_alfred.py filter "<query>"   -> prints Alfred Script Filter JSON items
  suprsonic_alfred.py run "<payload>"    -> executes action (copy, open, login, scrape, tx, search, enrich, verify)
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path
from typing import Any, Callable

__version__ = "1.0.0"

BASE_URL = (os.environ.get("SUPRSONIC_BASE_URL") or "https://suprsonic.ai").rstrip("/")
USER_AGENT = f"suprsonic-alfred/{__version__}"
DEVICE_GRANT_TYPE = "urn:ietf:params:oauth:grant-type:device_code"

STARTER_PACK_URL = "https://suprsonic.ai/get-api-key?buy_pack=starter_500&sent_by=alfred_402"
PRO_TRIAL_URL = "https://suprsonic.ai/app/subscription?plan=pro&screen_hint=signup&sent_by=alfred_402"


def key_file() -> Path:
    xdg = os.environ.get("XDG_CONFIG_HOME")
    root = Path(xdg) if xdg else Path.home() / ".config"
    return root / "suprsonic" / "key"


def resolve_key() -> str:
    for var in ("SUPRSONIC_API_KEY", "api_key"):
        val = (os.environ.get(var) or "").strip()
        if val:
            return val
    try:
        return key_file().read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def save_key(key: str) -> Path:
    dest = key_file()
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(f"key.{os.getpid()}")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(key.strip() + "\n")
    os.replace(tmp, dest)
    return dest


def http_request(
    method: str,
    url: str,
    *,
    headers: dict[str, str] | None = None,
    json_body: dict[str, Any] | None = None,
    form_body: dict[str, str] | None = None,
    timeout: float = 90.0,
) -> tuple[int, dict[str, Any]]:
    req_headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if headers:
        req_headers.update(headers)
    data: bytes | None = None
    if json_body is not None:
        data = json.dumps(json_body).encode("utf-8")
        req_headers["Content-Type"] = "application/json"
    elif form_body is not None:
        data = urllib.parse.urlencode(form_body).encode("utf-8")
        req_headers["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(url, data=data, headers=req_headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            status = resp.status
    except urllib.error.HTTPError as err:
        raw = err.read().decode("utf-8", errors="replace") if err.fp else ""
        status = err.code
    except urllib.error.URLError as err:
        return 599, {"detail": f"Could not reach Suprsonic: {err.reason}"}
    try:
        parsed = json.loads(raw) if raw.strip() else {}
    except ValueError:
        parsed = {"detail": raw.strip()[:300]}
    return status, parsed if isinstance(parsed, dict) else {"detail": str(parsed)[:300]}


def extract_402_links(payload: dict[str, Any]) -> dict[str, str]:
    sources: list[dict[str, Any]] = [payload]
    for k in ("detail", "error", "data"):
        v = payload.get(k)
        if isinstance(v, dict):
            sources.append(v)
    pack_url, plan_url = "", ""
    for src in sources:
        if not pack_url:
            for field in ("pack_pay_link", "pack_pay_url", "buy_credits_url", "checkout_url", "payment_url"):
                cand = src.get(field)
                if isinstance(cand, str) and cand.startswith("http"):
                    pack_url = cand
                    break
        if not plan_url:
            for field in ("plan_pay_link", "plan_pay_url", "trial_url", "pro_trial_url"):
                cand = src.get(field)
                if isinstance(cand, str) and cand.startswith("http"):
                    plan_url = cand
                    break
    return {"pack_url": pack_url or STARTER_PACK_URL, "plan_url": plan_url or PRO_TRIAL_URL}


def make_arg(action: str, value: str = "") -> str:
    return json.dumps({"action": action, "value": value})


def alfred_items(items: list[dict[str, Any]]) -> dict[str, Any]:
    return {"items": items}


def build_filter_response(
    raw_query: str,
    *,
    api_key: str | None = None,
    transport: Callable[..., tuple[int, dict[str, Any]]] = http_request,
) -> dict[str, Any]:
    key = resolve_key() if api_key is None else api_key
    q = (raw_query or "").strip()

    if not key and not q.startswith("login"):
        return alfred_items([
            {
                "title": "Sign In to Suprsonic (25 Free Credits, No Card)",
                "subtitle": "Press Enter to open 1-click browser sign-in and save your key to ~/.config/suprsonic/key",
                "arg": make_arg("login"),
            },
            {
                "title": "Start Free 7-Day Pro Trial ($0 Today, 300 Credits)",
                "subtitle": "Open Suprsonic Pro trial checkout in browser",
                "arg": make_arg("open", PRO_TRIAL_URL),
            },
            {
                "title": "Open Suprsonic Alfred Guide",
                "subtitle": "https://suprsonic.ai/alfred",
                "arg": make_arg("open", "https://suprsonic.ai/alfred"),
            },
        ])

    parts = q.split(None, 1)
    cmd = parts[0].lower() if parts else ""
    rest = parts[1].strip() if len(parts) > 1 else ""

    if not cmd:
        return alfred_items([
            {"title": "ss scrape <url>", "subtitle": "Scrape any webpage to clean LLM Markdown and copy to clipboard", "autocomplete": "scrape ", "valid": False},
            {"title": "ss tx <youtube-or-tiktok-url>", "subtitle": "Fetch timestamped video transcript and copy to clipboard", "autocomplete": "tx ", "valid": False},
            {"title": "ss search <query>", "subtitle": "Live Google SERP results (Enter opens link, Cmd+Enter scrapes to Markdown)", "autocomplete": "search ", "valid": False},
            {"title": "ss enrich <domain>", "subtitle": "Enrich a B2B company by domain and copy JSON", "autocomplete": "enrich ", "valid": False},
            {"title": "ss verify <email>", "subtitle": "Real-time SMTP email deliverability check", "autocomplete": "verify ", "valid": False},
            {"title": "ss status", "subtitle": "Check Suprsonic account balance & credits remaining", "autocomplete": "status", "valid": True, "arg": make_arg("status")},
            {"title": "ss login", "subtitle": "Connect or refresh Suprsonic API key via browser", "arg": make_arg("login")},
        ])

    if cmd == "login":
        return alfred_items([
            {
                "title": "Connect Suprsonic in Browser",
                "subtitle": "25 free credits, no card. Saves key to ~/.config/suprsonic/key",
                "arg": make_arg("login"),
            }
        ])

    if cmd == "status":
        status, body = transport("GET", f"{BASE_URL}/v1/account", headers={"Authorization": f"Bearer {key}"}, timeout=20.0)
        if status in (401, 403):
            return alfred_items([
                {"title": "API Key Invalid or Revoked", "subtitle": "Press Enter to sign in again", "arg": make_arg("login")}
            ])
        data = body.get("data") if isinstance(body.get("data"), dict) else body
        credits = int(data.get("credits") or 0)
        email = data.get("email") or "Connected"
        plan = data.get("plan") or "free"
        return alfred_items([
            {"title": f"{email}: {credits:,} credits remaining ({plan} plan)", "subtitle": "Press Enter to open Suprsonic API dashboard", "arg": make_arg("open", f"{BASE_URL}/app/api")},
            {"title": "Start Free 7-Day Pro Trial ($0 Today, 300 Credits)", "subtitle": "Then $29/mo for 2,000 credits. Cancel anytime.", "arg": make_arg("open", PRO_TRIAL_URL)},
            {"title": "Buy 500 Non-Expiring Credits ($9 Starter Pack)", "subtitle": "One-time payment, never expires, $0 on failed calls", "arg": make_arg("open", STARTER_PACK_URL)},
        ])

    if cmd == "scrape":
        if not rest:
            return alfred_items([{"title": "Type a URL to scrape to Markdown...", "subtitle": "Example: ss scrape https://example.com", "valid": False}])
        return alfred_items([{"title": f"Scrape to Markdown: {rest}", "subtitle": "Press Enter to scrape and copy clean Markdown to clipboard (1 credit)", "arg": make_arg("scrape", rest)}])

    if cmd in ("tx", "transcript"):
        if not rest:
            return alfred_items([{"title": "Type a YouTube or TikTok URL...", "subtitle": "Example: ss tx https://www.youtube.com/watch?v=jNQXAC9IVRw", "valid": False}])
        return alfred_items([{"title": f"Fetch Transcript: {rest}", "subtitle": "Press Enter to fetch timestamped captions and copy to clipboard (1 credit)", "arg": make_arg("tx", rest)}])

    if cmd == "enrich":
        if not rest:
            return alfred_items([{"title": "Type a company domain...", "subtitle": "Example: ss enrich stripe.com", "valid": False}])
        return alfred_items([{"title": f"Enrich Company: {rest}", "subtitle": "Press Enter to fetch B2B company profile JSON to clipboard", "arg": make_arg("enrich", rest)}])

    if cmd == "verify":
        if not rest:
            return alfred_items([{"title": "Type an email address...", "subtitle": "Example: ss verify support@suprsonic.ai", "valid": False}])
        return alfred_items([{"title": f"Verify Email: {rest}", "subtitle": "Press Enter to run real-time SMTP verification and copy verdict", "arg": make_arg("verify", rest)}])

    if cmd == "search":
        if len(rest) < 2:
            return alfred_items([{"title": "Type a Google search query...", "subtitle": "Example: ss search hosted mcp servers", "valid": False}])
        status, body = transport(
            "POST",
            f"{BASE_URL}/v1/agent",
            headers={"Authorization": f"Bearer {key}"},
            json_body={"capability": "search", "params": {"query": rest, "num_results": 8, "mode": "serp"}},
            timeout=30.0,
        )
        if status == 402:
            links = extract_402_links(body)
            return alfred_items([
                {"title": "Out of Credits: Start Free 7-Day Pro Trial ($0 Today)", "subtitle": "300 credits free for 7 days, then $29/mo", "arg": make_arg("open", links["plan_url"])},
                {"title": "Out of Credits: Buy 500 Non-Expiring Credits ($9)", "subtitle": "One-time Starter Pack, never expires", "arg": make_arg("open", links["pack_url"])},
            ])
        if status >= 400 or body.get("success") is False:
            return alfred_items([{"title": f"Search error (HTTP {status})", "subtitle": str(body.get("detail") or "Try again"), "valid": False}])
        data = body.get("data") if isinstance(body.get("data"), dict) else {}
        results = data.get("results") or data.get("organic_results") or []
        out = []
        for hit in results[:8]:
            if not isinstance(hit, dict):
                continue
            url = str(hit.get("url") or hit.get("link") or "")
            title = str(hit.get("title") or url or "Result")
            snippet = str(hit.get("snippet") or hit.get("description") or url)
            out.append({
                "title": title,
                "subtitle": snippet,
                "arg": make_arg("open", url),
                "mods": {
                    "cmd": {
                        "valid": True,
                        "arg": make_arg("scrape", url),
                        "subtitle": f"Scrape {url} to Markdown and copy to clipboard",
                    }
                },
            })
        return alfred_items(out or [{"title": "No Google results found", "subtitle": rest, "valid": False}])

    # Fallback: treat raw text as Google search shortcut
    return alfred_items([
        {"title": f"Google Search: {q}", "subtitle": "Press Enter to search and copy top results, or type `ss search <query>`", "arg": make_arg("search_copy", q)},
        {"title": f"Scrape URL: {q}", "subtitle": "Scrape as clean LLM Markdown", "arg": make_arg("scrape", q)},
    ])


def copy_clipboard(text: str) -> None:
    try:
        subprocess.run(["pbcopy"], input=text.encode("utf-8"), check=True)
    except Exception:
        pass


def device_login(
    *,
    transport: Callable[..., tuple[int, dict[str, Any]]] = http_request,
    sleep: Callable[[float], None] = time.sleep,
    open_url: Callable[[str], Any] = webbrowser.open,
) -> str:
    status, asked = transport("POST", f"{BASE_URL}/v1/oauth/device", form_body={"client_id": "suprsonic-alfred"}, timeout=30.0)
    if status != 200 or not asked.get("device_code"):
        return f"Could not start Suprsonic login (HTTP {status})"
    verify_url = str(asked.get("verification_uri_complete") or asked.get("verification_uri") or "")
    if verify_url:
        open_url(verify_url)
    token_ep = str(asked.get("token_endpoint") or f"{BASE_URL}/v1/oauth/token")
    interval = max(2.0, float(asked.get("interval") or 5))
    deadline = time.monotonic() + min(600, int(asked.get("expires_in") or 600))
    while time.monotonic() < deadline:
        sleep(interval)
        _, ans = transport(
            "POST",
            token_ep,
            form_body={"grant_type": DEVICE_GRANT_TYPE, "device_code": str(asked["device_code"])},
            timeout=30.0,
        )
        if ans.get("access_token"):
            save_key(str(ans["access_token"]))
            return "Connected to Suprsonic! Key saved to ~/.config/suprsonic/key"
        err = ans.get("error")
        if err == "slow_down":
            interval += 5
        elif err in ("access_denied", "expired_token", "invalid_grant"):
            return f"Sign-in cancelled or expired ({err})"
    return "Sign-in timed out. Run `ss login` again."


def run_action(
    raw_arg: str,
    *,
    api_key: str | None = None,
    transport: Callable[..., tuple[int, dict[str, Any]]] = http_request,
    clipboard: Callable[[str], None] = copy_clipboard,
    open_url: Callable[[str], Any] = webbrowser.open,
) -> str:
    try:
        parsed = json.loads(raw_arg)
        action = str(parsed.get("action") or "")
        value = str(parsed.get("value") or "")
    except ValueError:
        return "Invalid action payload"

    if action == "open" and value.startswith("http"):
        open_url(value)
        return f"Opened {value}"

    if action == "login":
        return device_login(transport=transport, open_url=open_url)

    key = resolve_key() if api_key is None else api_key
    if not key:
        open_url(f"{BASE_URL}/get-api-key?utm_source=alfred")
        return "Sign in first with `ss login` (25 free credits, no card)."

    cap_map = {
        "scrape": ("scrape", {"url": value, "output": "markdown"}),
        "tx": ("video-info", {"url": value, "captions": "en", "caption_times": True}),
        "enrich": ("companies", {"domain": value}),
        "verify": ("email-verify", {"email": value}),
        "search_copy": ("search", {"query": value, "num_results": 8, "mode": "serp"}),
    }
    if action not in cap_map:
        return "Done"

    cap, params = cap_map[action]
    status, body = transport("POST", f"{BASE_URL}/v1/agent", headers={"Authorization": f"Bearer {key}"}, json_body={"capability": cap, "params": params})
    if status == 402:
        links = extract_402_links(body)
        open_url(links["plan_url"])
        return "Out of Suprsonic credits. Opened Free 7-day Pro Trial ($0 today)."
    if status >= 400 or body.get("success") is False:
        return f"Suprsonic error (HTTP {status}): {body.get('detail') or 'request failed'}"

    data = body.get("data") if isinstance(body.get("data"), dict) else body
    if action == "scrape":
        text = str(data.get("markdown") or data.get("content") or json.dumps(data, indent=2))
        clipboard(text)
        return f"Copied Markdown ({len(text):,} chars) from {value}"
    if action == "tx":
        caps = data.get("captions")
        text = caps if isinstance(caps, str) else (caps.get("text") or caps.get("transcript") or "") if isinstance(caps, dict) else str(data.get("transcript") or "")
        if not text.strip():
            return "No captions found for this video (0 credits charged)."
        clipboard(text.strip())
        return f"Copied transcript ({len(text.strip()):,} chars)"
    if action == "search_copy":
        hits = data.get("results") or data.get("organic_results") or []
        lines = [f"{i}. {h.get('title', '')} - {h.get('url') or h.get('link', '')}" for i, h in enumerate(hits, 1) if isinstance(h, dict)]
        clipboard("\n".join(lines))
        return f"Copied {len(lines)} Google results to clipboard"
    clipboard(json.dumps(data, indent=2))
    return f"Copied Suprsonic {cap} result to clipboard"


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    mode = args[0] if args else "filter"
    payload = args[1] if len(args) > 1 else ""
    if mode == "filter":
        print(json.dumps(build_filter_response(payload)))
        return 0
    if mode == "run":
        print(run_action(payload))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
