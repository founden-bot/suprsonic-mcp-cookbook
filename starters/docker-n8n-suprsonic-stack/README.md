# Docker Compose Production Stack: n8n + Suprsonic yt-dlp-api + 28-Tool MCP Server

Launch a complete self-hosted automation stack in one command (`linux/amd64` + `linux/arm64`) wired to Suprsonic's paid endpoints on ONE API key:

1. **n8n** on `http://localhost:5678` (supports our verified `n8n-nodes-suprsonic` node + HTTP Request workflows)
2. **`suprsonicai/yt-dlp-api`** on `http://localhost:8000` (tries direct `yt-dlp` first, automatically falls back to Suprsonic when YouTube/TikTok/Reels/Facebook/X blocks datacenter IPs)
3. **`suprsonicai/mcp-server`** in Streamable HTTP mode on `http://localhost:3100/mcp` (exposes all 28 Suprsonic tools to n8n AI Agents, LangGraph, Claude, and Cursor)

## Quick Start (60 seconds)

```bash
cp .env.example .env
# Get 25 free credits (no card, Docker snippet prefilled):
# https://suprsonic.ai/get-api-key?starter=video_download&lang=docker&utm_source=cookbook&utm_medium=docker_n8n_stack
# Paste SUPRSONIC_API_KEY=omk_... into .env, then start all 3 services:
docker compose up -d
```

## Included Importable n8n Workflows (`./workflows/`)

1. **`workflows/docker-yt-dlp-api-pipeline.json`**: Webhook (`POST /webhook/docker-video-download`) -> local `http://yt-dlp-api:8000/download` container -> returns cloud-safe MP4/MP3 output with automatic Suprsonic IP-block fallback.
2. **`workflows/apify-drop-in-migration.json`**: Webhook (`POST /webhook/suprsonic-apify-drop-in`) -> 1-line drop-in replacement calling `POST https://suprsonic.ai/v1/apify/v2/acts/{actorId}/run-sync-get-dataset-items` (SerpAPI/Google Search, Web Scrape, Maps, Enrichment, Video) with zero Apify actor maintenance.

## Fund Production Credits in 1 Click

- **Free API Key (25 credits, no card):** [suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key?starter=video_download&lang=docker&utm_source=cookbook&utm_medium=docker_n8n_stack)
- **$9 Starter Pack (500 credits valid for 12 months, Stripe invoice PDF):** [Buy $9 Starter Pack](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=cookbook&utm_medium=docker_n8n_stack)
- **$29 Developer Pack (2,500 credits valid for 12 months):** [Buy $29 Developer Pack](https://suprsonic.ai/get-api-key?buy_pack=dev_29&utm_source=cookbook&utm_medium=docker_n8n_stack)
- **Pro Recurring Plan ($29/mo, 7-day free trial with 300 credits, then 2,000 cr/mo):** [Start Pro 7-day trial](https://suprsonic.ai/app/subscription?plan=pro&sent_by=api_dashboard&screen_hint=signup)
- **$290 Pro Annual Pass (24,000 credits valid for 12 months, +17% bonus, save $58):** [Buy $290 Annual Pass](https://suprsonic.ai/get-api-key?buy_pack=annual_pro_290&utm_source=cookbook&utm_medium=docker_n8n_stack)
- **$25 Volume API Balance (per-1,000 pricing from $1/1k):** [Add $25 Volume Balance](https://suprsonic.ai/get-api-key?buy_pack=balance_25&utm_source=cookbook&utm_medium=docker_n8n_stack)
