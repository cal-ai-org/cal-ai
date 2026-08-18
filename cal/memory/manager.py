"""
Unified Memory Manager.
Coordinates short-term rolling context, SQLite long-term persistence, and semantic vector search.
"""

import uuid
from typing import List, Dict, Any
from cal.memory.short_term import ShortTermMemory
from cal.memory.long_term import SQLiteLongTermMemory
from cal.memory.semantic import AbstractVectorStore, BuiltinVectorStore, VectorRecord
from cal.llm.base import ChatMessage
from cal.core.logging import get_logger

logger = get_logger(__name__)


class MemoryManager:
    """Unified memory orchestrator handling short-term, long-term, and semantic memory."""

    def __init__(
        self,
        short_term_capacity: int = 20,
        sqlite_db_path: str = "cal_memory.db",
        vector_store: AbstractVectorStore | None = None
    ) -> None:
        self.short_term = ShortTermMemory(capacity=short_term_capacity)
        self.long_term = SQLiteLongTermMemory(db_path=sqlite_db_path)
        self.vector_store = vector_store or BuiltinVectorStore()

    def add_interaction(self, session_id: str, role: str, content: str) -> None:
        """Record turn in short-term buffer, SQLite log, and vector memory."""
        msg = ChatMessage(role=role, content=content)
        self.short_term.add_message(msg)
        self.long_term.save_message(session_id, role, content)
        
        # Store in vector index for future semantic retrieval
        doc_id = str(uuid.uuid4())
        self.vector_store.add(doc_id, f"{role}: {content}", metadata={"session_id": session_id, "role": role})

    def search_semantic_memory(self, query: str, top_k: int = 3) -> List[VectorRecord]:
        """Search vector database for relevant memories."""
        return self.vector_store.search(query, top_k=top_k)

    def summarize_conversation(self) -> str:
        """Generate summary of active short-term conversation context."""
        messages = self.short_term.get_messages()
        if not messages:
            return "No recent context."
        summary_lines = [f"{m.role}: {m.content}" for m in messages[-6:]]
        return "Recent History:\n" + "\n".join(summary_lines)

    def forget_fact(self, key: str) -> None:
        """Remove fact or vector memory item."""
        self.long_term.set_user_fact(key, None)
        logger.info("Fact removed from long-term memory", key=key)
