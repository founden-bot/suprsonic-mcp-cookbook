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
        prog="hunter-proxy",
        description="1-line drop-in Hunter.io /v2/email-verifier & /v2/email-finder CLI powered by Suprsonic ($6/1k verify, 0 credits on failed calls).",
    )
    sub = p.add_subparsers(dest="cmd", required=True)
    pv = sub.add_parser("verify", help="Verify an email address via Hunter.io-compatible response")
    pv.add_argument("email", help="Email address to verify")
    pv.add_argument("--api-key", default=None)
    pv.add_argument("--base-url", default=os.environ.get("SUPRSONIC_BASE_URL", DEFAULT_BASE_URL))

    pf = sub.add_parser("find", help="Find a verified work email via Hunter.io-compatible response")
    pf.add_argument("--domain", required=True, help="Company domain")
    pf.add_argument("--first-name", required=True, help="First name")
    pf.add_argument("--last-name", required=True, help="Last name")
    pf.add_argument("--api-key", default=None)
    pf.add_argument("--base-url", default=os.environ.get("SUPRSONIC_BASE_URL", DEFAULT_BASE_URL))

    args = p.parse_args()
    key = require_key("hunter-proxy", "enrich", args.api_key)
    if args.cmd == "verify":
        res = call_api("GET", "/v1/hunter/v2/email-verifier", key, f"suprsonic-docker-hunter-proxy/{VERSION}", query={"email": args.email}, base_url=args.base_url)
    else:
        res = call_api("GET", "/v1/hunter/v2/email-finder", key, f"suprsonic-docker-hunter-proxy/{VERSION}", query={"domain": args.domain, "first_name": args.first_name, "last_name": args.last_name}, base_url=args.base_url)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
