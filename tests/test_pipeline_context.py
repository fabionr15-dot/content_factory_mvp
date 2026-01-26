"""Unit tests for content_factory.pipeline.context module."""
from __future__ import annotations

from pathlib import Path

import pytest

from content_factory.models.client_profile import (
    Brand,
    Business,
    ClientProfile,
    Publishing,
    Seo,
)
from content_factory.pipeline.context import PipelineContext, SourceItem


@pytest.fixture
def sample_profile() -> ClientProfile:
    """Create a sample ClientProfile for testing."""
    return ClientProfile(
        version="1.0",
        client_id="test_client",
        brand=Brand(name="Test Brand", voice="professional", language="en"),
        business=Business(
            industry="landscaping",
            service_area="Cyprus",
            offers=["garden maintenance"],
            differentiators=["quality"],
        ),
        seo=Seo(primary_topics=["gardening"], avoid_claims=True),
        publishing=Publishing(
            canonical_base_url="https://example.com",
            contact_cta="Contact us!",
        ),
    )


class TestSourceItem:
    """Tests for SourceItem dataclass."""

    def test_create_source_item(self) -> None:
        """SourceItem can be created with all fields."""
        source = SourceItem(
            id="src_001",
            title="Source Title",
            url="https://example.com/source",
            used_in=["sec_intro", "sec_conclusion"],
        )
        assert source.id == "src_001"
        assert source.title == "Source Title"
        assert source.url == "https://example.com/source"
        assert source.used_in == ["sec_intro", "sec_conclusion"]

    def test_source_item_is_frozen(self) -> None:
        """SourceItem is immutable (frozen)."""
        source = SourceItem(id="src", title="Title", url="https://x.com", used_in=[])
        with pytest.raises(AttributeError):
            source.id = "new_id"


class TestPipelineContext:
    """Tests for PipelineContext dataclass."""

    def test_create_context(self, sample_profile: ClientProfile, tmp_path: Path) -> None:
        """PipelineContext can be created with required fields."""
        ctx = PipelineContext(
            run_id="20251231_120000Z",
            client_id="test_client",
            profile=sample_profile,
            out_root=tmp_path,
        )
        assert ctx.run_id == "20251231_120000Z"
        assert ctx.client_id == "test_client"
        assert ctx.profile == sample_profile
        assert ctx.out_root == tmp_path
        assert ctx.artifacts == {}
        assert ctx.sources_used == []
        assert ctx.warnings == []

    def test_output_dir_property(self, sample_profile: ClientProfile, tmp_path: Path) -> None:
        """output_dir combines out_root, client_id, and run_id."""
        ctx = PipelineContext(
            run_id="20251231_120000Z",
            client_id="test_client",
            profile=sample_profile,
            out_root=tmp_path,
        )
        expected = tmp_path / "test_client" / "20251231_120000Z"
        assert ctx.output_dir == expected

    def test_context_is_frozen(self, sample_profile: ClientProfile, tmp_path: Path) -> None:
        """PipelineContext is immutable (frozen)."""
        ctx = PipelineContext(
            run_id="20251231_120000Z",
            client_id="test_client",
            profile=sample_profile,
            out_root=tmp_path,
        )
        with pytest.raises(AttributeError):
            ctx.run_id = "new_id"

    def test_with_artifact_creates_new_context(
        self, sample_profile: ClientProfile, tmp_path: Path
    ) -> None:
        """with_artifact returns a new context with the artifact added."""
        ctx = PipelineContext(
            run_id="20251231_120000Z",
            client_id="test_client",
            profile=sample_profile,
            out_root=tmp_path,
        )
        new_ctx = ctx.with_artifact("draft", {"title": "Test"})

        # New context has the artifact
        assert new_ctx.artifacts["draft"] == {"title": "Test"}
        # Original context is unchanged
        assert "draft" not in ctx.artifacts

    def test_with_artifact_preserves_existing_artifacts(
        self, sample_profile: ClientProfile, tmp_path: Path
    ) -> None:
        """with_artifact preserves existing artifacts."""
        ctx = PipelineContext(
            run_id="20251231_120000Z",
            client_id="test_client",
            profile=sample_profile,
            out_root=tmp_path,
            artifacts={"existing": "value"},
        )
        new_ctx = ctx.with_artifact("new", "new_value")

        assert new_ctx.artifacts["existing"] == "value"
        assert new_ctx.artifacts["new"] == "new_value"

    def test_with_artifact_preserves_other_fields(
        self, sample_profile: ClientProfile, tmp_path: Path
    ) -> None:
        """with_artifact preserves other context fields."""
        source = SourceItem(id="src", title="T", url="https://x.com", used_in=[])
        ctx = PipelineContext(
            run_id="20251231_120000Z",
            client_id="test_client",
            profile=sample_profile,
            out_root=tmp_path,
            sources_used=[source],
            warnings=["warning"],
        )
        new_ctx = ctx.with_artifact("key", "value")

        assert new_ctx.sources_used == [source]
        assert new_ctx.warnings == ["warning"]

    def test_with_sources_creates_new_context(
        self, sample_profile: ClientProfile, tmp_path: Path
    ) -> None:
        """with_sources returns a new context with sources set."""
        ctx = PipelineContext(
            run_id="20251231_120000Z",
            client_id="test_client",
            profile=sample_profile,
            out_root=tmp_path,
        )
        source = SourceItem(id="src", title="T", url="https://x.com", used_in=[])
        new_ctx = ctx.with_sources([source])

        assert new_ctx.sources_used == [source]
        assert ctx.sources_used == []

    def test_add_warning_creates_new_context(
        self, sample_profile: ClientProfile, tmp_path: Path
    ) -> None:
        """add_warning returns a new context with warning added."""
        ctx = PipelineContext(
            run_id="20251231_120000Z",
            client_id="test_client",
            profile=sample_profile,
            out_root=tmp_path,
        )
        new_ctx = ctx.add_warning("Warning message")

        assert new_ctx.warnings == ["Warning message"]
        assert ctx.warnings == []

    def test_add_warning_appends_to_existing(
        self, sample_profile: ClientProfile, tmp_path: Path
    ) -> None:
        """add_warning appends to existing warnings."""
        ctx = PipelineContext(
            run_id="20251231_120000Z",
            client_id="test_client",
            profile=sample_profile,
            out_root=tmp_path,
            warnings=["existing warning"],
        )
        new_ctx = ctx.add_warning("new warning")

        assert new_ctx.warnings == ["existing warning", "new warning"]
