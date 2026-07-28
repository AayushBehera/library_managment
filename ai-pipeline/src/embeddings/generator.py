"""Embedding generation using sentence-transformers."""

import logging
from typing import List

import numpy as np

logger = logging.getLogger(__name__)

_model = None


def _get_model(model_name: str = "all-MiniLM-L6-v2"):
    """Lazy-load the sentence-transformer model."""
    global _model
    if _model is None:
        try:
            from sentence_transformers import SentenceTransformer

            logger.info(f"Loading embedding model: {model_name}")
            _model = SentenceTransformer(model_name)
            logger.info("Embedding model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            raise
    return _model


def generate_embeddings(
    texts: List[str],
    model_name: str = "all-MiniLM-L6-v2",
    batch_size: int = 32,
) -> List[List[float]]:
    """Generate embeddings for a list of texts."""
    if not texts:
        return []

    model = _get_model(model_name)

    embeddings = model.encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=False,
        normalize_embeddings=True,
    )

    return embeddings.tolist()


def generate_query_embedding(
    query: str,
    model_name: str = "all-MiniLM-L6-v2",
) -> List[float]:
    """Generate embedding for a single query."""
    results = generate_embeddings([query], model_name)
    return results[0] if results else []


def cosine_similarity(a: List[float], b: List[float]) -> float:
    """Compute cosine similarity between two vectors."""
    a_arr = np.array(a)
    b_arr = np.array(b)
    return float(np.dot(a_arr, b_arr) / (np.linalg.norm(a_arr) * np.linalg.norm(b_arr)))
