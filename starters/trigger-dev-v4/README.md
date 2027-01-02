# Trigger.dev v4 + Suprsonic (`trigger-suprsonic`)

Long-running durable AI agent and video processing tasks for **Trigger.dev v4** backed by one `SUPRSONIC_API_KEY` (`https://suprsonic.ai`).

- **npm package:** [`trigger-suprsonic`](https://www.npmjs.com/package/trigger-suprsonic)
- **Live reliability proof:** https://suprsonic.ai/v1/reliability (0 credits charged on failed calls)

## Install

```bash
npm install trigger-suprsonic @trigger.dev/sdk
export SUPRSONIC_API_KEY="omk_your_key"
```

## Quickstart (Durable Video + Scrape + Transcribe Task)

```typescript
import { task } from "@trigger.dev/sdk/v3";
import { suprsonicVideoDownload, suprsonicTranscribe, suprsonicScrape } from "trigger-suprsonic";

export const ingestVideoAndSource = task({
  id: "ingest-video-and-source",
  run: async (payload: { videoUrl: string; articleUrl: string }) => {
    const [video, transcript, article] = await Promise.all([
      suprsonicVideoDownload({ url: payload.videoUrl, quality: "720", format: "mp4" }),
      suprsonicTranscribe({ audioUrl: payload.videoUrl, speakerLabels: true }),
      suprsonicScrape({ url: payload.articleUrl, output: "markdown" }),
    ]);
    return { video, transcript, article };
  },
});
```

## Transparent Pricing (One Key, 29 Capabilities, Zero Vendor Sprawl)

- **Free starter:** 25 free credits, no credit card required ([get a key](https://suprsonic.ai/get-api-key)).
- **One-time credit packs (valid 12 months, no subscription):** $9 for 500 credits, $25 for 2,000 credits, $29 for 2,500 credits, $99 for 9,000 credits ([plans](https://suprsonic.ai/plans)).
- **Prepaid API volume balances (valid 12 months, from $25):** Per-1,000 volume pricing on high-volume endpoints (e.g., `$2/1k` video-info, `$6/1k` email-verify, `$10/1k` company enrichment, `$15/1k` screenshots).
- **Pro subscription:** $29/mo for 2,000 credits/month (starts with a 7-day free trial with 300 credits, $0 due today).
- **Failed calls:** Always `0` credits (`X-Credits-Used: 0`).

