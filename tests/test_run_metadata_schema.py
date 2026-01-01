from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft202012Validator


def test_run_metadata_validates_after_run() -> None:
    repo = Path(__file__).resolve().parents[1]
    schema_path = repo / "src" / "content_factory" / "schemas" / "run_metadata.schema.json"

    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)

    # Prendiamo un run metadata già generato in out.
    # Se non esiste, il test deve fallire in modo chiaro.
    out_root = repo / "out"
    candidates = sorted(out_root.glob("*/**/run_metadata.json"))
    assert candidates, "No run_metadata.json found under out/. Run content_factory run or batch first."

    doc = json.loads(candidates[-1].read_text(encoding="utf-8"))
    errors = sorted(validator.iter_errors(doc), key=lambda e: e.path)
    assert not errors, "run_metadata.json does not match schema: " + "; ".join(e.message for e in errors)
