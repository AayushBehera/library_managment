"""Tests for ingestion pipeline."""

from src.ingest.pipeline import IngestionPipeline


def test_ingest_text_content():
    pipe = IngestionPipeline()
    result = pipe.ingest(
        content=b"This is a test document with enough content to be chunked properly. " * 20,
        filename="test.txt",
        content_type="text/plain",
        metadata={"title": "Test Document", "domain": "testing"},
    )
    assert result["success"] is True
    assert result["chunks_created"] > 0
    assert result["document_id"] is not None


def test_ingest_empty_content():
    pipe = IngestionPipeline()
    result = pipe.ingest(
        content=b"",
        filename="empty.txt",
        content_type="text/plain",
    )
    # Empty content should still produce a document (with empty text)
    assert result["document_id"] is not None


def test_ingest_with_metadata():
    pipe = IngestionPipeline()
    result = pipe.ingest(
        content=b"Research paper content about machine learning. " * 10,
        filename="paper.txt",
        content_type="text/plain",
        metadata={
            "title": "ML Paper",
            "authors": "Smith et al.",
            "domain": "machine-learning",
            "doc_type": "RESEARCH_PAPER",
        },
    )
    assert result["success"] is True
    assert "metadata" in result
