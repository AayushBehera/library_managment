"""PDF parsing utilities."""

import logging
from typing import Optional

logger = logging.getLogger(__name__)


def extract_pdf_metadata(content: bytes) -> dict:
    """Extract metadata from a PDF file."""
    try:
        import fitz

        doc = fitz.open(stream=content, filetype="pdf")
        metadata = doc.metadata or {}

        result = {
            "title": metadata.get("title", ""),
            "author": metadata.get("author", ""),
            "subject": metadata.get("subject", ""),
            "keywords": metadata.get("keywords", ""),
            "page_count": len(doc),
        }

        # Extract first page as abstract preview
        if len(doc) > 0:
            first_page_text = doc[0].get_text()[:1000]
            result["preview"] = first_page_text

        doc.close()
        return result
    except Exception as e:
        logger.error(f"PDF metadata extraction failed: {e}")
        return {}


def extract_pdf_text(content: bytes, max_pages: Optional[int] = None) -> str:
    """Extract full text from PDF."""
    try:
        import fitz

        doc = fitz.open(stream=content, filetype="pdf")
        pages = max_pages or len(doc)

        text_parts = []
        for i in range(min(pages, len(doc))):
            text_parts.append(doc[i].get_text())

        doc.close()
        return "\n\n".join(text_parts)
    except Exception as e:
        logger.error(f"PDF text extraction failed: {e}")
        return ""
