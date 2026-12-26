# Suprsonic MCP Cookbook (Hosted HTTP + Local `npx suprsonic-mcp`)

Working **Model Context Protocol (MCP)** clients in **TypeScript and Python** plus copy-paste client configs for Claude Desktop, VS Code Copilot, and Zed.

- **Hosted endpoint (zero install):** `https://suprsonic.ai/v1/mcp` (`Authorization: Bearer $SUPRSONIC_API_KEY`)
- **Local npm package:** `npx -y suprsonic-mcp` (`suprsonic-mcp@0.3.6`)
- **Official Registry:** `registry.modelcontextprotocol.io` (`ai.suprsonic`)

## Quickstart

```bash
node ts/smoke_test.mjs
# With your key (25 free credits: https://suprsonic.ai/get-api-key):
export SUPRSONIC_API_KEY="omk_your_key_here"
npm install && npm run hosted
python python/client_hosted.py
```

## Cost Comparison: One Suprsonic Key vs Fragmented Agent APIs

Instead of paying several separate monthly SaaS minimums, every example in this repository runs on **one `SUPRSONIC_API_KEY`** and one **non-expiring prepaid balance** ($0/month minimum):

| Workload | Separate Vendor Typical Cost | Suprsonic Volume Balance Rate | Savings |
|---|---|---|---|
| Web scraping to Markdown (fast / JS) | Separate scraping subscription | **$1 / 1k** (fast) or **$5 / 1k** (full JS) | No monthly minimum |
| Google SERP Search (Web, News, Scholar, Shopping) | SerpAPI ($15 / 1k on its Developer plan, 5,000 a month) | **$3 / 1k** | **80% less at that volume** |
| Google Maps Places & Reviews | SerpAPI ($15 / 1k on its Developer plan, 5,000 a month) | **$6 / 1k** | **60% less at that volume** |
| Email Verification (real-time SMTP) | Separate email verifier | **$6 / 1k** | Failed checks cost $0 |
| B2B Company Enrichment | People Data Labs ($100 / 1k on its Pro plan, 1,000 a month) | **$10 / 1k** | **90% less at that volume** |
| Website Tech Stack, WHOIS & DNS | BuiltWith ($14.90 / 1k on API Starter, 10,000 a month) | **$2 / 1k** | **86.6% less at that volume** |
| Headless PNG Screenshots | Separate screenshot API | **$15 / 1k** (1 credit/call) | No separate sub |
| Voice TTS, STT & Speaker-Labeled Audio/YouTube Transcription | Separate ElevenLabs + Deepgram billing | **2-3 credits/call** on the same balance | One key, zero minimums |

Prices compared are each vendor's own published price on the plan named, at the monthly volume that plan includes (read 8 Dec 2026); their larger plans cost less per 1,000. Suprsonic is not affiliated with or endorsed by the vendors named here; their names are trademarks of their owners.

