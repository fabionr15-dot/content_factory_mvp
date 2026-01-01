from __future__ import annotations

import json
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from content_factory.pipeline.context import PipelineContext


def step(ctx: PipelineContext) -> PipelineContext:
    draft = ctx.artifacts.get("draft")
    meta = ctx.artifacts.get("meta")
    if not isinstance(draft, dict) or not isinstance(meta, dict):
        raise RuntimeError("Missing draft or meta artifact")

    templates_dir = Path(__file__).resolve().parents[2] / "render"
    env = Environment(
        loader=FileSystemLoader(str(templates_dir)),
        autoescape=select_autoescape(enabled_extensions=("html",)),
    )
    tpl = env.get_template("blog_template.html")

    html = tpl.render(
        title=meta["title"],
        description=meta["description"],
        canonical_url=meta["canonical_url"],
        robots=meta["robots"],
        schema_org_json=json.dumps(meta["schema_org"], separators=(",", ":")),
        h1=draft["h1"],
        intro=draft["intro"],
        sections=draft["sections"],
        service_area=draft["service_area"],
        contact_cta=draft["contact_cta"],
    )

    return ctx.with_artifact("html", html)
