"""Unit tests for content_factory.generators.deterministic module."""
from __future__ import annotations

import pytest

from content_factory.generators.base import DraftResult
from content_factory.generators.deterministic import generate_draft_deterministic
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
        brand=Brand(name="Aegean Garden Studio", voice="professional", language="en"),
        business=Business(
            industry="landscaping",
            service_area="Cyprus",
            offers=["garden maintenance", "garden design"],
            differentiators=["quality", "reliability"],
        ),
        seo=Seo(primary_topics=["landscaping Cyprus"], avoid_claims=True),
        publishing=Publishing(
            canonical_base_url="https://example.com/blog",
            contact_cta="Contact us for a free consultation!",
        ),
    )


@pytest.fixture
def sample_keyword_plan() -> dict:
    """Create a sample keyword plan for testing."""
    return {
        "primary": ["garden maintenance", "landscaping Cyprus"],
        "secondary": ["irrigation", "seasonal cleanup"],
    }


class TestGenerateDraftDeterministic:
    """Tests for generate_draft_deterministic function."""

    def test_returns_draft_result(
        self, sample_profile: ClientProfile, sample_keyword_plan: dict
    ) -> None:
        """Returns a DraftResult instance."""
        result = generate_draft_deterministic(
            profile=sample_profile, keyword_plan=sample_keyword_plan
        )
        assert isinstance(result, DraftResult)

    def test_draft_has_required_fields(
        self, sample_profile: ClientProfile, sample_keyword_plan: dict
    ) -> None:
        """Draft contains all required fields."""
        result = generate_draft_deterministic(
            profile=sample_profile, keyword_plan=sample_keyword_plan
        )
        draft = result.draft

        assert "title" in draft
        assert "h1" in draft
        assert "intro" in draft
        assert "sections" in draft
        assert "service_area" in draft
        assert "contact_cta" in draft
        assert "topic" in draft

    def test_uses_profile_brand_name(
        self, sample_profile: ClientProfile, sample_keyword_plan: dict
    ) -> None:
        """Draft uses brand name from profile."""
        result = generate_draft_deterministic(
            profile=sample_profile, keyword_plan=sample_keyword_plan
        )
        # Brand name should appear somewhere in the content
        sections_text = str(result.draft["sections"])
        assert "Aegean Garden Studio" in sections_text

    def test_uses_profile_service_area(
        self, sample_profile: ClientProfile, sample_keyword_plan: dict
    ) -> None:
        """Draft uses service_area from profile."""
        result = generate_draft_deterministic(
            profile=sample_profile, keyword_plan=sample_keyword_plan
        )
        assert result.draft["service_area"] == "Cyprus"
        assert "Cyprus" in result.draft["title"]

    def test_uses_profile_contact_cta(
        self, sample_profile: ClientProfile, sample_keyword_plan: dict
    ) -> None:
        """Draft uses contact_cta from profile."""
        result = generate_draft_deterministic(
            profile=sample_profile, keyword_plan=sample_keyword_plan
        )
        assert result.draft["contact_cta"] == "Contact us for a free consultation!"

    def test_uses_first_offer_in_title(
        self, sample_profile: ClientProfile, sample_keyword_plan: dict
    ) -> None:
        """Title includes the first offer from the profile."""
        result = generate_draft_deterministic(
            profile=sample_profile, keyword_plan=sample_keyword_plan
        )
        # First offer is "garden maintenance"
        assert "Garden Maintenance" in result.draft["title"]

    def test_uses_keyword_plan_topic(
        self, sample_profile: ClientProfile, sample_keyword_plan: dict
    ) -> None:
        """Draft uses topic from keyword plan."""
        result = generate_draft_deterministic(
            profile=sample_profile, keyword_plan=sample_keyword_plan
        )
        # First primary topic
        assert result.draft["topic"] == "garden maintenance"

    def test_sections_have_required_structure(
        self, sample_profile: ClientProfile, sample_keyword_plan: dict
    ) -> None:
        """Each section has required fields."""
        result = generate_draft_deterministic(
            profile=sample_profile, keyword_plan=sample_keyword_plan
        )
        sections = result.draft["sections"]

        assert isinstance(sections, list)
        assert len(sections) >= 1

        for section in sections:
            assert "id" in section
            assert "title" in section
            assert "paragraphs" in section
            assert "bullets" in section

    def test_empty_sources_list(
        self, sample_profile: ClientProfile, sample_keyword_plan: dict
    ) -> None:
        """Deterministic generator returns empty sources list."""
        result = generate_draft_deterministic(
            profile=sample_profile, keyword_plan=sample_keyword_plan
        )
        assert result.sources_used == []

    def test_handles_empty_keyword_plan(self, sample_profile: ClientProfile) -> None:
        """Handles empty or None keyword plan."""
        result = generate_draft_deterministic(profile=sample_profile, keyword_plan={})
        assert result.draft["topic"] == "garden maintenance"

    def test_handles_none_keyword_plan(self, sample_profile: ClientProfile) -> None:
        """Handles None keyword plan."""
        result = generate_draft_deterministic(profile=sample_profile, keyword_plan=None)
        assert "topic" in result.draft

    def test_handles_profile_with_single_offer(self) -> None:
        """Works with profile that has only one offer."""
        profile = ClientProfile(
            version="1.0",
            client_id="test",
            brand=Brand(name="Test", voice="voice", language="en"),
            business=Business(
                industry="industry",
                service_area="Area",
                offers=["single offer"],
            ),
            seo=Seo(primary_topics=["topic"]),
            publishing=Publishing(
                canonical_base_url="https://example.com",
                contact_cta="CTA",
            ),
        )
        result = generate_draft_deterministic(profile=profile, keyword_plan={})
        assert "Single Offer" in result.draft["title"]
