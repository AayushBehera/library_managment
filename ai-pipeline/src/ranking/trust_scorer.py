"""Source credibility and trust scoring."""

import logging
from typing import Optional

logger = logging.getLogger(__name__)

# Known trusted sources and their base trust scores
TRUSTED_SOURCES = {
    "arxiv": 0.9,
    "ieee": 0.95,
    "acm": 0.95,
    "springer": 0.9,
    "elsevier": 0.9,
    "nature": 0.95,
    "science": 0.95,
    "pubmed": 0.9,
    "github": 0.7,
    "stackoverflow": 0.6,
    "wikipedia": 0.6,
    "o-reilly": 0.85,
    "mit-press": 0.9,
    "cambridge": 0.9,
    "oxford": 0.9,
}

# Document type trust modifiers
DOC_TYPE_MODIFIERS = {
    "RESEARCH_PAPER": 0.1,
    "THESIS": 0.08,
    "BOOK": 0.05,
    "REPORT": 0.02,
    "ARTICLE": 0.0,
    "MANUAL": 0.02,
    "CODE": -0.05,
    "LEGAL": 0.05,
    "NOTE": -0.1,
}


def compute_trust_score(
    source: Optional[str] = None,
    doc_type: Optional[str] = None,
    has_references: bool = False,
    has_abstract: bool = False,
    author_count: int = 0,
    year: Optional[int] = None,
) -> float:
    """Compute a trust score for a document based on multiple signals."""
    score = 0.5  # Base score

    # Source trust
    if source:
        source_lower = source.lower().strip()
        for known_source, known_score in TRUSTED_SOURCES.items():
            if known_source in source_lower:
                score = known_score
                break

    # Document type modifier
    if doc_type and doc_type in DOC_TYPE_MODIFIERS:
        score += DOC_TYPE_MODIFIERS[doc_type]

    # Has references (peer-reviewed indicator)
    if has_references:
        score += 0.05

    # Has abstract
    if has_abstract:
        score += 0.02

    # Multiple authors (collaborative work tends to be more reliable)
    if author_count > 1:
        score += min(0.05, author_count * 0.01)

    # Recency factor
    if year:
        current_year = 2025
        age = current_year - year
        if age < 3:
            score += 0.03
        elif age > 20:
            score -= 0.02

    return round(max(0.0, min(1.0, score)), 4)
