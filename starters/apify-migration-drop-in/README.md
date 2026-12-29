# Migrate from Apify Actors to Suprsonic (1-Line Drop-In Base URL + Predictable Per-1k Volume Pricing)

Replace fragmented Apify Actors (`apify~google-search-scraper`, `compass~crawler-google-places`, `apify~website-content-crawler`, plus YouTube/TikTok/Instagram Video Downloaders & Transcripts) with one REST / SDK / MCP key, zero Actor cold starts, and zero compute-unit surprises.

*Disclaimer: Suprsonic is not affiliated with or endorsed by Apify. Apify and Actor names are trademarks of their respective owners, used strictly to describe request compatibility.*

- **1-Line Apify Drop-In Endpoint:** `POST https://suprsonic.ai/v1/apify/v2/acts/{actor_id}/run-sync-get-dataset-items`
  - `apify~google-search-scraper` ($3 / 1,000 calls on prepaid volume balance)
  - `compass~crawler-google-places` ($6 / 1,000 calls)
  - `apify~website-content-crawler` ($1 / 1,000 fast Markdown, $5 / 1,000 JS-rendered browser)
- **Native Suprsonic Endpoints (same `omk_` key):**
  - Video details & YouTube/TikTok captions (`POST /v1/video/info`): $2 / 1,000 ($0 when no captions exist)
  - Company enrichment (`POST /v1/companies`): $10 / 1,000
  - Email verification (`POST /v1/email-verify`): $6 / 1,000
  - Failed calls: **$0**
- **Apify developer brief:** [suprsonic.ai/briefs/apify](https://suprsonic.ai/briefs/apify?utm_source=github&utm_medium=apify-migration-starter)
- **Zero-login live test:** [suprsonic.ai/playground](https://suprsonic.ai/playground?utm_source=github&utm_medium=apify-migration-starter)

## Quickstart

```bash
export SUPRSONIC_API_KEY="omk_your_key"

# 1-line cURL Apify drop-in (Google Maps Places, zero cold start)
curl -X POST "https://suprsonic.ai/v1/apify/v2/acts/compass~crawler-google-places/run-sync-get-dataset-items?token=$SUPRSONIC_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"searchStringsArray": ["specialty coffee roasters"], "locationQuery": "Austin, TX", "maxCrawledPlacesPerSearch": 5}'

# Python (httpx)
pip install httpx
python migrate_examples.py

# Node 20+ (native fetch, zero dependencies)
node migrate_examples.mjs
```

## Funding options (no monthly commitment required)

- **Free Start:** 25 free credits on email confirmation ([suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key?utm_source=github&utm_medium=apify-migration-starter))
- **Starter Pack:** [$9 once for 500 credits valid for 12 months](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=github&utm_medium=apify-migration-starter)
- **Prepaid Volume Balance:** [$25 volume balance ($1-$10/1k rates)](https://suprsonic.ai/get-api-key?buy_pack=balance_25&utm_source=github&utm_medium=apify-migration-starter)
- **Pro Annual Pass:** [$290 for 24,000 credits valid for 12 months (save $58)](https://suprsonic.ai/get-api-key?buy_pack=annual_pro_290&utm_source=github&utm_medium=apify-migration-starter)

## Fund Your API Key in 1 Click (Stripe Packs, Pro Plan & Volume Pricing)

- **Free API Key (25 credits, no card, `docker` tab prefilled):** [suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key?starter=search&lang=docker&utm_source=apify-migration&utm_medium=github)
- **Zero-copy terminal login (saves `~/.config/suprsonic/key`):** `uvx suprsonic login`
- **$9 Starter Pack (500 credits valid for 12 months, Stripe invoice PDF):** [Buy $9 Starter Pack](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=apify-migration&utm_medium=github&utm_campaign=pack)
- **$29 Developer Pack (2,500 credits valid for 12 months):** [Buy $29 Developer Pack](https://suprsonic.ai/get-api-key?buy_pack=dev_29&utm_source=apify-migration&utm_medium=github&utm_campaign=pack)
- **Pro Plan ($29/mo, 7-day free trial with 300 credits, then 2,000 cr/mo):** [Start Pro 7-day free trial](https://suprsonic.ai/app/subscription?plan=pro&sent_by=api_dashboard&screen_hint=signup)
- **$290 Pro Annual Pass (24,000 credits valid for 12 months, +17% bonus, save $58):** [Buy $290 Pro Annual Pass](https://suprsonic.ai/get-api-key?buy_pack=annual_pro_290&utm_source=apify-migration&utm_medium=github&utm_campaign=pack)
- **$25 Volume API Balance (per-1,000 rates from $1/1k):** [Add $25 Volume Balance](https://suprsonic.ai/get-api-key?buy_pack=balance_25&utm_source=apify-migration&utm_medium=github&utm_campaign=pack)
