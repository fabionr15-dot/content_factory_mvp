from __future__ import annotations

import json
from pathlib import Path

from content_factory.pipeline.run import run_pipeline


def test_run_metadata_written(tmp_path: Path) -> None:
    repo = Path(__file__).resolve().parents[1]
    profile = repo / "examples" / "client_profile_landscaper_cyprus.json"

    ctx = run_pipeline(profile_path=profile, out_root=tmp_path, run_id_override="TEST_RUN_ID")

    p = ctx.output_dir / "run_metadata.json"
    assert p.exists()

    data = json.loads(p.read_text(encoding="utf-8"))
    assert data["run_id"] == "TEST_RUN_ID"
    assert data["client_id"]
    assert "generator" in data
    assert "warnings" in data
    assert "sources_used" in data
