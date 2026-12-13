"""CrewAI custom tools backed by Suprsonic unified API."""
import os
from crewai.tools import BaseTool
from suprsonic import Suprsonic

client = Suprsonic(api_key=os.environ.get("SUPRSONIC_API_KEY", ""))


class SuprsonicSearchTool(BaseTool):
    name: str = "suprsonic_google_search"
    description: str = "Search Google SERP via Suprsonic and return top organic URLs and snippets."

    def _run(self, query: str) -> str:
        res = client.search.google(query=query, num_results=5)
        rows = [f"- {r.get('title')} ({r.get('url')})" for r in (res.get("organic_results") or [])[:5]]
        return "\n".join(rows) or "No results"


class SuprsonicScrapeTool(BaseTool):
    name: str = "suprsonic_fast_scrape"
    description: str = "Fetch clean markdown from any URL via Suprsonic."

    def _run(self, url: str) -> str:
        res = client.scrape.fast(url=url)
        return (res.get("markdown") or res.get("text") or "")[:2000]


class SuprsonicEmailVerifyTool(BaseTool):
    name: str = "suprsonic_email_verify"
    description: str = "Verify deliverability of a business email address live via Suprsonic."

    def _run(self, email: str) -> str:
        res = client.enrichment.email_verify(email=email)
        return f"status={res.get('status')} sub_status={res.get('sub_status')}"


if __name__ == "__main__":
    print("Loaded CrewAI tools:", SuprsonicSearchTool().name, SuprsonicScrapeTool().name, SuprsonicEmailVerifyTool().name)
