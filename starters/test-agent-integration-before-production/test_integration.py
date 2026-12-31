"""End-to-end local HTTP test + optional 0-credit live validation for Suprsonic."""
import os
import sys
import httpx
from suprsonic import Suprsonic
from suprsonic.testing.server import video_server

VIDEO_URL = os.environ.get("VIDEO_URL", "https://www.youtube.com/watch?v=jNQXAC9IVRw")


def run_local_http_tests() -> None:
    # 1. Happy path: start -> poll -> single simulated credit charge -> unauthenticated MP4 fetch
    with video_server("done") as base_url:
        with Suprsonic("simulated", base_url=base_url, transport=httpx.HTTPTransport(trust_env=False)) as api:
            res = api.video_download("https://source.invalid/demo", background=True, wait=True, poll_interval=0).raise_for_status()
            assert res.credits_used == 3
            dl_url = res.data["download_url"]
            file_resp = httpx.get(dl_url, trust_env=False)
            assert file_resp.status_code == 200 and file_resp.content[4:8] == b"ftyp"

    # 2. Private source refusal (HTTP 422, 0 credits)
    with video_server("video_private") as base_url:
        with Suprsonic("simulated", base_url=base_url, transport=httpx.HTTPTransport(trust_env=False)) as api:
            res = api.video_download("https://source.invalid/demo", background=True, wait=True, poll_interval=0)
            assert not res.success and res.error["status"] == 422 and res.error["code"] == "video_private"
            assert res.credits_used == 0

    # 3. Insufficient credits refusal (HTTP 402, 0 credits)
    with video_server("insufficient_credits") as base_url:
        with Suprsonic("simulated", base_url=base_url, transport=httpx.HTTPTransport(trust_env=False)) as api:
            res = api.video_download("https://source.invalid/demo", background=True, wait=True, poll_interval=0)
            assert not res.success and res.error["status"] == 402
            assert res.credits_used == 0

    print("Local loopback HTTP tests passed (done, video_private 422, insufficient_credits 402). 0 credits spent.")


def run_live_validation_if_key_present() -> None:
    if not os.environ.get("SUPRSONIC_API_KEY"):
        print("Skipping live /v1/agent/validate check (set SUPRSONIC_API_KEY to run for 0 credits).")
        return
    with Suprsonic(max_credits=3, max_cost_usd=0) as api:
        typo = api.validate("video-download", url=VIDEO_URL, backgrond=True)
        assert not typo.success and typo.credits_used == 0
        ok = api.validate("video-download", url=VIDEO_URL, background=True).raise_for_status()
        assert ok.credits_used == 0 and ok.data["validated"] is True and ok.data["executed"] is False
        print(f"Live /v1/agent/validate passed (0 credits). Status: {ok.data['funding']['status']}")


if __name__ == "__main__":
    run_local_http_tests()
    run_live_validation_if_key_present()
    sys.exit(0)
