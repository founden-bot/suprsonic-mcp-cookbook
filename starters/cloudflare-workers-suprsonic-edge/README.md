# Cloudflare Workers + Suprsonic Edge Starter

Zero-dependency TypeScript Cloudflare Worker calling Suprsonic's REST API (`/v1/scrape`, `/v1/search`, `/v1/email-verify`) directly at the edge with `fetch()`.

## Deploy
```bash
wrangler secret put SUPRSONIC_API_KEY
wrangler deploy
```

## Endpoints
- `GET /?url=https://example.com` -> calls `POST https://suprsonic.ai/v1/scrape`
- OpenAPI spec: https://suprsonic.ai/v1/openapi.json
- Credit packs (valid for 12 months): https://suprsonic.ai/plans
