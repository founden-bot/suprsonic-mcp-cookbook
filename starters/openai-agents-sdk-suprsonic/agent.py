"""OpenAI Agents SDK function tools backed by Suprsonic."""
import os
from agents import Agent, function_tool
from suprsonic import Suprsonic

client = Suprsonic(api_key=os.environ.get("SUPRSONIC_API_KEY", ""))


@function_tool
def web_search(query: str) -> dict:
    """Run a Google SERP search via Suprsonic."""
    return client.search.google(query=query, num_results=5)


@function_tool
def scrape_page(url: str) -> dict:
    """Scrape clean markdown from a URL via Suprsonic."""
    return client.scrape.fast(url=url)


@function_tool
def verify_email(email: str) -> dict:
    """Verify whether a business email is deliverable via Suprsonic."""
    return client.enrichment.email_verify(email=email)


research_agent = Agent(
    name="Suprsonic Research Agent",
    instructions="Search the web, inspect company sites, and verify contact emails before reporting.",
    tools=[web_search, scrape_page, verify_email],
)

if __name__ == "__main__":
    print("Initialized OpenAI Agent with tools:", [t.name for t in research_agent.tools])
