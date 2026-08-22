"""Fetch open-library corpora (archive.org, Project Gutenberg, arXiv) into the pipeline."""

import argparse
import json
import logging
import xml.etree.ElementTree as ET
from urllib.parse import quote

import httpx

from .ingest.pipeline import pipeline

logger = logging.getLogger(__name__)

HEADERS = {"User-Agent": "SearchEngine-ingest/1.0 (open corpus loader)"}
MAX_BYTES = 10 * 1024 * 1024  # ponytail: cap per-document download at 10MB


def _get(url: str) -> httpx.Response:
    return httpx.get(url, headers=HEADERS, timeout=60, follow_redirects=True)


def _ingest(content: bytes, filename: str, content_type: str, meta: dict) -> bool:
    if len(content) > MAX_BYTES:
        logger.warning("Skipping %s: %d bytes exceeds cap", filename, len(content))
        return False
    result = pipeline.ingest(
        content=content,
        filename=filename,
        content_type=content_type,
        metadata=meta,
    )
    ok = result.get("success")
    logger.info("%s %s (%s chunks)", "Ingested" if ok else "Failed", meta.get("title", filename), result.get("chunks_created"))
    return bool(ok)


def _archive_search(query: str, limit: int) -> list[dict]:
    # Exclude lending-library collections whose files are access-restricted
    q = quote(f"({query}) AND mediatype:texts AND NOT collection:(inlibrary OR printdisabled)")
    url = (
        "https://archive.org/advancedsearch.php"
        f"?q={q}&fl[]=identifier&fl[]=title&fl[]=creator&fl[]=year"
        f"&rows={limit * 3}&output=json"
    )
    resp = _get(url)
    resp.raise_for_status()
    return resp.json()["response"]["docs"]


def _archive_download(identifier: str) -> bytes:
    """Fetch best available plain-text file for an item via the metadata API."""
    meta = _get(f"https://archive.org/metadata/{identifier}")
    meta.raise_for_status()
    data = meta.json()
    files = [
        f["name"] for f in data.get("files", [])
        if f["name"].lower().endswith(("_djvu.txt", ".txt"))
        and not f["name"].lower().endswith(("_meta.txt", ".txt.txt"))
    ]
    name = next((n for n in files if n.endswith("_djvu.txt")), None) or next(iter(files), None)
    if not name:
        raise ValueError("no text file in item")
    resp = _get(f"https://{data['server']}{data['dir']}/{quote(name)}")
    resp.raise_for_status()
    return resp.content


def _ingest_archive_doc(doc: dict, doc_type: str, domain: str, source_prefix: str) -> bool:
    ident = doc.get("identifier", "")
    try:
        content = _archive_download(ident)
        if not content.strip():
            return False
        creator = doc.get("creator", "Unknown")
        meta = {
            "title": doc.get("title", ident),
            "authors": ", ".join(creator) if isinstance(creator, list) else creator,
            "doc_type": doc_type,
            "domain": domain,
            "year": str(doc.get("year", "")),
            "source": f"{source_prefix}:{ident}",
        }
        return _ingest(content, f"{ident}.txt", "text/plain", meta)
    except Exception as e:
        logger.warning("Skipping archive.org item %s: %s", ident, e)
        return False


def fetch_archiveorg(query: str, limit: int) -> int:
    """Full-text books/scans hosted on archive.org."""
    docs = _archive_search(query, limit)
    count = 0
    for doc in docs:
        if count >= limit:
            break
        count += _ingest_archive_doc(doc, "BOOK", "digital-archive", "archive.org")
    return count


def fetch_gutenberg(topic: str, limit: int) -> int:
    """Project Gutenberg public-domain books (mirrored on archive.org)."""
    docs = _archive_search(f"collection:(gutenberg) AND {topic}", limit)
    count = 0
    for doc in docs:
        if count >= limit:
            break
        count += _ingest_archive_doc(doc, "BOOK", topic or "literature", "gutenberg")
    return count


def fetch_arxiv(query: str, limit: int) -> int:
    """Research papers via the arXiv API (PDF full text)."""
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    resp = _get(
        f"https://export.arxiv.org/api/query?search_query=all:{quote(query)}&max_results={limit}"
    )
    resp.raise_for_status()
    entries = ET.fromstring(resp.text).findall("atom:entry", ns)

    count = 0
    for entry in entries:
        try:
            abs_id = entry.findtext("atom:id", "", ns).rsplit("/", 1)[-1]
            title = " ".join(entry.findtext("atom:title", "", ns).split())
            pdf_url = f"https://arxiv.org/pdf/{abs_id}"
            r = _get(pdf_url)
            if r.status_code != 200 or not r.content.startswith(b"%PDF"):
                continue
            meta = {
                "title": title,
                "authors": "; ".join(a.findtext("atom:name", "", ns) for a in entry.findall("atom:author", ns)),
                "doc_type": "RESEARCH_PAPER",
                "domain": query,
                "year": entry.findtext("atom:published", "", ns)[:4],
                "source": f"arxiv:{abs_id}",
            }
            count += _ingest(r.content, f"arxiv_{abs_id}.pdf", "application/pdf", meta)
        except Exception as e:
            logger.warning("Skipping arXiv entry: %s", e)
    return count


SOURCES = {
    "archiveorg": fetch_archiveorg,
    "gutenberg": fetch_gutenberg,
    "arxiv": fetch_arxiv,
}


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    ap = argparse.ArgumentParser(description="Ingest open corpora into the search engine")
    ap.add_argument("--source", choices=[*SOURCES, "all"], default="all")
    ap.add_argument("--query", default="literature")
    ap.add_argument("--limit", type=int, default=10, help="Documents per source")
    args = ap.parse_args()

    selected = SOURCES.values() if args.source == "all" else [SOURCES[args.source]]
    total = sum(fn(args.query, args.limit) for fn in selected)
    print(json.dumps({"ingested": total}))


if __name__ == "__main__":
    main()
