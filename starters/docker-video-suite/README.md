# Suprsonic Multi-Arch Docker Suite (`linux/amd64` & `linux/arm64`)

12 smoke-tested, cloud-safe containers under [`hub.docker.com/u/suprsonicai`](https://hub.docker.com/u/suprsonicai), all powered by one `SUPRSONIC_API_KEY` (25 free credits, no card at [suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key?utm_source=github&utm_medium=cookbook&utm_campaign=docker_suite)). Failed calls cost **$0**.

| Container | Purpose | Quick Run |
|---|---|---|
| `suprsonicai/mcp-server` | 28 AI agent tools (search, scrape, Maps, enrichment, voice, video) over stdio MCP | `docker run --rm -i -e SUPRSONIC_API_KEY suprsonicai/mcp-server` |
| `suprsonicai/yt-dlp-suprsonic` | Cloud-safe `yt-dlp` with FFmpeg, Deno & automatic Suprsonic fallback | `docker run --rm -v "$PWD:/videos" -e SUPRSONIC_API_KEY suprsonicai/yt-dlp-suprsonic <url>` |
| `suprsonicai/yt-dlp-api` | Self-hosted `yt-dlp` REST API container | `docker run --rm -p 8080:8080 -e SUPRSONIC_API_KEY suprsonicai/yt-dlp-api` |
| `suprsonicai/youtube-dataset-downloader` | AudioSet, VGGSound, Kinetics, MusicCaps & Panda-70M clip downloader | `docker run --rm -v "$PWD/datasets:/datasets" -e SUPRSONIC_API_KEY suprsonicai/youtube-dataset-downloader vggsound --split test --sample 100` |
| `suprsonicai/youtube-transcript` | Cloud-safe YouTube & TikTok transcript extractor (text/JSON/SRT) | `docker run --rm -e SUPRSONIC_API_KEY suprsonicai/youtube-transcript dQw4w9WgXcQ --format json` |
| `suprsonicai/video-ad-breakdown` | TikTok, Reels, YouTube & Facebook ad hook, script & storyboard CLI | `docker run --rm -v "$PWD:/work" -e SUPRSONIC_API_KEY suprsonicai/video-ad-breakdown <url> --format markdown` |
| `suprsonicai/video-clip` | Frame-accurate MP4/MP3 clip cutter (up to 50 clips/video for 1 charge) | `docker run --rm -v "$PWD/clips:/clips" -e SUPRSONIC_API_KEY suprsonicai/video-clip <url> --start 0:02 --end 0:12 --out /clips` |
| `suprsonicai/bulk-video-downloader` | Parallel channel, playlist & URL-list downloader (1,000+ sites) | `docker run --rm -v "$PWD/videos:/videos" -e SUPRSONIC_API_KEY suprsonicai/bulk-video-downloader --expand <channel> --limit 25 --out /videos` |
| `suprsonicai/tiktok-downloader` | No-watermark TikTok MP4/MP3 & captions CLI | `docker run --rm -v "$PWD/videos:/videos" -e SUPRSONIC_API_KEY suprsonicai/tiktok-downloader <url> --out /videos` |
| `suprsonicai/instagram-reels-downloader` | Instagram Reels MP4/MP3 downloader, transcriber & SRT/VTT CLI | `docker run --rm -v "$PWD/videos:/videos" -e SUPRSONIC_API_KEY suprsonicai/instagram-reels-downloader <url> --out /videos` |
| `suprsonicai/twitter-video-downloader` | X / Twitter video & transcript downloader CLI | `docker run --rm -v "$PWD/videos:/videos" -e SUPRSONIC_API_KEY suprsonicai/twitter-video-downloader <url> --out /videos` |
| `suprsonicai/facebook-video-downloader` | Facebook videos, Reels & recorded Lives downloader CLI | `docker run --rm -v "$PWD/videos:/videos" -e SUPRSONIC_API_KEY suprsonicai/facebook-video-downloader <url> --out /videos` |

## Pricing & Instant Playground

- Try live in your browser (zero login): [suprsonic.ai/playground](https://suprsonic.ai/playground?utm_source=github&utm_medium=cookbook&utm_campaign=docker_suite)
- Non-expiring Stripe packs ($0 on failed calls): **$9** Starter (500 cr), **$29** Dev (2,500 cr), **$99** Pro (9,000 cr), **$290** Pro Annual Pass (24,000 cr) at [suprsonic.ai/plans](https://suprsonic.ai/plans?utm_source=github&utm_medium=cookbook&utm_campaign=docker_suite).
