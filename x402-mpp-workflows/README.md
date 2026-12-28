# Suprsonic Multi-Capability x402 & Stripe MPP Workflows

Run 31 live AI agent APIs ($0.01 to $0.18 per call) with **no account, no API key, and no monthly subscription**, paying per request over **x402 (Base USDC, settle-after-delivery)** or **Stripe MPP (Tempo USDC.e, gas sponsored)**, or run the exact same multi-step chains in your browser with zero code at [suprsonic.ai/batch](https://suprsonic.ai/batch).

All 31 endpoints are verified live in production (HTTP 402 dual-rail `PAYMENT-REQUIRED` + `WWW-Authenticate` challenges, 0 billed credits/USDC on failed calls, audited live at `https://suprsonic.ai/api/v1/reliability`).

## Discovery Manifests

- OpenAPI 3.1 + `x-payment-info`: `https://suprsonic.ai/openapi.json`
- x402 v2 Bazaar resource catalog: `https://suprsonic.ai/discovery/resources`
- `.well-known/x402` manifest: `https://suprsonic.ai/.well-known/x402`
- Keyless Streamable HTTP MCP server (all 31 tools): `https://suprsonic.ai/api/pay/mcp`
- Live zero-code browser runner (up to 100 URLs): `https://suprsonic.ai/batch`

## Multi-Capability Chains Included

| Workflow | Capabilities Chained | Total x402/MPP Cost | File |
|---|---|---|---|
| Video Download + Transcript + Ad Breakdown | `video-download` ($0.02) + `youtube-transcript` ($0.01) + optional `ad-breakdown` ($0.18) | $0.03 to $0.21 | `chain_video_pipeline.mjs` |
| Competitor Web Audit (3-Step) | `scrape-fast` ($0.01) + `screenshot` ($0.01) + `site-intel` ($0.01) | $0.03 | `chain_web_audit.mjs` |
| Local Lead Enrichment (4-Step) | `google-maps` ($0.01) + `google-maps-reviews` ($0.01) + `emails` ($0.03) + `email-verify` ($0.01) | $0.06 | `chain_local_leads.py` |
| n8n Video Download + Transcript Chain | `POST /v1/video/download` + `POST /v1/video/info` | 4 credits (~$0.05) | `n8n/video_download_and_transcript_chain.json` |
| n8n Web Audit 3-Step Chain | `POST /v1/scrape` + `POST /v1/screenshots/capture` + `POST /v1/sites/intel` | 4 credits (~$0.05) | `n8n/web_audit_3step_chain.json` |
| Claude Code / Cursor / Goose Keyless MCP | Streamable HTTP MCP over x402/MPP | $0.01 to $0.18/call | `mcp/claude_cursor_keyless_x402.json` |

## Verify All 31 Live Endpoints Yourself

```bash
node verify_live_31.mjs
```

## Quick Start with Stripe MPP (`mppx`)

```bash
# Chain 1: Extract YouTube transcript ($0.01) + download 720p MP4 ($0.02)
npx mppx https://suprsonic.ai/api/pay/youtube-transcript -X POST -H "Content-Type: application/json" -d '{"url":"https://www.youtube.com/watch?v=jNQXAC9IVRw"}'
npx mppx https://suprsonic.ai/api/pay/video-download -X POST -H "Content-Type: application/json" -d '{"url":"https://www.youtube.com/watch?v=jNQXAC9IVRw","quality":"720","format":"mp4"}'
```

## Graduating to High Volume ($9 / $29 Packs or $1/1k Volume Balance)

Once an agent runs recurring batches, switch from `/api/pay/*` to one prepaid API key (`https://suprsonic.ai/get-api-key`, 25 free credits, non-expiring $9 Starter / $29 Developer packs, or $1/1k volume balance). Same JSON schemas, zero failed-call billing (`X-Credits-Used: 0`).
