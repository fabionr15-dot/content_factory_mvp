from __future__ import annotations

from pathlib import Path
from typing import Any

from content_factory.utils.jsonschema_validate import validate_json_against_schema


def validate_draft_schema(draft: dict[str, Any]) -> None:
    base = Path(__file__).resolve().parents[1]
    schema_path = base / "schemas" / "draft.schema.json"
    validate_json_against_schema(instance=draft, schema_path=schema_path)
