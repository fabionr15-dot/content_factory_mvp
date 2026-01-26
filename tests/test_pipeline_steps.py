"""Unit tests for pipeline step modules."""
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
from content_factory.pipeline.context import PipelineContext
from content_factory.pipeline.steps import keyword_plan, build_meta, build_social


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
        seo=Seo(
            primary_topics=["landscaping Cyprus", "garden maintenance", "irrigation"],
            avoid_claims=True,
        ),
        publishing=Publishing(
            canonical_base_url="https://example.com/blog",
            contact_cta="Contact us today!",
        ),
    )


@pytest.fixture
def base_context(sample_profile: ClientProfile, tmp_path: Path) -> PipelineContext:
    """Create a base pipeline context for testing."""
    return PipelineContext(
        run_id="20251231_120000Z",
        client_id="test_client",
        profile=sample_profile,
        out_root=tmp_path,
    )


class TestKeywordPlanStep:
    """Tests for keyword_plan step."""

    def test_creates_keyword_plan_artifact(self, base_context: PipelineContext) -> None:
        """Step creates keyword_plan artifact."""
        result = keyword_plan.step(base_context)
        assert "keyword_plan" in result.artifacts

    def test_keyword_plan_has_primary(self, base_context: PipelineContext) -> None:
        """Keyword plan has primary keywords."""
        result = keyword_plan.step(base_context)
        plan = result.artifacts["keyword_plan"]
        assert "primary" in plan
        assert plan["primary"] == ["landscaping Cyprus"]

    def test_keyword_plan_has_secondary(self, base_context: PipelineContext) -> None:
        """Keyword plan has secondary keywords from remaining topics."""
        result = keyword_plan.step(base_context)
        plan = result.artifacts["keyword_plan"]
        assert "secondary" in plan
        assert "garden maintenance" in plan["secondary"]
        assert "irrigation" in plan["secondary"]

    def test_keyword_plan_has_constraints(self, base_context: PipelineContext) -> None:
        """Keyword plan includes avoid_claims constraint."""
        result = keyword_plan.step(base_context)
        plan = result.artifacts["keyword_plan"]
        assert plan["constraints"]["avoid_claims"] is True

    def test_preserves_context_fields(self, base_context: PipelineContext) -> None:
        """Step preserves other context fields."""
        result = keyword_plan.step(base_context)
        assert result.run_id == base_context.run_id
        assert result.client_id == base_context.client_id


class TestBuildMetaStep:
    """Tests for build_meta step."""

    @pytest.fixture
    def context_with_draft(self, base_context: PipelineContext) -> PipelineContext:
        """Context with draft artifact."""
        draft = {
            "title": "Garden Maintenance in Cyprus",
            "h1": "Garden Maintenance",
            "intro": "Introduction text",
            "sections": [],
            "service_area": "Cyprus",
            "contact_cta": "Contact us!",
            "topic": "gardening",
        }
        ctx = base_context.with_artifact("draft", draft)
        return ctx.with_artifact("keyword_plan", {"primary": ["gardening"], "secondary": []})

    def test_creates_meta_artifact(self, context_with_draft: PipelineContext) -> None:
        """Step creates meta artifact."""
        result = build_meta.step(context_with_draft)
        assert "meta" in result.artifacts

    def test_meta_has_required_fields(self, context_with_draft: PipelineContext) -> None:
        """Meta artifact has required fields."""
        result = build_meta.step(context_with_draft)
        meta = result.artifacts["meta"]

        assert "version" in meta
        assert "client_id" in meta
        assert "run_id" in meta
        assert "language" in meta
        assert "title" in meta
        assert "description" in meta
        assert "keywords" in meta
        assert "canonical_url" in meta
        assert "robots" in meta
        assert "schema_org" in meta
        assert "created_at_utc" in meta

    def test_meta_uses_client_id(self, context_with_draft: PipelineContext) -> None:
        """Meta includes correct client_id."""
        result = build_meta.step(context_with_draft)
        meta = result.artifacts["meta"]
        assert meta["client_id"] == "test_client"

    def test_meta_uses_run_id(self, context_with_draft: PipelineContext) -> None:
        """Meta includes correct run_id."""
        result = build_meta.step(context_with_draft)
        meta = result.artifacts["meta"]
        assert meta["run_id"] == "20251231_120000Z"

    def test_canonical_url_includes_slug(self, context_with_draft: PipelineContext) -> None:
        """Canonical URL is formed from base URL and slug."""
        result = build_meta.step(context_with_draft)
        meta = result.artifacts["meta"]
        assert meta["canonical_url"].startswith("https://example.com/blog/")
        assert "garden" in meta["canonical_url"].lower()

    def test_raises_without_draft(self, base_context: PipelineContext) -> None:
        """Step raises RuntimeError if draft artifact is missing."""
        with pytest.raises(RuntimeError, match="Missing draft artifact"):
            build_meta.step(base_context)


