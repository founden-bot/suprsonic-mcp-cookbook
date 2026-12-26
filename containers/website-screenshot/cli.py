#!/usr/bin/env python3
"""Anti-bot website screenshot CLI powered by Suprsonic POST /v1/screenshots/capture."""
import argparse

import base64
import csv
import io
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Optional

import time
import urllib.parse

DEFAULT_BASE_URL = "https://suprsonic.ai"
VERSION = "0.2.0"


def key_file_path() -> Path:
    root = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    return Path(root, "suprsonic", "key")


def saved_key() -> str:
    """Read shared key saved by `--login` or `uvx suprsonic login` at ~/.config/suprsonic/key."""
    try:
        return key_file_path().read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def save_key(api_key: str) -> Path:
    path = key_file_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(api_key.strip() + "\n", encoding="utf-8")
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass
    return path


def _start_device_login(tool_slug: str, base_url: str = DEFAULT_BASE_URL) -> Optional[dict[str, Any]]:
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/v1/oauth/device",
        data=json.dumps({"client": f"suprsonic-docker-{tool_slug}/{VERSION}"}).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": f"suprsonic-{tool_slug}/{VERSION}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace"))
    except Exception:
        return None


def _poll_device_login(device_code: str, interval: int, expires_in: int, tool_slug: str, base_url: str = DEFAULT_BASE_URL) -> Optional[str]:
    deadline = time.time() + min(max(expires_in, 60), 240)
    step = max(interval, 2)
    url = f"{base_url.rstrip('/')}/v1/oauth/device/token"
    while time.time() < deadline:
        time.sleep(step)
        req = urllib.request.Request(
            url,
            data=urllib.parse.urlencode({"device_code": device_code}).encode("utf-8"),
            headers={"Content-Type": "application/x-www-form-urlencoded", "User-Agent": f"suprsonic-{tool_slug}/{VERSION}"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="replace"))
                tok = (data.get("api_key") or data.get("access_token") or "").strip()
                if tok.startswith("omk_"):
                    return tok
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8", errors="replace")
            try:
                err = json.loads(raw)
            except Exception:
                err = {}
            code = err.get("error") if isinstance(err, dict) else ""
            if code == "slow_down":
                step += 2
                continue
            if code in ("authorization_pending", ""):
                continue
            return None
        except Exception:
            continue
    return None


def run_device_login(tool_slug: str, starter: str, *, interactive: bool, base_url: str = DEFAULT_BASE_URL) -> Optional[str]:
    flow = _start_device_login(tool_slug, base_url=base_url)
    connect_url = (flow or {}).get("verification_uri_complete") or (
        f"{base_url.rstrip('/')}/get-api-key?starter={starter}&lang=docker&utm_source={tool_slug}&utm_medium=docker"
    )
    user_code = (flow or {}).get("user_code") or ""
    device_code = (flow or {}).get("device_code") or ""
    print(f"Connect Suprsonic in 1 click (25 free credits, no card):", file=sys.stderr)
    print(f"  {connect_url}", file=sys.stderr)
    if user_code:
        print(f"  Code: {user_code}", file=sys.stderr)
    if interactive and device_code:
        print("Waiting for browser approval (press Ctrl+C to cancel)...", file=sys.stderr)
        tok = _poll_device_login(
            device_code,
            int((flow or {}).get("interval") or 3),
            int((flow or {}).get("expires_in") or 180),
            tool_slug,
            base_url=base_url,
        )
        if tok:
            saved = save_key(tok)
            print(f"Connected! Saved key to {saved} (25 free credits ready).", file=sys.stderr)
            return tok
        print("Browser approval timed out or was cancelled.", file=sys.stderr)
    return None


def require_key(tool_slug: str, starter: str, cli_key: Optional[str] = None, base_url: str = DEFAULT_BASE_URL) -> str:
    key = (cli_key or os.environ.get("SUPRSONIC_API_KEY") or saved_key()).strip()
    if key:
        return key
    interactive = sys.stdin.isatty() and sys.stderr.isatty()
    tok = run_device_login(tool_slug, starter, interactive=interactive, base_url=base_url)
    if tok:
        return tok
    print(
        f"\nOr sign in interactively and persist your key:\n"
        f"  docker run --rm -it -v ~/.config/suprsonic:/root/.config/suprsonic suprsonicai/{tool_slug} --login\n"
        f"Or pass -e SUPRSONIC_API_KEY=omk_your_key (or run: uvx suprsonic login)\n"
        f"Scale (failed calls cost $0):\n"
        f"  $9 Starter Pack (500 cr): {base_url.rstrip('/')}/get-api-key?buy_pack=starter_500&utm_source={tool_slug}&utm_medium=docker\n"
        f"  $29 Developer Pack (2,500 cr): {base_url.rstrip('/')}/get-api-key?buy_pack=dev_29&utm_source={tool_slug}&utm_medium=docker\n"
        f"  Pro Plan ($29/mo, 7-day / 300-cr free trial): {base_url.rstrip('/')}/app/subscription?plan=pro&sent_by=docker_{tool_slug}&screen_hint=signup",
        file=sys.stderr,
    )
    raise SystemExit(2)


