from __future__ import annotations

import json
from pathlib import Path

from pydantic import ValidationError

from content_factory.models.client_profile import ClientProfile
from content_factory.pipeline.context import PipelineContext
from content_factory.pipeline.steps import (
    build_images,
    build_meta,
    build_social,
    build_sources,
    generate_draft,
    keyword_plan,
    render_html,
    validate_all,
    write_outputs,
    write_run_metadata,
)
from content_factory.utils.dates import utc_run_id


class PipelineError(RuntimeError):
    pass


def load_profile(profile_path: Path) -> ClientProfile:
    try:
        data = json.loads(profile_path.read_text(encoding="utf-8"))
        return ClientProfile.model_validate(data)
    except (OSError, json.JSONDecodeError) as e:
        raise PipelineError(f"Failed to read profile json: {e}") from e
    except ValidationError as e:
        raise PipelineError(f"Invalid client profile: {e}") from e


def run_pipeline(profile_path: Path, out_root: Path, run_id_override: str | None = None) -> PipelineContext:
    profile = load_profile(profile_path)
    run_id = run_id_override or utc_run_id()

    ctx = PipelineContext(
        run_id=run_id,
        client_id=profile.client_id,
        profile=profile,
        out_root=out_root,
    )

    steps = [
        keyword_plan.step,
        generate_draft.step,
        build_meta.step,
        render_html.step,
        build_social.step,
        build_images.step,
        build_sources.step,
        validate_all.step,
        write_run_metadata.step,
        write_outputs.step,
    ]

    for s in steps:
        ctx = s(ctx)

    return ctx
