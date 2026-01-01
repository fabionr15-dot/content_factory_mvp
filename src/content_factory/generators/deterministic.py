from __future__ import annotations

from content_factory.generators.base import DraftResult
from content_factory.models.client_profile import ClientProfile


def generate_draft_deterministic(*, profile: ClientProfile, keyword_plan: dict) -> DraftResult:
    brand = profile.brand.name
    area = profile.business.service_area
    offer = profile.business.offers[0] if profile.business.offers else "service"
    topic = (keyword_plan or {}).get("primary", ["garden maintenance"])[0]

    draft = {
        "title": f"{offer.title()} in {area}: A practical premium checklist",
        "h1": f"{offer.title()} in {area}: A practical premium checklist",
        "intro": f"{area} gardens face heat, wind, and seasonal shifts. This checklist helps you plan {offer} with clear priorities.",
        "sections": [
            {
                "id": "sec_irrigation",
                "title": "Start with irrigation checks",
                "paragraphs": [
                    "Look for uneven watering, clogged emitters, and obvious leaks before changing schedules.",
                    f"If you work with a provider like {brand}, ask for a simple visit plan that fits your property.",
                ],
                "bullets": [
                    "Inspect emitters and hoses",
                    "Check timer settings for season",
                    "Watch for runoff and pooling",
                ],
            }
        ],
        "service_area": area,
        "contact_cta": profile.publishing.contact_cta,
        "topic": topic,
    }

    return DraftResult(draft=draft, sources_used=[])
