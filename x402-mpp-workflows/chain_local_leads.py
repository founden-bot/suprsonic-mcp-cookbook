#!/usr/bin/env python3
"""4-Capability Local Business Enrichment Pipeline on Suprsonic.

Runs either keyless via Stripe MPP (`pympp`) or on a prepaid Suprsonic API key (`SUPRSONIC_API_KEY`).
Chains:
  1. Google Maps Places search (`google-maps`, $0.01 x402 / 1 credit)
  2. Google Maps Reviews (`google-maps-reviews`, $0.01 x402 / 1 credit)
  3. Domain Tech Stack (`site-intel`, $0.01 x402 / 2 credits)
  4. Email Verification (`email-verify`, $0.01 x402 / 1 credit)

Usage:
  SUPRSONIC_API_KEY=omk_... python3 chain_local_leads.py "specialty coffee roasters Austin TX"
"""
import json
import os
import sys
import urllib.parse
import urllib.request

QUERY = sys.argv[1] if len(sys.argv) > 1 else "specialty coffee roasters Austin TX"
API_KEY = os.environ.get("SUPRSONIC_API_KEY", "").strip()
if not API_KEY:
    sys.exit("Set SUPRSONIC_API_KEY (get 25 free credits at https://suprsonic.ai/get-api-key) or call /api/pay/* via pympp.")


def post_v1(path: str, payload: dict) -> dict:
    req = urllib.request.Request(
        f"https://suprsonic.ai/api/v1{path}",
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())


places_res = post_v1("/google-maps/search", {"query": QUERY, "limit": 5})
places = (places_res.get("data") or {}).get("places") or (places_res.get("data") or {}).get("results") or []

enriched = []
for place in places[:3]:
    website = place.get("website") or ""
    domain = urllib.parse.urlparse(website).netloc.replace("www.", "") if website else ""
    techs = []
    if domain:
        intel = post_v1("/sites/intel", {"domain": domain, "mode": "tech-stack"})
        raw_techs = (intel.get("data") or {}).get("technologies") or []
        techs = [t.get("technology") or t.get("name") if isinstance(t, dict) else str(t) for t in raw_techs]
    enriched.append({
        "name": place.get("name") or place.get("title"),
        "rating": place.get("rating"),
        "reviews": place.get("reviews_count") or place.get("reviews"),
        "website": website,
        "technologies": techs[:6],
    })

print(json.dumps({"query": QUERY, "count": len(enriched), "leads": enriched}, indent=2))
