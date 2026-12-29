# Suprsonic Official MCP Registry OCI Containers (`v0.4.0`, Multi-Arch `amd64` + `arm64`)

Run all **27+ live Suprsonic AI-agent tools** (Google Web/News/Scholar/Maps SERP, URL-to-Markdown scraping, screenshots, deep research, B2B company & work email verification, YouTube/TikTok/Instagram/Facebook video download, transcripts & ad breakdowns, voice TTS/STT, invoice/document OCR, and sandboxed code execution) in Docker with **zero local Node.js or Python setup** and **zero upfront API key env var**.

## 5 Official MCP Registry OCI Images (`linux/amd64` + `linux/arm64`)

| Official MCP Registry ID | Docker Hub Image | Scope |
|---|---|---|
| `ai.suprsonic/mcp` | `suprsonicai/mcp-server` | Full 27+ live tools + `suprsonic_connect` + `suprsonic_account_billing` |
| `ai.suprsonic/web-search-scrape` | `suprsonicai/web-mcp-server` | `search`, `scrape`, `screenshot`, `research`, `documents`, `site-intel` |
| `ai.suprsonic/video-download-transcript` | `suprsonicai/video-mcp-server` | `video-download`, `video-info`, `video-watch`, `ad-breakdown`, `transcribe`, `subtitle` |
| `ai.suprsonic/voice-tts-stt` | `suprsonicai/voice-mcp-server` | `tts`, `stt`, `transcribe`, `subtitle`, `sound-generate` |
| `ai.suprsonic/b2b-email-enrichment` | `suprsonicai/enrichment-mcp-server` | `companies`, `emails`, `email-verify`, `profiles`, `site-intel`, `domains` |

- **Zero-login live playground:** [suprsonic.ai/playground](https://suprsonic.ai/playground?utm_source=github&utm_medium=docker_mcp_starter)
- **Live 7-day reliability:** [suprsonic.ai/v1/reliability](https://suprsonic.ai/v1/reliability)
- **All 26 multi-arch Docker Hub containers:** [hub.docker.com/u/suprsonicai](https://hub.docker.com/u/suprsonicai)

## 1. Zero-Config 1-Click Start (Recommended for Claude Code, Cursor, Codex, Windsurf)

No `SUPRSONIC_API_KEY` env var required. On your first tool call (or by asking your assistant to run `suprsonic_connect`), the container starts **RFC 8628 1-click browser login**, prints a live link (`https://suprsonic.ai/app/connect?code=...`), grants **25 free credits (no card required)**, and automatically claims and saves your `omk_...` key to `~/.config/suprsonic/key` (plus in memory) with **zero Docker restart**.

### Claude Code

```bash
claude mcp add suprsonic -- docker run --rm -i -v ~/.config/suprsonic:/root/.config/suprsonic suprsonicai/mcp-server
```

### Cursor / Windsurf / Claude Desktop / Codex (`mcp.json`)

```json
{
  "mcpServers": {
    "suprsonic": {
      "command": "docker",
      "args": [
        "run", "--rm", "-i",
        "-v", "${HOME}/.config/suprsonic:/root/.config/suprsonic",
        "suprsonicai/mcp-server"
      ]
    }
  }
}
```

Swap `suprsonicai/mcp-server` for `suprsonicai/web-mcp-server`, `suprsonicai/video-mcp-server`, `suprsonicai/voice-mcp-server`, or `suprsonicai/enrichment-mcp-server` for smaller tool context.

### Headless / CI / Explicit Key Mode

Pass `-e SUPRSONIC_API_KEY="omk_your_key"` or run `uvx suprsonic login` once on your host machine to populate `~/.config/suprsonic/key`.

## 2. Run as a Streamable HTTP Server (n8n, LangChain, CrewAI, Team Servers)

```bash
export SUPRSONIC_API_KEY="omk_your_key"
docker compose up -d
```

Connect your agent framework or workflow tool to `http://localhost:3100/mcp`.

## 3. Built-In Billing & Zero-Friction Scale (Failed Calls Cost $0)

- Ask your assistant to call **`suprsonic_account_billing`** at any time to check live credits and get 1-click Stripe links.
- On low balance or HTTP 402, the container surfaces signed 1-click Stripe top-up links directly in the response so production agents recover immediately.
- **Free Start (25 credits, no card):** [suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key?utm_source=github&utm_medium=docker_mcp_starter)
- **Recurring Pro Plan ($29/mo, 7-day / 300-credit free trial):** [Start Pro 7-day trial](https://suprsonic.ai/app/subscription?plan=pro&sent_by=docker_mcp_starter&screen_hint=signup)
- **One-Time Credit Packs (valid for 12 months):** [$9 Starter (500 cr)](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=github&utm_medium=docker_mcp_starter) | [$29 Developer (2,500 cr)](https://suprsonic.ai/get-api-key?buy_pack=dev_29&utm_source=github&utm_medium=docker_mcp_starter) | [$290 Pro Annual Pass (24,000 cr)](https://suprsonic.ai/get-api-key?buy_pack=annual_pro_290&utm_source=github&utm_medium=docker_mcp_starter) | [$25 Volume Balance](https://suprsonic.ai/get-api-key?buy_pack=balance_25&utm_source=github&utm_medium=docker_mcp_starter)

## Prefer Zero-Container Hosted MCP?

Point any MCP client directly at `https://suprsonic.ai/v1/mcp` (or `/v1/mcp/web`, `/v1/mcp/video`, `/v1/mcp/voice`, `/v1/mcp/enrich`, or keyless x402 `/api/pay/mcp`). See [suprsonic.ai/mcp](https://suprsonic.ai/mcp).
