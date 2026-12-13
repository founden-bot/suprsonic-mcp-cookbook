"""AWS Strands Agents SDK tool wrappers for Suprsonic unified API."""
import os
import httpx

BASE_URL = os.environ.get("SUPRSONIC_BASE_URL", "https://suprsonic.ai").rstrip("/")


def call_suprsonic(path: str, payload: dict) -> dict:
    key = os.environ.get("SUPRSONIC_API_KEY", "").strip()
    if not key:
        raise RuntimeError("Set SUPRSONIC_API_KEY (100 free credits at https://suprsonic.ai/app/api)")
    r = httpx.post(f"{BASE_URL}{path}", headers={"Authorization": f"Bearer {key}"}, json=payload, timeout=30.0)
    r.raise_for_status()
    return r.json()


def strands_web_research(query: str, url_to_scrape: str | None = None) -> dict:
    serp = call_suprsonic("/v1/search", {"query": query, "mode": "serp", "num_results": 5})
    scraped = call_suprsonic("/v1/scrape", {"url": url_to_scrape, "mode": "fast"}) if url_to_scrape else None
    return {"serp": serp.get("data"), "scraped": scraped.get("data") if scraped else None}


if __name__ == "__main__":
    out = strands_web_research("unified developer api for ai agents", "https://example.com")
    print("SERP count:", len((out["serp"] or {}).get("organic_results") or []))
