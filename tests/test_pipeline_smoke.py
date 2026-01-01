from __future__ import annotations

import json
from pathlib import Path

from content_factory.pipeline.run import run_pipeline


def test_pipeline_run_produces_5_files(tmp_path: Path) -> None:
    repo = Path(__file__).resolve().parents[1]
    profile = repo / "examples" / "client_profile_landscaper_cyprus.json"

    ctx = run_pipeline(profile_path=profile, out_root=tmp_path, run_id_override="20251231_120000Z")
    out_dir = ctx.output_dir

    assert (out_dir / "blog.html").exists()
    assert (out_dir / "meta.json").exists()
    assert (out_dir / "social_pack.json").exists()
    assert (out_dir / "image_prompts.txt").exists()
    assert (out_dir / "sources.md").exists()

    meta = json.loads((out_dir / "meta.json").read_text(encoding="utf-8"))
    assert meta["client_id"] == "cy_landscaper_premium_01"
    assert meta["run_id"] == "20251231_120000Z"
