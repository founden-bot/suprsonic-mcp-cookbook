# One Unified Agent API Key vs Four Separate Provider Keys (2027 Quickstart)

Replace four separate vendor accounts, API keys, SDKs, and monthly minimums (**Search + Anti-Bot Scrape + B2B Enrichment + Speech**) with **one `SUPRSONIC_API_KEY`** and **5 hosted Streamable HTTP MCP servers**.

- **Start free:** 25 free credits after email confirmation, no card required ([get an API key](https://suprsonic.ai/get-api-key))
- **Prepaid packs (no subscription, valid 12 months):** $9 Starter Pack (500 credits) or $29 Developer Pack (2,500 credits)
- **Monthly Pro plan:** 7-day free trial (300 credits, $0 today), then $29/mo for 2,000 credits ([plans](https://suprsonic.ai/plans))
- **Prepaid per-1,000 volume balances ($25+):** Fast scrape $1/1k, JS anti-bot scrape $5/1k, Google SERP $3/1k, Email verify $6/1k, Company enrichment $10/1k
- **Failed calls cost $0.** Live 7-day reliability feed: https://suprsonic.ai/v1/reliability

## 4 Separate Keys vs 1 Key

### Before (4 vendor accounts, 4 keys, 4 monthly minimums)
```env
SERPAPI_API_KEY=...
FIRECRAWL_API_KEY=...
ZEROBOUNCE_API_KEY=...
ELEVENLABS_API_KEY=...
```

### After (1 key, 0 monthly floor, 29 capabilities)
```env
SUPRSONIC_API_KEY=omk_...
```

| Pillar | Separate Vendor Stack | Suprsonic Endpoint (1 Key) | Drop-In Route |
| --- | --- | --- | --- |
| Search (SERP, News, Maps) | SerpAPI / Tavily | `POST /v1/search` | `/v1/serpapi`, `/v1/tavily`, `/v1/exa` |
| Anti-Bot Markdown Scrape | Firecrawl / Apify | `POST /v1/scrape` | `/v1/firecrawl`, `/v1/apify` |
| B2B Enrichment & Verify | Apollo / PDL / ZeroBounce | `POST /v1/companies/find`, `POST /v1/emails/verify` | `/v1/pdl`, `/v1/email-validation`, `/v1/builtwith` |
| Speech (TTS, STT, SFX) | ElevenLabs / Deepgram | `POST /v1/speech/synthesize`, `POST /v1/transcribe` | Shared credit pool |

## Run the 4-in-1 Pipeline (Zero Dependencies)

### Python (3.10+)
```bash
# 1. Zero-credit dry-run validation (no credits spent)
python3 pipeline.py --validate

# 2. Run live Search + Scrape + Company Enrich + Speech TTS on 1 key
export SUPRSONIC_API_KEY="omk_..."
python3 pipeline.py --domain stripe.com --query "Stripe billing API pricing"
```

### TypeScript / Node (22+)
```bash
export SUPRSONIC_API_KEY="omk_..."
npx tsx pipeline.ts stripe.com "Stripe billing API pricing"
```

## Connect Non-ChatGPT Coding Agents & MCP Clients (60 Seconds)

### Claude Code (Hosted Streamable HTTP MCP)
```bash
claude mcp add --transport http suprsonic https://suprsonic.ai/v1/mcp/connect
```
Focused toolsets keep prompt tokens small:
- Web (search, scrape, screenshots, site intel): `https://suprsonic.ai/v1/mcp/web`
- Enrichment (company, email finder/verify, WHOIS): `https://suprsonic.ai/v1/mcp/enrich`
- Voice (TTS, speaker-diarized STT, subtitles, SFX): `https://suprsonic.ai/v1/mcp/voice`
- Video (download, watch, transcripts, channel feed): `https://suprsonic.ai/v1/mcp/video`

### Claude Desktop, Cursor, Windsurf & OpenCode
Copy [`mcp.json`](./mcp.json) into your client's MCP config, or connect OAuth 2.1 directly to `https://suprsonic.ai/v1/mcp/connect`.

### Gemini CLI & Google ADK
```bash
pip install google-adk-suprsonic
```
Full guide: https://suprsonic.ai/integrations/gemini-cli | Gemini brief: https://suprsonic.ai/briefs/gemini.md

### Machine-Readable Comparison Briefs (CC BY 4.0, <10 KB)
- JSON: https://suprsonic.ai/agent-api-brief.json
- Markdown: https://suprsonic.ai/agent-api-brief.md
- Interactive Stack Consolidation Calculator: https://suprsonic.ai/compare/single-key-saas-ai-stack-consolidation
- Zero-Login API Playground: https://suprsonic.ai/playground
