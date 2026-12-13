"""Python MCP client calling Suprsonic's hosted Streamable HTTP server."""

from __future__ import annotations

import asyncio
import json
import os

import httpx

MCP_URL = "https://suprsonic.ai/v1/mcp"


async def main() -> None:
    api_key = os.environ.get("SUPRSONIC_API_KEY", "").strip()
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": "suprsonic-mcp-cookbook/0.1.0",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    async with httpx.AsyncClient(timeout=30.0) as client:
        r = await client.post(
            MCP_URL,
            headers=headers,
            json={"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}},
        )
        r.raise_for_status()
        print("Hosted MCP tools/list response preview:")
        print(r.text[:1000])

        if api_key:
            call = await client.post(
                MCP_URL,
                headers=headers,
                json={
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/call",
                    "params": {
                        "name": "scrape",
                        "arguments": {"url": "https://example.com", "mode": "fast"},
                    },
                },
            )
            call.raise_for_status()
            print("Live scrape tool call preview:")
            print(call.text[:1000])


if __name__ == "__main__":
    asyncio.run(main())
