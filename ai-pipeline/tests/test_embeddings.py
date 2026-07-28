"""Tests for embedding module (lightweight, no model loading)."""

import numpy as np
from src.embeddings.similarity import cosine_similarity, dot_product, VectorIndex


def test_cosine_similarity_identical():
    vec = [1.0, 0.0, 0.0]
    score = cosine_similarity(vec, vec)
    assert abs(score - 1.0) < 1e-6


def test_cosine_similarity_orthogonal():
    a = [1.0, 0.0]
    b = [0.0, 1.0]
    score = cosine_similarity(a, b)
    assert abs(score) < 1e-6


def test_cosine_similarity_opposite():
    a = [1.0, 0.0]
    b = [-1.0, 0.0]
    score = cosine_similarity(a, b)
    assert abs(score + 1.0) < 1e-6


def test_cosine_similarity_empty():
    assert cosine_similarity([], []) == 0.0
    assert cosine_similarity([1.0], []) == 0.0


def test_dot_product_basic():
    a = [1.0, 2.0, 3.0]
    b = [4.0, 5.0, 6.0]
    assert abs(dot_product(a, b) - 32.0) < 1e-6


def test_vector_index_add_and_search():
    idx = VectorIndex()
    idx.add("doc1", [1.0, 0.0, 0.0])
    idx.add("doc2", [0.0, 1.0, 0.0])
    idx.add("doc3", [0.9, 0.1, 0.0])

    results = idx.search([1.0, 0.0, 0.0], top_k=2)
    assert len(results) == 2
    assert results[0][0] == "doc1"  # Most similar


def test_vector_index_len():
    idx = VectorIndex()
    assert idx.len() == 0
    idx.add("a", [1.0])
    assert idx.len() == 1
