# CrewAI + Suprsonic Research & Enrichment Crew

Runnable CrewAI multi-agent starter giving a Researcher, Scraper, and Verifier agent access to Suprsonic's unified search, scraping, site-intel, and live email-verify APIs under one `SUPRSONIC_API_KEY`.

## Cost Math
- 1,000 fast scrapes = 1,000 credits (~$10.87 on the $250 Growth Pack / 23,000 credits, valid for 12 months).
- 1,000 SERP lookups = 2,000 credits (~$21.74 on the $250 Growth Pack).
- Get started: https://suprsonic.ai/plans

## Run
```bash
pip install -r requirements.txt
export SUPRSONIC_API_KEY="sup_live_..."
python crew.py
```
