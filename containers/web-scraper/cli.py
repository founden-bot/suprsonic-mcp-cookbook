#!/usr/bin/env python3
"""Anti-bot URL-to-Markdown & HTML web scraper CLI powered by Suprsonic POST /v1/scrape."""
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
    p = argparse.ArgumentParser(prog="web-scraper", description="Scrape any JS or anti-bot protected webpage into clean LLM-ready Markdown or HTML via Suprsonic.")
    p.add_argument("urls", nargs="*", help="One or more webpage URLs to scrape.")
    p.add_argument("-f", "--file", help="Text file with one URL per line.")
    p.add_argument("--mode", choices=("fast", "standard", "thorough"), default="fast", help="fast ($1/1k, 1 cr), standard ($5/1k, 2 cr, JS), thorough ($25/1k, 5 cr, anti-bot).")
    p.add_argument("--output", choices=("markdown", "html", "raw_html"), default="markdown", help="Output format (default: markdown).")
    p.add_argument("--wait-for", help="Optional CSS selector to wait for in standard/thorough modes.")
    p.add_argument("--full-page", action="store_true", help="Include navigation, header, and footer (sets main_content_only=false).")
    p.add_argument("--json", action="store_true", help="Emit full JSON response envelope.")
    p.add_argument("-o", "--out", help="Write output to this file path (single URL) or directory (multiple URLs).")
    p.add_argument("--api-key", help="Suprsonic API key (or set SUPRSONIC_API_KEY).")
    args = p.parse_args(argv)

    urls = list(args.urls)
    if args.file:
        urls.extend(line.strip() for line in Path(args.file).read_text(encoding="utf-8").splitlines() if line.strip().startswith("http"))
    if not urls:
        p.print_help(sys.stderr)
        return 2

    key = require_key("web-scraper", "scrape", args.api_key)
    results = []
    for u in urls:
        payload = {"url": u, "mode": args.mode, "output": args.output, "main_content_only": not args.full_page}
        if args.wait_for:
            payload["wait_for"] = args.wait_for
        res = post_json("/v1/scrape", payload, key, "web-scraper")
        data = res.get("data") or {}
        content = data.get("markdown") or data.get("content") or data.get("html") or ""
        results.append({"url": u, "title": data.get("title"), "content": content, "credits_used": res.get("credits_used", 0)})

    if args.json:
        text = json.dumps(results if len(results) > 1 else results[0], indent=2, ensure_ascii=False)
    else:
        text = "\n\n---\n\n".join(r["content"] for r in results)

    if args.out:
        out_path = Path(args.out)
        if len(results) > 1 and not args.json and not out_path.suffix:
            out_path.mkdir(parents=True, exist_ok=True)
            ext = "md" if args.output == "markdown" else "html"
            for i, r in enumerate(results, 1):
                (out_path / f"page-{i}.{ext}").write_text(r["content"], encoding="utf-8")
        else:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(text, encoding="utf-8")
        print(f"Saved {len(results)} scraped page(s) to {out_path}", file=sys.stderr)
    else:
        print(text)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
