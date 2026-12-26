#!/usr/bin/env python3
"""Cloud audio & video transcription + SRT/VTT subtitle CLI powered by Suprsonic."""
import argparse

import base64
import csv
import io
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Optional

DEFAULT_BASE_URL = "https://suprsonic.ai"
VERSION = "0.1.0"


def saved_key() -> str:
    """Read shared key saved by `uvx suprsonic login` at ~/.config/suprsonic/key."""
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
            f"Or sign in from any terminal with zero copy-paste: uvx suprsonic login\n"
            f"Production volume: $9 Starter Pack (500 cr): "
            f"https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source={tool_slug}&utm_medium=docker | "
            f"$25 Volume Balance: https://suprsonic.ai/get-api-key?buy_pack=balance_25&utm_source={tool_slug}&utm_medium=docker | "
            f"Pro ($29/mo, 7-day trial): https://suprsonic.ai/app/subscription?plan=pro&sent_by=api_dashboard&screen_hint=signup",
            file=sys.stderr,
        )
        raise SystemExit(2)
    return key


def post_json(
    endpoint: str,
    payload: dict[str, Any],
    api_key: str,
    tool_slug: str,
    *,
    base_url: str = DEFAULT_BASE_URL,
    timeout: int = 120,
) -> dict[str, Any]:
    url = f"{base_url.rstrip('/')}{endpoint}"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": f"suprsonic-{tool_slug}/{VERSION}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            body = json.loads(raw)
            topup = resp.headers.get("X-Suprsonic-Topup-Url")
            if topup:
                print(f"[Suprsonic] Low balance. Top up in 1 click (no login): {topup}", file=sys.stderr)
            return body
    except urllib.error.HTTPError as exc:
        err_raw = exc.read().decode("utf-8", errors="replace")
        try:
            err_json = json.loads(err_raw)
        except Exception:
            err_json = {}
        detail = err_json.get("detail") if isinstance(err_json, dict) else None
        msg = err_raw[:400] or f"HTTP {exc.code}"
        pay_url = None
        if isinstance(detail, dict):
            msg = detail.get("detail") or detail.get("title") or msg
            pay_url = detail.get("payment_url") or detail.get("checkout_url")
        elif isinstance(detail, str):
            msg = detail
        hdrs = exc.headers or {}
        topup = pay_url or hdrs.get("X-Suprsonic-Topup-Url")
        vol = hdrs.get("X-Suprsonic-Volume-Url")
        annual = hdrs.get("X-Suprsonic-Annual-Pass-Url")
        print(f"Error (HTTP {exc.code}): {msg}", file=sys.stderr)
        if exc.code == 402:
            if topup:
                print(f"  1-click Stripe top-up: {topup}", file=sys.stderr)
            else:
                print(f"  $9 Starter Pack: https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source={tool_slug}&utm_medium=docker&utm_campaign=out_of_credits", file=sys.stderr)
            if vol:
                print(f"  Volume balance (per-1k rates): {vol}", file=sys.stderr)
            if annual:
                print(f"  Pro Annual Pass ($290, 24k cr): {annual}", file=sys.stderr)
            print("  Pro Plan ($29/mo, 7-day free trial): https://suprsonic.ai/app/subscription?plan=pro&sent_by=api_402&screen_hint=signup", file=sys.stderr)
        raise SystemExit(1)
    except urllib.error.URLError as exc:
        print(f"Network error contacting Suprsonic: {exc.reason}", file=sys.stderr)
        raise SystemExit(1)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="audio-transcriber", description="Transcribe podcasts, MP3/WAV/M4A/MP4 files, YouTube, TikTok, or Reels with speaker diarization or SRT/VTT subtitles (no GPU required).")
    p.add_argument("audio_url", nargs="?", help="Public audio/video file URL or YouTube/TikTok/Reels/X link.")
    p.add_argument("--language", help="Spoken language code (e.g. en, es, de). Auto-detected if omitted.")
    p.add_argument("--format", choices=("text", "json", "srt", "vtt"), default="text", help="Output format: text, json, srt, or vtt (default: text).")
    p.add_argument("--no-speakers", action="store_true", help="Disable speaker diarization for text/json mode.")
    p.add_argument("--by-speaker", action="store_true", help="Include timestamped speaker-turn lines.")
    p.add_argument("-o", "--out", help="Write transcript or subtitles to this file path.")
    p.add_argument("--api-key", help="Suprsonic API key (or set SUPRSONIC_API_KEY).")
    args = p.parse_args(argv)

    if not args.audio_url:
        p.print_help(sys.stderr)
        return 2

    key = require_key("audio-transcriber", "transcription", args.api_key)
    if args.format in ("srt", "vtt"):
        payload = {"audio_url": args.audio_url, "format": args.format}
        if args.language:
            payload["language"] = args.language
        res = post_json("/v1/subtitles/generate", payload, key, "audio-transcriber", timeout=180)
        data = res.get("data") or {}
        output = data.get("subtitles") or data.get("srt") or data.get("vtt") or data.get("content") or json.dumps(data, indent=2)
    else:
        payload = {"audio_url": args.audio_url, "speaker_labels": not args.no_speakers, "by_speaker": args.by_speaker}
        if args.language:
            payload["language"] = args.language
        res = post_json("/v1/audio/transcribe", payload, key, "audio-transcriber", timeout=180)
        data = res.get("data") or {}
        if args.format == "json":
            output = json.dumps(data, indent=2, ensure_ascii=False)
        else:
            output = data.get("transcript") or data.get("text") or json.dumps(data, indent=2, ensure_ascii=False)

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(str(output), encoding="utf-8")
        print(f"Saved output to {out_path} (credits used: {res.get('credits_used', 0)})", file=sys.stderr)
    else:
        print(output)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