def _handle_http_error(exc: urllib.error.HTTPError, tool_slug: str, base_url: str = DEFAULT_BASE_URL) -> None:
    err_raw = exc.read().decode("utf-8", errors="replace")
    try:
        err_json = json.loads(err_raw)
    except Exception:
        err_json = {}
    err_obj = {}
    if isinstance(err_json, dict):
        if isinstance(err_json.get("error"), dict):
            err_obj = err_json["error"]
        elif isinstance(err_json.get("detail"), dict):
            err_obj = err_json["detail"]
    msg = err_obj.get("tell_user") or err_obj.get("detail") or err_obj.get("title") or (
        err_json.get("detail") if isinstance(err_json, dict) and isinstance(err_json.get("detail"), str) else None
    ) or err_raw[:400] or f"HTTP {exc.code}"
    pay_url = err_obj.get("payment_url") or err_obj.get("checkout_url")
    trial_url = None
    for offer in (err_obj.get("offers") or []):
        if isinstance(offer, dict) and offer.get("kind") == "trial" and offer.get("url"):
            trial_url = str(offer["url"])
            break
    hdrs = exc.headers or {}
    topup = pay_url or hdrs.get("X-Suprsonic-Topup-Url")
    vol = hdrs.get("X-Suprsonic-Volume-Url")
    annual = hdrs.get("X-Suprsonic-Annual-Pass-Url")
    print(f"Error (HTTP {exc.code}): {msg}", file=sys.stderr)
    if exc.code == 402:
        if topup:
            print(f"  1-click Stripe top-up (no login): {topup}", file=sys.stderr)
        else:
            print(f"  $9 Starter Pack (500 cr): {base_url.rstrip('/')}/get-api-key?buy_pack=starter_500&utm_source={tool_slug}&utm_medium=docker&utm_campaign=out_of_credits", file=sys.stderr)
        if trial_url:
            print(f"  1-click Pro 7-day free trial ($0 today, no login): {trial_url}", file=sys.stderr)
        else:
            print(f"  Pro Plan ($29/mo, 7-day free trial): {base_url.rstrip('/')}/app/subscription?plan=pro&sent_by=api_402&screen_hint=signup", file=sys.stderr)
        if vol:
            print(f"  Volume balance (per-1k rates): {vol}", file=sys.stderr)
        if annual:
            print(f"  Pro Annual Pass ($290, 24k cr): {annual}", file=sys.stderr)
    raise SystemExit(1)


def _warn_low_balance(headers: Any) -> None:
    if not headers:
        return
    topup = headers.get("X-Suprsonic-Topup-Url")
    if topup:
        rem = headers.get("X-Credits-Remaining")
        rem_txt = f" ({rem} credits left)" if rem is not None else ""
        print(f"[Suprsonic] Low balance{rem_txt}. Top up in 1 click (no login): {topup}", file=sys.stderr)


def post_json(
    endpoint: str,
    payload: dict[str, Any],
    api_key: str,
    tool_slug: str,
    *,
    base_url: str = DEFAULT_BASE_URL,
    timeout: int = 120,
) -> dict[str, Any]:
    url = f"{base_url.rstrip('/')}{endpoint}"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": f"suprsonic-{tool_slug}/{VERSION}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            body = json.loads(raw)
            _warn_low_balance(resp.headers)
            return body
    except urllib.error.HTTPError as exc:
        _handle_http_error(exc, tool_slug, base_url=base_url)
        raise SystemExit(1)
    except urllib.error.URLError as exc:
        print(f"Network error contacting Suprsonic: {exc.reason}", file=sys.stderr)
        raise SystemExit(1)


def main(argv=None) -> int:
    _raw_argv = list(sys.argv[1:] if argv is None else argv)
    if _raw_argv and _raw_argv[0] in ("--login", "login"):
        tok = run_device_login("website-screenshot", "scrape", interactive=True)
        return 0 if tok else 1
    p = argparse.ArgumentParser(prog="website-screenshot", description="Capture clean PNG, JPG, or WebP screenshots of JS or anti-bot protected webpages without local Chromium.")
    p.add_argument("url", nargs="?", help="Webpage URL to screenshot.")
    p.add_argument("--width", type=int, default=1280, help="Viewport width in pixels (default: 1280).")
    p.add_argument("--height", type=int, default=720, help="Viewport height in pixels (default: 720).")
    p.add_argument("--format", choices=("png", "jpg", "webp"), default="png", help="Output image format (default: png).")
    p.add_argument("--full-page", action="store_true", help="Capture the entire scrollable page.")
    p.add_argument("-o", "--out", default="screenshot.png", help="Output image file path (default: screenshot.png).")
    p.add_argument("--json", action="store_true", help="Print JSON metadata instead of saving image.")
    p.add_argument("--api-key", help="Suprsonic API key (or set SUPRSONIC_API_KEY).")
    p.add_argument("--login", action="store_true", help="1-click browser login via RFC 8628 device flow (saves ~/.config/suprsonic/key, 25 free credits).")
    args = p.parse_args(argv)

    if not args.url:
        p.print_help(sys.stderr)
        return 2

    key = require_key("website-screenshot", "scrape", args.api_key)
    payload = {"url": args.url, "width": args.width, "height": args.height, "format": args.format, "full_page": args.full_page}
    res = post_json("/v1/screenshots/capture", payload, key, "website-screenshot")
    data = res.get("data") or {}

    if args.json:
        print(json.dumps(res, indent=2))
        return 0

    raw_b64 = data.get("image_base64") or data.get("screenshot_base64") or data.get("b64_json")
    img_url = data.get("screenshot_url") or data.get("image_url") or data.get("url")
    img_bytes = None
    if isinstance(raw_b64, str) and raw_b64:
        if "," in raw_b64 and raw_b64.startswith("data:"):
            raw_b64 = raw_b64.split(",", 1)[1]
        img_bytes = base64.b64decode(raw_b64)
    elif isinstance(img_url, str) and img_url.startswith("http"):
        with urllib.request.urlopen(img_url, timeout=60) as r:
            img_bytes = r.read()

    if not img_bytes:
        print("Screenshot succeeded but response contained no image bytes. Re-run with --json to inspect.", file=sys.stderr)
        return 1

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(img_bytes)
    print(f"Saved {len(img_bytes):,} bytes to {out_path} (credits used: {res.get('credits_used', 0)})")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
