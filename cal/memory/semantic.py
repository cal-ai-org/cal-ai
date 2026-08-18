"""
Semantic Vector Database Abstraction.
Supports FAISS, ChromaDB, LanceDB, and built-in pure Python vector store with cosine similarity ranking.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
import math
from typing import List, Dict, Any
from cal.memory.embeddings import AbstractEmbeddingModel, BuiltinEmbeddingModel
from cal.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class VectorRecord:
    id: str
    text: str
    vector: List[float]
    metadata: Dict[str, Any] = field(default_factory=dict)
    score: float = 0.0


class AbstractVectorStore(ABC):
    @abstractmethod
    def add(self, doc_id: str, text: str, metadata: Dict[str, Any] | None = None) -> None:
        """Add text document to vector store."""
        pass

    @abstractmethod
    def search(self, query: str, top_k: int = 5) -> List[VectorRecord]:
        """Search vector store for top_k relevant records."""
        pass

    @abstractmethod
    def delete(self, doc_id: str) -> bool:
        """Delete document by ID."""
        pass


class BuiltinVectorStore(AbstractVectorStore):
    """Pure Python in-memory vector store with cosine similarity ranking."""

    def __init__(self, embedder: AbstractEmbeddingModel | None = None) -> None:
        self.embedder = embedder or BuiltinEmbeddingModel()
        self._records: Dict[str, VectorRecord] = {}

    def add(self, doc_id: str, text: str, metadata: Dict[str, Any] | None = None) -> None:
        vec = self.embedder.embed_text(text)
        record = VectorRecord(id=doc_id, text=text, vector=vec, metadata=metadata or {})
        self._records[doc_id] = record

    def search(self, query: str, top_k: int = 5) -> List[VectorRecord]:
        query_vec = self.embedder.embed_text(query)
        if not self._records:
            return []

        results: List[VectorRecord] = []
        for rec in self._records.values():
            sim = self._cosine_similarity(query_vec, rec.vector)
            record_copy = VectorRecord(
                id=rec.id,
                text=rec.text,
                vector=rec.vector,
                metadata=rec.metadata,
                score=sim
            )
            results.append(record_copy)

        results.sort(key=lambda r: r.score, reverse=True)
        return results[:top_k]

    def delete(self, doc_id: str) -> bool:
        if doc_id in self._records:
            del self._records[doc_id]
            return True
        return False

    @staticmethod
    def _cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
        if not vec1 or not vec2 or len(vec1) != len(vec2):
            return 0.0
        dot = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = math.sqrt(sum(a * a for a in vec1))
        norm2 = math.sqrt(sum(b * b for b in vec2))
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (norm1 * norm2)
