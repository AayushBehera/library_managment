"""Embedding storage and retrieval."""

import json
import logging
from pathlib import Path
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


class EmbeddingIndex:
    """In-memory vector index with optional persistence."""

    def __init__(self, storage_path: str = "storage/embeddings"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self._index: Dict[str, dict] = {}
        self._load()

    def _load(self):
        index_file = self.storage_path / "index.json"
        if index_file.exists():
            try:
                self._index = json.loads(index_file.read_text(encoding="utf-8"))
                logger.info(f"Loaded {len(self._index)} embeddings from index")
            except Exception as e:
                logger.error(f"Failed to load embedding index: {e}")

    def _save(self):
        index_file = self.storage_path / "index.json"
        try:
            index_file.write_text(json.dumps(self._index), encoding="utf-8")
        except Exception as e:
            logger.error(f"Failed to save embedding index: {e}")

    def add(self, doc_id: str, chunks: List[dict]):
        """Add document chunks to the index."""
        self._index[doc_id] = {
            "chunks": chunks,
            "count": len(chunks),
        }
        self._save()

    def search(
        self,
        query_embedding: List[float],
        top_k: int = 20,
    ) -> List[dict]:
        """Find most similar chunks using cosine similarity."""
        import numpy as np

        results = []
        query_vec = np.array(query_embedding)

        for doc_id, data in self._index.items():
            for chunk in data["chunks"]:
                if "embedding" in chunk:
                    chunk_vec = np.array(chunk["embedding"])
                    similarity = float(
                        np.dot(query_vec, chunk_vec)
                        / (np.linalg.norm(query_vec) * np.linalg.norm(chunk_vec) + 1e-8)
                    )
                    results.append({
                        "document_id": doc_id,
                        "chunk_index": chunk.get("index", 0),
                        "content": chunk.get("content", ""),
                        "similarity": similarity,
                    })

        results.sort(key=lambda x: x["similarity"], reverse=True)
        return results[:top_k]

    def get_all_document_ids(self) -> List[str]:
        """Get all document IDs in the index."""
        return list(self._index.keys())

    def has_document(self, doc_id: str) -> bool:
        """Check if a document exists in the index."""
        return doc_id in self._index

    def get_document_data(self, doc_id: str) -> dict:
        """Get document data by ID."""
        return self._index.get(doc_id, {})

    def remove(self, doc_id: str):
        """Remove a document from the index."""
        if doc_id in self._index:
            del self._index[doc_id]
            self._save()
