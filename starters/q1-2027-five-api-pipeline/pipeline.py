"""Q1 2027 5-API AI Agent Pipeline on ONE SUPRSONIC_API_KEY.

Chains:
1. Google SERP Search        (POST /v1/search, mode="serp", 1 credit / $3 per 1k volume)
2. Markdown Web Scrape       (POST /v1/scrape, mode="fast", 1 credit / $1 per 1k volume)
3. Company Enrichment        (POST /v1/companies/find, 2 credits / $10 per 1k volume)
4. Text-to-Speech (MP3)      (POST /v1/speech/synthesize, 2 credits)
5. AI Image Generation (PNG) (POST /v1/images/generate, 1 credit at 512px)

Total cost for the full 5-API run: 7 credits (~$0.13 on $9 Starter Pack, ~$0.08 on $29 Developer Pack).
Failed calls cost 0 credits.

Usage:
    export SUPRSONIC_API_KEY="omk_..."  # 25 free credits: https://suprsonic.ai/get-api-key
    python pipeline.py "stripe.com"
"""

from __future__ import annotations

import base64
import json
import os
import sys
import urllib.request
from pathlib import Path

BASE = "https://suprsonic.ai"
KEY = os.environ.get("SUPRSONIC_API_KEY", "").strip()
if not KEY:
    sys.exit("Set SUPRSONIC_API_KEY first (25 free credits: https://suprsonic.ai/get-api-key)")


def call(path: str, payload: dict) -> dict:
    req = urllib.request.Request(
        f"{BASE}{path}",
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": f"Bearer {KEY}",
            "Content-Type": "application/json",
            "User-Agent": "suprsonic-q1-five-api-starter/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        rem = resp.headers.get("X-Credits-Remaining", "?")
        body = json.loads(resp.read().decode())
        print(f"OK {path} | credits_used={body.get('credits_used', '?')} | credits_remaining={rem}")
        return body.get("data") or body


def main() -> None:
    domain = sys.argv[1] if len(sys.argv) > 1 else "stripe.com"
    out_dir = Path("out")
    out_dir.mkdir(exist_ok=True)

    # 1. Search (1 credit)
    serp = call("/v1/search", {"query": f"{domain} API pricing 2027", "mode": "serp", "max_results": 3})
    top_url = (serp.get("results") or [{}])[0].get("url") or f"https://{domain}"

    # 2. Scrape top result to clean Markdown (1 credit)
    scraped = call("/v1/scrape", {"url": top_url, "mode": "fast"})
    excerpt = (scraped.get("markdown") or "")[:400].replace("\n", " ")

    # 3. Enrich company profile (2 credits)
    company = call("/v1/companies/find", {"domain": domain})
    name = company.get("name") or domain
    industry = company.get("industry") or "software"

    # 4. Synthesize executive audio brief (2 credits)
    brief_text = f"Q1 brief for {name} in {industry}. Top page reviewed: {top_url}. Summary: {excerpt[:180]}"
    speech = call("/v1/speech/synthesize", {"text": brief_text, "voice_model": "aura-asteria-en"})
    if speech.get("audio_base64"):
        (out_dir / "brief.mp3").write_bytes(base64.b64decode(speech["audio_base64"]))
        print("Saved out/brief.mp3")

    # 5. Generate 512px visual cover (1 credit)
    img = call("/v1/images/generate", {
        "prompt": f"Clean minimalist editorial geometric cover graphic for a {industry} market brief, crisp white background",
        "image_size": "512px",
        "aspect_ratio": "16:9",
    })
    img_b64 = img.get("b64_json") or img.get("image_base64")
    if img_b64:
        (out_dir / "cover.png").write_bytes(base64.b64decode(img_b64))
        print("Saved out/cover.png")

    (out_dir / "report.json").write_text(json.dumps({
        "domain": domain,
        "top_url": top_url,
        "company": {"name": name, "industry": industry},
        "excerpt": excerpt,
    }, indent=2))
    print("Done! Saved out/report.json. Refill or enable Auto-Top-Up anytime: https://suprsonic.ai/plans")


if __name__ == "__main__":
    main()
