"""Reproducible live latency and pricing benchmark runner against https://suprsonic.ai."""
import json
import os
import statistics
import sys
import time
import urllib.request

API_KEY = os.environ.get("SUPRSONIC_API_KEY", "").strip()
BASE_URL = os.environ.get("SUPRSONIC_BASE_URL", "https://suprsonic.ai").rstrip("/")

CASES = [
    ("fast_scrape", "/v1/scrape", {"url": "https://example.com", "mode": "fast"}, 1.00, 16.00),
    ("google_serp", "/v1/search", {"query": "unified api for ai agents", "mode": "serp", "num_results": 5}, 3.00, 15.00),
    ("google_maps", "/v1/search", {"query": "AI automation agency Austin TX", "mode": "serp", "vertical": "maps"}, 6.00, 17.00),
    ("site_intel", "/v1/sites/intel", {"domain": "suprsonic.ai"}, 2.00, 14.90),
    ("email_verify", "/v1/emails/verify", {"email": "support@suprsonic.ai"}, 6.00, 9.90),
]


def bench_one(path: str, payload: dict, runs: int = 3) -> list[int]:
    times = []
    for _ in range(runs):
        t0 = time.perf_counter()
        req = urllib.request.Request(
            f"{BASE_URL}{path}",
            data=json.dumps(payload).encode(),
            headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as r:
            _ = json.loads(r.read().decode())
            times.append(int((time.perf_counter() - t0) * 1000))
    return times


if __name__ == "__main__":
    if not API_KEY:
        print("Set SUPRSONIC_API_KEY (100 free credits at https://suprsonic.ai/app/api)", file=sys.stderr)
        sys.exit(1)
    summary = []
    for name, path, payload, ss_rate, inc_rate in CASES:
        lat = bench_one(path, payload, runs=2)
        summary.append({
            "capability": name,
            "path": path,
            "median_ms": int(statistics.median(lat)),
            "suprsonic_per_1k_usd": ss_rate,
            "incumbent_per_1k_usd": inc_rate,
            "savings_pct": round((1 - ss_rate / inc_rate) * 100, 1),
        })
    print(json.dumps({"base_url": BASE_URL, "results": summary}, indent=2))
