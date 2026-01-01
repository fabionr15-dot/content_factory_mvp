from __future__ import annotations

import re

_PERCENT_RE = re.compile(r"\b\d{1,3}\s*%\b")
_SUPERLATIVES_RE = re.compile(
    r"\b(best|top|number\s*one|#1|leading|guaranteed|always|never)\b",
    re.IGNORECASE,
)


def enforce_claims_policy(text: str, sources_present: bool) -> None:
    """
    MVP guardrails:
    If no sources are present, forbid percent claims and a conservative list of superlatives.
    Extension point: allow structured citations per section and whitelisting.
    """
    if sources_present:
        return

    if _PERCENT_RE.search(text):
        raise RuntimeError("Claims policy failed: percent claim found but no sources provided")

    if _SUPERLATIVES_RE.search(text):
        raise RuntimeError("Claims policy failed: superlative claim found but no sources provided")
