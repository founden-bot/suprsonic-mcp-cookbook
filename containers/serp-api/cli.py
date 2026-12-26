#!/usr/bin/env python3
import argparse
import base64
import csv
import io
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Optional

DEFAULT_BASE_URL = "https://suprsonic.ai"
VERSION = "0.1.0"


def saved_key() -> str:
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
            f"Or sign in from any terminal: uvx suprsonic login\n"
            f"Packs & plans: $9 Starter Pack (500 cr) https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source={tool_slug}&utm_medium=docker | "
            f"Pro $29/mo (7-day / 300-cr free trial) https://suprsonic.ai/app/subscription?plan=pro&sent_by=api_dashboard&screen_hint=signup | "
            f"$290 Annual Pass (24,000 cr) https://suprsonic.ai/get-api-key?buy_pack=annual_pro_290&utm_source={tool_slug}&utm_medium=docker",
            file=sys.stderr,
        )
        raise SystemExit(2)
    return key


def post_json(path: str, payload: dict[str, Any], api_key: str, ua: str, base_url: str = DEFAULT_BASE_URL) -> Any:
    url = base_url.rstrip("/") + path
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": ua,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(f"HTTP {exc.code} from {url}: {body[:600]}", file=sys.stderr)
        raise SystemExit(1)


def main() -> int:
    p = argparse.ArgumentParser(
        prog="serp-api",
        description="Google Search, News, Scholar, and Shopping SERP API CLI (replaces SerpAPI/Serper/Tavily; 0 credits on failed calls).",
    )
    p.add_argument("query", help="Search query string")
    p.add_argument("--vertical", default="web", choices=["web", "news", "scholar", "shopping", "images", "videos"], help="Google vertical (default: web)")
    p.add_argument("--num", type=int, default=10, help="Number of results (default: 10)")
    p.add_argument("--country", default="us", help="2-letter country code (default: us)")
    p.add_argument("--language", default="en", help="Language code (default: en)")
    p.add_argument("--location", default=None, help="Optional city/region location string")
    p.add_argument("--freshness", default=None, help="Recency filter (e.g. day, week, month, year)")
    p.add_argument("--format", choices=["json", "markdown", "csv"], default="json", help="Output format")
    p.add_argument("--api-key", default=None, help="Suprsonic API key (or set SUPRSONIC_API_KEY)")
    p.add_argument("--base-url", default=os.environ.get("SUPRSONIC_BASE_URL", DEFAULT_BASE_URL))
    args = p.parse_args()

    key = require_key("serp-api", "search", args.api_key)
    payload: dict[str, Any] = {
        "query": args.query,
        "vertical": args.vertical,
        "num_results": args.num,
        "country": args.country,
        "language": args.language,
    }
    if args.location:
        payload["location"] = args.location
    if args.freshness:
        payload["freshness"] = args.freshness

    res = post_json("/v1/search", payload, key, f"suprsonic-docker-serp-api/{VERSION}", args.base_url)
    items = (res.get("data") or {}).get("results") or (res.get("data") or {}).get("organic") or []
    if args.format == "markdown":
        for i, it in enumerate(items, 1):
            print(f"{i}. [{it.get('title', '')}]({it.get('url') or it.get('link', '')})\n   {it.get('snippet') or it.get('description', '')}")
    elif args.format == "csv":
        w = csv.writer(sys.stdout)
        w.writerow(["position", "title", "url", "snippet"])
        for i, it in enumerate(items, 1):
            w.writerow([i, it.get("title", ""), it.get("url") or it.get("link", ""), it.get("snippet") or it.get("description", "")])
    else:
        print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
