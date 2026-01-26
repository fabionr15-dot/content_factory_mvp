"""Unit tests for content_factory.utils.text_guards module."""
from __future__ import annotations

import pytest

from content_factory.utils.text_guards import enforce_claims_policy


class TestEnforceClaimsPolicyWithSources:
    """Tests for enforce_claims_policy when sources are present."""

    def test_allows_percent_with_sources(self) -> None:
        """Percent claims are allowed when sources are present."""
        text = "Our service improves efficiency by 50%"
        # Should not raise
        enforce_claims_policy(text, sources_present=True)

    def test_allows_superlatives_with_sources(self) -> None:
        """Superlative claims are allowed when sources are present."""
        text = "We are the best in the industry"
        # Should not raise
        enforce_claims_policy(text, sources_present=True)

    def test_allows_multiple_claims_with_sources(self) -> None:
        """Multiple claims are allowed when sources are present."""
        text = "The #1 leading provider with 99% satisfaction guaranteed"
        # Should not raise
        enforce_claims_policy(text, sources_present=True)


class TestEnforceClaimsPolicyWithoutSources:
    """Tests for enforce_claims_policy when no sources are present."""

    def test_allows_neutral_text(self) -> None:
        """Neutral text without claims is allowed."""
        text = "We provide garden maintenance services in Cyprus."
        # Should not raise
        enforce_claims_policy(text, sources_present=False)

    def test_blocks_percent_before_word(self) -> None:
        """Percent immediately followed by word character is caught."""
        # Word boundary between % (non-word) and letter (word)
        text = "We achieved a 50%increase in quality"
        with pytest.raises(RuntimeError, match="percent claim found"):
            enforce_claims_policy(text, sources_present=False)

    def test_blocks_percent_before_digit(self) -> None:
        """Percent followed by digit (word char) is caught."""
        # Word boundary between % (non-word) and digit (word)
        text = "Ranges from 10%2 different levels"
        with pytest.raises(RuntimeError, match="percent claim found"):
            enforce_claims_policy(text, sources_present=False)

    def test_blocks_best_superlative(self) -> None:
        """'best' superlative is blocked without sources."""
        text = "We are the best provider"
        with pytest.raises(RuntimeError, match="superlative claim found"):
            enforce_claims_policy(text, sources_present=False)

    def test_blocks_top_superlative(self) -> None:
        """'top' superlative is blocked without sources."""
        text = "top rated service"
        with pytest.raises(RuntimeError, match="superlative claim found"):
            enforce_claims_policy(text, sources_present=False)

    def test_blocks_number_one(self) -> None:
        """'number one' is blocked without sources."""
        text = "the number one choice"
        with pytest.raises(RuntimeError, match="superlative claim found"):
            enforce_claims_policy(text, sources_present=False)

    def test_blocks_number_one_phrase(self) -> None:
        """'number one' phrase is blocked without sources."""
        # The regex matches "number one" or "number\s*one"
        text = "We are the number one choice"
        with pytest.raises(RuntimeError, match="superlative claim found"):
            enforce_claims_policy(text, sources_present=False)

    def test_blocks_leading(self) -> None:
        """'leading' is blocked without sources."""
        text = "a leading company"
        with pytest.raises(RuntimeError, match="superlative claim found"):
            enforce_claims_policy(text, sources_present=False)

    def test_blocks_guaranteed(self) -> None:
        """'guaranteed' is blocked without sources."""
        text = "satisfaction guaranteed"
        with pytest.raises(RuntimeError, match="superlative claim found"):
            enforce_claims_policy(text, sources_present=False)

    def test_blocks_always(self) -> None:
        """'always' is blocked without sources."""
        text = "we always deliver on time"
        with pytest.raises(RuntimeError, match="superlative claim found"):
            enforce_claims_policy(text, sources_present=False)

    def test_blocks_never(self) -> None:
        """'never' is blocked without sources."""
        text = "we never fail"
        with pytest.raises(RuntimeError, match="superlative claim found"):
            enforce_claims_policy(text, sources_present=False)

    def test_case_insensitive_superlatives(self) -> None:
        """Superlatives are detected case-insensitively."""
        test_cases = ["BEST", "Best", "bEsT", "TOP", "LEADING"]
        for word in test_cases:
            text = f"We are the {word} provider"
            with pytest.raises(RuntimeError, match="superlative claim found"):
                enforce_claims_policy(text, sources_present=False)
