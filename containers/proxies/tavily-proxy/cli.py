#!/usr/bin/env python3
import argparse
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


def call_api(method: str, path: str, api_key: str, ua: str, payload: Optional[dict[str, Any]] = None, query: Optional[dict[str, Any]] = None, base_url: str = DEFAULT_BASE_URL) -> Any:
    url = base_url.rstrip("/") + path
    if query:
        clean_q = {k: v for k, v in query.items() if v is not None}
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(clean_q)
    headers = {"Authorization": f"Bearer {api_key}", "User-Agent": ua}
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(f"HTTP {exc.code} from {url}: {body[:600]}", file=sys.stderr)
        raise SystemExit(1)


def main() -> int:
    p = argparse.ArgumentParser(
        prog="tavily-proxy",
        description="1-line drop-in Tavily /search & /extract CLI powered by Suprsonic ($3/1k basic SERP, $18/1k deep AI answer, 0 credits on failed calls).",
    )
    sub = p.add_subparsers(dest="cmd", required=True)
    ps = sub.add_parser("search", help="Run a Tavily-compatible search")
    ps.add_argument("query", help="Search query")
    ps.add_argument("--depth", default="basic", choices=["basic", "advanced"], help="Search depth (default: basic)")
    ps.add_argument("--max-results", type=int, default=5, help="Max results (default: 5)")
    ps.add_argument("--include-answer", action="store_true", help="Include AI summary answer")
    ps.add_argument("--api-key", default=None)
    ps.add_argument("--base-url", default=os.environ.get("SUPRSONIC_BASE_URL", DEFAULT_BASE_URL))

    pe = sub.add_parser("extract", help="Run a Tavily-compatible URL content extraction")
    pe.add_argument("urls", nargs="+", help="One or more URLs to extract")
    pe.add_argument("--api-key", default=None)
    pe.add_argument("--base-url", default=os.environ.get("SUPRSONIC_BASE_URL", DEFAULT_BASE_URL))

    args = p.parse_args()
    key = require_key("tavily-proxy", "search", args.api_key)
    if args.cmd == "search":
        payload = {"query": args.query, "search_depth": args.depth, "max_results": args.max_results, "include_answer": args.include_answer}
        res = call_api("POST", "/v1/tavily/search", key, f"suprsonic-docker-tavily-proxy/{VERSION}", payload=payload, base_url=args.base_url)
    else:
        payload = {"urls": args.urls}
        res = call_api("POST", "/v1/tavily/extract", key, f"suprsonic-docker-tavily-proxy/{VERSION}", payload=payload, base_url=args.base_url)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
