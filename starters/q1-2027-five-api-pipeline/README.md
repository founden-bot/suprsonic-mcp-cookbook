# Q1 2027 5-API Starter Pipeline (Search + Scrape + Enrichment + Speech + Image)

Run five production AI-agent capabilities on **one `SUPRSONIC_API_KEY`** and one credit balance (failed calls cost 0 credits):

1. **Google SERP Search** (`POST /v1/search`, `mode: "serp"`): 1 credit ($3/1k on prepaid balance)
2. **Web Scrape to Markdown** (`POST /v1/scrape`, `mode: "fast"`): 1 credit ($1/1k on prepaid balance)
3. **B2B Company Enrichment** (`POST /v1/companies/find`): 2 credits ($10/1k on prepaid balance)
4. **Text-to-Speech MP3** (`POST /v1/speech/synthesize`): 2 credits
5. **AI Image Generation** (`POST /v1/images/generate`, `512px`): 1 credit

Total cost for the full 5-step run: **7 credits** (~$0.13 on the $9 Starter Pack, ~$0.08 on the $29 Developer Pack).

## Run in 60 seconds

```bash
export SUPRSONIC_API_KEY="omk_your_key"  # 25 free credits, no card: https://suprsonic.ai/get-api-key
python pipeline.py stripe.com
# or TypeScript (Node 20+, zero dependencies):
npx tsx pipeline.ts stripe.com
```

## Live Q1 2027 Benchmarks & 1-Click Setup

- **Live production benchmarks (100k+ calls):** [`benchmarks/q1-2027-live-benchmark.md`](../../benchmarks/q1-2027-live-benchmark.md) | Live 7-day public feed: `curl -s https://suprsonic.ai/api/v1/reliability`
- **Zero-login live playground:** https://suprsonic.ai/playground
- **1-click OAuth MCP install:** [Install in Cursor](https://suprsonic.ai/mcp?client=cursor) | [Install in VS Code](https://suprsonic.ai/mcp?client=vscode)
- **Self-serve Stripe packs (valid 12 months, optional Auto-Top-Up) & 7-day Pro Trial ($0 today):** https://suprsonic.ai/plans
