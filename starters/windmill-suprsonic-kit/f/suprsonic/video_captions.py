import json
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def main(suprsonic: dict, url: str, include_captions: bool = True):
    """Fetch video metadata and captions from YouTube or TikTok via Suprsonic (failed calls cost 0 credits)."""
    req = Request(
        "https://suprsonic.ai/v1/video/info",
        data=json.dumps({"url": url, "include_captions": include_captions}).encode(),
        headers={
            "Authorization": f"Bearer {suprsonic['api_key']}",
            "Content-Type": "application/json",
            "User-Agent": "suprsonic-windmill/1.0",
        },
    )
    try:
        with urlopen(req, timeout=45) as resp:
            payload = json.loads(resp.read())
    except HTTPError as err:
        body = json.loads(err.read().decode("utf-8", "replace"))
        err_obj = body.get("error") or {}
        pay = f" Top up: {err_obj['payment_url']}" if err_obj.get("payment_url") else ""
        raise RuntimeError(f"{err_obj.get('detail') or err_obj.get('title') or err}{pay}") from err
    if not payload.get("success"):
        raise RuntimeError(str(payload.get("error") or "Request failed"))
    return payload["data"]
