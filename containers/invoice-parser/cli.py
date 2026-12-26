#!/usr/bin/env python3
"""Structured JSON/CSV invoice, receipt & webpage extractor CLI powered by Suprsonic POST /v1/documents/extract."""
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


DEFAULT_INVOICE_PROMPT = (
    "Extract vendor_name, invoice_number, invoice_date, due_date, currency, subtotal, tax, total, "
    "and line_items (description, quantity, unit_price, amount) as clean JSON."
)

def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="invoice-parser", description="Extract structured invoice, receipt, or webpage fields into strict JSON or CSV using Suprsonic /v1/documents/extract.")
    p.add_argument("source", nargs="?", help="Public invoice/document/webpage URL, or local text/Markdown file path.")
    p.add_argument("--prompt", default=DEFAULT_INVOICE_PROMPT, help="Extraction instructions (defaults to invoice/receipt fields).")
    p.add_argument("--schema", help="Optional path to a JSON Schema file to enforce strict output types.")
    p.add_argument("--json", dest="json_out", help="Write extracted JSON to this file path.")
    p.add_argument("--api-key", help="Suprsonic API key (or set SUPRSONIC_API_KEY).")
    args = p.parse_args(argv)

    if not args.source:
        p.print_help(sys.stderr)
        return 2

    key = require_key("invoice-parser", "scrape", args.api_key)
    payload: dict[str, Any] = {"extraction_prompt": args.prompt}
    if args.source.startswith(("http://", "https://")):
        payload["url"] = args.source
    else:
        payload["content"] = Path(args.source).read_text(encoding="utf-8")[:120000]
    if args.schema:
        payload["schema"] = json.loads(Path(args.schema).read_text(encoding="utf-8"))

    res = post_json("/v1/documents/extract", payload, key, "invoice-parser")
    data = res.get("data") or res
    rendered = json.dumps(data, indent=2, ensure_ascii=False)
    if args.json_out:
        Path(args.json_out).write_text(rendered, encoding="utf-8")
        print(f"Saved extracted JSON to {args.json_out} (credits used: {res.get('credits_used', 0)})", file=sys.stderr)
    else:
        print(rendered)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
