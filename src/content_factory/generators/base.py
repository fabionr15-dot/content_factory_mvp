from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from content_factory.pipeline.context import SourceItem


@dataclass(frozen=True, slots=True)
class DraftResult:
    draft: dict
    sources_used: list[SourceItem]


class TextGenerator(Protocol):
    def generate_draft(self, *, profile: object, keyword_plan: dict) -> DraftResult:
        ...
