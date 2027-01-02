# Suprsonic — One Pay-on-Success API Key for Botpress Agents

Give any Botpress Autonomous Node or workflow **live Google Search, anti-bot Markdown web scraping, YouTube/TikTok video downloads & captions, B2B company enrichment, email verification, voice (TTS), and image generation** through **one API key**.

- **25 free credits on signup (no card):** [https://suprsonic.ai/get-api-key?utm_source=botpress](https://suprsonic.ai/get-api-key?utm_source=botpress)
- **Pay only on success:** upstream timeouts, blocked URLs, and unavailable videos cost **0 credits** (verifiable anytime via `GET /v1/usage`).
- **Prepaid packs, no subscription required:** `$9` Starter Pack (500 credits) or `$29` Developer Pack (2,500 credits), valid for 12 months with optional Auto-Top-Up so production bots never stall.
- **Full API docs & Botpress guide:** [https://suprsonic.ai/integrations/botpress](https://suprsonic.ai/integrations/botpress)

## Setup (60 Seconds)

1. Get a free API key (25 credits, no card) at [https://suprsonic.ai/get-api-key?utm_source=botpress](https://suprsonic.ai/get-api-key?utm_source=botpress).
2. Click **Install** on this integration in Botpress Studio.
3. Paste your `omk_...` key into **Suprsonic API Key** and save.
4. Enable any of the 7 Suprsonic actions inside your **Autonomous Node** or drag them into any **Workflow**:
   - **Search Web** (`searchWeb`) — Live Google SERP (Web, News, Maps, Scholar) with organic results and optional AI answer.
   - **Scrape Webpage** (`scrapeWebpage`) — Extract clean Markdown or text from JS-rendered and anti-bot protected pages.
   - **Video Info & Captions** (`getVideoInfoAndCaptions`) — Fetch YouTube or TikTok metadata, duration, and full captions/transcripts.
   - **Download Video** (`downloadVideo`) — Server-unblocked YouTube, TikTok, Instagram Reels, or Facebook MP4/MP3 signed download URL.
   - **Enrich Company** (`enrichCompany`) — B2B firmographics, headcount, HQ, and ICP details from any domain.
   - **Verify Email** (`verifyEmail`) — Real-time SMTP mailbox deliverability check.
   - **Ask Suprsonic Agent** (`askSuprsonicAgent`) — Natural-language router across all 28+ Suprsonic APIs (screenshots, text-to-speech, images, audio transcription, deep research).

## Error Handling & Top-Ups

Failed upstream calls cost **0 credits**. If your free credits run out, actions return an actionable error message including your direct 1-click Stripe top-up link (`payment_url`).
