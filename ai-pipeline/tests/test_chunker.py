"""Tests for text chunking module."""

from src.ingest.chunker import chunk_text


def test_chunk_text_basic():
    text = "Sentence one. Sentence two. Sentence three. Sentence four."
    chunks = chunk_text(text, max_size=10, overlap=2)
    assert len(chunks) > 0
    assert all(isinstance(c, str) for c in chunks)


def test_chunk_text_empty():
    assert chunk_text("") == []
    assert chunk_text("   ") == []


def test_chunk_text_short_text():
    text = "Short text."
    chunks = chunk_text(text, max_size=100)
    assert len(chunks) == 1
    assert chunks[0] == text


def test_chunk_text_respects_max_size():
    text = ". ".join(f"Sentence {i}" for i in range(50))
    chunks = chunk_text(text, max_size=20, overlap=5)
    for chunk in chunks:
        word_count = len(chunk.split())
        assert word_count <= 30  # Some overlap is expected


def test_chunk_text_overlap():
    text = ". ".join(f"Word{i}" for i in range(100))
    chunks = chunk_text(text, max_size=15, overlap=5)
    assert len(chunks) > 1
