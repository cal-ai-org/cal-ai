"""
Example Custom Memory Plugin.
Demonstrates implementing the MemoryPlugin interface for custom Vector Database stores (e.g. Qdrant, Milvus, Weaviate).
"""

from typing import List, Dict, Any
from cal.plugins.sdk import MemoryPlugin
from cal.memory.semantic import VectorRecord


class ExampleVectorStorePlugin(MemoryPlugin):
    name = "ExampleVectorStore"
    description = "In-memory indexed vector store plugin."

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._store: Dict[str, VectorRecord] = {}

    def add(self, doc_id: str, text: str, metadata: Dict[str, Any] | None = None) -> None:
        self._store[doc_id] = VectorRecord(id=doc_id, text=text, vector=[], metadata=metadata or {})

    def search(self, query: str, top_k: int = 5) -> List[VectorRecord]:
        results = [
            VectorRecord(id=doc.id, text=doc.text, vector=[], metadata=doc.metadata, score=0.95)
            for doc in self._store.values()
            if any(w in doc.text.lower() for w in query.lower().split())
        ]
        return results[:top_k]

    def delete(self, doc_id: str) -> bool:
        if doc_id in self._store:
            del self._store[doc_id]
            return True
        return False
