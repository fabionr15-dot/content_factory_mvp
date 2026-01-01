from __future__ import annotations

from typing import Any

from content_factory.models.client_profile import ClientProfile


def _clamp(s: str, *, max_len: int) -> str:
    s = " ".join((s or "").split()).strip()
    if len(s) <= max_len:
        return s
    cut = s[: max_len + 1]
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    return cut.rstrip(" ,;:-")


def normalize_draft(*, draft: dict[str, Any], profile: ClientProfile) -> dict[str, Any]:
    """
    Deterministic normalization to satisfy schema:
    - service_area must be the canonical profile service_area
    - contact_cta must be profile contact_cta
    - clamp some strings to avoid schema failures
    """
    out = dict(draft)

    out["service_area"] = profile.business.service_area
    out["contact_cta"] = profile.publishing.contact_cta

    if isinstance(out.get("topic"), str):
        out["topic"] = _clamp(out["topic"], max_len=120)

    if isinstance(out.get("title"), str):
        out["title"] = _clamp(out["title"], max_len=160)

    if isinstance(out.get("h1"), str):
        out["h1"] = _clamp(out["h1"], max_len=160)

    if isinstance(out.get("intro"), str):
        out["intro"] = _clamp(out["intro"], max_len=800)

    return out
