"""AI-powered document summarization."""

import logging
from typing import List

from ..ai_provider import get_ai_provider

logger = logging.getLogger(__name__)


def extractive_summary(text: str, max_sentences: int = 5) -> str:
    """Generate an extractive summary by selecting key sentences."""
    if not text or not text.strip():
        return ""

    sentences = [s.strip() for s in text.split(".") if s.strip() and len(s.strip()) > 20]

    if not sentences:
        return text[:500]

    scored = []
    for i, sentence in enumerate(sentences):
        score = 0.0

        if i < 3:
            score += 0.3
        if i >= len(sentences) - 2:
            score += 0.2

        words = len(sentence.split())
        if 10 < words < 40:
            score += 0.2

        important_words = {
            "result", "conclude", "findings", "significant", "important",
            "novel", "propose", "method", "approach", "demonstrate",
            "show", "analysis", "contribution", "key", "primary",
        }
        sentence_lower = sentence.lower()
        for word in important_words:
            if word in sentence_lower:
                score += 0.1
                break

        scored.append((score, i, sentence))

    scored.sort(key=lambda x: x[0], reverse=True)
    top = sorted(scored[:max_sentences], key=lambda x: x[1])

    return ". ".join(s[2] for s in top) + "."


def extract_key_points(text: str, max_points: int = 5) -> List[str]:
    """Extract key points from document text."""
    if not text:
        return []

    sentences = [s.strip() for s in text.split(".") if s.strip() and len(s.strip()) > 30]

    scored = []
    for sentence in sentences:
        score = 0.0
        sentence_lower = sentence.lower()

        key_phrases = [
            "we propose", "we show", "our method", "the key",
            "importantly", "significant", "novel", "contribution",
            "we find", "results show", "in conclusion", "this paper",
            "the main", "primary", "first", "important",
        ]
        for phrase in key_phrases:
            if phrase in sentence_lower:
                score += 1.0
                break

        if score > 0:
            scored.append((score, sentence))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [s[1].strip() + "." for s in scored[:max_points]]


def summarize(text: str, max_length: int = 200) -> str:
    """Generate an abstractive summary using the configured AI provider."""
    try:
        provider = get_ai_provider()
        return provider.summarize(text, max_length=max_length)
    except Exception as e:
        logger.warning(f"AI summarization failed, falling back to extractive: {e}")
        return extractive_summary(text, max_sentences=3)