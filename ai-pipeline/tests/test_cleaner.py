"""Tests for text cleaning module."""

from src.ingest.cleaner import clean_text


def test_clean_text_normalizes_whitespace():
    text = "Hello   world\t\tfoo"
    result = clean_text(text)
    assert "\t" not in result
    assert "   " not in result


def test_clean_text_removes_null_bytes():
    text = "Hello\x00world"
    result = clean_text(text)
    assert "\x00" not in result
    assert "Hello" in result
    assert "world" in result


def test_clean_text_limits_newlines():
    text = "a\n\n\n\n\n\n\n\n\n\nb"
    result = clean_text(text)
    assert result.count("\n") <= 4


def test_clean_text_strips():
    text = "  hello  "
    result = clean_text(text)
    assert result == "hello"


def test_clean_text_empty():
    assert clean_text("") == ""
    assert clean_text(None) == ""


def test_clean_text_preserves_content():
    text = "This is a normal sentence with proper content."
    result = clean_text(text)
    assert result == text
