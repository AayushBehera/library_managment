"""Vector similarity utilities."""

from typing import List
import numpy as np


def cosine_similarity(a: List[float], b: List[float]) -> float:
    """Compute cosine similarity between two vectors."""
    if len(a) != len(b) or not a:
        return 0.0

    a_arr = np.array(a, dtype=np.float32)
    b_arr = np.array(b, dtype=np.float32)

    norm_a = np.linalg.norm(a_arr)
    norm_b = np.linalg.norm(b_arr)

    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0

    return float(np.dot(a_arr, b_arr) / (norm_a * norm_b))


def dot_product(a: List[float], b: List[float]) -> float:
    """Compute dot product of two vectors."""
    return float(np.dot(np.array(a), np.array(b)))


class VectorIndex:
    """Simple in-memory vector index."""

    def __init__(self):
        self.ids: List[str] = []
        self.vectors: List[List[float]] = []

    def add(self, id: str, vector: List[float]):
        self.ids.append(id)
        self.vectors.append(vector)

    def search(self, query: List[float], top_k: int = 10) -> List[tuple]:
        results = [
            (id_, cosine_similarity(query, vec))
            for id_, vec in zip(self.ids, self.vectors)
        ]
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]

    def __len__(self) -> int:
        return len(self.ids)

    def len(self) -> int:
        return len(self.ids)
