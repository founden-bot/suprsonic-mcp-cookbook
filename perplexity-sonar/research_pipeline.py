"""Deterministic web research pipeline: Suprsonic raw Google SERP + anti-bot Markdown scrape -> Perplexity Sonar synthesis."""

from __future__ import annotations

import os
import sys
from openai import OpenAI
from suprsonic import Suprsonic


def run(query: str) -> str:
    sup = Suprsonic(api_key=os.environ["SUPRSONIC_API_KEY"])
    pplx = OpenAI(
        api_key=os.environ["PERPLEXITY_API_KEY"],
        base_url="https://api.perplexity.ai",
    )

    # 1. Raw Google SERP results ($3/1k on balance, 0 credits on failure)
    serp = sup.search(query=query, mode="serp", num_results=5)
    hits = (serp.get("data") or {}).get("results") or []

    # 2. Full JS-rendered Markdown from the top 2 results ($1-$5/1k on balance)
    sources = []
    for hit in hits[:2]:
        url = hit.get("url") or hit.get("link")
        if not url:
            continue
        page = sup.scrape(url=url, output="markdown")
        md = ((page.get("data") or {}).get("markdown") or "")[:4000]
        sources.append(f"URL: {url}\nTITLE: {hit.get('title', '')}\nCONTENT:\n{md}")

    evidence = "\n\n---\n\n".join(sources)
    completion = pplx.chat.completions.create(
        model="sonar",
        messages=[
            {
                "role": "system",
                "content": "Answer concisely using ONLY the provided scraped primary sources and cite exact URLs.",
            },
            {
                "role": "user",
                "content": f"Query: {query}\n\nPrimary Sources:\n{evidence}",
            },
        ],
    )
    return completion.choices[0].message.content or ""


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]).strip() or "unified api for video download and web scraping"
    print(run(q))
