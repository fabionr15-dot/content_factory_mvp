from __future__ import annotations

from dataclasses import asdict, is_dataclass
from typing import Any


def to_jsonable(x: Any) -> Any:
    if x is None or isinstance(x, (str, int, float, bool)):
        return x

    if isinstance(x, dict):
        return {str(k): to_jsonable(v) for k, v in x.items()}

    if isinstance(x, (list, tuple)):
        return [to_jsonable(v) for v in x]

    if is_dataclass(x):
        return to_jsonable(asdict(x))

    if hasattr(x, "model_dump"):
        return to_jsonable(x.model_dump())

    if hasattr(x, "dict"):
        return to_jsonable(x.dict())

    if hasattr(x, "__dict__"):
        return to_jsonable(vars(x))

    return str(x)
