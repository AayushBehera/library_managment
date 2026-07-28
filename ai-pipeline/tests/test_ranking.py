"""Tests for ranking module."""

from src.ranking.ranker import (
    bm25_score,
    reciprocal_rank_fusion,
    compute_confidence,
    explain_match,
)
from src.ranking.trust_scorer import compute_trust_score
from src.ranking.summarizer import extractive_summary, extract_key_points


def test_bm25_score_basic():
    query = ["python", "programming"]
    doc = ["python", "is", "a", "programming", "language"]
    score = bm25_score(query, doc)
    assert score > 0


def test_bm25_score_no_match():
    query = ["java"]
    doc = ["python", "is", "great"]
    score = bm25_score(query, doc)
    assert score == 0.0


def test_bm25_score_empty():
    assert bm25_score([], ["hello"]) == 0.0
    assert bm25_score(["hello"], []) == 0.0


def test_rrf_fusion():
    ranking1 = [
        {"document_id": "doc1", "title": "First"},
        {"document_id": "doc2", "title": "Second"},
    ]
    ranking2 = [
        {"document_id": "doc2", "title": "Second"},
        {"document_id": "doc1", "title": "First"},
    ]
    result = reciprocal_rank_fusion([ranking1, ranking2])
    assert len(result) == 2
    assert all("rrf_score" in r for r in result)


def test_compute_confidence():
    c = compute_confidence(0.9, 0.8, 300)
    assert 0.0 <= c <= 1.0
    assert c > 0.5  # High scores should produce high confidence


def test_explain_match():
    doc = {"title": "Python Guide", "domain": "programming"}
    explanation = explain_match("python tutorial", doc, 0.8)
    assert "match" in explanation.lower()
    assert "Python Guide" in explanation


def test_trust_score_known_source():
    score = compute_trust_score(source="arxiv", doc_type="RESEARCH_PAPER")
    assert score > 0.7


def test_trust_score_unknown_source():
    score = compute_trust_score(source="random-blog.com", doc_type="NOTE")
    assert 0.0 <= score <= 1.0


def test_extractive_summary():
    text = "First important sentence. Second key finding. Third conclusion. " * 10
    summary = extractive_summary(text, max_sentences=3)
    assert len(summary) > 0
    assert len(summary) < len(text)


def test_extract_key_points():
    text = "We propose a new method. The results show significant improvement. In conclusion, this works."
    points = extract_key_points(text, max_points=3)
    assert isinstance(points, list)
