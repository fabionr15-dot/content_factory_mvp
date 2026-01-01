from __future__ import annotations

from content_factory.pipeline.context import PipelineContext


def step(ctx: PipelineContext) -> PipelineContext:
    """
    MVP keyword plan derived from profile only.
    Extension point: replace with real keyword research and SERP or LLM based expansion.
    """
    topics = ctx.profile.seo.primary_topics
    plan = {
        "primary": topics[:1],
        "secondary": topics[1:4],
        "constraints": {"avoid_claims": bool(ctx.profile.seo.avoid_claims)},
    }
    return ctx.with_artifact("keyword_plan", plan)
