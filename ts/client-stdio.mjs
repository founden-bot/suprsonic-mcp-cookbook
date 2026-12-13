// Launch Suprsonic's official npm MCP server (suprsonic-mcp@0.3.5) over stdio
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";

const apiKey = (process.env.SUPRSONIC_API_KEY || "").trim();
if (!apiKey) {
  console.error("Set SUPRSONIC_API_KEY (25 free credits: https://suprsonic.ai/get-api-key)");
  process.exit(1);
}

const transport = new StdioClientTransport({
  command: "npx",
  args: ["-y", "suprsonic-mcp"],
  env: { ...process.env, SUPRSONIC_API_KEY: apiKey },
});

const client = new Client({ name: "suprsonic-mcp-stdio-example", version: "0.1.0" });
await client.connect(transport);
const { tools } = await client.listTools();
console.log("Local stdio MCP tools:", tools.map((t) => t.name).join(", "));
await client.close();
