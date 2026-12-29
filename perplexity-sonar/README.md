# Perplexity Sonar + Suprsonic Cookbook

Pair **Perplexity Sonar** (`sonar` / `sonar-pro`) synthesis with **Suprsonic** deterministic web data, raw Google SERP/Maps JSON, anti-bot Markdown scraping, YouTube/TikTok transcripts, live website screenshots, and B2B enrichment behind one API key.

- Full Perplexity developer brief: https://suprsonic.ai/briefs/perplexity
- Try 14 Suprsonic APIs live with zero login: https://suprsonic.ai/apis/search | https://suprsonic.ai/apis/scrape | https://suprsonic.ai/apis/video-download | https://suprsonic.ai/apis/screenshot | https://suprsonic.ai/apis/tts
- Pricing: 25 free credits on signup (no card), $9 Starter Pack (500 credits, valid for 12 months), $29/mo Pro (7-day free trial), or $290 Pro Annual Pass (24,000 credits). Failed calls cost 0 credits.

## Why pair Perplexity Sonar with Suprsonic?

Perplexity Sonar returns cited prose summaries, not raw SERP rankings, full-page JS-rendered Markdown, YouTube/TikTok captions, or verified work emails. Use Suprsonic as your deterministic grounding and extraction layer, then pass verified evidence to Sonar (or any LLM).

## Quickstart (Python)

```bash
pip install suprsonic openai
export SUPRSONIC_API_KEY="omk_..."
export PERPLEXITY_API_KEY="pplx-..."
python research_pipeline.py "best unified scraping apis 2027"
```
