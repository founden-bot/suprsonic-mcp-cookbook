# `suprsonicai/company-enrichment` (Multi-Arch Docker CLI)

B2B company domain enrichment and verified work email finder CLI (replaces Clearbit/Apollo/PDL).

Multi-arch (`linux/amd64` + `linux/arm64`), zero native dependencies, backed by Suprsonic's production API with automatic provider failover. Failed calls always cost 0 credits.

## Quick Start

```bash
docker run --rm -e SUPRSONIC_API_KEY="omk_your_key" suprsonicai/company-enrichment --help
docker run --rm -e SUPRSONIC_API_KEY="omk_your_key" suprsonicai/company-enrichment company-enrichment company stripe.com
```

## Get & Fund Your API Key in 1 Click

- **Free API Key (25 credits, no card, Docker tab prefilled):** [suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key?starter=enrich&lang=docker&utm_source=company-enrichment&utm_medium=dockerhub)
- **Zero-copy terminal login (saves `~/.config/suprsonic/key`):** `uvx suprsonic login`
- **Zero-login browser playground:** [suprsonic.ai/playground](https://suprsonic.ai/playground?utm_source=company-enrichment&utm_medium=dockerhub)
- **$9 Starter Pack (500 credits valid for 12 months, Stripe invoice PDF):** [Buy $9 Starter Pack](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=company-enrichment&utm_medium=dockerhub&utm_campaign=pack)
- **$29 Developer Pack (2,500 credits valid for 12 months):** [Buy $29 Developer Pack](https://suprsonic.ai/get-api-key?buy_pack=dev_29&utm_source=company-enrichment&utm_medium=dockerhub&utm_campaign=pack)
- **Pro Plan ($29/mo, 7-day free trial with 300 credits, then 2,000 cr/mo):** [Start Pro 7-day free trial](https://suprsonic.ai/app/subscription?plan=pro&sent_by=api_dashboard&screen_hint=signup)
- **$290 Pro Annual Pass (24,000 credits valid for 12 months, save $58):** [Buy $290 Pro Annual Pass](https://suprsonic.ai/get-api-key?buy_pack=annual_pro_290&utm_source=company-enrichment&utm_medium=dockerhub&utm_campaign=pack)
