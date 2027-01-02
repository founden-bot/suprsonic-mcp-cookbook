# suprsonic

Official zero-dependency Ruby SDK & CLI for **[Suprsonic](https://suprsonic.ai)** — one pay-on-success API key for Ruby, Rails, Sidekiq, and AI-agent workflows (`RubyLLM`, `ActiveAgent`, `Langchainrb`).

Replace 5+ separate API keys (SerpAPI, Firecrawl, Bright Data, Apify, ElevenLabs) with one key:
- **Google Search** (`/v1/search`) — live Web, News, Maps, Shopping, Scholar SERP
- **Anti-Bot Web Scraping** (`/v1/scrape`) — JS-rendered pages to clean Markdown
- **Video Downloads & Captions** (`/v1/video/download`, `/v1/video/info`, `/v1/video/watch`) — YouTube, TikTok, Instagram Reels, Facebook, X from cloud servers
- **B2B Enrichment & Verification** (`/v1/companies/find`, `/v1/emails/verify`, `/v1/emails/find`)
- **Voice, Transcription & Images** (`/v1/speech/synthesize`, `/v1/audio/transcribe`, `/v1/images/generate`)
- **Zero-credit ops** — `usage` (`GET /v1/usage`), `validate` (`POST /v1/agent/validate`), and `topup` (`GET /v1/account/topup`)

**Pay only on success:** upstream timeouts, blocked pages, and unavailable videos cost **0 credits**.
Get **25 free credits (no card)** at https://suprsonic.ai/get-api-key?utm_source=rubygems

## Install

```bash
gem install suprsonic
```

Or in your `Gemfile`:

```ruby
gem "suprsonic", "~> 0.1"
```

## Quickstart

```ruby
require "suprsonic"

client = Suprsonic::Client.new # reads ENV["SUPRSONIC_API_KEY"]

# 1. Google Search
search = client.search("Ruby on Rails AI agent frameworks 2027")
puts search["organic_results"].first["url"]

# 2. Anti-bot JS page to Markdown
page = client.scrape("https://rubyonrails.org", output: "markdown")
puts page["content"][0, 300]

# 3. YouTube / TikTok metadata & captions
info = client.video_info("https://www.youtube.com/watch?v=dQw4w9WgXcQ", include_captions: true)
puts info["title"]

# 4. Server-unblocked video download (polls async jobs automatically)
video = client.video_download("https://www.youtube.com/watch?v=dQw4w9WgXcQ", format: "mp4", quality: "720")
puts video["download_url"]

# 5. Company enrichment & email verification
company = client.enrich_company("stripe.com")
email   = client.verify_email("support@suprsonic.ai")

# 6. Zero-credit billing proof & 1-click top-up URL
puts client.usage(days: 7)
puts client.topup("starter_500")["checkout_url"]
```

## Error Handling & HTTP 402 Refills

If your free credits run out, `Suprsonic::BillingError` exposes `error.payment_url` so Sidekiq workers or Rails ops alerts can surface a direct 1-click Stripe pack checkout (`$9` = 500 credits, `$29` = 2,500 credits, valid 12 months, no subscription).

```ruby
begin
  client.search("latest ruby release")
rescue Suprsonic::BillingError => e
  warn "Out of credits. Top up in 1 click: #{e.payment_url}"
end
```

## CLI

```bash
export SUPRSONIC_API_KEY="omk_..."
suprsonic search "RubyLLM tools"
suprsonic scrape https://rubyonrails.org
suprsonic usage
suprsonic topup starter_500
```
