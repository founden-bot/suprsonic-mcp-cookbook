---
name: video-subtitle
description: Generate accurate SRT (.srt) or WebVTT (.vtt) subtitles from any public YouTube, TikTok, Instagram Reels, Facebook, X, Vimeo, or direct MP4/MP3/WAV URL, even when the video has no published captions. Uses Suprsonic API (2 credits per 10 min) or keyless x402 ($0.04/call) without installing yt-dlp, ffmpeg, or Whisper locally.
---

# Video Subtitle Generator (SRT & WebVTT via Suprsonic)

Use this skill whenever the user asks for `.srt` or `.vtt` subtitle files from a public video URL (YouTube, TikTok, Instagram Reels, Facebook, X/Twitter, Vimeo, or a direct MP4/MP3/M4A/WAV URL), especially when the video has no captions or runs on a cloud server where YouTube blocks `yt-dlp`.

## Authentication

- Check `SUPRSONIC_API_KEY` in the environment.
- If missing, ask the user to create a free key (25 free credits = 12 ten-minute videos, no card) at https://suprsonic.ai/get-api-key?utm_source=agent-skill&utm_medium=skill&utm_campaign=video-subtitle
- Or use the keyless HTTP 402 endpoint `POST https://suprsonic.ai/api/pay/subtitle` ($0.04 USDC via x402 Base or Stripe MPP Tempo, no API key required).

## Calling the API

```bash
curl -s -X POST https://suprsonic.ai/v1/subtitles/generate \
  -H "Authorization: Bearer $SUPRSONIC_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "audio_url": "https://www.youtube.com/watch?v=jNQXAC9IVRw",
    "format": "srt"
  }'
```

Parameters:
- `audio_url` (required): public video page link (YouTube, TikTok, Instagram Reels, Facebook, X, 1,000+ sites) or direct audio/video file URL.
- `format` (optional, default `"srt"`): `"srt"` or `"vtt"`.
- `language` (optional): BCP-47 code such as `"en"`, `"es"`, `"fr"`, `"de"`, `"ja"`. Omit for automatic language detection.

## Handling `status: "processing"`

If the response returns `"data": {"status": "processing", "retry_after_seconds": N}`, wait `N` seconds and resend the exact same POST request. Polling is free; credits are only charged once `subtitle_content` returns.

## Output & Saving

- Write `data.subtitle_content` verbatim to a `.srt` or `.vtt` file requested by the user.
- Report `data.language`, `data.utterance_count`, and `data.duration_seconds`.
- Pricing: 2 credits for the first 10 minutes of speech (+1 credit per additional 2 minutes). Failed links cost 0 credits.
- If the account runs out of credits (HTTP 402), show the user `error.tell_user` and `error.payment_url` from the API response so they can add a one-time credit pack, valid for 12 months ($9 for 500 credits = 250 videos). Fallback link if not returned: https://suprsonic.ai/get-api-key?buy_pack=starter_500&sent_by=video_subtitle&utm_source=agent-skill&utm_medium=skill&utm_campaign=out_of_credits
- Browser batch tool (up to 50 URLs): https://suprsonic.ai/subtitle-generator
