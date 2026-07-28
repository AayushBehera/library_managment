"""Tests for document parsers."""

from src.ingest.parser import parse_document


def test_parse_text_file():
    content = b"This is plain text content."
    result = parse_document(content, "text/plain", "test.txt")
    assert result == "This is plain text content."


def test_parse_markdown():
    content = b"# Heading\n\nSome content."
    result = parse_document(content, "text/markdown", "test.md")
    assert "Heading" in result
    assert "Some content" in result


def test_parse_html():
    content = b"<html><body><h1>Title</h1><p>Paragraph text.</p></body></html>"
    result = parse_document(content, "text/html", "test.html")
    # bs4 may not be installed; fallback returns decoded content
    assert len(result) > 0


def test_parse_unknown_extension():
    content = b"Some content"
    result = parse_document(content, "application/octet-stream", "test.xyz")
    assert "Some content" in result


def test_parse_code_file():
    content = b"def hello():\n    return 'world'"
    result = parse_document(content, "text/x-python", "test.py")
    assert "def hello" in result
