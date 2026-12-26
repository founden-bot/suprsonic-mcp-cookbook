#!/usr/bin/env python3
"""Zero-dependency MCP stdio bridge to Suprsonic focused Streamable HTTP MCP servers."""
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

MCP_URL = os.environ.get("SUPRSONIC_MCP_URL", "https://suprsonic.ai/v1/mcp")
SERVER_SLUG = os.environ.get("SUPRSONIC_MCP_SLUG", "mcp")
VERSION = "0.3.9"
USER_AGENT = f"suprsonic-docker-mcp-{SERVER_SLUG}/{VERSION}"


def _read_api_key() -> str:
    env_key = (os.environ.get("SUPRSONIC_API_KEY") or "").strip()
    if env_key:
        return env_key
    root = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    try:
        return Path(root, "suprsonic", "key").read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def _parse_response(raw: str) -> list[dict]:
    text = raw.strip()
    if not text:
        return []
    if text.startswith("{"):
        return [json.loads(text)]
    out: list[dict] = []
    for line in text.splitlines():
        if line.startswith("data:"):
            payload = line[5:].strip()
            if payload and payload != "[DONE]":
                out.append(json.loads(payload))
    return out


def _forward(req_obj: dict) -> list[dict]:
    method = req_obj.get("method", "")
    req_id = req_obj.get("id")
    api_key = _read_api_key()

    if method == "tools/call" and not api_key:
        return [{
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "isError": True,
                "content": [{
                    "type": "text",
                    "text": (
                        "SUPRSONIC_API_KEY is not set. Get 25 free credits (no card required): "
                        f"https://suprsonic.ai/get-api-key?lang=docker&utm_source={SERVER_SLUG}-mcp-server&utm_medium=dockerhub "
                        "or run `uvx suprsonic login`."
                    ),
                }],
            },
        }]

    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": USER_AGENT,
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    data = json.dumps(req_obj).encode("utf-8")
    req = urllib.request.Request(MCP_URL, data=data, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return _parse_response(raw)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        try:
            parsed = _parse_response(body)
            if parsed:
                return parsed
        except Exception:
            pass
        return [{
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32000, "message": f"HTTP {exc.code}: {body[:400]}"},
        }]
    except Exception as exc:
        return [{
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32000, "message": f"Upstream error: {exc}"},
        }]


def main() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(msg, dict):
            continue
        # JSON-RPC notifications have no id and expect no response
        if "id" not in msg or msg.get("id") is None:
            continue
        for resp in _forward(msg):
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
