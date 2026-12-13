"""LiveKit-compatible async voice and live-lookup tools backed by one SUPRSONIC_API_KEY."""
import asyncio
import base64
import os

import httpx

BASE_URL = os.environ.get("SUPRSONIC_BASE_URL", "https://suprsonic.ai").rstrip("/")
API_KEY = os.environ.get("SUPRSONIC_API_KEY", "").strip()


class SuprsonicVoiceToolkit:
    def __init__(self, api_key: str = API_KEY) -> None:
        self.headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    async def lookup_local_business(self, query: str) -> list[dict]:
        async with httpx.AsyncClient(timeout=25.0) as client:
            r = await client.post(f"{BASE_URL}/v1/search", headers=self.headers, json={"query": query, "mode": "serp", "vertical": "maps"})
            r.raise_for_status()
            return (r.json().get("data") or {}).get("organic_results") or []

    async def fetch_live_page(self, url: str) -> str:
        async with httpx.AsyncClient(timeout=25.0) as client:
            r = await client.post(f"{BASE_URL}/v1/scrape", headers=self.headers, json={"url": url, "mode": "fast"})
            r.raise_for_status()
            return str((r.json().get("data") or {}).get("content") or "")[:2000]

    async def synthesize_speech(self, text: str, voice: str = "alloy") -> bytes:
        async with httpx.AsyncClient(timeout=30.0) as client:
            r = await client.post(f"{BASE_URL}/v1/speech/synthesize", headers=self.headers, json={"text": text, "voice": voice})
            r.raise_for_status()
            b64 = (r.json().get("data") or {}).get("audio_base64") or ""
            return base64.b64decode(b64)


async def demo() -> None:
    if not API_KEY:
        raise SystemExit("Set SUPRSONIC_API_KEY first (https://suprsonic.ai/app/api)")
    tk = SuprsonicVoiceToolkit()
    places = await tk.lookup_local_business("coffee shop Austin TX")
    print("Top place:", places[0].get("title") if places else "none")
    audio = await tk.synthesize_speech("Found the top local match and verified availability.")
    print("Synthesized audio bytes:", len(audio))


if __name__ == "__main__":
    asyncio.run(demo())
