"""DOCX parsing utilities."""

import logging
from io import BytesIO
from typing import Optional

logger = logging.getLogger(__name__)


def extract_docx_content(content: bytes) -> dict:
    """Extract structured content from a DOCX file."""
    try:
        from docx import Document

        doc = Document(BytesIO(content))

        paragraphs = []
        headings = []

        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                continue

            if para.style and para.style.name.startswith("Heading"):
                headings.append(text)
            else:
                paragraphs.append(text)

        # Extract tables
        tables = []
        for table in doc.tables:
            table_data = []
            for row in table.rows:
                row_data = [cell.text.strip() for cell in row.cells]
                table_data.append(row_data)
            tables.append(table_data)

        full_text = "\n\n".join(paragraphs)

        return {
            "headings": headings,
            "content": full_text,
            "paragraph_count": len(paragraphs),
            "table_count": len(tables),
            "word_count": len(full_text.split()),
        }
    except Exception as e:
        logger.error(f"DOCX parsing failed: {e}")
        return {"headings": [], "content": "", "paragraph_count": 0, "table_count": 0, "word_count": 0}
