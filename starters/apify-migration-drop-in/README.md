# Migrate from Apify Actors to Suprsonic (One API Key, Predictable Per-1k Volume Pricing)

Replace fragmented Apify Actors (Google Maps Scraper, Google Search Results, Website Content Crawler, YouTube/TikTok/Instagram Video Downloaders & Transcripts) with one REST / SDK / MCP key and zero Actor compute-unit surprises.

- **Apify developer brief:** [suprsonic.ai/briefs/apify](https://suprsonic.ai/briefs/apify?utm_source=github&utm_medium=apify-migration-starter)
- **Zero-login live test:** [suprsonic.ai/playground](https://suprsonic.ai/playground?utm_source=github&utm_medium=apify-migration-starter)
- **Per-1,000 volume pricing (prepaid dollar balance, never expires):**
  - Fast URL-to-Markdown scrape: **$1 / 1,000** (`POST /v1/scrape`)
  - Google SERP: **$3 / 1,000** (`POST /v1/search`)
  - Google Maps places & reviews: **$6 / 1,000** (`POST /v1/search`, `vertical: "maps"` / `"reviews"`)
  - Video details & YouTube/TikTok captions: **$2 / 1,000** (`POST /v1/video/info`, $0 when no captions exist)
  - Company enrichment: **$10 / 1,000** (`POST /v1/companies`)
  - Failed calls: **$0**

## Quickstart

```bash
export SUPRSONIC_API_KEY="omk_your_key"

# Python (zero extra dependencies beyond httpx)
pip install httpx
python migrate_examples.py

# Node 20+ (native fetch, zero dependencies)
node migrate_examples.mjs
```

## Funding options (no monthly commitment required)

- **Free Start:** 25 free credits on email confirmation ([suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key?utm_source=github&utm_medium=apify-migration-starter))
- **Starter Pack:** [$9 once for 500 non-expiring credits](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=github&utm_medium=apify-migration-starter)
- **Prepaid Volume Balance:** [$25 volume balance ($1-$10/1k rates)](https://suprsonic.ai/get-api-key?buy_pack=balance_25&utm_source=github&utm_medium=apify-migration-starter)
- **Pro Annual Pass:** [$290 for 24,000 non-expiring credits (save $58)](https://suprsonic.ai/get-api-key?buy_pack=annual_pro_290&utm_source=github&utm_medium=apify-migration-starter)
