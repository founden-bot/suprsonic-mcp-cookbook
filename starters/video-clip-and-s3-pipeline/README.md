# Video Clipping (50 Clips / 3 Credits) & Direct-to-S3/R2 Pipeline

Cut up to **50 frame-accurate MP4/MP3 clips** from one YouTube, TikTok, Instagram Reels, Facebook, or X video for **3 credits total within 24 hours**, stream finished files straight to **Amazon S3 or Cloudflare R2** via `upload_url` (zero server disk or egress), or connect **Claude, Codex, Cursor, and ChatGPT** via Hosted Video MCP (`https://suprsonic.ai/v1/mcp/video`).

## 1. Hosted Video MCP Config (Claude, Codex, Cursor, ChatGPT)

```json
{
  "mcpServers": {
    "suprsonic-video": {
      "url": "https://suprsonic.ai/v1/mcp/video"
    }
  }
}
```

Interactive assistant setup: [suprsonic.ai/mcp](https://suprsonic.ai/mcp?utm_source=github&utm_medium=cookbook&utm_campaign=video-clip-s3).

## 2. Node.js Packages (Zero Dependencies, Cloud-Safe)

```bash
# Direct YouTube/TikTok/Reels to S3 or Cloudflare R2
npm install youtube-to-s3

# Cloud-safe yt-dlp & @distube/ytdl-core fallbacks (bypass cloud IP bot walls)
npm install yt-dlp-suprsonic yt-dlp-wrap-suprsonic distube-ytdl-core-suprsonic

# Frame-accurate multi-clip cutter (50 clips for 3 credits in 24h)
npm install video-clip-suprsonic
```

## 3. Python Packages & CLI

```bash
pip install youtube-to-s3 yt-dlp-suprsonic bulk-video-downloader llm-suprsonic
```

## 4. Direct REST Example (`POST /v1/video/download`)

```bash
curl -X POST https://suprsonic.ai/v1/video/download \
  -H "Authorization: Bearer $SUPRSONIC_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.youtube.com/watch?v=_eeZQw9PBc0",
    "quality": "1080",
    "format": "mp4",
    "start_seconds": 15,
    "end_seconds": 45,
    "upload_url": "https://my-bucket.s3.amazonaws.com/clip.mp4?X-Amz-Signature=..."
  }'
```

## Pricing

- **25 free credits** on signup (no card): [suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key?utm_source=github&utm_medium=cookbook&utm_campaign=video-clip-s3)
- **Starter Pack ($9 once, 500 credits, valid 12 months):** [Buy $9 Pack](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=github&utm_medium=cookbook&utm_campaign=video-clip-s3)
- **Builder Pack ($25 once, 2,000 credits, valid 12 months):** [Buy $25 Pack](https://suprsonic.ai/get-api-key?buy_pack=builder_2000&utm_source=github&utm_medium=cookbook&utm_campaign=video-clip-s3)
- **Pro Plan ($29/mo, 2,000 credits/mo, 7-day free trial):** [See Plans](https://suprsonic.ai/plans?plan=pro&utm_source=github&utm_medium=cookbook&utm_campaign=video-clip-s3)
