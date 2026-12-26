# Suprsonic MCP Cookbook & Multi-Framework AI Agent Starters

Working, copy-paste starters and MCP configurations for **Vercel AI SDK v5+**, **OpenAI Agents SDK**, **Google ADK (Gemini)**, **CrewAI**, **LangChain / LangGraph**, **PydanticAI**, **Agno**, **Claude Code / Cursor / Claude Desktop / VS Code / Zed**, and **n8n** using **one `SUPRSONIC_API_KEY`** across 29 live web-data, B2B enrichment, video, and voice capabilities.

- **Try zero-login live playground:** [suprsonic.ai/playground](https://suprsonic.ai/playground)
- **Hosted MCP (all 29 tools):** `https://suprsonic.ai/v1/mcp` (`Authorization: Bearer $SUPRSONIC_API_KEY`)
- **Focused Hosted MCP Servers (smaller tool context):**
  - Web Search & Scraping: `https://suprsonic.ai/v1/mcp/web`
  - B2B Email & Company Enrichment: `https://suprsonic.ai/v1/mcp/enrich`
  - Voice TTS & Transcription: `https://suprsonic.ai/v1/mcp/voice`
  - Video Download, Clipping & Captions: `https://suprsonic.ai/v1/mcp/video`
  - Keyless Pay-Per-Call (x402 / Stripe MPP): `https://suprsonic.ai/api/pay/mcp`
- **Local stdio MCP CLI:** `npx -y suprsonic-mcp` (`suprsonic-mcp@0.3.8`)
- **Official MCP Registry:** `registry.modelcontextprotocol.io` (`ai.suprsonic`)
- **Machine-readable discovery:** [`/.well-known/mcp.json`](https://suprsonic.ai/.well-known/mcp.json) | [`/facts.json`](https://suprsonic.ai/facts.json) | [`/llms.txt`](https://suprsonic.ai/llms.txt) | [`/openapi.json`](https://suprsonic.ai/openapi.json) | [`/briefs`](https://suprsonic.ai/briefs)

## Ready-to-Run Framework Starters

| Framework | Starter Directory | Package / Connection |
|---|---|---|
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
- All 5 Focused MCP Servers + x402: [`configs/focused_mcp_servers.json`](configs/focused_mcp_servers.json)
- Claude Desktop: [`configs/claude_desktop_config.json`](configs/claude_desktop_config.json)
- VS Code Copilot: [`configs/vscode_mcp.json`](configs/vscode_mcp.json)
- Zed: [`configs/zed_settings.json`](configs/zed_settings.json)

## Pricing (No Monthly Minimum Required, $0 on Failed Calls)

- **Free Start:** 25 free credits on email confirmation, no credit card required ([suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key?utm_source=github&utm_medium=suprsonic-mcp-cookbook))
- **One-Time Non-Expiring Credit Packs:** [$9 Starter Pack (500 credits)](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=github&utm_medium=suprsonic-mcp-cookbook), $25 Builder Pack (2,000 credits), $29 Developer Pack (2,500 credits), $99 Pro Pack (9,000 credits), $250 Growth Pack (23,000 credits)
- **Pro Plan ($29/month):** 2,000 credits/month with a **7-day free trial (300 credits, $0 due today)** ([suprsonic.ai/plans](https://suprsonic.ai/plans))
- **Pro Annual Pass ($290/year):** [24,000 credits for 12 months](https://suprsonic.ai/get-api-key?buy_pack=annual_pro_290&utm_source=github&utm_medium=suprsonic-mcp-cookbook)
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
- [`docs/Q1-2027-AGENT-WORKFLOWS.md`](docs/Q1-2027-AGENT-WORKFLOWS.md): Full 29-tool agent workflow guide
