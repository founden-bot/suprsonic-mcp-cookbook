# Importable Make.com Scenario Blueprints for Suprsonic

Import either blueprint JSON directly into Make.com (`Scenarios -> Create a new scenario -> More (...) -> Import Blueprint`) and paste your `SUPRSONIC_API_KEY` (`omk_...`).

1. **`video-ad-breakdown-to-sheets.json`**: Accepts a TikTok, Instagram Reels, YouTube, or Facebook video ad URL via webhook, runs `POST https://suprsonic.ai/v1/video/ad-breakdown` to extract the hook, script, pacing, and scene storyboard, and returns structured JSON for Sheets/Notion/Slack.
2. **`google-maps-leads-enrichment.json`**: Queries Google Maps via `POST https://suprsonic.ai/v1/search` (`vertical: "maps"`), enriches each business domain via `POST https://suprsonic.ai/v1/companies`, and verifies candidate work emails via `POST https://suprsonic.ai/v1/email-verify`.

- **Free API key (25 credits, no card):** [suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key?utm_source=github&utm_medium=make-blueprints)
- **Official Make.com playbook:** [suprsonic.ai/integrations/make](https://suprsonic.ai/integrations/make?utm_source=github&utm_medium=make-blueprints)
- **Non-expiring packs & volume balances:** [$9 Starter Pack (500 cr)](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=github&utm_medium=make-blueprints) | [$290 Pro Annual Pass (24,000 cr)](https://suprsonic.ai/get-api-key?buy_pack=annual_pro_290&utm_source=github&utm_medium=make-blueprints)
