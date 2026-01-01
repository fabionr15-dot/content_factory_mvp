from __future__ import annotations

from content_factory.pipeline.context import PipelineContext


def step(ctx: PipelineContext) -> PipelineContext:
    """
    MVP sources builder.
    If no sources are used, emits a standard line.
    Extension point: add structured sources from an LLM or crawler, only if cited in content.
    """
    if not ctx.sources_used:
        md = "No external sources used in this run.\n"
        return ctx.with_artifact("sources_md", md)

    lines = ["Sources used\n"]
    for s in ctx.sources_used:
        used_in = ", ".join(s.used_in) if s.used_in else ""
        lines.append(f"- {s.title}\n  {s.url}\n  Used in: {used_in}\n")
    return ctx.with_artifact("sources_md", "\n".join(lines).rstrip() + "\n")
