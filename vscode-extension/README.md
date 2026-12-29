# Suprsonic for VS Code, Cursor & Windsurf

Connect **Suprsonic's hosted MCP server (28 AI agent tools)** to GitHub Copilot Agent Mode, Cursor, and Windsurf with one click, and run live web scraping, YouTube/TikTok transcripts, Google SERP search, company enrichment, email verification, and domain intel directly from the Command Palette.

## Features

- **Native VS Code MCP Server Provider (`suprsonic.mcpProvider`)**: Registers `https://suprsonic.ai/v1/mcp` (or focused profiles: `video`, `web`, `enrich`, `voice`) for GitHub Copilot Agent Mode with zero local server setup.
- **1-Click Workspace MCP Config**: Run **Suprsonic: Configure MCP Server** to write `.vscode/mcp.json` or `.cursor/mcp.json` without overwriting your other MCP servers.
- **1-Click Browser Sign-In (25 Free Credits, No Card)**: Run **Suprsonic: Sign In** to authenticate via RFC 8628 device flow. Keys are stored in VS Code `SecretStorage` and mirrored to `~/.config/suprsonic/key` so the Suprsonic CLI, Python SDK, and Docker containers share one login.
- **7 Built-In Editor Commands**:
  - `Suprsonic: Scrape URL to Markdown`
  - `Suprsonic: Get Video Transcript (YouTube / TikTok)`
  - `Suprsonic: Google Search (SERP)`
  - `Suprsonic: Enrich Company by Domain`
  - `Suprsonic: Verify Email Address`
  - `Suprsonic: Inspect Site Tech Stack & DNS`
  - `Suprsonic: Check Account & Credits`

## Quick Start

1. Install from the [Visual Studio Marketplace](https://marketplace.visualstudio.com/items?itemName=suprsonic.suprsonic-mcp) (`code --install-extension suprsonic.suprsonic-mcp`), or install the `.vsix` in Cursor or Windsurf.
2. Open the Command Palette (`Cmd+Shift+P` / `Ctrl+Shift+P`) and run **Suprsonic: Sign In (25 Free Credits)**.
3. Start using Suprsonic tools in Copilot Agent Mode, or run **Suprsonic: Configure MCP Server** to write `.vscode/mcp.json` / `.cursor/mcp.json`.

## Pricing

- **Free start**: 25 free credits on email confirmation, no card required.
- **7-day Pro Trial**: 300 credits free for 7 days ($0 today, then $29/mo for 2,000 credits) at [suprsonic.ai/app/subscription?plan=pro](https://suprsonic.ai/app/subscription?plan=pro&screen_hint=signup&sent_by=vscode_readme).
- **One-time Credit Packs**: [500 credits valid for 12 months for $9](https://suprsonic.ai/get-api-key?buy_pack=starter_500&sent_by=vscode_readme) or [24,000 credits Pro Annual Pass for $290](https://suprsonic.ai/get-api-key?buy_pack=annual_pro_290&sent_by=vscode_readme).
- **$0 on failed calls**: You are only charged when a call succeeds.

## Documentation & Support

- Extension guide: https://suprsonic.ai/vscode
- Hosted MCP docs: https://suprsonic.ai/mcp
- Source & issues: https://github.com/founden-bot/suprsonic-mcp-cookbook
- Support: support@suprsonic.ai
