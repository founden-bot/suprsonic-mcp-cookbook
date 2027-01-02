# Suprsonic for Windmill — One Pay-on-Success API Key for Scripts, Flows & MCP Agents

Replace 5+ separate Windmill workspace resources (SerpAPI, Firecrawl, Bright Data, Apify, ElevenLabs) with **one `suprsonic` resource (`{ api_key }`)** powering Google Search, anti-bot Markdown scraping, YouTube/TikTok/Instagram/Facebook video downloads & transcripts, B2B company/email enrichment, text-to-speech, and image generation.

- **25 free credits on signup (no card):** https://suprsonic.ai/get-api-key?utm_source=windmill&utm_medium=github
- **Pay only on success:** upstream timeouts, blocked pages, and unavailable videos cost **0 credits** (verifiable anytime via `GET /v1/usage`).
- **Prepaid packs (no subscription, valid 12 months):** `$9` Starter Pack (500 cr) · `$29` Developer Pack (2,500 cr) · optional Auto-Top-Up so unattended Windmill schedules never stall on HTTP 402.
- **Full Windmill Playbook:** https://suprsonic.ai/integrations/windmill

## Quick Setup (2 Minutes)

1. Copy your API key from https://suprsonic.ai/get-api-key?utm_source=windmill&utm_medium=github
2. In Windmill (**Resources -> Resource Types -> + Add Resource Type**), create a Resource Type named `suprsonic` using [`suprsonic.resource-type.yaml`](./suprsonic.resource-type.yaml) (single secret string field: `api_key`).
3. Create a resource `u/<your-user>/suprsonic` with your `omk_...` key.
4. Import any script under [`f/suprsonic/`](./f/suprsonic/) via `wmill sync push` or paste directly into the Windmill editor (zero npm/pip dependencies required):
   - [`search_web.ts`](./f/suprsonic/search_web.ts) — Live Google Web/News/Maps/Scholar SERP (`POST /v1/search`)
   - [`scrape_markdown.ts`](./f/suprsonic/scrape_markdown.ts) — Anti-bot JS page-to-Markdown scraper (`POST /v1/scrape`)
   - [`video_download.ts`](./f/suprsonic/video_download.ts) — Server-unblocked YouTube/TikTok/IG/FB MP4/MP3 downloader with async polling (`POST /v1/video/download`)
   - [`video_captions.py`](./f/suprsonic/video_captions.py) — Python YouTube/TikTok video metadata & captions (`POST /v1/video/info`)
   - [`enrich_company.ts`](./f/suprsonic/enrich_company.ts) — B2B company firmographics & ICP signals (`POST /v1/companies/find`)
   - [`text_to_speech.ts`](./f/suprsonic/text_to_speech.ts) — Deepgram Aura-2 + ElevenLabs failover speech synthesis (`POST /v1/speech/synthesize`)
5. Or import the multi-step AI agent flow [`f/suprsonic/research_and_media_agent.flow/flow.yaml`](./f/suprsonic/research_and_media_agent.flow/flow.yaml) (Search -> Scrape -> Enrich on one key).

## Use with Windmill MCP / AI Agents

Point any MCP client (Cursor, Claude, Windsurf, or Windmill MCP) to `https://suprsonic.ai/mcp` with `Authorization: Bearer $SUPRSONIC_API_KEY` using the exact same balance.
