# Google ADK & Gemini Starter (`google-adk-suprsonic`)

Wire Google Agent Development Kit (`google-adk`) and Gemini agents to 27+ live web search, Markdown scraping, B2B company & work email enrichment, voice TTS/STT, and video download/transcript tools on one key.

## 1-Click Start (25 Free Credits, No Card)

```bash
pip install -r requirements.txt
uvx suprsonic login                     # 1-click browser login (saves ~/.config/suprsonic/key)
export GOOGLE_API_KEY=...
adk run .
```

Or pass `export SUPRSONIC_API_KEY=omk_your_key` explicitly ([get an API key](https://suprsonic.ai/get-api-key?utm_source=github&utm_medium=cookbook_google_adk)).

Prefer Docker MCP with zero API key env var? Run `docker run --rm -i -v ~/.config/suprsonic:/root/.config/suprsonic suprsonicai/mcp-server` (or `web-mcp-server`, `video-mcp-server`, `voice-mcp-server`, `enrichment-mcp-server`).

## Links & Self-Serve Pricing (Failed Calls Cost $0)

- Standalone SDK Repo (`v0.1.2`): [founden-bot/google-adk-suprsonic](https://github.com/founden-bot/google-adk-suprsonic)
- PyPI: [google-adk-suprsonic](https://pypi.org/project/google-adk-suprsonic/) | npm: `npm install google-adk-suprsonic`
- Gemini CLI Extension: [founden-bot/suprsonic-gemini-extension](https://github.com/founden-bot/suprsonic-gemini-extension)
- **Recurring Pro Plan ($29/mo, 7-day / 300-credit free trial):** [Start Pro 7-day trial](https://suprsonic.ai/app/subscription?plan=pro&sent_by=cookbook_google_adk&screen_hint=signup)
- **Prepaid Credit Packs (valid for 12 months):** [$9 Starter (500 cr)](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=github&utm_medium=cookbook_google_adk) | [$29 Developer (2,500 cr)](https://suprsonic.ai/get-api-key?buy_pack=dev_29&utm_source=github&utm_medium=cookbook_google_adk) | [$290 Pro Annual Pass (24,000 cr)](https://suprsonic.ai/get-api-key?buy_pack=annual_pro_290&utm_source=github&utm_medium=cookbook_google_adk)
