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

DEFAULT_BASE_URL = "https://suprsonic.ai"
VERSION = "0.1.0"


def saved_key() -> str:
    """Read shared key saved by `uvx suprsonic login` at ~/.config/suprsonic/key."""
    root = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    try:
        return Path(root, "suprsonic", "key").read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def require_key(tool_slug: str, starter: str, cli_key: Optional[str] = None) -> str:
    key = (cli_key or os.environ.get("SUPRSONIC_API_KEY") or saved_key()).strip()
    if not key:
        print(
            f"Error: SUPRSONIC_API_KEY is not set (and no saved key in ~/.config/suprsonic/key).\n"
            f"Get 25 free credits (no card, Docker tab prefilled):\n"
            f"  https://suprsonic.ai/get-api-key?starter={starter}&lang=docker&utm_source={tool_slug}&utm_medium=docker\n"
            f"Or sign in from any terminal with zero copy-paste: uvx suprsonic login\n"
            f"Production volume: $9 Starter Pack (500 cr): "
            f"https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source={tool_slug}&utm_medium=docker | "
            f"$25 Volume Balance: https://suprsonic.ai/get-api-key?buy_pack=balance_25&utm_source={tool_slug}&utm_medium=docker | "
            f"Pro ($29/mo, 7-day trial): https://suprsonic.ai/app/subscription?plan=pro&sent_by=api_dashboard&screen_hint=signup",
            file=sys.stderr,
        )
        raise SystemExit(2)
    return key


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
            topup = resp.headers.get("X-Suprsonic-Topup-Url")
            if topup:
                print(f"[Suprsonic] Low balance. Top up in 1 click (no login): {topup}", file=sys.stderr)
            return body
    except urllib.error.HTTPError as exc:
        err_raw = exc.read().decode("utf-8", errors="replace")
        try:
            err_json = json.loads(err_raw)
        except Exception:
            err_json = {}
        detail = err_json.get("detail") if isinstance(err_json, dict) else None
        msg = err_raw[:400] or f"HTTP {exc.code}"
        pay_url = None
        if isinstance(detail, dict):
            msg = detail.get("detail") or detail.get("title") or msg
            pay_url = detail.get("payment_url") or detail.get("checkout_url")
        elif isinstance(detail, str):
            msg = detail
        hdrs = exc.headers or {}
        topup = pay_url or hdrs.get("X-Suprsonic-Topup-Url")
        vol = hdrs.get("X-Suprsonic-Volume-Url")
        annual = hdrs.get("X-Suprsonic-Annual-Pass-Url")
        print(f"Error (HTTP {exc.code}): {msg}", file=sys.stderr)
        if exc.code == 402:
            if topup:
                print(f"  1-click Stripe top-up: {topup}", file=sys.stderr)
            else:
                print(f"  $9 Starter Pack: https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source={tool_slug}&utm_medium=docker&utm_campaign=out_of_credits", file=sys.stderr)
            if vol:
                print(f"  Volume balance (per-1k rates): {vol}", file=sys.stderr)
            if annual:
                print(f"  Pro Annual Pass ($290, 24k cr): {annual}", file=sys.stderr)
            print("  Pro Plan ($29/mo, 7-day free trial): https://suprsonic.ai/app/subscription?plan=pro&sent_by=api_402&screen_hint=signup", file=sys.stderr)
        raise SystemExit(1)
    except urllib.error.URLError as exc:
        print(f"Network error contacting Suprsonic: {exc.reason}", file=sys.stderr)
        raise SystemExit(1)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="website-screenshot", description="Capture clean PNG, JPG, or WebP screenshots of JS or anti-bot protected webpages without local Chromium.")
    p.add_argument("url", nargs="?", help="Webpage URL to screenshot.")
    p.add_argument("--width", type=int, default=1280, help="Viewport width in pixels (default: 1280).")
    p.add_argument("--height", type=int, default=720, help="Viewport height in pixels (default: 720).")
    p.add_argument("--format", choices=("png", "jpg", "webp"), default="png", help="Output image format (default: png).")
    p.add_argument("--full-page", action="store_true", help="Capture the entire scrollable page.")
    p.add_argument("-o", "--out", default="screenshot.png", help="Output image file path (default: screenshot.png).")
    p.add_argument("--json", action="store_true", help="Print JSON metadata instead of saving image.")
    p.add_argument("--api-key", help="Suprsonic API key (or set SUPRSONIC_API_KEY).")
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
