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
        prog="company-enrichment",
        description="B2B company domain enrichment and verified work email finder CLI (replaces Clearbit/Apollo/PDL; 0 credits on failed calls).",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    pc = sub.add_parser("company", help="Enrich a company by domain (headcount, industry, funding, socials, description)")
    pc.add_argument("domain", help="Company domain (e.g. stripe.com)")
    pc.add_argument("--name", default=None, help="Optional company name")
    pc.add_argument("--api-key", default=None)
    pc.add_argument("--base-url", default=os.environ.get("SUPRSONIC_BASE_URL", DEFAULT_BASE_URL))

    pe = sub.add_parser("email", help="Find a verified work email by name and domain")
    pe.add_argument("--first-name", required=True, help="Person first name")
    pe.add_argument("--last-name", required=True, help="Person last name")
    pe.add_argument("--domain", required=True, help="Company domain")
    pe.add_argument("--company", default=None, help="Optional company name")
    pe.add_argument("--api-key", default=None)
    pe.add_argument("--base-url", default=os.environ.get("SUPRSONIC_BASE_URL", DEFAULT_BASE_URL))

    args = p.parse_args()
    key = require_key("company-enrichment", "enrich", args.api_key)
    if args.cmd == "company":
        payload: dict[str, Any] = {"domain": args.domain}
        if args.name:
            payload["company_name"] = args.name
        res = post_json("/v1/companies/find", payload, key, f"suprsonic-docker-company-enrichment/{VERSION}", args.base_url)
    else:
        payload = {"first_name": args.first_name, "last_name": args.last_name, "domain": args.domain}
        if args.company:
            payload["company"] = args.company
        res = post_json("/v1/emails/find", payload, key, f"suprsonic-docker-company-enrichment/{VERSION}", args.base_url)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
