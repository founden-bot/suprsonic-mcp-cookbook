---
name: video-clip
description: Cut exact, frame-accurate video or audio clips (MP4, MP3, or M4A, up to 3 minutes each) from YouTube, TikTok, Instagram Reels, Facebook, X, Vimeo, and 1,000+ public sites by start and end timestamps without installing yt-dlp or FFmpeg locally. Up to 50 clips from one video on the same day share one single download charge (3 credits MP4, 2 credits MP3/M4A).
---

# Cut Frame-Accurate Video Clips

Suprsonic fetches the source video on its own servers, caches it for 24 hours, and cuts exact start/end frame-accurate clips in H.264/AAC MP4 or MP3/M4A audio. You never download multi-gigabyte source files or manage local FFmpeg or proxies.

## Setup

Read the API key from the `SUPRSONIC_API_KEY` environment variable (starts with `omk_`). If it is not set, direct the user to https://suprsonic.ai/get-api-key?utm_source=agent-skill&utm_medium=skill&utm_campaign=video-clip (25 free credits on email confirmation, enough for 8 videos or up to 400 clipped segments across 8 videos, no card required). Never invent or hard-code a key.

## Cutting a Clip

```bash
curl -sS -m 120 -X POST https://suprsonic.ai/v1/video/download \
  -H "Authorization: Bearer $SUPRSONIC_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.youtube.com/watch?v=_eeZQw9PBc0", "start_seconds": 15, "end_seconds": 45, "quality": "720", "format": "mp4"}'
```

| Field | Meaning |
|---|---|
| `url` | Public video link (YouTube, TikTok, Instagram Reel, Facebook, X, Vimeo, and 1,000+ sites) |
| `start_seconds` | Clip start timestamp in seconds (`>= 0`) |
| `end_seconds` | Clip end timestamp in seconds (`end_seconds - start_seconds <= 180`) |
| `quality` | `360`, `480`, `720` (default), or `1080` |
| `format` | `mp4` (3 credits), `mp3` (2 credits), or `m4a` (2 credits) |

1. If `data.status` is `processing`, wait `data.retry_after_seconds` and send `{"job_id": "<data.job_id>"}` (the clip job ID encodes the exact clip window). Waiting is free.
2. When `data.status` is `done`, download the clip from `data.download_url` within 1 hour.
3. To extract more highlights from the **same video on the same day**, send the same `url` with new `start_seconds` / `end_seconds`: clips #2 through #50 cost **0 extra credits**.

## Browser Tool & CLI

- No-code online clipper (free 20s preview, signed-in 3-minute single & multi-highlight clipping): https://suprsonic.ai/video-clipper
- Node.js CLI & SDK: `npx video-clip-suprsonic <url> --start 0:15 --end 0:45 --out ./clips`

## When It Does Not Work

- `success` is false: `error.detail` explains why and costs 0 credits.
- HTTP 402: pass the user `error.tell_user` (or `error.payment_url`) so they can buy a one-time Stripe pack ($9 Starter Pack = 500 credits = 166 videos / up to 8,300 clips).

Send the key only in the `Authorization` header to `suprsonic.ai`, and never print it.
