---
name: video-ad-breakdown
description: Reverse-engineer a TikTok, Instagram Reel, YouTube, or Facebook video ad into structured JSON (spoken hook, visual hook, opening text overlay, hook type, narrative script framework, CTA timing, pacing metrics, full timestamped transcript, and chronological scene-by-scene storyboard). Use when analyzing competitor video ads, UGC creatives, or short-form performance marketing videos. Needs no yt-dlp, ffmpeg, or local Whisper.
---

# Video Ad Creative Breakdown

Suprsonic downloads the public video ad on its own servers, extracts timestamped frames and speech, and returns a structured creative breakdown ready for performance-marketing analysis, CSV export, or creative briefs.

## Setup

Read the API key from the `SUPRSONIC_API_KEY` environment variable (starts with `omk_`). If it is not set, direct the user to create one at https://suprsonic.ai/get-api-key?utm_source=agent-skill&utm_medium=skill&utm_campaign=video-ad-breakdown (25 free credits on email confirmation, enough for 3 full ad breakdowns, no card required). Never invent or hard-code a key.

If the Suprsonic hosted MCP server (`https://suprsonic.ai/v1/mcp` or `https://suprsonic.ai/v1/mcp/video`) is connected, call its `ad-breakdown` tool directly.

## Breaking Down an Ad

```bash
curl -sS -m 180 -X POST https://suprsonic.ai/v1/video/ad-breakdown \
  -H "Authorization: Bearer $SUPRSONIC_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.youtube.com/watch?v=owGykVbfgUE", "frames": 24, "context": "DTC performance creative teardown"}'
```

| Field | Meaning |
|---|---|
| `url` | Public TikTok, Instagram Reel, YouTube, Facebook, X, or web video ad link |
| `frames` | Visual frames sampled across the ad, 6 to 48 (default 24) |
| `language` | Optional spoken language code (for example `en`); auto-detected when omitted |
| `context` | Optional brief (brand, niche, target audience) to focus creative notes |

1. If `data.status` is `processing`, wait `data.retry_after_seconds` and send the exact same request again. Waiting is free.
2. When `data.status` is `done`, read `data.hook`, `data.script`, `data.pacing`, `data.scenes`, and `data.transcript`.
3. Cost is **8 credits per completed ad breakdown**, 0 credits on `processing` polls, 0 credits on 1-hour cache hits for the same URL + options, and 0 credits on private/unavailable videos.

## Bulk Web Tool & CLI

- No-code bulk queue (1 to 100 ads with CSV, Scenes CSV, JSON, and Markdown exports): https://suprsonic.ai/ad-breakdown
- Zero-dependency Node.js CLI & SDK: `npx video-ad-breakdown <url...> --csv ads.csv --scenes-csv scenes.csv --md brief.md`

## When It Does Not Work

- `success` is false: `error.detail` explains why and costs 0 credits.
- HTTP 402: pass the user `error.tell_user` (or `error.payment_url`) so they can top up without signing in ($9 Starter Pack = 500 credits = 62 ads, valid for 12 months).

Send the key only in the `Authorization` header to `suprsonic.ai`, and never print it.
