#!/usr/bin/env python3
"""Run Search + Anti-Bot Scrape + Company Enrichment + Speech TTS with ONE SUPRSONIC_API_KEY.

Zero external dependencies (Python 3.10+ stdlib only).
Supports --validate for a 0-credit live payload check against POST https://suprsonic.ai/v1/agent/validate.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

BASE = "https://suprsonic.ai"


def post_json(path: str, payload: dict, api_key: str | None = None) -> tuple[int, dict, dict]:
    headers = {"Content-Type": "application/json", "User-Agent": "suprsonic-one-key-starter/1.0"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    req = urllib.request.Request(
        f"{BASE}{path}",
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, dict(resp.headers), json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(body)
        except json.JSONDecodeError:
            parsed = {"raw": body}
        return exc.code, dict(exc.headers), parsed


def validate_only(domain: str, query: str) -> int:
    """Validate payloads via POST /v1/agent/validate (0 credits spent; requires SUPRSONIC_API_KEY)."""
    api_key = os.environ.get("SUPRSONIC_API_KEY", "").strip()
    if not api_key:
        print("Set SUPRSONIC_API_KEY for 0-credit live validation (25 free credits at https://suprsonic.ai/get-api-key), or run `npx suprsonic serve --port 8765` for an offline loopback mock.", file=sys.stderr)
        return 1
    checks = [
        {"capability": "search", "params": {"query": query}},
        {"capability": "scrape", "params": {"url": f"https://{domain}", "mode": "fast"}},
        {"capability": "companies", "params": {"domain": domain}},
        {"capability": "tts", "params": {"text": f"Research briefing ready for {domain}."}},
    ]
    for item in checks:
        status, _, data = post_json("/v1/agent/validate", item, api_key=api_key)
        print(f"[validate] {item['capability']:10s} -> HTTP {status} | ok={((data.get('data') or {}).get('validated') if data.get('success') else False)}")
    return 0


def run_live(domain: str, query: str) -> int:
    api_key = os.environ.get("SUPRSONIC_API_KEY", "").strip()
    if not api_key:
        print("Set SUPRSONIC_API_KEY first (25 free credits at https://suprsonic.ai/get-api-key)", file=sys.stderr)
        return 1

    steps = [
        ("1. Search", "/v1/search", {"query": query}),
        ("2. Scrape", "/v1/scrape", {"url": f"https://{domain}", "mode": "fast"}),
        ("3. Enrich", "/v1/companies/find", {"domain": domain}),
        ("4. Speech", "/v1/speech/synthesize", {"text": f"Executive summary ready for {domain}."}),
    ]
    for label, path, payload in steps:
        status, headers, data = post_json(path, payload, api_key=api_key)
        rem = headers.get("X-Credits-Remaining") or (data.get("metadata") or {}).get("credits_remaining")
        topup = headers.get("X-Suprsonic-Topup-Url")
        print(f"{label:10s} {path:24s} -> HTTP {status} | credits_remaining={rem}")
        if status == 402:
            print("  Out of credits. Top up once ($9 for 500 cr):", (data.get("error") or {}).get("alternative_action") or f"{BASE}/get-api-key?buy_pack=starter_500")
            return 2
        if topup:
            print(f"  Low credits notice -> 1-click top-up: {topup}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="4-in-1 Suprsonic agent pipeline on one API key.")
    parser.add_argument("--domain", default="stripe.com", help="Company domain to scrape and enrich")
    parser.add_argument("--query", default="Stripe billing API pricing", help="Web search query")
    parser.add_argument("--validate", action="store_true", help="Run 0-credit payload validation only")
    args = parser.parse_args()
    return validate_only(args.domain, args.query) if args.validate else run_live(args.domain, args.query)


if __name__ == "__main__":
    raise SystemExit(main())
