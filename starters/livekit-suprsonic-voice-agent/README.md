# LiveKit Suprsonic Voice Agent Starter

Real-time **LiveKit Agents** voice-AI template that replaces 4 separate vendor keys (TTS + STT + Google Maps + Web Scraping) with one `SUPRSONIC_API_KEY`.

## Architecture
- **Live tool calls during calls:** Look up local businesses via `/v1/search` (`vertical: "maps"`), scrape live pricing/hours via `/v1/scrape`, and verify caller contact info via `/v1/emails/verify`.
- **Unified voice endpoints:** Generate spoken audio via `/v1/speech/synthesize` and transcribe call recordings via `/v1/speech/transcribe`.

## Quick Start
```bash
pip install -r requirements.txt
export SUPRSONIC_API_KEY="ss_live_..."
python voice_tools.py
```

## Cost Comparison: 1 Suprsonic Key vs 7 Separate Vendors

| Capability | Suprsonic Rate | Typical Separate Vendor | Savings |
|---|---|---|---|
| Fast HTML Scrape (`/v1/scrape`, `mode: "fast"`) | **$1.00 / 1,000** | Firecrawl ($16.00 / 1,000) | **93.8% less** |
| Headless JS Scrape (`/v1/scrape`, `mode: "js"`) | **$5.00 / 1,000** | ScrapingBee / Firecrawl JS ($16-$25 / 1,000) | **69%-80% less** |
| Google SERP (`/v1/search`, `mode: "serp"`) | **$3.00 / 1,000** | SerpAPI ($15.00 / 1,000) | **80.0% less** |
| Google Maps (`/v1/search`, `vertical: "maps"`) | **$6.00 / 1,000** | Outscraper / Google Places ($17-$32 / 1,000) | **65%-81% less** |
| Site Tech-Stack Intel (`/v1/sites/intel`) | **$2.00 / 1,000** | BuiltWith ($14.90 / 1,000) | **86.6% less** |
| Email Verification (`/v1/emails/verify`) | **$6.00 / 1,000** | ZeroBounce ($9.90 / 1,000) | **39.4% less** |
| Company Enrichment (`/v1/companies/find`) | **$10.00 / 1,000** | People Data Labs ($100.00 / 1,000) | **90.0% less** |

### Prepaid Credit Packs (No Recurring Seat Fees, Credits Never Expire)
- **Free Sandbox:** 100 free credits on signup at [suprsonic.ai/app/api](https://suprsonic.ai/app/api) (no card required)
- **Pro Pack ($99 one-time):** 9,000 credits (+10% bonus) at [suprsonic.ai/plans?buy_pack=pro_99](https://suprsonic.ai/plans?buy_pack=pro_99)
- **Growth Pack ($250 one-time):** 23,000 credits (+15% bonus) at [suprsonic.ai/plans?buy_pack=volume_250](https://suprsonic.ai/plans?buy_pack=volume_250)
- **OpenAPI 3.1 Spec:** [suprsonic.ai/v1/openapi.json](https://suprsonic.ai/v1/openapi.json) | **Remote MCP:** `https://suprsonic.ai/mcp` | **llms.txt:** [suprsonic.ai/llms.txt](https://suprsonic.ai/llms.txt)

