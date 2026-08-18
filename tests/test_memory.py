"""
Unit tests for Short-term, Long-term SQLite, and Semantic memory.
"""

import pytest
import os
from cal.memory.short_term import ShortTermMemory
from cal.memory.long_term import SQLiteLongTermMemory
from cal.memory.semantic import BuiltinVectorStore
from cal.memory.manager import MemoryManager
from cal.llm.base import ChatMessage


def test_short_term_memory():
    mem = ShortTermMemory(capacity=3)
    mem.add_message(ChatMessage(role="user", content="1"))
    mem.add_message(ChatMessage(role="user", content="2"))
    mem.add_message(ChatMessage(role="user", content="3"))
    mem.add_message(ChatMessage(role="user", content="4"))
    
    msgs = mem.get_messages()
    assert len(msgs) == 3
    assert msgs[0].content == "2"


def test_sqlite_long_term_memory(tmp_path):
    db_file = tmp_path / "test_mem.db"
    mem = SQLiteLongTermMemory(db_path=str(db_file))
    mem.save_message("s1", "user", "Hello SQLite")
    history = mem.get_recent_conversations("s1")
    assert len(history) == 1
    assert history[0]["content"] == "Hello SQLite"


def test_builtin_vector_store():
    store = BuiltinVectorStore()
    store.add("doc1", "The weather is sunny in New York.")
    store.add("doc2", "Python 3.12 is an awesome language.")

    results = store.search("weather forecast", top_k=1)
    assert len(results) == 1
    assert results[0].id == "doc1"
