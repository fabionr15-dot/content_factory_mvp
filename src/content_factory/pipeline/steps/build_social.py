from __future__ import annotations

from content_factory.config.defaults import TIMEBOX_DAYS
from content_factory.pipeline.context import PipelineContext
from content_factory.utils.dates import utc_now_iso


def step(ctx: PipelineContext) -> PipelineContext:
    meta = ctx.artifacts.get("meta")
    draft = ctx.artifacts.get("draft")
    if not isinstance(meta, dict) or not isinstance(draft, dict):
        raise RuntimeError("Missing meta or draft artifact")

    posts = [
        {
            "channel": "linkedin",
            "intent": "educate",
            "copy": (
                f"{draft['service_area']} gardens need a maintenance plan that respects heat and seasonality. "
                "Start with irrigation checks before adjusting anything else. A small, consistent routine beats occasional big fixes."
            ),
            "cta": f"{ctx.profile.publishing.contact_cta}",
            "hashtags": ["landscaping", "cyprus", "gardenmaintenance", "irrigation"],
            "assets": {"image_prompt_ids": ["img_001"]},
        },
        {
            "channel": "instagram",
            "intent": "community",
            "copy": (
                "Quick garden tip for Cyprus. Check emitters and timers before changing watering schedules. "
                "Small fixes prevent bigger stress later."
            ),
            "cta": "Save this for your next garden check.",
            "hashtags": ["cypruslife", "garden", "landscaping", "homecare"],
            "assets": {"image_prompt_ids": ["img_001", "img_002"]},
        },
    ]

    social_pack = {
        "version": "1.0",
        "client_id": ctx.client_id,
        "run_id": ctx.run_id,
        "language": "en",
        "timebox_days": TIMEBOX_DAYS,
        "created_at_utc": utc_now_iso(),
        "posts": posts,
    }
    return ctx.with_artifact("social_pack", social_pack)
