"""Agno-compatible tool functions backed by one SUPRSONIC_API_KEY."""
import os
import httpx

BASE_URL = os.environ.get("SUPRSONIC_BASE_URL", "https://suprsonic.ai").rstrip("/")


def _post(path: str, payload: dict) -> dict:
    key = os.environ.get("SUPRSONIC_API_KEY", "").strip()
    if not key:
        raise RuntimeError("Set SUPRSONIC_API_KEY first (100 free credits at https://suprsonic.ai/app/api)")
    r = httpx.post(f"{BASE_URL}{path}", headers={"Authorization": f"Bearer {key}"}, json=payload, timeout=30.0)
    r.raise_for_status()
    return r.json()


def scrape_markdown(url: str, mode: str = "fast") -> str:
    """Scrape a webpage into clean markdown ($1/1k fast, $5/1k JS)."""
    return str((_post("/v1/scrape", {"url": url, "mode": mode}).get("data") or {}).get("content") or "")


def google_serp(query: str, num_results: int = 5) -> list[dict]:
    """Query live Google SERP results ($3/1k)."""
    return (_post("/v1/search", {"query": query, "mode": "serp", "num_results": num_results}).get("data") or {}).get("organic_results") or []


def site_tech_intel(domain: str) -> dict:
    """Inspect domain WHOIS, DNS, and detected technologies ($2/1k)."""
    return _post("/v1/sites/intel", {"domain": domain}).get("data") or {}


def verify_business_email(email: str) -> dict:
    """Verify mailbox deliverability before outreach ($6/1k)."""
    return _post("/v1/emails/verify", {"email": email}).get("data") or {}


if __name__ == "__main__":
    print("Scrape chars:", len(scrape_markdown("https://example.com")))
    print("SERP hits:", len(google_serp("suprsonic unified api", 3)))
