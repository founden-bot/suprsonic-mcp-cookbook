"""LiveKit Voice Agents: live web grounding + raw 16-bit PCM synthesis via one Suprsonic API key."""
import base64
import os
import httpx
from livekit.agents import Agent, RunContext, function_tool

SUPRSONIC_KEY = os.environ["SUPRSONIC_API_KEY"]
HEADERS = {"Authorization": f"Bearer {SUPRSONIC_KEY}", "Content-Type": "application/json"}


class GroundedVoiceAgent(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions="You are a concise voice assistant. Use live_web_lookup for current facts, pricing, or docs."
        )

    @function_tool()
    async def live_web_lookup(self, context: RunContext, query: str) -> str:
        """Search the web and scrape the top result to clean markdown via Suprsonic."""
        async with httpx.AsyncClient(timeout=20.0) as client:
            search = (
                await client.post(
                    "https://suprsonic.ai/v1/search",
                    headers=HEADERS,
                    json={"query": query, "num_results": 3},
                )
            ).json()
            top = (search.get("data", {}).get("results") or [{}])[0]
            url = top.get("url")
            if not url:
                return f"No live results found for {query}."
            scraped = (
                await client.post(
                    "https://suprsonic.ai/v1/scrape",
                    headers=HEADERS,
                    json={"url": url, "output": "markdown"},
                )
            ).json()
            markdown = (scraped.get("data", {}).get("markdown") or "")[:1800]
            return f"Source: {url}\n\n{markdown}"


def synthesize_pcm_buffer(text: str, sample_rate: int = 24000) -> bytes:
    """Generate raw 16-bit mono linear16 PCM audio via POST /v1/speech/synthesize."""
    resp = httpx.post(
        "https://suprsonic.ai/v1/speech/synthesize",
        headers=HEADERS,
        json={"text": text, "encoding": "linear16", "sample_rate": sample_rate},
        timeout=30.0,
    )
    resp.raise_for_status()
    return base64.b64decode(resp.json()["data"]["audio_base64"])
