"""Drop-in smolagents @tool compatible functions powered by Suprsonic."""
import os
import httpx

BASE_URL = os.environ.get("SUPRSONIC_BASE_URL", "https://suprsonic.ai").rstrip("/")


def _suprsonic(path: str, payload: dict) -> dict:
    key = os.environ.get("SUPRSONIC_API_KEY", "").strip()
    if not key:
        raise RuntimeError("Set SUPRSONIC_API_KEY (100 free credits at https://suprsonic.ai/app/api)")
    resp = httpx.post(f"{BASE_URL}{path}", headers={"Authorization": f"Bearer {key}"}, json=payload, timeout=30.0)
    resp.raise_for_status()
    return resp.json()


def suprsonic_scrape_tool(url: str, mode: str = "fast") -> str:
    """Fetch a webpage as markdown for a smolagents CodeAgent."""
    return str((_suprsonic("/v1/scrape", {"url": url, "mode": mode}).get("data") or {}).get("content") or "")


def suprsonic_maps_tool(query: str) -> list[dict]:
    """Search Google Maps businesses and websites ($6/1k)."""
    return (_suprsonic("/v1/search", {"query": query, "mode": "serp", "vertical": "maps"}).get("data") or {}).get("organic_results") or []


def suprsonic_verify_email_tool(email: str) -> dict:
    """Verify an email address in real time ($6/1k)."""
    return _suprsonic("/v1/emails/verify", {"email": email}).get("data") or {}


if __name__ == "__main__":
    print("Smoke scrape chars:", len(suprsonic_scrape_tool("https://example.com")))
