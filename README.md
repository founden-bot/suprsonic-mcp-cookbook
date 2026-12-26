# Suprsonic MCP Cookbook & Multi-Framework AI Agent Starters

> **GitHub Template Repository:** Click **Use this template** to spin up runnable AI-agent, Docker MCP, n8n, Make.com, and Apify-migration workflows wired to **one `SUPRSONIC_API_KEY`** across 28 live web-data, B2B enrichment, video, and voice capabilities.

- **Try zero-login live playground:** [suprsonic.ai/playground](https://suprsonic.ai/playground)
- **Hosted MCP (all 28 tools):** `https://suprsonic.ai/v1/mcp` (`Authorization: Bearer $SUPRSONIC_API_KEY`)
- **Focused Hosted MCP Servers (smaller tool context):**
  - Web Search & Scraping: `https://suprsonic.ai/v1/mcp/web`
  - B2B Email & Company Enrichment: `https://suprsonic.ai/v1/mcp/enrich`
  - Voice TTS & Transcription: `https://suprsonic.ai/v1/mcp/voice`
  - Video Download, Clipping & Captions: `https://suprsonic.ai/v1/mcp/video`
  - Keyless Pay-Per-Call (x402 / Stripe MPP): `https://suprsonic.ai/api/pay/mcp`
- **Multi-arch Docker Hub MCP image (amd64 & arm64):** `docker run --rm -i -e SUPRSONIC_API_KEY=omk_your_key suprsonicai/mcp-server`
- **Local stdio MCP CLI:** `npx -y suprsonic-mcp`
- **Official MCP Registry:** `registry.modelcontextprotocol.io` (`ai.suprsonic`)
- **Machine-readable discovery:** [`/.well-known/mcp.json`](https://suprsonic.ai/.well-known/mcp.json) | [`/facts.json`](https://suprsonic.ai/facts.json) | [`/llms.txt`](https://suprsonic.ai/llms.txt) | [`/openapi.json`](https://suprsonic.ai/openapi.json) | [`/briefs`](https://suprsonic.ai/briefs)

## Ready-to-Run Framework & Workflow Starters

| Ecosystem / Framework | Starter Directory | Package / Connection |
|---|---|---|
| **Docker MCP Server (amd64/arm64)** | [`starters/docker-mcp-server/`](starters/docker-mcp-server/) | `docker pull suprsonicai/mcp-server` + Compose |
| **Apify Actor Drop-In Migration** | [`starters/apify-migration-drop-in/`](starters/apify-migration-drop-in/) | Python & Node 20+ (Maps, SERP, Scrape, Video) |
| **Make.com Scenario Blueprints** | [`starters/make-com-blueprints/`](starters/make-com-blueprints/) | 2 importable JSON blueprints (Ad Breakdown, Maps) |
| **Dify Workflow DSL Templates** | [`starters/dify-workflows/`](starters/dify-workflows/) | 5 importable Dify YAML workflows (Maps, B2B, Watch, YouTube) |
| **Cursor Rules (`.mdc`)** | [`.cursor/rules/suprsonic.mdc`](.cursor/rules/suprsonic.mdc) | Auto-teaches Cursor all 28 tools, MCP & drop-in base URLs |
| **Vercel AI SDK v5+ & Mastra** | [`starters/vercel-ai-sdk/`](starters/vercel-ai-sdk/) | `npm install suprsonic-ai-sdk ai` |
| **OpenAI Agents SDK** | [`starters/openai-agents-sdk/`](starters/openai-agents-sdk/) | `pip install openai-agents-suprsonic` + Hosted MCP |
| **Google ADK (Gemini)** | [`starters/google-adk-gemini/`](starters/google-adk-gemini/) | `pip install google-adk-suprsonic google-adk` |
| **CrewAI** | [`starters/crewai-research-crew/`](starters/crewai-research-crew/) | `pip install suprsonic crewai` |
| **LangChain & LangGraph** | [`starters/langchain-langgraph/`](starters/langchain-langgraph/) | `pip install langchain-suprsonic` (cloud-safe YouTube + web) |
| **PydanticAI** | [`starters/pydantic-ai/`](starters/pydantic-ai/) | `MCPServerStreamableHTTP("https://suprsonic.ai/v1/mcp")` |
| **n8n Automation** | [`starters/n8n-workflows/`](starters/n8n-workflows/) | Importable JSON + `n8n-nodes-suprsonic` |
| **Claude Agent SDK** | [`starters/claude-agent-sdk-suprsonic-mcp/`](starters/claude-agent-sdk-suprsonic-mcp/) | Remote HTTP + stdio configs |
| **Agno** | [`starters/agno-suprsonic-cookbook/`](starters/agno-suprsonic-cookbook/) | Python Agno tools |

## IDE & Coding Assistant MCP Configs

- Cursor: [`configs/cursor_mcp.json`](configs/cursor_mcp.json)
- Claude Code: [`configs/claude_code_mcp.json`](configs/claude_code_mcp.json)
- Docker MCP (Claude Desktop / Cursor / Windsurf): [`configs/docker_mcp_desktop.json`](configs/docker_mcp_desktop.json)
- All 5 Focused MCP Servers + x402: [`configs/focused_mcp_servers.json`](configs/focused_mcp_servers.json)
- Claude Desktop: [`configs/claude_desktop_config.json`](configs/claude_desktop_config.json)
- VS Code Copilot: [`configs/vscode_mcp.json`](configs/vscode_mcp.json)
- Zed: [`configs/zed_settings.json`](configs/zed_settings.json)

## Pricing (No Monthly Minimum Required, $0 on Failed Calls)

- **Free Start:** 25 free credits on email confirmation, no credit card required ([suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key?utm_source=github&utm_medium=suprsonic-mcp-cookbook))
- **One-Time Non-Expiring Credit Packs:** [$9 Starter Pack (500 credits)](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=github&utm_medium=suprsonic-mcp-cookbook), [$29 Developer Pack (2,500 credits)](https://suprsonic.ai/get-api-key?buy_pack=dev_29&utm_source=github&utm_medium=suprsonic-mcp-cookbook), [$99 Pro Pack (9,000 credits, +10% bonus)](https://suprsonic.ai/get-api-key?buy_pack=pro_99&utm_source=github&utm_medium=suprsonic-mcp-cookbook), [$250 Volume Pack (23,000 credits, +15% bonus)](https://suprsonic.ai/get-api-key?buy_pack=volume_250&utm_source=github&utm_medium=suprsonic-mcp-cookbook)
- **Prepaid Volume Balances ($25 to $2,500):** Pay per 1,000 calls ($1-$10/1k) with zero subscription ([suprsonic.ai/get-api-key?buy_pack=balance_25](https://suprsonic.ai/get-api-key?buy_pack=balance_25&utm_source=github&utm_medium=suprsonic-mcp-cookbook))
- **Pro Plan ($29/month):** 2,000 credits/month with a **7-day free trial (300 credits, $0 due today)** ([suprsonic.ai/plans](https://suprsonic.ai/plans))
- **Pro Annual Pass ($290/year):** [24,000 non-expiring credits (12 months for the price of 10, save $58)](https://suprsonic.ai/get-api-key?buy_pack=annual_pro_290&utm_source=github&utm_medium=suprsonic-mcp-cookbook)
- **Keyless Pay-Per-Call (x402 / Stripe MPP):** Pay per call with USDC or Stripe MPP at [suprsonic.ai/pay-per-call](https://suprsonic.ai/pay-per-call)

## Quickstart

```bash
export SUPRSONIC_API_KEY="omk_your_key_here"
npm install && npm run hosted
python python/client_hosted.py
```

## Benchmarks & Migration Guides

- [`benchmarks/suprsonic-unified-api-benchmarks/`](benchmarks/suprsonic-unified-api-benchmarks/): Live latency and cost benchmarks
- [`guides/suprsonic-vs-brightdata-oxylabs-firecrawl/`](guides/suprsonic-vs-brightdata-oxylabs-firecrawl/): Web scraping drop-in migration
- [`guides/suprsonic-vs-serpapi-outscraper-apify/`](guides/suprsonic-vs-serpapi-outscraper-apify/): Google SERP & Maps drop-in migration
- [`guides/suprsonic-vs-elevenlabs-deepgram-zerobounce/`](guides/suprsonic-vs-elevenlabs-deepgram-zerobounce/): Voice, transcription & email verification
- [`docs/Q1-2027-AGENT-WORKFLOWS.md`](docs/Q1-2027-AGENT-WORKFLOWS.md): Full agent workflow guide

## 12 Multi-Arch Docker Hub Containers (`linux/amd64` + `linux/arm64`)

See [`starters/docker-video-suite/`](starters/docker-video-suite/README.md) and [`docker-compose.yml`](starters/docker-video-suite/docker-compose.yml) for ready-to-run Docker recipes across all 12 images on [`hub.docker.com/u/suprsonicai`](https://hub.docker.com/u/suprsonicai): `mcp-server`, `yt-dlp-suprsonic`, `yt-dlp-api`, `youtube-dataset-downloader`, `youtube-transcript`, `video-ad-breakdown`, `video-clip`, `bulk-video-downloader`, `tiktok-downloader`, `instagram-reels-downloader`, `twitter-video-downloader`, and `facebook-video-downloader`.
