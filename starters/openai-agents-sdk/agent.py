"""OpenAI Agents SDK starter with Suprsonic multi-tool API."""

import asyncio
import os
from agents import Agent, Runner
from openai_agents_suprsonic import suprsonic_tools

async def main() -> None:
    if not os.environ.get("SUPRSONIC_API_KEY"):
        raise SystemExit("Set SUPRSONIC_API_KEY (25 free credits at https://suprsonic.ai/get-api-key)")
    agent = Agent(
        name="Suprsonic Research & Enrichment Agent",
        instructions="Use Suprsonic tools to search the live web, scrape pages to Markdown, and enrich company domains.",
        tools=suprsonic_tools(["search", "scrape", "enrich_company", "verify_email"]),
    )
    result = await Runner.run(agent, "Enrich linear.app and summarize its current pricing tiers.")
    print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())
