// Connect to Suprsonic's hosted Streamable HTTP MCP server (https://suprsonic.ai/v1/mcp)
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StreamableHTTPClientTransport } from "@modelcontextprotocol/sdk/client/streamableHttp.js";

const apiKey = (process.env.SUPRSONIC_API_KEY || "").trim();
if (!apiKey) {
  console.error("Set SUPRSONIC_API_KEY (25 free credits: https://suprsonic.ai/get-api-key)");
  process.exit(1);
}

const transport = new StreamableHTTPClientTransport(new URL("https://suprsonic.ai/v1/mcp"), {
  requestInit: {
    headers: {
      Authorization: `Bearer ${apiKey}`,
      "User-Agent": "suprsonic-mcp-cookbook/0.1.0",
    },
  },
});

const client = new Client({ name: "suprsonic-mcp-cookbook", version: "0.1.0" });
await client.connect(transport);

const { tools } = await client.listTools();
console.log(`Connected to Suprsonic Hosted MCP (${tools.length} tools available).`);

const searchRes = await client.callTool({
  name: "search",
  arguments: { query: "Model Context Protocol servers 2026", mode: "serp", num_results: 3 },
});
console.log(JSON.stringify(searchRes, null, 2).slice(0, 1200));
await client.close();
