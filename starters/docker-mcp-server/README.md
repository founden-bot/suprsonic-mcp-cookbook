# Suprsonic MCP Server on Docker (`suprsonicai/mcp-server`)

Run all 28 Suprsonic AI agent tools (Google SERP & Maps, URL-to-Markdown scraping, B2B company & email enrichment, email verification, YouTube/TikTok/Instagram/Facebook video download & transcripts, video ad breakdowns, voice TTS/STT, screenshots, and deep research) inside a multi-arch Docker container (`linux/amd64` and `linux/arm64`) with zero local Node.js setup.

- **Docker Hub:** `suprsonicai/mcp-server:latest`
- **GHCR:** `ghcr.io/founden-bot/suprsonic-mcp:latest`
- **Zero-login live test:** [suprsonic.ai/playground](https://suprsonic.ai/playground?utm_source=dockerhub&utm_medium=mcp-server)
- **Free API key (25 credits, no card):** [suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key?utm_source=dockerhub&utm_medium=mcp-server)

## 1. Run via stdio (Claude Desktop, Cursor, Windsurf, Docker MCP Toolkit)

```bash
docker run --rm -i \
  -e SUPRSONIC_API_KEY="omk_your_key" \
  suprsonicai/mcp-server
```

Drop-in client config (`configs/docker_mcp_desktop.json`):

```json
{
  "mcpServers": {
    "suprsonic": {
      "command": "docker",
      "args": ["run", "--rm", "-i", "-e", "SUPRSONIC_API_KEY", "suprsonicai/mcp-server"],
      "env": {
        "SUPRSONIC_API_KEY": "omk_your_key"
      }
    }
  }
}
```

## 2. Run as a Streamable HTTP server (n8n, LangChain, CrewAI, team servers)

```bash
export SUPRSONIC_API_KEY="omk_your_key"
docker compose up -d
```

Connect your agent framework or workflow tool to `http://localhost:3100/mcp`.

## Prefer zero-container hosted MCP?

Point any MCP client directly at:
- All tools: `https://suprsonic.ai/v1/mcp`
- Focused servers (smaller tool context): `/v1/mcp/web`, `/v1/mcp/enrich`, `/v1/mcp/voice`, `/v1/mcp/video`
- Keyless pay-per-call (x402 / Stripe MPP): `https://suprsonic.ai/api/pay/mcp`

## Pricing (No Monthly Minimum, $0 on Failed Calls)

- **Free Start:** 25 credits on email confirmation ([suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key?utm_source=dockerhub&utm_medium=mcp-server))
- **Non-Expiring Credit Packs:** [$9 Starter Pack (500 cr)](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=dockerhub&utm_medium=mcp-server), [$29 Dev Pack (2,500 cr)](https://suprsonic.ai/get-api-key?buy_pack=dev_29&utm_source=dockerhub&utm_medium=mcp-server), [$99 Pro Pack (9,000 cr)](https://suprsonic.ai/get-api-key?buy_pack=pro_99&utm_source=dockerhub&utm_medium=mcp-server)
- **Pro Annual Pass ($290/year):** [24,000 non-expiring credits, save $58](https://suprsonic.ai/get-api-key?buy_pack=annual_pro_290&utm_source=dockerhub&utm_medium=mcp-server)
- **Prepaid Volume Balances ($25 to $2,500):** Pay per 1,000 calls ($1-$10/1k) at [suprsonic.ai/plans](https://suprsonic.ai/plans?utm_source=dockerhub&utm_medium=mcp-server)
