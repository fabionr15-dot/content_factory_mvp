"""Unit tests for content_factory.utils.dates module."""
from __future__ import annotations

import re
from datetime import datetime, timezone

from content_factory.utils.dates import utc_now_iso, utc_run_id


def test_utc_now_iso_format() -> None:
    """utc_now_iso returns ISO 8601 format ending with Z."""
    result = utc_now_iso()
    # Should end with Z and be valid ISO format
    assert result.endswith("Z")
    # Should be parseable as ISO format
    dt = datetime.fromisoformat(result.replace("Z", "+00:00"))
    assert dt.tzinfo is not None


def test_utc_now_iso_no_microseconds() -> None:
    """utc_now_iso should not include microseconds."""
    result = utc_now_iso()
    # ISO format without microseconds: YYYY-MM-DDTHH:MM:SSZ
    assert re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$", result)


def test_utc_run_id_format() -> None:
    """utc_run_id returns expected format: YYYYMMDD_HHMMSSZ."""
    result = utc_run_id()
    assert re.match(r"^\d{8}_\d{6}Z$", result)


def test_utc_run_id_components() -> None:
    """utc_run_id contains valid date/time components."""
    result = utc_run_id()
    date_part = result[:8]
    time_part = result[9:15]

    # Verify date is valid
    year = int(date_part[:4])
    month = int(date_part[4:6])
    day = int(date_part[6:8])
    assert 2020 <= year <= 2100
    assert 1 <= month <= 12
    assert 1 <= day <= 31

    # Verify time is valid
    hour = int(time_part[:2])
    minute = int(time_part[2:4])
    second = int(time_part[4:6])
    assert 0 <= hour <= 23
    assert 0 <= minute <= 59
    assert 0 <= second <= 59


def test_utc_run_id_is_utc() -> None:
    """utc_run_id uses UTC timezone (ends with Z)."""
    result = utc_run_id()
    assert result.endswith("Z")
