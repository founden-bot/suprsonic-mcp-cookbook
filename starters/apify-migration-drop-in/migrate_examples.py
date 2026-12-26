"""1-line Apify Actor drop-in + native Suprsonic equivalents using one Suprsonic API key."""

from __future__ import annotations

import os
import sys
from typing import Any

import httpx

BASE_URL = "https://suprsonic.ai"


def _api_key() -> str:
    api_key = os.environ.get("SUPRSONIC_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "Set SUPRSONIC_API_KEY (25 free credits at https://suprsonic.ai/get-api-key)"
        )
    return api_key


def _headers() -> dict[str, str]:
    return {"Authorization": f"Bearer {_api_key()}", "Content-Type": "application/json"}


def apify_dropin_google_places(query: str, location: str, limit: int = 5) -> list[dict[str, Any]]:
    """1-line base-URL swap for compass~crawler-google-places ($6/1k on prepaid volume balance)."""
    resp = httpx.post(
        f"{BASE_URL}/v1/apify/v2/acts/compass~crawler-google-places/run-sync-get-dataset-items",
        params={"token": _api_key()},
        json={"searchStringsArray": [query], "locationQuery": location, "maxCrawledPlacesPerSearch": limit},
        timeout=30.0,
    )
    resp.raise_for_status()
    return resp.json()


def apify_dropin_website_crawler(url: str) -> list[dict[str, Any]]:
    """1-line base-URL swap for apify~website-content-crawler ($1/1k fast, $5/1k browser)."""
    resp = httpx.post(
        f"{BASE_URL}/v1/apify/v2/acts/apify~website-content-crawler/run-sync-get-dataset-items",
        params={"token": _api_key()},
        json={"startUrls": [{"url": url}]},
        timeout=45.0,
    )
    resp.raise_for_status()
    return resp.json()


def video_transcript(url: str) -> dict[str, Any]:
    """Native Suprsonic video info + captions ($2/1k, $0 when no captions exist)."""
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
        print("Ready: apify_dropin_google_places, apify_dropin_website_crawler, video_transcript")
        return
    places = apify_dropin_google_places("specialty coffee roasters", "Austin, TX", limit=3)
    print("Apify drop-in places:", len(places))
    pages = apify_dropin_website_crawler("https://suprsonic.ai/briefs/apify")
    print("Apify drop-in pages:", len(pages))
    vid = video_transcript("https://www.youtube.com/watch?v=jNQXAC9IVRw")
    print("Video title:", vid.get("data", {}).get("title"))


if __name__ == "__main__":
    main()
