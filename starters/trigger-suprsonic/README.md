# trigger-suprsonic

Durable [Trigger.dev](https://trigger.dev) v4 tasks and pay-on-success API helpers for **[Suprsonic](https://suprsonic.ai)** (`https://suprsonic.ai`).

Equip long-running Trigger.dev AI agents and background workflows with **Google Search, anti-bot Markdown scraping, YouTube/TikTok video downloads & transcripts (using durable `wait.for` polling with zero compute burn), B2B company enrichment, email verification, speech synthesis, and 28-capability `/v1/agent` routing** behind **one API key**.

- **Pay only on success:** upstream timeouts, blocked pages, and unavailable videos cost **0 credits** (verifiable anytime with `suprsonicUsage()`).
- **25 free credits, no card required:** [suprsonic.ai/get-api-key?utm_source=triggerdev](https://suprsonic.ai/get-api-key?utm_source=triggerdev)
- **Durable video polling:** `videoDownload` uses Trigger.dev's `wait.for({ seconds })` checkpointing instead of sleeping inside compute.
- **No monthly lock-in:** prepaid packs start at $9 (500 credits) or $29 (2,500 credits, valid 12 months) with optional Auto-Top-Up.

## Install

```bash
npm install trigger-suprsonic @trigger.dev/sdk
```

## Quick Start (`src/trigger/suprsonic.ts`)

```ts
import { task, wait } from "@trigger.dev/sdk";
import { createSuprsonicTasks } from "trigger-suprsonic";

// Reads SUPRSONIC_API_KEY from environment
export const {
  search: suprsonicSearch,
  scrape: suprsonicScrape,
  videoInfo: suprsonicVideoInfo,
  videoDownload: suprsonicVideoDownload,
  enrichCompany: suprsonicEnrichCompany,
  verifyEmail: suprsonicVerifyEmail,
  synthesizeSpeech: suprsonicSynthesizeSpeech,
  agent: suprsonicAgent,
} = createSuprsonicTasks({ task, wait });
```

## Trigger from Your App or AI Agent

```ts
import { suprsonicVideoDownload, suprsonicScrape } from "./trigger/suprsonic";

const video = await suprsonicVideoDownload.triggerAndWait({
  url: "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
  format: "mp4",
});

const page = await suprsonicScrape.triggerAndWait({
  url: "https://example.com",
  output: "markdown",
});
```

## Zero-Credit Diagnostics & HTTP 402 Recovery

```ts
import { SuprsonicBillingError, suprsonicUsage, suprsonicTopup } from "trigger-suprsonic";

const usage = await suprsonicUsage(7); // 0 credits: proves failed calls cost 0
try {
  // ... call Suprsonic
} catch (err) {
  if (err instanceof SuprsonicBillingError) {
    console.log("Top up credits:", err.paymentUrl);
  }
}
```
