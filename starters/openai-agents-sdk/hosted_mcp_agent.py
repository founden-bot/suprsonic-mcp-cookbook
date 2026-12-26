"""OpenAI Agents SDK starter connecting directly to Suprsonic hosted Streamable HTTP MCP."""

import asyncio
import os
from agents import Agent, Runner
from agents.mcp import MCPServerStreamableHttp

async def main() -> None:
    api_key = os.environ.get("SUPRSONIC_API_KEY")
    if not api_key:
        raise SystemExit("Set SUPRSONIC_API_KEY (25 free credits at https://suprsonic.ai/get-api-key)")
    async with MCPServerStreamableHttp(
        name="Suprsonic Web MCP",
        params={
            "url": "https://suprsonic.ai/v1/mcp/web",
            "headers": {"Authorization": f"Bearer {api_key}"},
        },
    ) as server:
        agent = Agent(
            name="Suprsonic Hosted MCP Agent",
            instructions="Search and scrape live pages using Suprsonic MCP tools.",
            mcp_servers=[server],
        )
        result = await Runner.run(agent, "Find the latest release notes for openai-agents on GitHub.")
        print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())