class TestBuildSocialStep:
    """Tests for build_social step."""

    @pytest.fixture
    def context_with_meta(self, base_context: PipelineContext) -> PipelineContext:
        """Context with draft and meta artifacts."""
        draft = {
            "title": "Garden Maintenance",
            "service_area": "Cyprus",
            "contact_cta": "Contact us!",
        }
        meta = {
            "title": "Garden Maintenance",
            "client_id": "test_client",
            "run_id": "20251231_120000Z",
        }
        ctx = base_context.with_artifact("draft", draft)
        return ctx.with_artifact("meta", meta)

    def test_creates_social_pack_artifact(self, context_with_meta: PipelineContext) -> None:
        """Step creates social_pack artifact."""
        result = build_social.step(context_with_meta)
        assert "social_pack" in result.artifacts

    def test_social_pack_has_required_fields(self, context_with_meta: PipelineContext) -> None:
        """Social pack has required fields."""
        result = build_social.step(context_with_meta)
        pack = result.artifacts["social_pack"]

        assert "version" in pack
        assert "client_id" in pack
        assert "run_id" in pack
        assert "language" in pack
        assert "timebox_days" in pack
        assert "created_at_utc" in pack
        assert "posts" in pack

    def test_social_pack_has_posts(self, context_with_meta: PipelineContext) -> None:
        """Social pack contains posts."""
        result = build_social.step(context_with_meta)
        pack = result.artifacts["social_pack"]
        posts = pack["posts"]

        assert isinstance(posts, list)
        assert len(posts) >= 1

    def test_posts_have_required_fields(self, context_with_meta: PipelineContext) -> None:
        """Each post has required fields."""
        result = build_social.step(context_with_meta)
        pack = result.artifacts["social_pack"]

        for post in pack["posts"]:
            assert "channel" in post
            assert "intent" in post
            assert "copy" in post
            assert "cta" in post
            assert "hashtags" in post
            assert "assets" in post

    def test_includes_linkedin_post(self, context_with_meta: PipelineContext) -> None:
        """Social pack includes a LinkedIn post."""
        result = build_social.step(context_with_meta)
        pack = result.artifacts["social_pack"]
        channels = [p["channel"] for p in pack["posts"]]
        assert "linkedin" in channels

    def test_includes_instagram_post(self, context_with_meta: PipelineContext) -> None:
        """Social pack includes an Instagram post."""
        result = build_social.step(context_with_meta)
        pack = result.artifacts["social_pack"]
        channels = [p["channel"] for p in pack["posts"]]
        assert "instagram" in channels

    def test_raises_without_meta(self, base_context: PipelineContext) -> None:
        """Step raises RuntimeError if meta artifact is missing."""
        ctx = base_context.with_artifact("draft", {"service_area": "Cyprus"})
        with pytest.raises(RuntimeError, match="Missing meta or draft artifact"):
            build_social.step(ctx)

    def test_raises_without_draft(self, base_context: PipelineContext) -> None:
        """Step raises RuntimeError if draft artifact is missing."""
        ctx = base_context.with_artifact("meta", {"title": "Test"})
        with pytest.raises(RuntimeError, match="Missing meta or draft artifact"):
            build_social.step(ctx)
