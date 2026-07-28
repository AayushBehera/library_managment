"""Document parsers for various file types."""

import logging
from io import BytesIO

logger = logging.getLogger(__name__)


def parse_document(content: bytes, content_type: str, filename: str) -> str:
    """Parse a document and extract text content."""
    parsers = {
        "application/pdf": _parse_pdf,
        "text/html": _parse_html,
        "text/plain": _parse_text,
        "text/markdown": _parse_text,
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document": _parse_docx,
    }

    parser = parsers.get(content_type)
    if parser:
        return parser(content, filename)

    # Fallback: try by extension
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    ext_parsers = {
        "pdf": _parse_pdf,
        "html": _parse_html,
        "htm": _parse_html,
        "txt": _parse_text,
        "md": _parse_text,
        "docx": _parse_docx,
        "py": _parse_code,
        "js": _parse_code,
        "ts": _parse_code,
        "java": _parse_code,
        "rs": _parse_code,
        "go": _parse_code,
        "c": _parse_code,
        "cpp": _parse_code,
        "h": _parse_code,
    }

    parser = ext_parsers.get(ext)
    if parser:
        return parser(content, filename)

    logger.warning(f"No parser found for content_type={content_type}, ext={ext}")
    return content.decode("utf-8", errors="replace")


def _parse_pdf(content: bytes, filename: str) -> str:
    """Extract text from PDF using PyMuPDF."""
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(stream=content, filetype="pdf")
        text_parts = []
        for page in doc:
            text_parts.append(page.get_text())
        doc.close()
        return "\n".join(text_parts)
    except Exception as e:
        logger.error(f"PDF parsing failed for {filename}: {e}")
        return ""


def _parse_html(content: bytes, filename: str) -> str:
    """Extract text from HTML."""
    try:
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(content.decode("utf-8", errors="replace"), "html.parser")

        # Remove script and style elements
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()

        return soup.get_text(separator="\n", strip=True)
    except ImportError:
        # Fallback: strip tags with regex
        import re
        text = content.decode("utf-8", errors="replace")
        text = re.sub(r"<script[^>]*>.*?</script>", "", text, flags=re.DOTALL)
        text = re.sub(r"<style[^>]*>.*?</style>", "", text, flags=re.DOTALL)
        text = re.sub(r"<[^>]+>", " ", text)
        return re.sub(r"\s+", " ", text).strip()
    except Exception as e:
        logger.error(f"HTML parsing failed for {filename}: {e}")
        return ""


def _parse_text(content: bytes, filename: str) -> str:
    """Parse plain text files."""
    return content.decode("utf-8", errors="replace")


def _parse_docx(content: bytes, filename: str) -> str:
    """Extract text from DOCX files."""
    try:
        from docx import Document

        doc = Document(BytesIO(content))
        return "\n".join(paragraph.text for paragraph in doc.paragraphs if paragraph.text.strip())
    except Exception as e:
        logger.error(f"DOCX parsing failed for {filename}: {e}")
        return ""


def _parse_code(content: bytes, filename: str) -> str:
    """Parse source code files, extracting comments and structure."""
    text = content.decode("utf-8", errors="replace")
    lines = text.split("\n")

    parts = []
    in_block_comment = False

    for line in lines:
        stripped = line.strip()

        # Track block comments
        if "/*" in stripped:
            in_block_comment = True
        if "*/" in stripped:
            in_block_comment = False
            continue

        # Include comments and significant lines
        if in_block_comment or stripped.startswith(("#", "//", "/*", "*", "///")):
            parts.append(stripped)
        elif stripped.startswith(("def ", "class ", "function ", "fn ", "pub ", "func ", "import ", "from ", "use ")):
            parts.append(stripped)

    return "\n".join(parts) if parts else text[:5000]
