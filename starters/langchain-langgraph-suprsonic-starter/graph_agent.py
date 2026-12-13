"""Runnable LangGraph StateGraph research + verify workflow on Suprsonic."""
import os
import sys
from typing import TypedDict
from langgraph.graph import StateGraph, END
from suprsonic import Suprsonic


class ResearchState(TypedDict):
    query: str
    top_url: str
    markdown_excerpt: str
    verified_email: dict


client = Suprsonic(api_key=os.environ["SUPRSONIC_API_KEY"])


def search_node(state: ResearchState) -> dict:
    res = client.search.google(query=state["query"], num_results=5)
    organic = (res.get("organic_results") or [{}])
    return {"top_url": organic[0].get("url", "https://suprsonic.ai")}


def scrape_node(state: ResearchState) -> dict:
    res = client.scrape.fast(url=state["top_url"])
    md = (res.get("markdown") or res.get("text") or "")[:1200]
    return {"markdown_excerpt": md}


def verify_node(state: ResearchState) -> dict:
    domain = state["top_url"].split("//")[-1].split("/")[0].replace("www.", "")
    res = client.enrichment.email_verify(email=f"hello@{domain}")
    return {"verified_email": res}


workflow = StateGraph(ResearchState)
workflow.add_node("search", search_node)
workflow.add_node("scrape", scrape_node)
workflow.add_node("verify", verify_node)
workflow.set_entry_point("search")
workflow.add_edge("search", "scrape")
workflow.add_edge("scrape", "verify")
workflow.add_edge("verify", END)
app = workflow.compile()

if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "AI automation agency Austin"
    out = app.invoke({"query": q, "top_url": "", "markdown_excerpt": "", "verified_email": {}})
    print("Top URL:", out["top_url"])
    print("Verify:", out["verified_email"])
    print("Excerpt:", out["markdown_excerpt"][:300])
