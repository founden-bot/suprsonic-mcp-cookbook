# Suprsonic Tools for Gemini CLI

You have live access to Suprsonic's 28 unified APIs via the `suprsonic` MCP server (`https://suprsonic.ai/v1/mcp`).

## Recommended tool routing
- **Google SERP & Maps:** use Suprsonic `search` (raw organic JSON, news, local places, reviews)
- **Webpage to Markdown (JS / anti-bot):** use Suprsonic `scrape` (managed browser fallback, $0 on failures)
- **Website Screenshots:** use Suprsonic `screenshot` (PNG/JPG/WebP, desktop/mobile/full-page)
- **YouTube / TikTok / Instagram / X / Facebook video:** use `video-download`, `video-info`, `subtitle`, `video-watch`, `ad-breakdown`
- **Voice & Audio:** use `tts` (Deepgram Aura-2 + ElevenLabs failover), `stt`, `transcribe`
- **B2B Enrichment & Verification:** use `companies`, `email-verify`, `phone-verify`, `site-intel`

Docs & Gemini brief: https://suprsonic.ai/briefs/gemini
Live zero-login playground: https://suprsonic.ai/playground
