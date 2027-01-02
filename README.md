# Suprsonic MCP Cookbook & Multi-Framework AI Agent Starters

> **GitHub Template Repository:** Click **Use this template** to spin up runnable AI-agent, Docker MCP, n8n, Make.com, and Apify-migration workflows wired to **one `SUPRSONIC_API_KEY`** across 27+ live web-data, B2B enrichment, video, and voice capabilities.

- **Python SDK (`suprsonic==0.3.33` on PyPI):** `pip install suprsonic` includes built-in drop-in `GoogleSearch` (SerpAPI), `TavilyClient` (Tavily), and `FirecrawlApp` (Firecrawl) clients alongside video download, clipping, ad breakdown, and scraping on one key ([PyPI](https://pypi.org/project/suprsonic/0.3.33/)).
- **n8n Verified Community Node (`n8n-nodes-suprsonic` v0.3.4, approved by n8n for n8n Cloud):** download & clip YouTube/TikTok/Instagram/Facebook/X videos, pull captions, watch frames, and break down ads with zero self-hosted `yt-dlp` ([n8n guide & JSON workflows](https://suprsonic.ai/integrations/n8n)).
- **5 Claude Code / Codex Video Skills (`skills/`):** [`watch-video`](skills/watch-video/SKILL.md), [`video-clip`](skills/video-clip/SKILL.md), [`video-transcript`](skills/video-transcript/SKILL.md), [`video-subtitle`](skills/video-subtitle/SKILL.md), and [`video-ad-breakdown`](skills/video-ad-breakdown/SKILL.md).
- **Q1 2027 5-API Starter & Live Production Benchmarks (Search, Scrape, Enrichment, Speech, Image):** [`starters/q1-2027-five-api-pipeline/`](starters/q1-2027-five-api-pipeline/) | [`benchmarks/q1-2027-live-benchmark.md`](benchmarks/q1-2027-live-benchmark.md) (100k+ calls measured; live feed at `https://suprsonic.ai/api/v1/reliability`).
- **Try zero-login live playground:** [suprsonic.ai/playground](https://suprsonic.ai/playground)
- **1-Click OAuth MCP Install (Cursor, VS Code, Claude Code, Codex):** [Install in Cursor](https://suprsonic.ai/mcp?client=cursor) · [Install in VS Code](https://suprsonic.ai/mcp?client=vscode) · OAuth endpoint `https://suprsonic.ai/v1/mcp/connect` (25 free credits on email confirmation; pay only on success; optional single-checkout Auto-Top-Up on [suprsonic.ai/plans](https://suprsonic.ai/plans) so pipelines never stop at HTTP 402).
- **Hosted MCP (all 28 tools):** `https://suprsonic.ai/v1/mcp` (`Authorization: Bearer $SUPRSONIC_API_KEY`)
- **Focused Hosted MCP Servers (smaller tool context):**
  - Web Search & Scraping: `https://suprsonic.ai/v1/mcp/web`
  - B2B Email & Company Enrichment: `https://suprsonic.ai/v1/mcp/enrich`
  - Voice TTS & Transcription: `https://suprsonic.ai/v1/mcp/voice`
  - Video Download, Clipping & Captions: `https://suprsonic.ai/v1/mcp/video`
  - Keyless Pay-Per-Call (x402 / Stripe MPP): `https://suprsonic.ai/api/pay/mcp`
- **5 Official MCP Registry OCI Containers (`v0.4.0`, `amd64` + `arm64`, 1-click in-chat device login, no env var required):** `docker run --rm -i -v ~/.config/suprsonic:/root/.config/suprsonic suprsonicai/mcp-server` (full 27+ live tools) or focused servers `suprsonicai/web-mcp-server`, `suprsonicai/video-mcp-server`, `suprsonicai/voice-mcp-server`, and `suprsonicai/enrichment-mcp-server`. Built-in `suprsonic_connect` opens a 1-click `https://suprsonic.ai/app/connect?code=...` link, grants 25 free credits (no card), and activates in-session with zero restart; `suprsonic_account_billing` + HTTP 402 surface signed 1-click Stripe top-up & Pro 7-day trial links.
- **Full 38-Container Multi-Arch Docker Hub Suite:** [hub.docker.com/u/suprsonicai](https://hub.docker.com/u/suprsonicai) (5 MCP OCI servers (`v0.4.1`) + 27 CLI/API containers (`v0.2.0` with 1-click `--login`) across video, web scraping, screenshots, audio transcription, subtitles, background removal, deep research, Google Maps, SERP, email finder/verification, company enrichment, tech stack intel, code sandbox, TTS, invoice OCR, and `apify-proxy`).
- **6 Multi-Arch Drop-In Competitor API Proxy Containers on GHCR (`v0.1.0`, `amd64` + `arm64`):** [`containers/proxies/`](containers/proxies/) (`ghcr.io/founden-bot/firecrawl-proxy`, `tavily-proxy`, `exa-proxy`, `serpapi-proxy`, `hunter-proxy`, `pdl-proxy`): 1-line drop-in CLI replacements for Firecrawl, Tavily, Exa, SerpAPI, Hunter.io, and People Data Labs on one `SUPRSONIC_API_KEY` (0 credits on failed calls).
- **Standalone Python Agent SDK Repos (`v0.1.2`):** [founden-bot/openai-agents-suprsonic](https://github.com/founden-bot/openai-agents-suprsonic) and [founden-bot/google-adk-suprsonic](https://github.com/founden-bot/google-adk-suprsonic)
- **Official VS Code, Cursor & Windsurf Extension (`v1.0.0`):** Live on [Visual Studio Marketplace](https://marketplace.visualstudio.com/items?itemName=suprsonic.suprsonic-mcp) (`code --install-extension suprsonic.suprsonic-mcp`) + [`vscode-extension/`](vscode-extension/) + [`.vsix` download](https://github.com/founden-bot/suprsonic-mcp-cookbook/releases/latest/download/suprsonic-mcp-1.0.0.vsix) ([suprsonic.ai/vscode](https://suprsonic.ai/vscode)): registers `https://suprsonic.ai/v1/mcp` natively in VS Code Copilot Agent Mode + 1-click sign-in and 7 inline scrape/transcript/SERP/enrichment commands.
- **Official Zero-Dependency CLI & Homebrew Tap (`v1.1.0`):** `brew tap founden-bot/suprsonic https://github.com/founden-bot/suprsonic-mcp-cookbook.git && brew install founden-bot/suprsonic/suprsonic` ([suprsonic.ai/cli](https://suprsonic.ai/cli), [`cli/suprsonic`](cli/suprsonic), [`Formula/suprsonic.rb`](Formula/suprsonic.rb)). Run `suprsonic topup` for the recommended pack or `suprsonic topup dev --open` to review the Developer pack. Keep the link private. The command costs no credits and only you confirm payment in Stripe.
- **Official Raycast Extension & Script Commands (`v1.0.0`):** [`raycast-scripts/`](raycast-scripts/) ([suprsonic.ai/raycast](https://suprsonic.ai/raycast)): Scrape URL to Markdown, YouTube/TikTok transcripts, Google SERP, company enrichment & email verification right from Raycast.
- **Official Alfred 5 Workflow (`v1.0.0`):** [`alfred-workflow/`](alfred-workflow/) + [`Suprsonic.alfredworkflow`](https://github.com/founden-bot/suprsonic-mcp-cookbook/releases/latest/download/Suprsonic.alfredworkflow) ([suprsonic.ai/alfred](https://suprsonic.ai/alfred)): `ss scrape`, `ss tx`, `ss search`, `ss enrich`, `ss verify` & 1-click `ss login`.
- **Official Obsidian Plugin (`v1.0.0`):** [`obsidian-plugin/`](obsidian-plugin/) + [`suprsonic-obsidian-1.0.0.zip`](https://github.com/founden-bot/suprsonic-mcp-cookbook/releases/latest/download/suprsonic-obsidian-1.0.0.zip) ([suprsonic.ai/obsidian](https://suprsonic.ai/obsidian)): clip JS webpages to clean Markdown notes, insert YouTube/TikTok transcripts & Google SERP citations.
- **Local stdio MCP CLI:** `npx -y suprsonic-mcp`
- **Official MCP Registry:** `registry.modelcontextprotocol.io` (`ai.suprsonic`)
- **Machine-readable discovery:** [`/.well-known/mcp.json`](https://suprsonic.ai/.well-known/mcp.json) | [`/facts.json`](https://suprsonic.ai/facts.json) | [`/llms.txt`](https://suprsonic.ai/llms.txt) | [`/openapi.json`](https://suprsonic.ai/openapi.json) | [`/briefs`](https://suprsonic.ai/briefs) | [`/agent-api-brief.md`](https://suprsonic.ai/agent-api-brief.md)

## Ready-to-Run Framework & Workflow Starters

| Ecosystem / Framework | Starter Directory | Package / Connection |
|---|---|---|
| **1 Key vs 4 Keys (Search + Scrape + Enrich + Speech)** | [`starters/one-key-vs-four-keys/`](starters/one-key-vs-four-keys/) | Zero-dep Python & Node 22+ + Claude/Gemini/Cursor MCP (replaces 4 vendor keys) |
| **Test Before Production (0 Credits)** | [`starters/test-agent-integration-before-production/`](starters/test-agent-integration-before-production/) | Local loopback HTTP server + `POST /v1/agent/validate` (Python & Node 20+) |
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
- **One-Time Credit Packs (valid for 12 months):** [$9 Starter Pack (500 credits)](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=github&utm_medium=suprsonic-mcp-cookbook), [$29 Developer Pack (2,500 credits)](https://suprsonic.ai/get-api-key?buy_pack=dev_29&utm_source=github&utm_medium=suprsonic-mcp-cookbook), [$99 Pro Pack (9,000 credits, +10% bonus)](https://suprsonic.ai/get-api-key?buy_pack=pro_99&utm_source=github&utm_medium=suprsonic-mcp-cookbook), [$250 Volume Pack (23,000 credits, +15% bonus)](https://suprsonic.ai/get-api-key?buy_pack=volume_250&utm_source=github&utm_medium=suprsonic-mcp-cookbook)
- **Prepaid Volume Balances ($25 to $2,500):** Pay per 1,000 calls ($1-$10/1k) with zero subscription ([suprsonic.ai/get-api-key?buy_pack=balance_25](https://suprsonic.ai/get-api-key?buy_pack=balance_25&utm_source=github&utm_medium=suprsonic-mcp-cookbook))
- **Pro Plan ($29/month):** 2,000 credits/month with a **7-day free trial (300 credits, $0 due today)** ([suprsonic.ai/plans](https://suprsonic.ai/plans))
- **Pro Annual Pass ($290/year):** [24,000 credits valid for 12 months (12 months for the price of 10, save $58)](https://suprsonic.ai/get-api-key?buy_pack=annual_pro_290&utm_source=github&utm_medium=suprsonic-mcp-cookbook)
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

## 38 Multi-Arch Docker Hub Containers (`linux/amd64` + `linux/arm64`)

See [`starters/docker-video-suite/`](starters/docker-video-suite/README.md) and [`docker-compose.yml`](starters/docker-video-suite/docker-compose.yml) for ready-to-run Docker recipes across all 12 images on [`hub.docker.com/u/suprsonicai`](https://hub.docker.com/u/suprsonicai): `mcp-server`, `yt-dlp-suprsonic`, `yt-dlp-api`, `youtube-dataset-downloader`, `youtube-transcript`, `video-ad-breakdown`, `video-clip`, `bulk-video-downloader`, `tiktok-downloader`, `instagram-reels-downloader`, `twitter-video-downloader`, and `facebook-video-downloader`.

## Self-Hosted Docker Compose Stack: n8n + yt-dlp-api + 28-Tool MCP Server

Need a single copy-paste production stack? Open [`starters/docker-n8n-suprsonic-stack/`](./starters/docker-n8n-suprsonic-stack/) and run `docker compose up -d` to launch **n8n** (`:5678`), **`suprsonicai/yt-dlp-api`** (`:8000`), and **`suprsonicai/mcp-server --http`** (`:3100/mcp`) wired to ONE `SUPRSONIC_API_KEY`, complete with importable n8n workflows for cloud-safe video downloads and 1-line `/v1/apify` drop-in migration.

- **25 free credits (Docker tab prefilled):** [suprsonic.ai/get-api-key?starter=video_download&lang=docker](https://suprsonic.ai/get-api-key?starter=video_download&lang=docker&utm_source=cookbook&utm_medium=readme)
- **One-time Stripe credit packs (valid for 12 months):** [$9 Starter (500 cr)](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=cookbook&utm_medium=readme) | [$29 Developer (2,500 cr)](https://suprsonic.ai/get-api-key?buy_pack=dev_29&utm_source=cookbook&utm_medium=readme) | [$290 Pro Annual Pass (24,000 cr)](https://suprsonic.ai/get-api-key?buy_pack=annual_pro_290&utm_source=cookbook&utm_medium=readme)
- **Recurring Pro Plan ($29/mo, 7-day free trial):** [Start Pro 7-day trial](https://suprsonic.ai/app/subscription?plan=pro&sent_by=api_dashboard&screen_hint=signup)

## Zero-Dependency Category & Drop-In SDKs (npm, PyPI, Go)

All packages below require zero runtime dependencies, accept `SUPRSONIC_API_KEY` (25 free credits at [suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key)), charge $0 on failed calls, and surface 1-click $9 Starter Pack links on HTTP 402:

| Ecosystem | Package | Install / Run | Capability |
| --- | --- | --- | --- |
| npm | `website-screenshot-api` | `npx website-screenshot-api https://example.com --full-page` | Headless PNG/JPG/WebP screenshots ($15/1k) |
| npm | `email-verifier-api` | `npx email-verifier-api hello@stripe.com` | MX/SMTP/catch-all/disposable email verification ($6/1k) |
| npm | `url-to-markdown-api` | `npx url-to-markdown-api https://example.com` | JS & anti-bot URL-to-Markdown scraping ($1-$5/1k) |
| npm | `audio-transcriber-api` | `npx audio-transcriber-api https://example.com/audio.mp3` | URL-native audio & video speech-to-text |
| npm | `company-enrichment-api` | `npx company-enrichment-api stripe.com` | Structured B2B company firmographics ($10/1k) |
| npm | `firecrawl-suprsonic` | `npx firecrawl-suprsonic https://example.com` | Firecrawl-compatible scrape SDK & CLI |
| npm | `serpapi-suprsonic` | `npx serpapi-suprsonic "best espresso machine"` | SerpAPI-compatible Google SERP SDK & CLI ($3/1k) |
| npm | `tavily-suprsonic` | `npx tavily-suprsonic "AI agent benchmarks 2026"` | Tavily-compatible AI search & extract SDK & CLI |
| npm | `exa-suprsonic` | `npx exa-suprsonic "AI agent frameworks 2026"` | Exa-compatible neural search & contents SDK & CLI |
| PyPI | `firecrawl-suprsonic` | `pip install firecrawl-suprsonic` | Python Firecrawl-compatible scrape client |
| Go | `suprsonic.ai/go/client@v0.2.0` | `go get suprsonic.ai/go/client@v0.2.0` | Unified Go client (search, scrape, screenshot, verify, enrich, site intel, research, transcribe, TTS, video) |
| Packagist (PHP / Laravel) | `suprsonic/suprsonic` | `composer require suprsonic/suprsonic` | Zero-dependency PHP 8.1+ & Laravel unified SDK (search, scrape, screenshot, verify, enrich, site intel, research, transcribe, TTS, video) |

## Windmill (Workflow Automation & AI Flows)
- [`starters/windmill-suprsonic-kit`](./starters/windmill-suprsonic-kit): Official Windmill `suprsonic` Resource Type, 6 zero-dependency TypeScript/Python scripts (Search, Scrape, Video Download, Captions, Enrich, TTS), and a multi-step AI Research & Enrichment Flow (`flow.yaml`) powered by one pay-on-success API key. Playbook: https://suprsonic.ai/integrations/windmill

## Ruby & Rails (`gem install suprsonic`)
- [`starters/ruby-suprsonic-gem`](./starters/ruby-suprsonic-gem): Zero-dependency Ruby 3+ SDK & CLI (`Net::HTTP` stdlib only) for Rails, Sidekiq, RubyLLM, ActiveAgent, and Langchainrb powered by one pay-on-success Suprsonic API key. Playbook: https://suprsonic.ai/integrations/ruby

## Botpress Hub (AI Agent & Workflow Platform)
- [`starters/botpress-suprsonic-integration`](./starters/botpress-suprsonic-integration): Official Botpress Hub integration (`@botpress/sdk`) exposing 7 typed actions (`searchWeb`, `scrapeWebpage`, `getVideoInfoAndCaptions`, `downloadVideo`, `enrichCompany`, `verifyEmail`, `askSuprsonicAgent`) on one pay-on-success Suprsonic API key. Playbook: https://suprsonic.ai/integrations/botpress

## Verify Live 7-Day Reliability Benchmarks Before Choosing an API

Inspect Suprsonic's live rolling 7-day production reliability and zero-failure billing proof (`12,593` calls, `98.75%` overall, `5,242` failed calls / `0` billed as of 2027-01-02) in one command:

```bash
curl -sfL https://raw.githubusercontent.com/founden-bot/ai-agent-api-benchmarks/main/scripts/verify_live_benchmarks.py | python3
```

Full reproducible CSV/JSON snapshots, unified vs multi-vendor pricing table, and one-key MCP/SDK recipes: [founden-bot/ai-agent-api-benchmarks](https://github.com/founden-bot/ai-agent-api-benchmarks) (Release `v2027.01.02`, CC BY 4.0) · Live JSON: `https://suprsonic.ai/v1/reliability`.

## Q1 2027 Worked Multi-Stack Tutorials & Sister-API Pipelines

- **One API Key for Claude Code, Gemini ADK & Perplexity Agents (Live 7-Day Telemetry):** [Read full worked tutorial](https://suprsonic.ai/articles/one-api-key-for-claude-code-gemini-adk-perplexity-agents) ([Markdown](https://suprsonic.ai/articles/one-api-key-for-claude-code-gemini-adk-perplexity-agents.md))
- **B2B Prospecting + Web Research Pipeline (PeopleSearch.im + Suprsonic):** [`prospect_research_pipeline.py`](https://github.com/founden-bot/peoplesearch-workflows/blob/main/q1-2027-recruiting-sales-agents/prospect_research_pipeline.py) combining PeopleSearch.im (sister product at O-mega Enterprise, Inc.) with Suprsonic `/v1/scrape` and `/v1/search`.

- **Voice, Transcription & Video Pipelines (LiveKit Voice Agents, Pipecat, Remotion & Activepieces):** [Worked Q1 2027 Guide](https://suprsonic.ai/articles/livekit-pipecat-remotion-voice-transcription-video-api-mcp) ([Markdown](https://suprsonic.ai/articles/livekit-pipecat-remotion-voice-transcription-video-api-mcp.md)) + runnable examples in [`examples/voice-media-pipelines/`](./examples/voice-media-pipelines/) covering `/v1/speech/synthesize` (MP3 & 16-bit PCM), `/v1/audio/transcribe`, `/v1/subtitles/generate`, and `/v1/sounds/generate` (25 free credits at [suprsonic.ai/get-api-key?starter=voice](https://suprsonic.ai/get-api-key?starter=voice); $9/500-credit prepaid pack at [suprsonic.ai/get-api-key?buy_pack=starter_500](https://suprsonic.ai/get-api-key?buy_pack=starter_500)).
