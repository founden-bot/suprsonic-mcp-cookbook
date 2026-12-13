"""Pipecat tool & TTS adapter backed by Suprsonic unified API."""
import asyncio
import base64
import os

import httpx

BASE_URL = os.environ.get("SUPRSONIC_BASE_URL", "https://suprsonic.ai").rstrip("/")
API_KEY = os.environ.get("SUPRSONIC_API_KEY", "").strip()


async def suprsonic_tts(text: str, voice: str = "alloy") -> bytes:
    async with httpx.AsyncClient(timeout=30.0) as client:
        r = await client.post(
            f"{BASE_URL}/v1/speech/synthesize",
            headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
            json={"text": text, "voice": voice},
        )
        r.raise_for_status()
        return base64.b64decode((r.json().get("data") or {}).get("audio_base64") or "")


async def suprsonic_web_answer(query: str) -> list[dict]:
    async with httpx.AsyncClient(timeout=25.0) as client:
        r = await client.post(
            f"{BASE_URL}/v1/search",
            headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
            json={"query": query, "mode": "serp", "num_results": 3},
        )
        r.raise_for_status()
        return (r.json().get("data") or {}).get("organic_results") or []


async def main() -> None:
    if not API_KEY:
        raise SystemExit("Set SUPRSONIC_API_KEY first (https://suprsonic.ai/app/api)")
    hits = await suprsonic_web_answer("Pipecat voice agent framework")
    audio = await suprsonic_tts(f"I found {len(hits)} live web results for your question.")
    print(f"Results={len(hits)}, AudioBytes={len(audio)}")


if __name__ == "__main__":
    asyncio.run(main())
