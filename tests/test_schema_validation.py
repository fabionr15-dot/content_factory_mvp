from __future__ import annotations

import json
from pathlib import Path

from content_factory.utils.jsonschema_validate import validate_json_against_schema


def test_example_schemas_validate() -> None:
    repo = Path(__file__).resolve().parents[1]
    schemas = repo / "src" / "content_factory" / "schemas"

    meta_schema = schemas / "meta.schema.json"
    social_schema = schemas / "social_pack.schema.json"

    examples = repo / "examples" / "output_minimal"
    meta = json.loads((examples / "meta.json").read_text(encoding="utf-8"))
    social = json.loads((examples / "social_pack.json").read_text(encoding="utf-8"))

    validate_json_against_schema(meta, meta_schema)
    validate_json_against_schema(social, social_schema)
