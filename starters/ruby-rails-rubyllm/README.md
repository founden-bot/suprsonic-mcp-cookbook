# Official Ruby SDK & CLI for Suprsonic (`suprsonic` gem)

One Ruby gem and one `SUPRSONIC_API_KEY` for Google search, anti-bot Markdown scraping, YouTube/TikTok/Instagram video downloads and captions, speaker-diarized audio transcription, TTS, screenshots, and B2B enrichment in **Rails**, **Sidekiq**, **ActiveAgent**, and **RubyLLM**.

- **RubyGems:** [`suprsonic`](https://rubygems.org/gems/suprsonic)
- **Live reliability proof:** https://suprsonic.ai/v1/reliability (0 credits charged on failed calls)

## Install

```bash
gem install suprsonic
export SUPRSONIC_API_KEY="omk_your_key"
```

## Quickstart (One Key, Multiple Capabilities)

```ruby
require "suprsonic"

client = Suprsonic::Client.new(api_key: ENV.fetch("SUPRSONIC_API_KEY"))

# 1. Live Google search
serp = client.search(query: "rails ai agent frameworks 2027", num_results: 5)

# 2. Anti-bot Markdown scrape
page = client.scrape(url: "https://suprsonic.ai/mcp", output: "markdown")

# 3. Video metadata & captions
video = client.video_info(url: "https://www.youtube.com/watch?v=dQw4w9WgXcQ", captions: true)
```

## Transparent Pricing (One Key, 29 Capabilities, Zero Vendor Sprawl)

- **Free starter:** 25 free credits, no credit card required ([get a key](https://suprsonic.ai/get-api-key)).
- **One-time credit packs (valid 12 months, no subscription):** $9 for 500 credits, $25 for 2,000 credits, $29 for 2,500 credits, $99 for 9,000 credits ([plans](https://suprsonic.ai/plans)).
- **Prepaid API volume balances (valid 12 months, from $25):** Per-1,000 volume pricing on high-volume endpoints (e.g., `$2/1k` video-info, `$6/1k` email-verify, `$10/1k` company enrichment, `$15/1k` screenshots).
- **Pro subscription:** $29/mo for 2,000 credits/month (starts with a 7-day free trial with 300 credits, $0 due today).
- **Failed calls:** Always `0` credits (`X-Credits-Used: 0`).

