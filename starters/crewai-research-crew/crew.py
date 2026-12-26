"""CrewAI multi-agent research and B2B lead enrichment crew using Suprsonic."""

import os
from crewai import Agent, Crew, Task
from suprsonic.integrations.crewai import suprsonic_crewai_tools

def main() -> None:
    if not os.environ.get("SUPRSONIC_API_KEY"):
        raise SystemExit("Set SUPRSONIC_API_KEY (25 free credits at https://suprsonic.ai/get-api-key)")
    researcher = Agent(
        role="Web & Company Intelligence Analyst",
        goal="Gather fresh web facts, pricing details, and enriched company metadata",
        backstory="You verify every claim using live web search, Markdown scraping, and domain enrichment.",
        tools=suprsonic_crewai_tools(["search", "scrape", "companies", "verify_email"]),
    )
    task = Task(
        description="Enrich vercel.com, scrape their pricing page, and produce a concise 3-bullet brief.",
        expected_output="Structured company profile and 3 sourced bullet points.",
        agent=researcher,
    )
    output = Crew(agents=[researcher], tasks=[task]).kickoff()
    print(output)

if __name__ == "__main__":
    main()
