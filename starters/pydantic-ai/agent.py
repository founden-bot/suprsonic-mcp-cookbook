"""PydanticAI starter connected directly to Suprsonic hosted Streamable HTTP MCP."""

import asyncio
import os
from pydantic import BaseModel
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServerStreamableHTTP

class CompanyBrief(BaseModel):
    domain: str
    summary: str
    pricing_model: str

async def main() -> None:
    api_key = os.environ.get("SUPRSONIC_API_KEY")
    if not api_key:
        raise SystemExit("Set SUPRSONIC_API_KEY (25 free credits at https://suprsonic.ai/get-api-key)")
    mcp = MCPServerStreamableHTTP(
        "https://suprsonic.ai/v1/mcp",
        headers={"Authorization": f"Bearer {api_key}"},
    )
    agent = Agent(
        "anthropic:claude-sonnet-4-5",
        output_type=CompanyBrief,
        toolsets=[mcp],
        instructions="Research the domain using Suprsonic MCP tools and return a grounded CompanyBrief.",
    )
    async with agent.run_mcp_servers():
        res = await agent.run("Research linear.app and return a CompanyBrief.")
        print(res.output.model_dump_json(indent=2))

if __name__ == "__main__":
    asyncio.run(main())
