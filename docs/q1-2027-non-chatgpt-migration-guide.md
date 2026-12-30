# Q1 2027 Non-ChatGPT AI-Agent & API Migration Guide

Migrate production search, scraping, enrichment, and automation stacks off fragmented per-vendor subscriptions onto one Suprsonic API key across **Claude Code, Cursor, Windsurf, Codex CLI, Gemini CLI, n8n (`0.3.4`), and Python (`suprsonic>=0.3.27`)**.

## 1. Python SDK Drop-In Clients (`suprsonic>=0.3.27`)

```bash
pip install "suprsonic>=0.3.27"
uvx suprsonic login
```

```python
from suprsonic import GoogleSearch, TavilyClient, FirecrawlApp

serp = GoogleSearch({"engine": "google", "q": "ai agent apis 2027"}).get_dict()
tavily = TavilyClient().search("mcp server directory 2027", max_results=5)
md = FirecrawlApp().scrape_url("https://suprsonic.ai/switch", params={"formats": ["markdown"]})
```

## 2. Hosted Streamable HTTP MCP Across Coding Agents

- **Claude Code:**
  ```bash
  claude mcp add --transport http suprsonic https://suprsonic.ai/v1/mcp \
    --header "Authorization: Bearer $SUPRSONIC_API_KEY"
  ```
- **Cursor (`.cursor/mcp.json`):**
  ```json
  { "mcpServers": { "suprsonic": { "url": "https://suprsonic.ai/v1/mcp", "headers": { "Authorization": "Bearer ${env:SUPRSONIC_API_KEY}" } } } }
  ```
- **Windsurf (`~/.codeium/windsurf/mcp_config.json`):**
  ```json
  { "mcpServers": { "suprsonic": { "serverUrl": "https://suprsonic.ai/v1/mcp", "headers": { "Authorization": "Bearer ${SUPRSONIC_API_KEY}" } } } }
  ```
- **Codex CLI (`~/.codex/config.toml`):**
  ```toml
  [mcp_servers.suprsonic]
  url = "https://suprsonic.ai/v1/mcp"
  bearer_token_env_var = "SUPRSONIC_API_KEY"
  ```
- **Gemini CLI (`~/.gemini/settings.json`):**
  ```json
  { "mcpServers": { "suprsonic": { "httpUrl": "https://suprsonic.ai/v1/mcp", "headers": { "Authorization": "Bearer $SUPRSONIC_API_KEY" } } } }
  ```

## 3. Verified n8n Community Node (`n8n-nodes-suprsonic@0.3.4`)

Install `n8n-nodes-suprsonic` v0.3.4 directly inside n8n Cloud or self-hosted n8n to access Google Search, Anti-Bot Scraping, Video Download, Clipping, Subtitles, Transcription, TTS, and B2B Enrichment on one credential. See https://suprsonic.ai/integrations/n8n.

## 4. Transparent Prepaid Billing (Zero Failed-Call Charges)

- 25 free credits on signup (no card): https://suprsonic.ai/get-api-key
- One-time credit packs (valid 12 months, automatic Stripe invoice PDF): $9 (500 cr), $29 (2,500 cr), $99 (9,000 cr)
- Monthly Pro plan: $29/mo (7-day free trial with 300 cr, then 2,000 cr/mo)
- Volume prepaid balance from $25: Google Web SERP $3/1k, Fast Markdown scrape $1/1k, JS anti-bot scrape $5/1k, BuiltWith tech stack $2/1k, Email verify $6/1k, Company enrichment $10/1k
