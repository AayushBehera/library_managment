"""Document ingestion pipeline orchestrator."""

import uuid
import time
import logging
from pathlib import Path
from typing import Optional

from ..utils.config import get_settings
from ..embeddings.generator import generate_embeddings as embed_texts
from .parser import parse_document
from .cleaner import clean_text
from .chunker import chunk_text

logger = logging.getLogger(__name__)


class IngestionPipeline:
    """Orchestrates the full document ingestion flow."""

    def __init__(self, embedding_index=None):
        self.settings = get_settings()
        self.embedding_index = embedding_index
        self._ensure_dirs()

    def _ensure_dirs(self):
        Path(self.settings.raw_path).mkdir(parents=True, exist_ok=True)
        Path(self.settings.processed_path).mkdir(parents=True, exist_ok=True)

    def ingest(
        self,
        content: bytes,
        filename: str,
        content_type: str,
        metadata: Optional[dict] = None,
        generate_embeddings: bool = True,
    ) -> dict:
        """Run the full ingestion pipeline on a document."""
        start_time = time.time()
        doc_id = str(uuid.uuid4())

        logger.info(f"Starting ingestion for {filename} (id={doc_id})")

        # Step 1: Save raw file
        raw_path = Path(self.settings.raw_path) / f"{doc_id}_{filename}"
        raw_path.write_bytes(content)

        # Step 2: Parse document to extract text
        raw_text = parse_document(content, content_type, filename)
        if not raw_text:
            return {
                "document_id": doc_id,
                "success": False,
                "message": "Failed to extract text from document",
                "chunks_created": 0,
            }

        # Step 3: Clean text
        cleaned_text = clean_text(raw_text)

        # Step 4: Chunk text
        chunks = chunk_text(
            cleaned_text,
            max_size=self.settings.max_chunk_size,
            overlap=self.settings.chunk_overlap,
        )

        # Step 5: Save processed data
        processed_path = Path(self.settings.processed_path) / f"{doc_id}.json"
        import json

        doc_data = {
            "id": doc_id,
            "filename": filename,
            "content_type": content_type,
            "metadata": metadata or {},
            "text_length": len(cleaned_text),
            "chunks": [{"index": i, "content": c} for i, c in enumerate(chunks)],
            "ingested_at": time.time(),
        }
        processed_path.write_text(json.dumps(doc_data, indent=2), encoding="utf-8")

        # Step 6: index all chunks (embeddings attached when model available)
        if self.embedding_index is not None and chunks:
            chunk_data = [{"index": i, "content": c} for i, c in enumerate(chunks)]
            if generate_embeddings:
                try:
                    for cd, v in zip(chunk_data, embed_texts(chunks)):
                        cd["embedding"] = v
                except Exception as e:
                    logger.warning(f"Embedding generation failed for {doc_id}: {e}")
            self.embedding_index.add(doc_id, chunk_data)

        elapsed = time.time() - start_time
        logger.info(
            f"Ingestion complete for {filename}: {len(chunks)} chunks in {elapsed:.2f}s"
        )

        return {
            "document_id": doc_id,
            "success": True,
            "message": f"Document ingested successfully with {len(chunks)} chunks",
            "chunks_created": len(chunks),
            "metadata": {
                "id": doc_id,
                "title": metadata.get("title", filename) if metadata else filename,
                "authors": [metadata.get("authors", "Unknown")] if metadata else ["Unknown"],
                "doc_type": metadata.get("doc_type", "DOCUMENT") if metadata else "DOCUMENT",
                "domain": metadata.get("domain", "general") if metadata else "general",
                "language": metadata.get("language", "en") if metadata else "en",
            },
        }


pipeline = IngestionPipeline()
