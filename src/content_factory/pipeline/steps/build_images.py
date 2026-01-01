from __future__ import annotations

from content_factory.pipeline.context import PipelineContext


def step(ctx: PipelineContext) -> PipelineContext:
    """
    MVP image prompt builder.
    Extension point: attach licensing metadata if using stock images.
    """
    prompts = [
        (
            "img_001",
            "Photorealistic premium garden scene in Cyprus, early morning light, tidy irrigation lines near shrubs, clean composition, no people, editorial style, 3:2",
        ),
        (
            "img_002",
            "Closeup of drip irrigation emitter and clean mulch bed, Mediterranean plants, premium look, shallow depth of field, 4:5",
        ),
    ]

    text = []
    for pid, p in prompts:
        text.append(pid)
        text.append(p)
        text.append("")
    image_prompts_txt = "\n".join(text).rstrip() + "\n"

    return ctx.with_artifact("image_prompts", image_prompts_txt)
