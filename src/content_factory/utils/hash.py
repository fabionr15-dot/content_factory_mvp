from __future__ import annotations

import hashlib
from pathlib import Path


def file_sha256(p: Path) -> str:
    h = hashlib.sha256()
    h.update(p.read_bytes())
    return h.hexdigest()
