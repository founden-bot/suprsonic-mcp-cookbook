"""Typed prospect enrichment pipeline powered by Suprsonic."""
import os
from pydantic import BaseModel
from suprsonic import Suprsonic


class ProspectBrief(BaseModel):
    domain: str
    site_title: str
    email: str
    verify_status: str


def enrich_prospect(domain: str, email: str) -> ProspectBrief:
    client = Suprsonic(api_key=os.environ["SUPRSONIC_API_KEY"])
    intel = client.scrape.site_intel(url=f"https://{domain}")
    ver = client.enrichment.email_verify(email=email)
    return ProspectBrief(
        domain=domain,
        site_title=str(intel.get("title") or domain),
        email=email,
        verify_status=str(ver.get("status") or "unknown"),
    )


if __name__ == "__main__":
    print("PydanticAI ProspectBrief schema:", ProspectBrief.model_json_schema()["required"])
