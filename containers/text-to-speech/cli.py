#!/usr/bin/env python3
import argparse
import base64
import csv
import io
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Optional

DEFAULT_BASE_URL = "https://suprsonic.ai"
VERSION = "0.1.0"


def saved_key() -> str:
    root = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    try:
        return Path(root, "suprsonic", "key").read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def require_key(tool_slug: str, starter: str, cli_key: Optional[str] = None) -> str:
    key = (cli_key or os.environ.get("SUPRSONIC_API_KEY") or saved_key()).strip()
    if not key:
        print(
            f"Error: SUPRSONIC_API_KEY is not set (and no saved key in ~/.config/suprsonic/key).\n"
            f"Get 25 free credits (no card, Docker tab prefilled):\n"
            f"  https://suprsonic.ai/get-api-key?starter={starter}&lang=docker&utm_source={tool_slug}&utm_medium=docker\n"
            f"Or sign in from any terminal: uvx suprsonic login\n"
            f"Packs & plans: $9 Starter Pack (500 cr) https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source={tool_slug}&utm_medium=docker | "
            f"Pro $29/mo (7-day / 300-cr free trial) https://suprsonic.ai/app/subscription?plan=pro&sent_by=api_dashboard&screen_hint=signup | "
            f"$290 Annual Pass (24,000 cr) https://suprsonic.ai/get-api-key?buy_pack=annual_pro_290&utm_source={tool_slug}&utm_medium=docker",
            file=sys.stderr,
        )
        raise SystemExit(2)
    return key


def post_json(path: str, payload: dict[str, Any], api_key: str, ua: str, base_url: str = DEFAULT_BASE_URL) -> Any:
    url = base_url.rstrip("/") + path
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": ua,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(f"HTTP {exc.code} from {url}: {body[:600]}", file=sys.stderr)
        raise SystemExit(1)


def main() -> int:
    p = argparse.ArgumentParser(
        prog="text-to-speech",
        description="Cloud Text-to-Speech (TTS) CLI with Deepgram Aura + ElevenLabs automatic failover (zero GPU; 0 credits on failed calls).",
    )
    p.add_argument("text", help="Text to synthesize into speech (or @path/to/script.txt)")
    p.add_argument("-o", "--output", default="speech.mp3", help="Output audio file path (default: speech.mp3)")
    p.add_argument("--voice-model", default=None, help="Voice model (e.g. aura-asteria-en, aura-2-thalia-en)")
    p.add_argument("--voice-id", default=None, help="Optional ElevenLabs voice ID")
    p.add_argument("--provider", default=None, choices=["deepgram", "elevenlabs"], help="Optional preferred TTS provider")
    p.add_argument("--encoding", default="mp3", choices=["mp3", "linear16", "mulaw", "alaw", "flac", "opus"], help="Audio encoding (default: mp3)")
    p.add_argument("--api-key", default=None, help="Suprsonic API key (or set SUPRSONIC_API_KEY)")
    p.add_argument("--base-url", default=os.environ.get("SUPRSONIC_BASE_URL", DEFAULT_BASE_URL))
    args = p.parse_args()

    key = require_key("text-to-speech", "tts", args.api_key)
    txt = Path(args.text[1:]).read_text(encoding="utf-8") if args.text.startswith("@") else args.text
    payload: dict[str, Any] = {"text": txt, "encoding": args.encoding}
    if args.voice_model:
        payload["voice_model"] = args.voice_model
    if args.voice_id:
        payload["voice_id"] = args.voice_id
    if args.provider:
        payload["provider"] = args.provider

    res = post_json("/v1/speech/synthesize", payload, key, f"suprsonic-docker-text-to-speech/{VERSION}", args.base_url)
    data = res.get("data") or {}
    b64 = data.get("audio_base64") or data.get("audio")
    if b64:
        out_path = Path(args.output)
        out_path.write_bytes(base64.b64decode(b64))
        print(json.dumps({"saved": str(out_path), "bytes": out_path.stat().st_size, "provider": (res.get("metadata") or {}).get("provider_used")}))
    else:
        print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
