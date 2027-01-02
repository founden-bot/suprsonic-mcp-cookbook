# Inngest AgentKit + Suprsonic (`inngest-agent-suprsonic`)

Durable, step-retried AI agent tools for **Inngest AgentKit** backed by one `SUPRSONIC_API_KEY` (`https://suprsonic.ai`).

- **npm package:** [`inngest-agent-suprsonic`](https://www.npmjs.com/package/inngest-agent-suprsonic)
- **Live reliability proof:** https://suprsonic.ai/v1/reliability (0 credits charged on failed calls)
- **All 29 endpoints & pricing:** https://suprsonic.ai/facts.json

## Install

```bash
npm install inngest-agent-suprsonic @inngest/agent-kit inngest
export SUPRSONIC_API_KEY="omk_your_key"
```

## Quickstart (Durable Multi-Capability Agent Tools)

```typescript
import { createAgent, anthropic } from "@inngest/agent-kit";
import { createSuprsonicTools } from "inngest-agent-suprsonic";

const researchAgent = createAgent({
  name: "Suprsonic Durable Research & Video Agent",
  model: anthropic({ model: "claude-sonnet-4-6" }),
  tools: createSuprsonicTools({ apiKey: process.env.SUPRSONIC_API_KEY! }),
});
```

Works seamlessly with **Claude**, **Gemini**, and **OpenAI** models inside Inngest AgentKit networks, sharing one credit balance across Google search, anti-bot Markdown scraping, YouTube/TikTok downloads and transcripts, screenshots, voice synthesis, and B2B enrichment.

## Transparent Pricing (One Key, 29 Capabilities, Zero Vendor Sprawl)

- **Free starter:** 25 free credits, no credit card required ([get a key](https://suprsonic.ai/get-api-key)).
- **One-time credit packs (valid 12 months, no subscription):** $9 for 500 credits, $25 for 2,000 credits, $29 for 2,500 credits, $99 for 9,000 credits ([plans](https://suprsonic.ai/plans)).
- **Prepaid API volume balances (valid 12 months, from $25):** Per-1,000 volume pricing on high-volume endpoints (e.g., `$2/1k` video-info, `$6/1k` email-verify, `$10/1k` company enrichment, `$15/1k` screenshots).
- **Pro subscription:** $29/mo for 2,000 credits/month (starts with a 7-day free trial with 300 credits, $0 due today).
- **Failed calls:** Always `0` credits (`X-Credits-Used: 0`).

