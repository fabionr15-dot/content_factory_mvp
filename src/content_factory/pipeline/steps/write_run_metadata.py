from __future__ import annotations

import json
from typing import Any

from content_factory.pipeline.context import PipelineContext


def _jsonable(x: Any) -> Any:
    if x is None or isinstance(x, (str, int, float, bool)):
        return x
    if isinstance(x, dict):
        return {str(k): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    # Pydantic v2 objects or dataclasses often have model_dump
    if hasattr(x, "model_dump"):
        try:
            return _jsonable(x.model_dump())
        except Exception:
            pass
    # Fallback: represent as string to avoid breaking JSON
    return str(x)


def step(ctx: PipelineContext) -> PipelineContext:
    # Ensure output dir exists for both run and batch
    ctx.output_dir.mkdir(parents=True, exist_ok=True)

    generator = ctx.artifacts.get("generator_info")
    if not isinstance(generator, dict):
        generator = None

    payload = {
        "run_id": ctx.run_id,
        "client_id": ctx.client_id,
        "profile_slug": getattr(ctx.profile, "client_slug", None),
        "generator": _jsonable(generator),
        "warnings": list(ctx.warnings),
        "sources_used": list(ctx.sources_used),
    }

    (ctx.output_dir / "run_metadata.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    return ctx
