"""Search result ranking with hybrid scoring."""

import math
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


def bm25_score(query_terms: List[str], doc_terms: List[str], avg_dl: float = 100, k1: float = 1.5, b: float = 0.75) -> float:
    """Compute BM25 score for a document."""
    doc_len = len(doc_terms)
    term_freq = {}
    for t in doc_terms:
        term_freq[t] = term_freq.get(t, 0) + 1

    score = 0.0
    for qt in query_terms:
        if qt in term_freq:
            tf = term_freq[qt]
            numerator = tf * (k1 + 1)
            denominator = tf + k1 * (1 - b + b * doc_len / avg_dl)
            score += numerator / denominator

    return score


def reciprocal_rank_fusion(rankings: List[List[dict]], k: int = 60) -> List[dict]:
    """Fuse multiple ranked lists using Reciprocal Rank Fusion."""
    scores: Dict[str, float] = {}
    doc_map: Dict[str, dict] = {}

    for ranking in rankings:
        for rank, item in enumerate(ranking, 1):
            doc_id = item.get("document_id", item.get("id", ""))
            if not doc_id:
                continue

            rrf_score = 1.0 / (k + rank)
            scores[doc_id] = scores.get(doc_id, 0) + rrf_score
            doc_map[doc_id] = item

    # Sort by combined RRF score
    sorted_ids = sorted(scores.keys(), key=lambda x: scores[x], reverse=True)

    results = []
    for doc_id in sorted_ids:
        item = doc_map[doc_id].copy()
        item["rrf_score"] = scores[doc_id]
        results.append(item)

    return results


def compute_confidence(relevance_score: float, trust_score: float, snippet_length: int) -> float:
    """Compute overall confidence score."""
    # Weight factors
    relevance_weight = 0.5
    trust_weight = 0.3
    completeness_weight = 0.2

    # Completeness based on snippet quality
    completeness = min(1.0, snippet_length / 200)

    confidence = (
        relevance_weight * relevance_score
        + trust_weight * trust_score
        + completeness_weight * completeness
    )

    return round(min(1.0, confidence), 4)


def explain_match(query: str, document: dict, score: float) -> str:
    """Generate a human-readable explanation of why a document matched."""
    doc_title = document.get("title", "Unknown")
    doc_domain = document.get("domain", "general")

    if score > 0.8:
        strength = "strong"
    elif score > 0.5:
        strength = "moderate"
    else:
        strength = "partial"

    parts = [
        f"This document is a {strength} match for your query.",
        f"It covers the topic '{doc_domain}' and is titled '{doc_title}'.",
    ]

    if score > 0.7:
        parts.append("The content closely aligns with your search terms.")
    elif score > 0.4:
        parts.append("The content is related but may cover adjacent topics.")
    else:
        parts.append("The connection is indirect — consider refining your query.")

    return " ".join(parts)
