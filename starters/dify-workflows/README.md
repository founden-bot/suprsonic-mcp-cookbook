# Suprsonic's templates on the Dify Marketplace

Each `.yml` here is a Dify workflow on the Suprsonic plugin, written by `../templates.py` (never edit a file by hand:
change the script and run it again). Dify Marketplace lists templates at marketplace.dify.ai/templates, and a Dify user
opens one in Studio with a click; the file's `dependencies` make Dify offer to install the Suprsonic plugin, and its
setup steps send the user to make a Suprsonic key.

**Publishing one** (Creator Center, signed in as Suprsonic's Dify account):

1. In Dify Studio, import the file (Create app > Import DSL file) and let it install the Suprsonic and OpenAI plugins.
2. Authorize the Suprsonic plugin with a Suprsonic key, run the workflow once with the example input below, and check
   its output. Dify reviews templates for compatibility against the latest Dify Community Edition.
3. Publish > Publish Update > Publish to Marketplace (or upload the file in Creator Center), with the listing below:
   the name, a custom icon, its categories, the overview and the numbered setup steps.
4. Dify's Business Template Spotlight (30 Oct 2026 to 31 Jan 2027, up to 3 templates per creator) features the month's
   most used entries on the Marketplace's Hottest Templates banner. An entry's overview starts with
   `[Dify Business Spotlight]`, it must be published by the 20th of a month to count for that month, and it is entered
   with the program's entry form.

## Local Business Leads from Google Maps + AI Opening Lines

File: `local-business-leads-google-maps.yml` · Icon 📍 · Categories: sales, marketing

**Overview:** [Dify Business Spotlight] Builds a lead list of up to 20 local businesses from Google Maps for any business
type and city: name, category, rating and reviews, website, phone and address. AI then ranks each lead for fit with your
offer and writes an opening line that cites something true about them. For agencies, B2B sales teams and freelancers
who prospect local businesses. One Suprsonic key runs it, at 2 credits a search (Suprsonic.ai, this template's author).

**Setup steps:**
1. Import the template and install the Suprsonic plugin when Dify asks.
2. Make a Suprsonic API key at suprsonic.ai/get-api-key?utm_source=dify&utm_medium=template&utm_campaign=maps-leads (25 free credits once your email is confirmed).
3. Open Plugins > Suprsonic > Authorize and paste the key.
4. Choose your model in the "Rank leads and write opening lines" node (any chat model works).
5. Click Run: enter a business type, a city and one sentence about what you sell.
6. Copy the ranked table and its opening lines into your outreach tool.

Example input: `coffee shop`, `Austin, Texas`, `A loyalty app that brings regulars back twice a month.`

## Competitor Watch: This Week's News and Search Presence Brief

File: `competitor-watch-brief.yml` · Icon 🔭 · Categories: marketing, sales

**Overview:** [Dify Business Spotlight] Writes a one-page competitor brief every time you run it: what the competitor
announced in the past week on Google News, how Google presents them (their results, knowledge panel and the questions
people ask) and three moves for your team, each claim linked to its source. For marketing, product marketing and sales
teams who track a few rivals. One Suprsonic key runs it, at 2 credits a brief (Suprsonic.ai, this template's author).

**Setup steps:**
1. Import the template and install the Suprsonic plugin when Dify asks.
2. Make a Suprsonic API key at suprsonic.ai/get-api-key?utm_source=dify&utm_medium=template&utm_campaign=competitor-watch (25 free credits once your email is confirmed).
3. Open Plugins > Suprsonic > Authorize and paste the key.
4. Choose your model in the "Write the brief" node (any chat model works).
5. Click Run: enter the competitor's name or website and a sentence about your company.
6. Share the brief with your team, or schedule the app to run weekly.

Example input: `Notion`, `We make a team wiki for engineering teams.`

## Sales Call Recording to CRM Notes and a Follow-up Email

File: `sales-call-to-crm-notes.yml` · Icon 🎧 · Categories: sales, operations

**Overview:** [Dify Business Spotlight] Turns a recorded sales or discovery call into CRM-ready notes: needs and
objections in the buyer's own words, budget and timeline, decision makers, next steps and the deal stage, plus a
follow-up email draft. Takes a link to an MP3, MP4 or WAV file or a YouTube video and transcribes it with who spoke
when. One Suprsonic key runs it, at 3 credits a recording (Suprsonic.ai, this template's author).

**Setup steps:**
1. Import the template and install the Suprsonic plugin when Dify asks.
2. Make a Suprsonic API key at suprsonic.ai/get-api-key?utm_source=dify&utm_medium=template&utm_campaign=call-notes (25 free credits once your email is confirmed).
3. Open Plugins > Suprsonic > Authorize and paste the key.
4. Choose your model in the "Write CRM notes and the follow-up" node (any chat model works).
5. Click Run: paste the recording's link and a sentence about what you sell.
6. Paste the notes into your CRM and send the follow-up.

Example input: `https://dpgr.am/spacewalk.wav` (a 25-second public sample), `Training programs for astronaut candidates.`

## YouTube & Podcast to Executive Brief, Voice Digest & Cover Image

File: `youtube-podcast-to-voice-brief.yml` · Icon 🎙️ · Categories: marketing, media

**Overview:** Transcribes any YouTube video or podcast audio URL with speaker labels, turns it into a concise 100-word spoken executive digest, generates an MP3 voiceover via Text to Speech, and creates a matching 16:9 cover image. Built for AI content studios, media agencies, and newsletter teams who want transcription, voice, and images on one Suprsonic API key and one credit balance.

**Setup steps:**
1. Import `youtube-podcast-to-voice-brief.yml` in Dify Studio (**Create app > Import DSL file**) and install the Suprsonic plugin when prompted.
2. Create a Suprsonic API key at suprsonic.ai/get-api-key?utm_source=dify&utm_medium=template&utm_campaign=youtube-voice-brief (25 free credits once your email is confirmed).
3. Open **Plugins > Suprsonic > Authorize** and paste your key.
4. Pick your preferred chat model in the "Write executive brief and spoken script" node.
5. Click **Run** with a YouTube or audio URL and target audience.

Example input: `https://dpgr.am/spacewalk.wav`, `AI automation agency founders`

## B2B Account Research: Company Data, Tech Stack & Verified Email

File: `b2b-account-research-and-email-verify.yml` · Icon 🔍 · Categories: sales, operations

**Overview:** Enriches any B2B domain with firmographics, inspects its live tech stack and DNS/WHOIS records, locates and verifies a decision-maker's work email, and writes a tailored account brief with two concrete outreach angles. Replaces Clearbit/People Data Labs, BuiltWith, Hunter, and a separate email verifier behind one Suprsonic API key.

**Setup steps:**
1. Import `b2b-account-research-and-email-verify.yml` in Dify Studio (**Create app > Import DSL file**) and install the Suprsonic plugin when prompted.
2. Create a Suprsonic API key at suprsonic.ai/get-api-key?utm_source=dify&utm_medium=template&utm_campaign=b2b-account-research (25 free credits once your email is confirmed).
3. Open **Plugins > Suprsonic > Authorize** and paste your key.
4. Pick your preferred chat model in the "Write account research brief" node.
5. Click **Run** with a target company domain, contact name, and your offer.

Example input: `stripe.com`, `Patrick`, `Collison`, `Unified API credits replacing 4 separate web-data subscriptions.`

## December 2026 Developer Guides & Benchmarks

- [Best Unified APIs for AI Agents in 2026 (One Key)](https://suprsonic.ai/articles/best-unified-apis-for-ai-agents-in-2026-one-key)
- [How to Download YouTube, TikTok, Instagram & Facebook Videos with an API (2026)](https://suprsonic.ai/articles/how-to-download-youtube-tiktok-facebook-videos-api-2026)
- [How to Scrape JavaScript & Anti-Bot Websites to Markdown with an API (2026)](https://suprsonic.ai/articles/how-to-scrape-javascript-websites-to-markdown-api-2026)
- [How to Verify Emails in Real Time & Bulk with a Pay-As-You-Go API (2026)](https://suprsonic.ai/articles/how-to-verify-emails-with-pay-as-you-go-api-2026)
- [How to Screenshot Anti-Bot Protected Websites with an API (2026)](https://suprsonic.ai/articles/how-to-screenshot-anti-bot-protected-websites-api-2026)
- [How to Search Google SERPs, News & Maps Places with a Pay-As-You-Go API (2026)](https://suprsonic.ai/articles/how-to-search-google-serps-and-maps-with-api-2026)
