from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from content_factory.models.client_profile import ClientProfile


@dataclass(frozen=True, slots=True)
class SourceItem:
    id: str
    title: str
    url: str
    used_in: list[str]


@dataclass(frozen=True, slots=True)
class PipelineContext:
    run_id: str
    client_id: str
    profile: ClientProfile
    out_root: Path
    artifacts: dict[str, Any] = field(default_factory=dict)
    sources_used: list[SourceItem] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def output_dir(self) -> Path:
        return self.out_root / self.client_id / self.run_id

    def with_artifact(self, key: str, value: Any) -> "PipelineContext":
        new_artifacts = dict(self.artifacts)
        new_artifacts[key] = value
        return PipelineContext(
            run_id=self.run_id,
            client_id=self.client_id,
            profile=self.profile,
            out_root=self.out_root,
            artifacts=new_artifacts,
            sources_used=list(self.sources_used),
            warnings=list(self.warnings),
        )

    def with_sources(self, sources: list[SourceItem]) -> "PipelineContext":
        return PipelineContext(
            run_id=self.run_id,
            client_id=self.client_id,
            profile=self.profile,
            out_root=self.out_root,
            artifacts=dict(self.artifacts),
            sources_used=list(sources),
            warnings=list(self.warnings),
        )

    def add_warning(self, msg: str) -> "PipelineContext":
        new_warnings = list(self.warnings) + [msg]
        return PipelineContext(
            run_id=self.run_id,
            client_id=self.client_id,
            profile=self.profile,
            out_root=self.out_root,
            artifacts=dict(self.artifacts),
            sources_used=list(self.sources_used),
            warnings=new_warnings,
        )
