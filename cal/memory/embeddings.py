"""
Text Embeddings Provider Interface.
Computes vector embeddings for text documents and queries.
"""

from abc import ABC, abstractmethod
import math
from typing import List


class AbstractEmbeddingModel(ABC):
    @abstractmethod
    def embed_text(self, text: str) -> List[float]:
        """Compute embedding vector for text string."""
        pass


class BuiltinEmbeddingModel(AbstractEmbeddingModel):
    """Deterministic hash/character-n-gram vector embedding generator for zero-dependency local vector search."""

    def __init__(self, dimension: int = 64) -> None:
        self.dimension = dimension

    def embed_text(self, text: str) -> List[float]:
        vec = [0.0] * self.dimension
        words = text.lower().split()
        if not words:
            return vec

        for word in words:
            for idx, char in enumerate(word):
                pos = (ord(char) + idx * 13) % self.dimension
                vec[pos] += 1.0

        # L2 normalize
        norm = math.sqrt(sum(v * v for v in vec))
        if norm > 0:
            vec = [v / norm for v in vec]
        return vec
