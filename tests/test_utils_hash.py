"""Unit tests for content_factory.utils.hash module."""
from __future__ import annotations

from pathlib import Path

from content_factory.utils.hash import file_sha256


def test_file_sha256_returns_hex_string(tmp_path: Path) -> None:
    """file_sha256 returns a valid hex string."""
    test_file = tmp_path / "test.txt"
    test_file.write_text("hello world")

    result = file_sha256(test_file)

    # SHA256 produces 64 hex characters
    assert len(result) == 64
    assert all(c in "0123456789abcdef" for c in result)


def test_file_sha256_known_value(tmp_path: Path) -> None:
    """file_sha256 returns correct hash for known input."""
    test_file = tmp_path / "test.txt"
    test_file.write_bytes(b"hello")

    result = file_sha256(test_file)

    # SHA256 of "hello" is well-known
    expected = "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
    assert result == expected


def test_file_sha256_empty_file(tmp_path: Path) -> None:
    """file_sha256 handles empty files."""
    test_file = tmp_path / "empty.txt"
    test_file.write_bytes(b"")

    result = file_sha256(test_file)

    # SHA256 of empty string
    expected = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    assert result == expected


def test_file_sha256_binary_content(tmp_path: Path) -> None:
    """file_sha256 correctly hashes binary content."""
    test_file = tmp_path / "binary.bin"
    test_file.write_bytes(bytes([0, 1, 2, 255, 254, 253]))

    result = file_sha256(test_file)

    assert len(result) == 64
    assert all(c in "0123456789abcdef" for c in result)


def test_file_sha256_same_content_same_hash(tmp_path: Path) -> None:
    """Same content produces same hash."""
    file1 = tmp_path / "file1.txt"
    file2 = tmp_path / "file2.txt"
    content = "identical content"

    file1.write_text(content)
    file2.write_text(content)

    assert file_sha256(file1) == file_sha256(file2)


def test_file_sha256_different_content_different_hash(tmp_path: Path) -> None:
    """Different content produces different hash."""
    file1 = tmp_path / "file1.txt"
    file2 = tmp_path / "file2.txt"

    file1.write_text("content A")
    file2.write_text("content B")

    assert file_sha256(file1) != file_sha256(file2)
