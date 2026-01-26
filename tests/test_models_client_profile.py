"""Unit tests for content_factory.models.client_profile module."""
from __future__ import annotations

import pytest
from pydantic import ValidationError

from content_factory.models.client_profile import (
    Brand,
    Business,
    ClientProfile,
    Publishing,
    Seo,
)


class TestBrand:
    """Tests for Brand model."""

    def test_valid_brand(self) -> None:
        """Valid brand data creates a Brand instance."""
        brand = Brand(name="Test Brand", voice="professional", language="en")
        assert brand.name == "Test Brand"
        assert brand.voice == "professional"
        assert brand.language == "en"

    def test_name_required(self) -> None:
        """Brand name cannot be empty."""
        with pytest.raises(ValidationError):
            Brand(name="", voice="professional", language="en")

    def test_voice_required(self) -> None:
        """Brand voice cannot be empty."""
        with pytest.raises(ValidationError):
            Brand(name="Test", voice="", language="en")

    def test_language_must_be_en(self) -> None:
        """Only 'en' is accepted as language."""
        with pytest.raises(ValidationError):
            Brand(name="Test", voice="professional", language="de")


class TestBusiness:
    """Tests for Business model."""

    def test_valid_business(self) -> None:
        """Valid business data creates a Business instance."""
        business = Business(
            industry="landscaping",
            service_area="Cyprus",
            offers=["garden maintenance"],
            differentiators=["quality"],
        )
        assert business.industry == "landscaping"
        assert business.service_area == "Cyprus"
        assert business.offers == ["garden maintenance"]
        assert business.differentiators == ["quality"]

    def test_industry_required(self) -> None:
        """Industry cannot be empty."""
        with pytest.raises(ValidationError):
            Business(
                industry="",
                service_area="Cyprus",
                offers=["service"],
            )

    def test_service_area_required(self) -> None:
        """service_area cannot be empty."""
        with pytest.raises(ValidationError):
            Business(
                industry="landscaping",
                service_area="",
                offers=["service"],
            )

    def test_offers_required(self) -> None:
        """offers list must have at least one item."""
        with pytest.raises(ValidationError):
            Business(
                industry="landscaping",
                service_area="Cyprus",
                offers=[],
            )

    def test_differentiators_optional(self) -> None:
        """differentiators defaults to empty list."""
        business = Business(
            industry="landscaping",
            service_area="Cyprus",
            offers=["service"],
        )
        assert business.differentiators == []


class TestSeo:
    """Tests for Seo model."""

    def test_valid_seo(self) -> None:
        """Valid SEO data creates a Seo instance."""
        seo = Seo(primary_topics=["topic1", "topic2"], avoid_claims=True)
        assert seo.primary_topics == ["topic1", "topic2"]
        assert seo.avoid_claims is True

    def test_primary_topics_required(self) -> None:
        """primary_topics must have at least one item."""
        with pytest.raises(ValidationError):
            Seo(primary_topics=[])

    def test_avoid_claims_defaults_true(self) -> None:
        """avoid_claims defaults to True."""
        seo = Seo(primary_topics=["topic"])
        assert seo.avoid_claims is True

    def test_avoid_claims_can_be_false(self) -> None:
        """avoid_claims can be set to False."""
        seo = Seo(primary_topics=["topic"], avoid_claims=False)
        assert seo.avoid_claims is False


class TestPublishing:
    """Tests for Publishing model."""

    def test_valid_publishing(self) -> None:
        """Valid publishing data creates a Publishing instance."""
        pub = Publishing(
            canonical_base_url="https://example.com",
            contact_cta="Contact us!",
        )
        assert str(pub.canonical_base_url) == "https://example.com/"
        assert pub.contact_cta == "Contact us!"

    def test_canonical_base_url_must_be_valid_url(self) -> None:
        """canonical_base_url must be a valid HTTP URL."""
        with pytest.raises(ValidationError):
            Publishing(
                canonical_base_url="not-a-url",
                contact_cta="Contact us!",
            )

    def test_contact_cta_required(self) -> None:
        """contact_cta cannot be empty."""
        with pytest.raises(ValidationError):
            Publishing(
                canonical_base_url="https://example.com",
                contact_cta="",
            )


class TestClientProfile:
    """Tests for ClientProfile model."""

    def test_valid_profile(self) -> None:
        """Valid profile data creates a ClientProfile instance."""
        profile = ClientProfile(
            version="1.0",
            client_id="test_client",
            brand=Brand(name="Brand", voice="professional", language="en"),
            business=Business(
                industry="landscaping",
                service_area="Cyprus",
                offers=["maintenance"],
            ),
            seo=Seo(primary_topics=["gardening"]),
            publishing=Publishing(
                canonical_base_url="https://example.com",
                contact_cta="Contact us!",
            ),
        )
        assert profile.version == "1.0"
        assert profile.client_id == "test_client"

    def test_version_required(self) -> None:
        """version cannot be empty."""
        with pytest.raises(ValidationError):
            ClientProfile(
                version="",
                client_id="test",
                brand=Brand(name="Brand", voice="voice", language="en"),
                business=Business(
                    industry="ind",
                    service_area="area",
                    offers=["offer"],
                ),
                seo=Seo(primary_topics=["topic"]),
                publishing=Publishing(
                    canonical_base_url="https://example.com",
                    contact_cta="cta",
                ),
            )

    def test_client_id_required(self) -> None:
        """client_id cannot be empty."""
        with pytest.raises(ValidationError):
            ClientProfile(
                version="1.0",
                client_id="",
                brand=Brand(name="Brand", voice="voice", language="en"),
                business=Business(
                    industry="ind",
                    service_area="area",
                    offers=["offer"],
                ),
                seo=Seo(primary_topics=["topic"]),
                publishing=Publishing(
                    canonical_base_url="https://example.com",
                    contact_cta="cta",
                ),
            )

    def test_from_json_dict(self) -> None:
        """ClientProfile can be created from a dict (like JSON data)."""
        data = {
            "version": "1.0",
            "client_id": "test_client",
            "brand": {"name": "Brand", "voice": "professional", "language": "en"},
            "business": {
                "industry": "landscaping",
                "service_area": "Cyprus",
                "offers": ["maintenance"],
                "differentiators": ["quality"],
            },
            "seo": {"primary_topics": ["gardening"], "avoid_claims": True},
            "publishing": {
                "canonical_base_url": "https://example.com",
                "contact_cta": "Contact us!",
            },
        }
        profile = ClientProfile.model_validate(data)
        assert profile.client_id == "test_client"
        assert profile.brand.name == "Brand"
        assert profile.business.service_area == "Cyprus"

    def test_missing_required_field_raises(self) -> None:
        """Missing required nested fields raise ValidationError."""
        data = {
            "version": "1.0",
            "client_id": "test_client",
            "brand": {"name": "Brand", "voice": "professional", "language": "en"},
            # Missing business, seo, publishing
        }
        with pytest.raises(ValidationError):
            ClientProfile.model_validate(data)
