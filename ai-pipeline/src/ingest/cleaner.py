"""Text cleaning and normalization."""

import re


def clean_text(text: str) -> str:
    """Clean and normalize extracted text."""
    if not text:
        return ""

    # Normalize whitespace
    text = re.sub(r"\t", " ", text)
    text = re.sub(r" {3,}", "  ", text)

    # Remove excessive newlines
    text = re.sub(r"\n{4,}", "\n\n\n", text)

    # Remove null bytes and control characters (keep newlines and tabs)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)

    # Normalize unicode
    text = text.encode("utf-8", errors="replace").decode("utf-8")

    # Strip trailing whitespace per line
    lines = [line.rstrip() for line in text.split("\n")]
    text = "\n".join(lines)

    # Remove page headers/footers patterns
    text = re.sub(r"\n\d+\n", "\n", text)
    text = re.sub(r"Page \d+ of \d+", "", text)

    return text.strip()
