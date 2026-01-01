from __future__ import annotations

import re


_DOCTYPE_RE = re.compile(r"<!doctype html>", re.IGNORECASE)
_LANG_EN_RE = re.compile(r'<html[^>]*\slang="en"[^>]*>', re.IGNORECASE)
_H1_RE = re.compile(r"<h1\b", re.IGNORECASE)
_META_DESC_RE = re.compile(r'<meta\s+name="description"\s+content="[^"]{10,}"\s*/?>', re.IGNORECASE)
_CANONICAL_RE = re.compile(r'<link\s+rel="canonical"\s+href="[^"]{5,}"\s*/?>', re.IGNORECASE)


def validate_html_basic(html: str) -> None:
    if not _DOCTYPE_RE.search(html):
        raise RuntimeError("HTML validation failed: missing doctype")

    if not _LANG_EN_RE.search(html):
        raise RuntimeError("HTML validation failed: missing lang=en")

    h1_count = len(_H1_RE.findall(html))
    if h1_count != 1:
        raise RuntimeError(f"HTML validation failed: expected 1 h1, got {h1_count}")

    if not _META_DESC_RE.search(html):
        raise RuntimeError("HTML validation failed: missing meta description")

    if not _CANONICAL_RE.search(html):
        raise RuntimeError("HTML validation failed: missing canonical link")
