from __future__ import annotations

import json

from content_factory.config.defaults import OUTPUT_FILES
from content_factory.pipeline.context import PipelineContext
from content_factory.utils.fs import ensure_dir


def step(ctx: PipelineContext) -> PipelineContext:
    out_dir = ctx.output_dir
    ensure_dir(out_dir)

    html = ctx.artifacts.get("html")
    meta = ctx.artifacts.get("meta")
    social = ctx.artifacts.get("social_pack")
    image_prompts = ctx.artifacts.get("image_prompts")
    sources_md = ctx.artifacts.get("sources_md")

    if not isinstance(html, str):
        raise RuntimeError("Missing html artifact")
    if not isinstance(meta, dict) or not isinstance(social, dict):
        raise RuntimeError("Missing meta or social_pack artifact")
    if not isinstance(image_prompts, str) or not isinstance(sources_md, str):
        raise RuntimeError("Missing image_prompts or sources_md artifact")

    (out_dir / "blog.html").write_text(html, encoding="utf-8")
    (out_dir / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out_dir / "social_pack.json").write_text(
        json.dumps(social, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (out_dir / "image_prompts.txt").write_text(image_prompts, encoding="utf-8")
    (out_dir / "sources.md").write_text(sources_md, encoding="utf-8")

    for fname in OUTPUT_FILES:
        if not (out_dir / fname).exists():
            raise RuntimeError(f"Missing expected output file: {fname}")

    return ctx
