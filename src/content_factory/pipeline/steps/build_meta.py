from __future__ import annotations

from content_factory.config.defaults import DEFAULT_ROBOTS
from content_factory.pipeline.context import PipelineContext
from content_factory.utils.dates import utc_now_iso


def _slugify(s: str) -> str:
    out = []
    for ch in s.lower():
        if ch.isalnum():
            out.append(ch)
        elif ch in {" ", "_"}:
            out.append("_")
    slug = "".join(out).strip("_")
    while "__" in slug:
        slug = slug.replace("__", "_")
    return slug[:80] if slug else "post"


def _clamp(s: str, *, min_len: int, max_len: int) -> str:
    s = " ".join((s or "").split()).strip()
    if len(s) < min_len:
        return s + ("." if not s.endswith(".") else "") + " " + ("Read more." if min_len <= 20 else "Learn more.")
    if len(s) <= max_len:
        return s
    # truncate at word boundary
    cut = s[: max_len + 1]
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    cut = cut.rstrip(" ,;:-")
    return cut


def step(ctx: PipelineContext) -> PipelineContext:
    draft = ctx.artifacts.get("draft")
    if not isinstance(draft, dict):
        raise RuntimeError("Missing draft artifact")

    canonical_base = str(ctx.profile.publishing.canonical_base_url).rstrip("/")
    title_raw = str(draft.get("title", "")).strip() or "Garden maintenance checklist"
    title = _clamp(title_raw, min_len=10, max_len=70)

    slug = _slugify(title)
    canonical_url = f"{canonical_base}/{slug}"

    plan = ctx.artifacts.get("keyword_plan") or {}
    keywords = []
    keywords.extend(plan.get("primary", []))
    keywords.extend(plan.get("secondary", []))
    keywords = [k for k in keywords if isinstance(k, str) and k.strip()]
    keywords = keywords[:10] if keywords else ["landscaping", "garden maintenance", "cyprus"]

    desc_default = (
        "A practical, premium checklist for Cyprus gardens, covering irrigation checks, seasonal cleanup, and how to plan reliable visits."
    )
    description_raw = str(draft.get("description", "")).strip() or desc_default
    description = _clamp(description_raw, min_len=50, max_len=160)

    meta = {
        "version": "1.0",
        "client_id": ctx.client_id,
        "run_id": ctx.run_id,
        "language": "en",
        "title": title,
        "description": description,
        "keywords": keywords,
        "canonical_url": canonical_url,
        "robots": DEFAULT_ROBOTS,
        "schema_org": {
            "@context": "https://schema.org",
            "@type": "BlogPosting",
            "headline": title,
        },
        "created_at_utc": utc_now_iso(),
    }

    return ctx.with_artifact("meta", meta)
