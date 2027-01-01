# Suprsonic Q1 2027 Live Production Benchmark (Search, Scrape, Enrichment, Speech, Image)

Measured directly from Suprsonic production telemetry (`2026-12-02` to `2027-01-01 UTC`, 100,000+ calls across live endpoints) and independently verifiable against Suprsonic's public 7-day reliability feed at `https://suprsonic.ai/api/v1/reliability`.

Verify live reliability yourself right now:

```bash
curl -s https://suprsonic.ai/api/v1/reliability | jq '{as_of, failed_call_billing, capabilities}'
```

## 1. Real 30-Day Production Latency & Reliability (Search, Scrape, Enrichment, Speech, Image)

| Capability | Endpoint | Mode | 30-Day Calls | 30-Day Success | p50 Latency | p95 Latency | Credits / Call | Volume Balance Rate |
|---|---|---|---:|---:|---:|---:|---:|---|
| Google SERP Search | `POST /v1/search` | `serp` | 12,764 | 99.9% | 1,236 ms | 3,434 ms | 1 | $3 / 1,000 calls |
| AI Synthesized Search | `POST /v1/search` | `ai` | 10,829 | 99.6% | 1,948 ms | 4,814 ms | 2 | $15 / 1,000 calls |
| Deep Search (SERP + AI) | `POST /v1/search` | `deep` | 2,234 | 100.0% | 4,706 ms | 10,307 ms | 3 | $18 / 1,000 calls |
| Web Scrape to Markdown | `POST /v1/scrape` | `fast` | 259 | 86.5% | 1,975 ms | 9,070 ms | 1 | $1 / 1,000 calls |
| JS-Rendered Scrape | `POST /v1/scrape` | `standard` | 19,093 | 85.2% | 2,047 ms | 9,231 ms | 2 | $5 / 1,000 calls |
| Website Screenshot | `POST /v1/screenshots/capture` | default | 50 | 98.0% | 5,069 ms | 10,303 ms | 1 | $15 / 1,000 calls |
| Company Enrichment | `POST /v1/companies/find` | default | 984 | 98.8% | 6,354 ms | 15,243 ms | 2 | $10 / 1,000 calls |
| Site Tech Stack & Intel | `POST /v1/sites/intel` | default | 86 | 96.5% | 1,520 ms | 10,533 ms | 2 | $2 / 1,000 calls |
| People Profile Enrich | `POST /v1/profiles/find` | default | 119 | 97.5% | 1,007 ms | 4,209 ms | 2 | Credit packs / plans |
| Text-to-Speech (MP3) | `POST /v1/speech/synthesize` | Deepgram + ElevenLabs failover | 6,923 | 97.4% | 3,179 ms | 10,901 ms | 2 | Credit packs / plans |
| Speech-to-Text (STT) | `POST /v1/speech/transcribe` | batch | 2,243 | 96.9% | 606 ms | 1,855 ms | 2 | Credit packs / plans |
| AI Image Generation | `POST /v1/images/generate` | 512px to 4K | 100 | 100.0% | 8,004 ms | 18,528 ms | 1 to 5 | Credit packs / plans |

**Failed-call billing proof (live public feed, `2027-01-01T22:15Z`, 7-day window):** `5,257` failed calls across all capabilities, **`0` failed calls billed**, **`0` credits charged on failures**.

## 2. Exact Per-Call Economics on One Key (vs Multi-Vendor Sprawl)

| Option | Price | Included Credits / Rates | Validity & Refills | Best For |
|---|---:|---|---|---|
| Free Start | $0 (no card) | 25 free credits on email confirmation | One-time welcome grant | Testing live calls in 60 seconds |
| Starter Pack | $9 one-time | 500 credits ($0.018 / credit) | Valid 12 months; optional Auto-Top-Up at 50 credits | First production agent pipeline (~500 SERP or 250 JS scrapes / TTS / enrich calls) |
| Developer Pack | $29 one-time | 2,500 credits ($0.0116 / credit) | Valid 12 months; optional Auto-Top-Up | Growing Q1 multi-capability pipelines |
| Pro Monthly Plan | $29/month ($0 today) | 7-day free trial (300 credits), then 2,000 credits/mo | Resets each billing cycle; cancel anytime | Recurring monthly workloads + SMS/code execution |
| Prepaid API Balance | From $25 one-time | $1/1k fast scrape, $2/1k site intel, $3/1k Google SERP, $6/1k email verify, $10/1k company enrich | Valid 12 months; no monthly minimum | High-volume search, scrape, and enrichment jobs |

Verified vendor comparisons (checked against published pricing pages at each vendor's stated monthly volume):
- **Google SERP (`$3/1k`)** vs SerpAPI Developer plan (`$15/1k` at 5,000 searches/mo): 80% lower at that volume.
- **Company Enrichment (`$10/1k`)** vs People Data Labs Pro plan (`$100/1k` at 1,000 records/mo): 90% lower at that volume.
- **Tech Stack & WHOIS (`$2/1k`)** vs BuiltWith API Starter (`$14.90/1k` at 10,000 lookups/mo): 86% lower at that volume.

## 3. Try It Without Signing Up & Install in 1 Click

- **Zero-login live playground (Search, Scrape, Enrich, Speech, Screenshot):** https://suprsonic.ai/playground
- **1-click OAuth MCP install:** [Install in Cursor](https://suprsonic.ai/mcp?client=cursor) | [Install in VS Code](https://suprsonic.ai/mcp?client=vscode) | [Claude Code & Codex](https://suprsonic.ai/mcp)
- **Get 25 free credits (no card):** https://suprsonic.ai/get-api-key
- **Buy $9 Starter Pack (optional Auto-Top-Up):** https://suprsonic.ai/plans
- **Start 7-day Pro Trial ($0 today):** https://suprsonic.ai/app/subscription?plan=pro&sent_by=playground&screen_hint=signup
- **CLI refill & balance check:** `npx suprsonic credits` (or `suprsonic credits` via `pip install suprsonic`)
