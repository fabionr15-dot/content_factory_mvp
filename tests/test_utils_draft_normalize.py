"""Unit tests for content_factory.utils.draft_normalize module."""
from __future__ import annotations

import pytest

from content_factory.models.client_profile import (
    Brand,
    Business,
    ClientProfile,
    Publishing,
    Seo,
)
from content_factory.utils.draft_normalize import normalize_draft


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
            contact_cta="Contact us today!",
        ),
    )


class TestNormalizeDraft:
    """Tests for normalize_draft function."""

    def test_sets_service_area_from_profile(self, sample_profile: ClientProfile) -> None:
        """service_area is always set from profile."""
        draft = {"service_area": "Wrong Area"}
        result = normalize_draft(draft=draft, profile=sample_profile)
        assert result["service_area"] == "Cyprus"

    def test_sets_contact_cta_from_profile(self, sample_profile: ClientProfile) -> None:
        """contact_cta is always set from profile."""
        draft = {"contact_cta": "Wrong CTA"}
        result = normalize_draft(draft=draft, profile=sample_profile)
        assert result["contact_cta"] == "Contact us today!"

    def test_preserves_other_fields(self, sample_profile: ClientProfile) -> None:
        """Other fields in draft are preserved."""
        draft = {
            "title": "My Title",
            "h1": "My Heading",
            "intro": "Introduction text",
            "custom_field": "custom value",
        }
        result = normalize_draft(draft=draft, profile=sample_profile)
        assert result["title"] == "My Title"
        assert result["h1"] == "My Heading"
        assert result["intro"] == "Introduction text"
        assert result["custom_field"] == "custom value"

    def test_clamps_topic_with_words(self, sample_profile: ClientProfile) -> None:
        """topic field with words is clamped at word boundary."""
        # Use words to ensure word-boundary clamping works
        long_topic = " ".join(["word"] * 50)  # Much longer than 120 chars
        draft = {"topic": long_topic}
        result = normalize_draft(draft=draft, profile=sample_profile)
        assert len(result["topic"]) <= 120

    def test_clamps_title_with_words(self, sample_profile: ClientProfile) -> None:
        """title field with words is clamped at word boundary."""
        long_title = " ".join(["word"] * 50)  # Much longer than 160 chars
        draft = {"title": long_title}
        result = normalize_draft(draft=draft, profile=sample_profile)
        assert len(result["title"]) <= 160

    def test_clamps_h1_with_words(self, sample_profile: ClientProfile) -> None:
        """h1 field with words is clamped at word boundary."""
        long_h1 = " ".join(["word"] * 50)  # Much longer than 160 chars
        draft = {"h1": long_h1}
        result = normalize_draft(draft=draft, profile=sample_profile)
        assert len(result["h1"]) <= 160

    def test_clamps_intro_with_words(self, sample_profile: ClientProfile) -> None:
        """intro field with words is clamped at word boundary."""
        long_intro = " ".join(["word"] * 200)  # Much longer than 800 chars
        draft = {"intro": long_intro}
        result = normalize_draft(draft=draft, profile=sample_profile)
        assert len(result["intro"]) <= 800

    def test_clamp_preserves_word_boundaries(self, sample_profile: ClientProfile) -> None:
        """Clamping tries to preserve word boundaries."""
        # Create a string with words that would be cut in the middle
        words = ["word"] * 40  # 40 * 5 = 200 chars with spaces
        long_topic = " ".join(words)
        draft = {"topic": long_topic}
        result = normalize_draft(draft=draft, profile=sample_profile)
        # Result should not end with partial word
        assert not result["topic"].endswith("wor")
        assert not result["topic"].endswith("wo")
        assert not result["topic"].endswith("w")

    def test_clamp_removes_trailing_punctuation(self, sample_profile: ClientProfile) -> None:
        """Clamping removes trailing punctuation."""
        # String that when clamped would end with punctuation
        draft = {"topic": "word, " * 30}
        result = normalize_draft(draft=draft, profile=sample_profile)
        assert not result["topic"].endswith(",")
        assert not result["topic"].endswith(";")
        assert not result["topic"].endswith(":")
        assert not result["topic"].endswith("-")

    def test_normalizes_whitespace(self, sample_profile: ClientProfile) -> None:
        """Multiple whitespace is normalized to single space."""
        draft = {"topic": "hello    world   test"}
        result = normalize_draft(draft=draft, profile=sample_profile)
        assert result["topic"] == "hello world test"

    def test_handles_missing_optional_fields(self, sample_profile: ClientProfile) -> None:
        """Missing optional fields don't cause errors."""
        draft = {}
        result = normalize_draft(draft=draft, profile=sample_profile)
        # Should still have required fields from profile
        assert result["service_area"] == "Cyprus"
        assert result["contact_cta"] == "Contact us today!"

    def test_handles_non_string_topic(self, sample_profile: ClientProfile) -> None:
        """Non-string topic is not modified."""
        draft = {"topic": 123}
        result = normalize_draft(draft=draft, profile=sample_profile)
        assert result["topic"] == 123

    def test_does_not_modify_original_draft(self, sample_profile: ClientProfile) -> None:
        """Original draft dict is not modified."""
        draft = {"title": "Original Title", "service_area": "Original Area"}
        normalize_draft(draft=draft, profile=sample_profile)
        assert draft["service_area"] == "Original Area"
