# Claude Code, Cursor & Claude Desktop + Suprsonic MCP Starter

Drop-in configuration for connecting Claude Code, Cursor, Windsurf, Cline, and Claude Desktop to all 25+ Suprsonic web, search, media, voice, and B2B enrichment tools via Hosted Remote MCP (`https://suprsonic.ai/mcp`) or local stdio (`npx -y suprsonic-mcp`).

## Option 1: Hosted Remote MCP (Zero Local Install)
See `mcp-remote.json`:
```json
{
  "mcpServers": {
    "suprsonic": {
      "url": "https://suprsonic.ai/mcp",
      "headers": {
        "X-API-Key": "YOUR_SUPRSONIC_API_KEY"
      }
    }
  }
}
```

## Option 2: Local stdio via npx (`suprsonic-mcp` v0.3.5)
See `mcp-stdio.json`:
```json
{
  "mcpServers": {
    "suprsonic": {
      "command": "npx",
      "args": ["-y", "suprsonic-mcp"],
      "env": {
        "SUPRSONIC_API_KEY": "YOUR_SUPRSONIC_API_KEY"
      }
    }
  }
}
```

## Verify Connection
```bash
curl -s https://suprsonic.ai/llms.txt | head -n 20
```