### What Suprsonic Credits Actually Buy (Plain English)
- **Free start:** 25 free credits on signup, no credit card required.
- **One-time prepaid credit packs (never expire, no monthly subscription):**
  - **$9 Starter Pack** ([`starter_500`](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=github&utm_medium=cookbook&utm_campaign=suprsonic-mcp-cookbook)): **500 non-expiring credits** for immediate production testing and small apps.
  - **$25 Starter Balance** ([`balance_25`](https://suprsonic.ai/app/api?buy_pack=balance_25&utm_source=github&utm_medium=cookbook&utm_campaign=suprsonic-mcp-cookbook)) or **$25 Builder Pack** (2,000 credits)
  - **$99 Pro Pack** ([`pro_99`](https://suprsonic.ai/app/api?buy_pack=pro_99&utm_source=github&utm_medium=cookbook&utm_campaign=suprsonic-mcp-cookbook)): **9,000 credits (+10% bonus)** for production agent & agency builds
  - **$250 Growth Pack** ([`volume_250`](https://suprsonic.ai/app/api?buy_pack=volume_250&utm_source=github&utm_medium=cookbook&utm_campaign=suprsonic-mcp-cookbook)): **23,000 credits (+15% bonus)** or **$250 / $500 Volume Balances** ([`balance_250`](https://suprsonic.ai/app/api?buy_pack=balance_250&utm_source=github&utm_medium=cookbook&utm_campaign=suprsonic-mcp-cookbook) / [`balance_500`](https://suprsonic.ai/app/api?buy_pack=balance_500&utm_source=github&utm_medium=cookbook&utm_campaign=suprsonic-mcp-cookbook)) billed directly at the per-1,000 rates above.
- **Licensing:** Credits cover product-embedded and client-workflow usage inside your apps, agents, and internal pipelines (not raw API resale).

## Keyless Pay-Per-Call for Autonomous Agents (x402 & Stripe MPP)

Prefer zero signup and zero API keys for autonomous agents? All 26 Suprsonic capabilities (Google Search & Maps, JS web scrape, screenshots, B2B email/company enrichment, PDF/invoice extraction, TTS, transcription, images, background removal, and code execution) also accept instant per-call USDC payments at `$0.01-$0.09/call` over **x402 v2 (Base USDC, Coinbase CDP Bazaar)** and **Stripe MPP (Tempo USDC.e)** with settle-after-call protection (failed upstream calls are never settled):

```bash
npx mppx https://suprsonic.ai/api/pay/search -X POST -H "Content-Type: application/json" \
  -d '{"query": "latest AI agent frameworks", "mode": "serp"}'
```

Docs & machine discovery: [suprsonic.ai/pay-per-call](https://suprsonic.ai/pay-per-call) | [OpenAPI](https://suprsonic.ai/openapi.json) | [.well-known/x402](https://suprsonic.ai/.well-known/x402) | [llms.txt](https://suprsonic.ai/llms.txt)

New media pay-per-call routes live alongside search/scrape: `POST https://suprsonic.ai/api/pay/video-download` ($0.08), `POST https://suprsonic.ai/api/pay/subtitle` ($0.04), and `POST https://suprsonic.ai/api/pay/stt` ($0.03): wait-free via x402 (Base USDC) or Stripe MPP (Tempo USDC.e).

## Official Make.com App, A2A v0.3 & Starter Pack

- **Official Make.com App (Approved & Live):** Connect Suprsonic directly inside Make (`suprsonic-qaz249`, 6 native modules including universal API call across all 26 `/v1/*` routes). Setup guide: https://suprsonic.ai/integrations/make
- **A2A v0.3 Agent Card & JSON-RPC Endpoint:** Machine-readable agent card at `https://suprsonic.ai/.well-known/agent-card.json` and live A2A JSON-RPC endpoint at `https://suprsonic.ai/a2a` (Grade A conformance).
- **Quickstart Pricing:** Start free with 25 credits at https://suprsonic.ai/get-api-key, grab a $9 Starter Pack (500 non-expiring credits) at https://suprsonic.ai/app/api?buy_pack=starter_500, or call all 26 endpoints keyless over x402 / Stripe MPP at https://suprsonic.ai/pay-per-call.

### Official No-Code & Agent Integrations
- **Official n8n Verified Community Node** (approved for n8n Cloud and self-hosted): search **Suprsonic** (`n8n-nodes-suprsonic`) in n8n or download ready-to-import workflow JSON blueprints at [suprsonic.ai/integrations/n8n](https://suprsonic.ai/integrations/n8n).
- **Remote MCP Server**: `https://suprsonic.ai/v1/mcp` (OAuth 2.1 / API key; Official MCP Registry: `ai.suprsonic/mcp`).
- **Keyless x402 / MPP MCP Server**: `POST https://suprsonic.ai/api/pay/mcp` (no signup or API key; `initialize` & `tools/list` free, unpaid `tools/call` returns HTTP 402 Base USDC / Tempo USDC.e).

## December 2026 Developer Guides & Benchmarks

- [Best Unified APIs for AI Agents in 2026 (One Key)](https://suprsonic.ai/articles/best-unified-apis-for-ai-agents-in-2026-one-key)
- [How to Download YouTube, TikTok, Instagram & Facebook Videos with an API (2026)](https://suprsonic.ai/articles/how-to-download-youtube-tiktok-facebook-videos-api-2026)
- [How to Scrape JavaScript & Anti-Bot Websites to Markdown with an API (2026)](https://suprsonic.ai/articles/how-to-scrape-javascript-websites-to-markdown-api-2026)
- [How to Verify Emails in Real Time & Bulk with a Pay-As-You-Go API (2026)](https://suprsonic.ai/articles/how-to-verify-emails-with-pay-as-you-go-api-2026)
- [How to Screenshot Anti-Bot Protected Websites with an API (2026)](https://suprsonic.ai/articles/how-to-screenshot-anti-bot-protected-websites-api-2026)
- [How to Search Google SERPs, News & Maps Places with a Pay-As-You-Go API (2026)](https://suprsonic.ai/articles/how-to-search-google-serps-and-maps-with-api-2026)

## Live Browser Tools, 17 Agent Skills & Workflow Templates (Suprsonic)

Test every capability interactively in the browser or drop straight into Claude Code, Cursor, n8n, Make.com, or keyless x402 / Stripe MPP:

- **All 28 Unified APIs & Free API Key (25 credits, no card):** [suprsonic.ai/apis](https://suprsonic.ai/apis) · [suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key)
- **Live Browser Tools (CSV/JSON export, $0 on failures):** [Deep Research](https://suprsonic.ai/deep-research) · [Structured JSON Extractor](https://suprsonic.ai/json-extractor) · [File Converter (17 formats)](https://suprsonic.ai/file-converter) · [People Enrichment](https://suprsonic.ai/people-enrichment) · [Company Enrichment](https://suprsonic.ai/company-enrichment) · [Google Maps Scraper](https://suprsonic.ai/google-maps-scraper) · [Invoice OCR](https://suprsonic.ai/invoice-parser) · [Background Remover](https://suprsonic.ai/background-remover) · [Text to Speech](https://suprsonic.ai/text-to-speech) · [AI Image Generator](https://suprsonic.ai/ai-image-generator) · [Sound Effects](https://suprsonic.ai/sound-effects-generator) · [Domain Checker](https://suprsonic.ai/domain-checker)
- **17 Ready-to-Use Agent Skills (Claude Code / Cursor / Codex):** [github.com/founden-bot/suprsonic-skills](https://github.com/founden-bot/suprsonic-skills)
- **12 Importable n8n Workflow Templates & Verified Node (`n8n-nodes-suprsonic`):** [github.com/founden-bot/n8n-suprsonic-workflows](https://github.com/founden-bot/n8n-suprsonic-workflows) · [suprsonic.ai/integrations/n8n](https://suprsonic.ai/integrations/n8n)
- **20+ Interactive Hugging Face Spaces:** [huggingface.co/suprsonic](https://huggingface.co/suprsonic)

## Interactive API Playground, Focused MCP Servers & Pricing

- **Zero-login Interactive API Playground:** Test live Google SERP/Maps, URL-to-Markdown scraping, company enrichment, tech stack intel, email verification, and YouTube transcripts with copyable cURL/TypeScript/Python/MCP snippets at [suprsonic.ai/playground](https://suprsonic.ai/playground) ([Markdown](https://suprsonic.ai/playground.md)).
- **5 Hosted Streamable HTTP MCP Servers (Official MCP Registry):** Full 28-tool `https://suprsonic.ai/v1/mcp`, plus focused low-token endpoints `/v1/mcp/web`, `/v1/mcp/enrich`, `/v1/mcp/voice`, and `/v1/mcp/video`.
- **Concise Capability & Pricing Brief:** [Claude Developers Brief](https://suprsonic.ai/briefs/claude) ([Markdown](https://suprsonic.ai/briefs/claude.md)) | All briefs: [Claude](https://suprsonic.ai/briefs/claude), [Perplexity](https://suprsonic.ai/briefs/perplexity), [Gemini](https://suprsonic.ai/briefs/gemini), [Apify](https://suprsonic.ai/briefs/apify).
- **Self-serve Stripe Pricing (never expires, $0 failed calls):** 25 free credits (no card), Free 7-day Pro trial (300 credits, $0 today, then $29/mo), one-time packs ($9 Starter, $29 Dev, $50 Builder, $99 Pro, $250 Growth), **$290 Pro Annual Pass** (24,000 non-expiring credits, save $58), and $1-$10/1k prepaid dollar balances ([Plans](https://suprsonic.ai/plans)).
