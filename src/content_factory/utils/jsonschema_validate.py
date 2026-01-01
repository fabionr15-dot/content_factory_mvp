from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator


def validate_json_against_schema(instance: dict[str, Any], schema_path: Path) -> None:
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(instance), key=lambda e: e.path)
    if errors:
        msg = "; ".join([f"{'/'.join(map(str, e.path))}: {e.message}" for e in errors])
        raise RuntimeError(f"JSON schema validation failed for {schema_path.name}: {msg}")
