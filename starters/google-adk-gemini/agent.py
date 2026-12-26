"""Google ADK + Gemini LlmAgent starter with Suprsonic tools."""

import os
from google.adk.agents import LlmAgent
from google_adk_suprsonic import suprsonic_tools

if not os.environ.get("SUPRSONIC_API_KEY"):
    raise SystemExit("Set SUPRSONIC_API_KEY (25 free credits at https://suprsonic.ai/get-api-key)")

root_agent = LlmAgent(
    name="suprsonic_research_agent",
    model="gemini-2.5-flash",
    instruction="Search the web, scrape pages to Markdown, enrich company domains, and verify work emails.",
    tools=suprsonic_tools(["search", "scrape", "enrich_company", "verify_email"]),
)
