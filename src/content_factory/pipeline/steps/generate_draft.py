from __future__ import annotations

import os

from content_factory.generators.select import generate_draft
from content_factory.pipeline.context import PipelineContext
from content_factory.pipeline.errors import PipelineError


def step(ctx: PipelineContext) -> PipelineContext:
    keyword_plan = ctx.artifacts.get("keyword_plan") or {}
    result = generate_draft(profile=ctx.profile, keyword_plan=keyword_plan)

    draft = result.draft

    gen: dict | None = None
    if isinstance(draft, dict):
        maybe = draft.get("_generator")
        if isinstance(maybe, dict):
            gen = maybe

    requested = (os.getenv("CONTENT_FACTORY_GENERATOR") or "").strip().lower()

    if requested == "openai":
        mode = (gen or {}).get("mode")
        if mode != "openai":
            raise PipelineError(
                f"OpenAI requested but generator mode was {mode!r}. "
                "Refusing fallback output. "
                "Fix OpenAI configuration or set CONTENT_FACTORY_GENERATOR=fallback."
            )

    ctx = ctx.with_artifact("draft", draft)

    if result.sources_used:
        ctx = ctx.with_sources(result.sources_used)

    if isinstance(gen, dict):
        ctx = ctx.with_artifact("generator_info", gen)

    return ctx
