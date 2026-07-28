"""HTML parsing utilities."""

import logging

logger = logging.getLogger(__name__)


def extract_html_content(html: str) -> dict:
    """Extract structured content from HTML."""
    try:
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(html, "html.parser")

        # Extract title
        title_tag = soup.find("title")
        title = title_tag.get_text(strip=True) if title_tag else ""

        # Extract meta description
        meta_desc = soup.find("meta", attrs={"name": "description"})
        description = meta_desc.get("content", "") if meta_desc else ""

        # Extract main content
        main = soup.find("main") or soup.find("article") or soup.find("body")
        for tag in main.find_all(["script", "style", "nav", "footer", "header"]):
            tag.decompose()

        content = main.get_text(separator="\n", strip=True) if main else ""

        return {
            "title": title,
            "description": description,
            "content": content,
            "word_count": len(content.split()),
        }
    except Exception as e:
        logger.error(f"HTML parsing failed: {e}")
        return {"title": "", "description": "", "content": "", "word_count": 0}
