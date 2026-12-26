#!/usr/bin/env python3
"""Google Maps places & reviews CLI to CSV/JSON powered by Suprsonic POST /v1/search."""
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
    p = argparse.ArgumentParser(prog="google-maps-scraper", description="Scrape Google Maps places (name, phone, website, rating, address) or place reviews to CSV/JSON without headless Chrome.")
    p.add_argument("query", nargs="?", help="Search query (e.g. 'coffee shops in Austin TX') or place_id/data_id with --reviews.")
    p.add_argument("--location", help="Optional city/region bias (e.g. 'Austin, Texas, United States').")
    p.add_argument("--ll", help="Optional map center '@lat,lng,zoom'.")
    p.add_argument("--country", default="us", help="ISO country code (default: us).")
    p.add_argument("--language", default="en", help="Language code (default: en).")
    p.add_argument("--reviews", action="store_true", help="Fetch reviews for the given place_id / data_id / cid instead of searching places.")
    p.add_argument("--sort-by", choices=("most_relevant", "newest", "highest_rating", "lowest_rating"), default="most_relevant", help="Review sort order.")
    p.add_argument("--csv", dest="csv_out", help="Write results as CSV to this file path.")
    p.add_argument("--json", dest="json_out", help="Write raw JSON to this file path.")
    p.add_argument("--api-key", help="Suprsonic API key (or set SUPRSONIC_API_KEY).")
    args = p.parse_args(argv)

    if not args.query:
        p.print_help(sys.stderr)
        return 2

    key = require_key("google-maps-scraper", "search", args.api_key)
    payload = {
        "query": args.query,
        "mode": "serp",
        "vertical": "reviews" if args.reviews else "maps",
        "country": args.country,
        "language": args.language,
    }
    if args.location:
        payload["location"] = args.location
    if args.ll:
        payload["ll"] = args.ll
    if args.reviews:
        payload["sort_by"] = args.sort_by

    res = post_json("/v1/search", payload, key, "google-maps-scraper")
    data = res.get("data") or {}
    rows = data.get("reviews") if args.reviews else (data.get("places") or data.get("local_results") or data.get("results") or [])

    if args.json_out:
        Path(args.json_out).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Saved JSON to {args.json_out} ({len(rows)} rows)", file=sys.stderr)
    if args.csv_out:
        buf = io.StringIO()
        if rows and isinstance(rows[0], dict):
            fields = list(dict.fromkeys(k for r in rows if isinstance(r, dict) for k in r.keys()))
            w = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore")
            w.writeheader()
            for r in rows:
                if isinstance(r, dict):
                    w.writerow({k: (json.dumps(v) if isinstance(v, (dict, list)) else v) for k, v in r.items()})
        Path(args.csv_out).write_text(buf.getvalue(), encoding="utf-8")
        print(f"Saved CSV to {args.csv_out} ({len(rows)} rows)", file=sys.stderr)
    if not args.json_out and not args.csv_out:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
