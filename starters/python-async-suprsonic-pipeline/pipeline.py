"""Bounded-concurrency async pipeline on one SUPRSONIC_API_KEY."""
import asyncio
import json
import os
import sys
import urllib.parse

import httpx

BASE_URL = os.environ.get("SUPRSONIC_BASE_URL", "https://suprsonic.ai").rstrip("/")
API_KEY = os.environ.get("SUPRSONIC_API_KEY", "").strip()


async def post(client: httpx.AsyncClient, path: str, payload: dict) -> dict:
    r = await client.post(f"{BASE_URL}{path}", json=payload)
    r.raise_for_status()
    return r.json()


async def enrich_place(sem: asyncio.Semaphore, client: httpx.AsyncClient, place: dict) -> dict | None:
    url = place.get("website") or ""
    if not url:
        return None
    dom = (urllib.parse.urlparse(url).hostname or "").replace("www.", "")
    if not dom:
        return None
    async with sem:
        scrape_res, intel_res = await asyncio.gather(
            post(client, "/v1/scrape", {"url": url, "mode": "fast"}),
            post(client, "/v1/sites/intel", {"domain": dom}),
            return_exceptions=True,
        )
    return {
        "title": place.get("title"),
        "domain": dom,
        "scrape_chars": len((scrape_res.get("data") or {}).get("content", "")) if isinstance(scrape_res, dict) else 0,
        "whois_registrar": ((intel_res.get("data") or {}).get("whois") or {}).get("registrar") if isinstance(intel_res, dict) else None,
    }


async def main() -> None:
    if not API_KEY:
        raise SystemExit("Set SUPRSONIC_API_KEY first (100 free credits at https://suprsonic.ai/app/api)")
    query = sys.argv[1] if len(sys.argv) > 1 else "AI automation agency London UK"
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    sem = asyncio.Semaphore(5)
    async with httpx.AsyncClient(headers=headers, timeout=30.0) as client:
        maps = await post(client, "/v1/search", {"query": query, "mode": "serp", "vertical": "maps"})
        places = (maps.get("data") or {}).get("organic_results") or []
        rows = await asyncio.gather(*(enrich_place(sem, client, p) for p in places[:10]))
        for row in rows:
            if row:
                print(json.dumps(row))


if __name__ == "__main__":
    asyncio.run(main())
