"""Semantic text chunking for embedding and indexing."""

from typing import List


def chunk_text(
    text: str,
    max_size: int = 512,
    overlap: int = 64,
) -> List[str]:
    """Split text into overlapping chunks, respecting sentence boundaries."""
    if not text or not text.strip():
        return []

    # Split into sentences first
    sentences = _split_sentences(text)

    chunks: List[str] = []
    current_chunk: List[str] = []
    current_length = 0

    for sentence in sentences:
        sentence_length = len(sentence.split())

        if current_length + sentence_length > max_size and current_chunk:
            chunks.append(" ".join(current_chunk))

            # Overlap: keep last few sentences
            overlap_words = 0
            overlap_sentences = []
            for s in reversed(current_chunk):
                words = len(s.split())
                if overlap_words + words > overlap:
                    break
                overlap_sentences.insert(0, s)
                overlap_words += words

            current_chunk = overlap_sentences
            current_length = overlap_words

        current_chunk.append(sentence)
        current_length += sentence_length

    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return [c for c in chunks if c.strip()]


def _split_sentences(text: str) -> List[str]:
    """Split text into sentences."""
    import re

    # Split on sentence-ending punctuation followed by space/newline
    sentences = re.split(r"(?<=[.!?])\s+", text)

    # Merge very short sentences
    merged: List[str] = []
    buffer = ""

    for sent in sentences:
        if len(buffer) + len(sent) < 50:
            buffer = (buffer + " " + sent).strip()
        else:
            if buffer:
                merged.append(buffer)
            buffer = sent

    if buffer:
        merged.append(buffer)

    return merged
