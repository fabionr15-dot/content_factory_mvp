from __future__ import annotations

from pathlib import Path

from content_factory.pipeline.context import PipelineContext
from content_factory.utils.html_checks import validate_html_basic
from content_factory.utils.jsonschema_validate import validate_json_against_schema
from content_factory.utils.text_guards import enforce_claims_policy


def step(ctx: PipelineContext) -> PipelineContext:
    draft = ctx.artifacts.get("draft")
    meta = ctx.artifacts.get("meta")
    social = ctx.artifacts.get("social_pack")
    html = ctx.artifacts.get("html")
    sources_md = ctx.artifacts.get("sources_md")

    if not isinstance(draft, dict):
        raise RuntimeError("Missing draft artifact")
    if not isinstance(meta, dict) or not isinstance(social, dict):
        raise RuntimeError("Missing meta or social_pack artifact")
    if not isinstance(html, str) or not isinstance(sources_md, str):
        raise RuntimeError("Missing html or sources_md artifact")

    base = Path(__file__).resolve().parents[2]
    draft_schema = base / "schemas" / "draft.schema.json"
    meta_schema = base / "schemas" / "meta.schema.json"
    social_schema = base / "schemas" / "social_pack.schema.json"

    validate_json_against_schema(instance=draft, schema_path=draft_schema)
    validate_json_against_schema(instance=meta, schema_path=meta_schema)
    validate_json_against_schema(instance=social, schema_path=social_schema)

    validate_html_basic(html)

    sources_present = bool(ctx.sources_used)
    enforce_claims_policy(text=html, sources_present=sources_present)

    if sources_present and "No external sources used" in sources_md:
        raise RuntimeError("Sources policy mismatch: sources_used present but sources.md says none")

    if (not sources_present) and ("Sources used" in sources_md):
        raise RuntimeError("Sources policy mismatch: sources.md lists sources but sources_used is empty")

    return ctx
