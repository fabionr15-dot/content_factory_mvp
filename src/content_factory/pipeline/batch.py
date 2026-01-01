from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from content_factory.pipeline.errors import PipelineError
from content_factory.pipeline.run import run_pipeline
from content_factory.utils.dates import utc_now_iso
from content_factory.utils.hash import file_sha256
def json_safe(o: Any):
    # pydantic v2
    if hasattr(o, "model_dump") and callable(getattr(o, "model_dump")):
        try:
            return o.model_dump()
        except Exception:
            pass

    # pydantic v1
    if hasattr(o, "dict") and callable(getattr(o, "dict")):
        try:
            return o.dict()
        except Exception:
            pass

    # dataclasses or plain objects
    if hasattr(o, "__dict__"):
        try:
            d = {k: v for k, v in vars(o).items() if not k.startswith("_")}
            if d:
                return d
        except Exception:
            pass

    return str(o)


@dataclass(frozen=True, slots=True)
class BatchItemResult:
    profile_path: Path
    ok: bool
    output_dir: Path | None
    error: str | None
    warnings: list[str]
    generator: dict[str, Any] | None


def run_batch(profiles_dir: Path, out_root: Path, run_id_override: str | None = None) -> list[BatchItemResult]:
    profiles = sorted(p for p in profiles_dir.glob("*.json") if p.is_file())
    results: list[BatchItemResult] = []

    for p in profiles:
        try:
            ctx = run_pipeline(profile_path=p, out_root=out_root, run_id_override=run_id_override)
            gen = ctx.artifacts.get("generator_info")
            results.append(
                BatchItemResult(
                    profile_path=p,
                    ok=True,
                    output_dir=ctx.output_dir,
                    error=None,
                    warnings=[w for w in ctx.warnings if not w.startswith("generator_")],
                    generator=gen if isinstance(gen, dict) else None,
                )
            )
        except (PipelineError, Exception) as e:
            results.append(
                BatchItemResult(
                    profile_path=p,
                    ok=False,
                    output_dir=None,
                    error=str(e),
                    warnings=[],
                    generator=None,
                )
            )

    run_id = run_id_override or results[0].output_dir.name
    report_dir = out_root / "batch_reports"
    report_dir.mkdir(parents=True, exist_ok=True)

    report = {
        "run_id": run_id,
        "created_at_utc": utc_now_iso(),
        "items": [
            {
                "profile": r.profile_path.name,
                "ok": r.ok,                "output_dir": str(r.output_dir) if r.output_dir else None,
                "error": r.error,
                "warnings": r.warnings,
                "profile_hash": file_sha256(r.profile_path),
                "generator": r.generator,
            }
            for r in results
        ],
    }

    (report_dir / f"{run_id}.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False, default=json_safe) + "\n",
        encoding="utf-8",
    )

    return results
