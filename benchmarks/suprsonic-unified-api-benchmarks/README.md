# Suprsonic Unified API vs Multi-Vendor Benchmarks (2026-2027)

Reproducible open-source **latency and cost-per-1,000 benchmark suite** comparing one unified `SUPRSONIC_API_KEY` against a typical multi-vendor AI-agent stack (scraping, Google search, maps, email verification, tech stack, company enrichment and voice).

## Live Measured Results (2026-12-13 UTC, `https://suprsonic.ai`)

| Endpoint | HTTP | Measured Latency | Suprsonic Rate | Multi-Vendor Incumbent | Unit Savings |
|---|---|---|---|---|---|
| `POST /v1/scrape` (`mode: fast`) | 200 | 9699 ms | **$1.00 / 1,000** | Separate scraping API | No monthly minimum |
| `POST /v1/search` (`mode: serp`) | 200 | 2065 ms | **$3.00 / 1,000** | SerpAPI ($15.00 / 1,000 on its Developer plan, 5,000 a month) | **80% at that volume** |
| `POST /v1/search` (`vertical: maps`) | 200 | 4528 ms | **$6.00 / 1,000** | Separate maps data API | Same key and balance |
| `POST /v1/sites/intel` | 200 | Live 200 | **$2.00 / 1,000** | BuiltWith ($14.90 / 1,000 on API Starter, 10,000 a month) | **86.6% at that volume** |
| `POST /v1/emails/verify` | 200 | Live 200 | **$6.00 / 1,000** | Separate email verifier | Failed checks cost $0 |
| `POST /v1/companies/find` | 200 | Live 200 | **$10.00 / 1,000** | People Data Labs ($100.00 / 1,000 on its Pro plan, 1,000 a month) | **90% at that volume** |

## Monthly Agency Workload Cost (100k Fast Scrapes + 25k SERP + 10k Maps + 10k Email Verifies + 10k Site Intel)
- **Typical 5-Vendor Stack:** ~$2,344 / month (plus 5 subscriptions, 5 keys, 5 invoices)
- **Suprsonic Prepaid Balance:** **$315 total** (one $250 Growth Pack + one $99 Pro Pack = $349 with +10%-15% bonus credits, zero monthly minimums, credits valid for 12 months)

## Run the Benchmark Yourself
```bash
export SUPRSONIC_API_KEY="ss_live_..."
python run_benchmarks.py
```

## Cost Comparison: 1 Suprsonic Key vs 7 Separate Vendors

| Capability | Suprsonic Rate | Typical Separate Vendor | Savings |
|---|---|---|---|
| Fast HTML Scrape (`/v1/scrape`, `mode: "fast"`) | **$1.00 / 1,000** | Separate scraping API | No monthly minimum |
| Headless JS Scrape (`/v1/scrape`, `mode: "js"`) | **$5.00 / 1,000** | Separate scraping API | No monthly minimum |
| Google SERP (`/v1/search`, `mode: "serp"`) | **$3.00 / 1,000** | SerpAPI ($15.00 / 1,000 on its Developer plan, 5,000 a month) | **80% less at that volume** |
| Google Maps (`/v1/search`, `vertical: "maps"`) | **$6.00 / 1,000** | Separate maps data API | Same key and balance |
| Site Tech-Stack Intel (`/v1/sites/intel`) | **$2.00 / 1,000** | BuiltWith ($14.90 / 1,000 on API Starter, 10,000 a month) | **86.6% less at that volume** |
| Email Verification (`/v1/emails/verify`) | **$6.00 / 1,000** | Separate email verifier | Failed checks cost $0 |
| Company Enrichment (`/v1/companies/find`) | **$10.00 / 1,000** | People Data Labs ($100.00 / 1,000 on its Pro plan, 1,000 a month) | **90% less at that volume** |

Prices compared are each vendor's own published price on the plan named, at the monthly volume that plan includes (read 8 Dec 2026); their larger plans cost less per 1,000. Suprsonic is not affiliated with or endorsed by the vendors named here; their names are trademarks of their owners.

### Prepaid Credit Packs (No Recurring Seat Fees, Valid for 12 Months)
- **Free Sandbox:** 100 free credits on signup at [suprsonic.ai/app/api](https://suprsonic.ai/app/api) (no card required)
- **Pro Pack ($99 one-time):** 9,000 credits (+10% bonus) at [suprsonic.ai/plans?buy_pack=pro_99](https://suprsonic.ai/plans?buy_pack=pro_99)
- **Growth Pack ($250 one-time):** 23,000 credits (+15% bonus) at [suprsonic.ai/plans?buy_pack=volume_250](https://suprsonic.ai/plans?buy_pack=volume_250)
- **OpenAPI 3.1 Spec:** [suprsonic.ai/v1/openapi.json](https://suprsonic.ai/v1/openapi.json) | **Remote MCP:** `https://suprsonic.ai/mcp` | **llms.txt:** [suprsonic.ai/llms.txt](https://suprsonic.ai/llms.txt)

