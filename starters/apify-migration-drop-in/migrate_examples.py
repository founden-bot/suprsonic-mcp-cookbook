"""Drop-in equivalents for common Apify Actors using one Suprsonic API key."""

from __future__ import annotations

import os
import sys
from typing import Any

import httpx

BASE_URL = "https://suprsonic.ai"


def _headers() -> dict[str, str]:
    api_key = os.environ.get("SUPRSONIC_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "Set SUPRSONIC_API_KEY (25 free credits at https://suprsonic.ai/get-api-key)"
        )
    return {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}


def google_maps_places(query: str, limit: int = 10) -> dict[str, Any]:
    """Replaces Apify Google Maps Scraper ($6/1k on prepaid volume balance)."""
    resp = httpx.post(
        f"{BASE_URL}/v1/search",
        headers=_headers(),
        json={"query": query, "vertical": "maps", "num_results": limit},
        timeout=30.0,
    )
    resp.raise_for_status()
    return resp.json()


def scrape_markdown(url: str, mode: str = "fast") -> dict[str, Any]:
    """Replaces Apify Website Content Crawler ($1/1k fast, $5/1k browser)."""
    resp = httpx.post(
        f"{BASE_URL}/v1/scrape",
        headers=_headers(),
        json={"url": url, "mode": mode, "format": "markdown"},
        timeout=45.0,
    )
    resp.raise_for_status()
    return resp.json()


def video_transcript(url: str) -> dict[str, Any]:
    """Replaces Apify YouTube/TikTok Transcript Actors ($2/1k video info + captions)."""
    resp = httpx.post(
        f"{BASE_URL}/v1/video/info",
        headers=_headers(),
        json={"url": url, "captions": True},
        timeout=30.0,
    )
    resp.raise_for_status()
    return resp.json()


def main() -> None:
    if "--dry-run" in sys.argv:
        print("Ready: google_maps_places, scrape_markdown, video_transcript")
        return
    maps = google_maps_places("specialty coffee roasters Austin TX", limit=3)
    print("Maps results:", len(maps.get("data", {}).get("results", [])))
    page = scrape_markdown("https://suprsonic.ai/briefs/apify")
    print("Scraped chars:", len(str(page.get("data", {}).get("markdown", ""))))
    vid = video_transcript("https://www.youtube.com/watch?v=jNQXAC9IVRw")
    print("Video title:", vid.get("data", {}).get("title"))


if __name__ == "__main__":
    main()
