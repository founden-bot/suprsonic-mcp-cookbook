# n8n Workflow Templates for Suprsonic

Import either JSON file directly into n8n (Cloud or self-hosted) and set an HTTP Header Auth credential (`Authorization: Bearer omk_your_key`), or install the verified community node `n8n-nodes-suprsonic` (`npm install n8n-nodes-suprsonic`).

- `ai-agent-web-research-scrape.json`: Search Google via `/v1/search/web` and scrape the top result to clean Markdown via `/v1/scrape`.
- `b2b-company-email-enrichment.json`: Webhook-triggered company enrichment (`/v1/companies/find`) and SMTP email verification (`/v1/emails/verify`).
- More n8n, Make, Zapier, Activepieces, and Flowise templates: [founden-bot/n8n-suprsonic-workflows](https://github.com/founden-bot/n8n-suprsonic-workflows)
- Verified n8n node docs: [suprsonic.ai/integrations/n8n](https://suprsonic.ai/integrations/n8n)
