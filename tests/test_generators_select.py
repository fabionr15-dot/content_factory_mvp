"""Unit tests for content_factory.generators.select module."""
from __future__ import annotations

import os

import pytest

from content_factory.generators.base import DraftResult
from content_factory.generators.select import GeneratorModeError, generate_draft
from content_factory.models.client_profile import (
    Brand,
    Business,
    ClientProfile,
    Publishing,
    Seo,
)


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


@pytest.fixture
def sample_keyword_plan() -> dict:
    """Create a sample keyword plan for testing."""
    return {"primary": ["gardening"], "secondary": []}


class TestGenerateDraftModes:
    """Tests for generate_draft with different modes."""

    def test_deterministic_mode(
        self, sample_profile: ClientProfile, sample_keyword_plan: dict, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Deterministic mode uses template-based generator."""
        monkeypatch.setenv("CONTENT_FACTORY_GENERATOR", "deterministic")

        result = generate_draft(profile=sample_profile, keyword_plan=sample_keyword_plan)

        assert isinstance(result, DraftResult)
        assert result.draft["_generator"]["mode"] == "deterministic"

    def test_fallback_mode(
        self, sample_profile: ClientProfile, sample_keyword_plan: dict, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Fallback mode also uses template-based generator."""
        monkeypatch.setenv("CONTENT_FACTORY_GENERATOR", "fallback")

        result = generate_draft(profile=sample_profile, keyword_plan=sample_keyword_plan)

        assert isinstance(result, DraftResult)
        assert result.draft["_generator"]["mode"] == "fallback_deterministic"

    def test_default_mode_is_deterministic(
        self, sample_profile: ClientProfile, sample_keyword_plan: dict, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Default mode (no env var) uses deterministic."""
        monkeypatch.delenv("CONTENT_FACTORY_GENERATOR", raising=False)

        result = generate_draft(profile=sample_profile, keyword_plan=sample_keyword_plan)

        assert isinstance(result, DraftResult)
        assert result.draft["_generator"]["mode"] == "deterministic"

    def test_unknown_mode_raises_error(
        self, sample_profile: ClientProfile, sample_keyword_plan: dict, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Unknown generator mode raises GeneratorModeError."""
        monkeypatch.setenv("CONTENT_FACTORY_GENERATOR", "unknown_mode")

        with pytest.raises(GeneratorModeError, match="Unknown CONTENT_FACTORY_GENERATOR"):
            generate_draft(profile=sample_profile, keyword_plan=sample_keyword_plan)

    def test_mode_is_case_insensitive(
        self, sample_profile: ClientProfile, sample_keyword_plan: dict, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Mode detection is case-insensitive."""
        monkeypatch.setenv("CONTENT_FACTORY_GENERATOR", "DETERMINISTIC")

        result = generate_draft(profile=sample_profile, keyword_plan=sample_keyword_plan)

        assert isinstance(result, DraftResult)

    def test_mode_is_whitespace_trimmed(
        self, sample_profile: ClientProfile, sample_keyword_plan: dict, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Mode detection trims whitespace."""
        monkeypatch.setenv("CONTENT_FACTORY_GENERATOR", "  deterministic  ")

        result = generate_draft(profile=sample_profile, keyword_plan=sample_keyword_plan)

        assert isinstance(result, DraftResult)


class TestGenerateDraftOpenAIModeWithoutKey:
    """Tests for OpenAI mode when API key is missing."""

    def test_openai_mode_without_key_raises(
        self, sample_profile: ClientProfile, sample_keyword_plan: dict, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """OpenAI mode without API key raises RuntimeError."""
        monkeypatch.setenv("CONTENT_FACTORY_GENERATOR", "openai")
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)

        with pytest.raises(RuntimeError, match="OPENAI_API_KEY"):
            generate_draft(profile=sample_profile, keyword_plan=sample_keyword_plan)

    def test_auto_mode_falls_back_without_key(
        self, sample_profile: ClientProfile, sample_keyword_plan: dict, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Auto mode falls back to deterministic when OpenAI fails."""
        monkeypatch.setenv("CONTENT_FACTORY_GENERATOR", "auto")
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)

        result = generate_draft(profile=sample_profile, keyword_plan=sample_keyword_plan)

        assert isinstance(result, DraftResult)
        assert result.draft["_generator"]["mode"] == "fallback_deterministic"
        assert "error" in result.draft["_generator"]
