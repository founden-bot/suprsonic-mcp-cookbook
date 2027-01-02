# inngest-agent-suprsonic

Official **[@inngest/agent-kit](https://agentkit.inngest.com)** durable AI-agent and workflow tool suite powered by **one pay-on-success [Suprsonic](https://suprsonic.ai) API key**.

Replace 5+ separate API keys (SerpAPI, Firecrawl, Bright Data, Apify, ElevenLabs) in your Inngest AgentKit networks and durable workflows with a single key:
- **Durable step execution:** every tool automatically wraps Suprsonic HTTP calls in `step.run(...)` when running inside an Inngest function so retries are memoized and never double-charged.
- **Pay only on success:** upstream timeouts, blocked pages, and unavailable videos cost **0 credits** (verifiable anytime via `GET /v1/usage`).
- **25 free credits (no card):** https://suprsonic.ai/get-api-key?utm_source=inngest
- **Prepaid packs (no subscription, valid 12 months):** `$9` Starter Pack (500 cr) · `$29` Developer Pack (2,500 cr) · optional Auto-Top-Up so durable agent networks never stall on HTTP 402.
- **Playbook & docs:** https://suprsonic.ai/integrations/inngest-agent-kit

## Install

```bash
npm install inngest-agent-suprsonic @inngest/agent-kit zod
```

## Quickstart (Durable AgentKit Network)

```ts
import { createAgent, createNetwork, openai } from "@inngest/agent-kit";
import { createSuprsonicTools, createSuprsonicMcpServer } from "inngest-agent-suprsonic";

// Reads process.env.SUPRSONIC_API_KEY automatically (or pass { apiKey })
const suprsonicTools = createSuprsonicTools();

const researchAgent = createAgent({
  name: "research_and_media_agent",
  system: "You research companies, scrape pricing pages, and pull YouTube/TikTok transcripts.",
  model: openai({ model: "gpt-4o-mini" }),
  tools: suprsonicTools,
});

// Or connect all 28+ Suprsonic tools via AgentKit's native Streamable HTTP MCP transport:
const mcpAgent = createAgent({
  name: "suprsonic_mcp_agent",
  model: openai({ model: "gpt-4o-mini" }),
  mcpServers: [createSuprsonicMcpServer()],
});
```

## Included Durable Tools (`createSuprsonicTools`)

| Tool name | Suprsonic Endpoint | What it does |
| --- | --- | --- |
| `suprsonic_search` | `POST /v1/search` | Live Google Web, News, Maps & Scholar SERP |
| `suprsonic_scrape` | `POST /v1/scrape` | Anti-bot JS-rendered page to clean Markdown |
| `suprsonic_video_info` | `POST /v1/video/info` | YouTube/TikTok metadata & full transcript captions |
| `suprsonic_video_download` | `POST /v1/video/download` | Server-unblocked YouTube/TikTok/IG/FB MP4/MP3 download (auto-polls async jobs) |
| `suprsonic_enrich_company` | `POST /v1/companies/find` | B2B company firmographics & ICP signals |
| `suprsonic_verify_email` | `POST /v1/emails/verify` | Real-time SMTP email deliverability verification |
| `suprsonic_text_to_speech` | `POST /v1/speech/synthesize` | Multi-provider failover speech synthesis |
| `suprsonic_agent` | `POST /v1/agent` | Plain-English router across all 28+ Suprsonic capabilities |

## Error Handling & 1-Click HTTP 402 Refills

When credits run low, `SuprsonicBillingError` surfaces `error.paymentUrl` so your Inngest failure handler or Slack alert includes a direct 1-click Stripe credit-pack link (`$9` = 500 credits, `$29` = 2,500 credits, valid 12 months).
