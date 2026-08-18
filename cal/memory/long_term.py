"""
Long-Term Memory Persistence Backend.
Backed by SQLite for conversation transcripts, user facts, and persistent key-value attributes.
"""

import sqlite3
import json
import time
from pathlib import Path
from typing import List, Dict, Any
from cal.core.logging import get_logger

logger = get_logger(__name__)


class SQLiteLongTermMemory:
    """Persistent SQLite database manager for user facts and chat sessions."""

    def __init__(self, db_path: str = "cal_memory.db") -> None:
        self.db_path = Path(db_path)
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT,
                    role TEXT,
                    content TEXT,
                    timestamp REAL
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_facts (
                    key TEXT PRIMARY KEY,
                    value TEXT,
                    updated_at REAL
                )
            """)
            conn.commit()

    def save_message(self, session_id: str, role: str, content: str) -> None:
        """Store message in conversation table."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO conversations (session_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
                (session_id, role, content, time.time())
            )
            conn.commit()

    def get_recent_conversations(self, session_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Fetch past conversation turns."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT role, content, timestamp FROM conversations WHERE session_id = ? ORDER BY timestamp DESC LIMIT ?",
                (session_id, limit)
            )
            rows = cursor.fetchall()
            return [{"role": r[0], "content": r[1], "timestamp": r[2]} for r in reversed(rows)]

    def set_user_fact(self, key: str, value: Any) -> None:
        """Set user key-value fact."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            val_str = json.dumps(value) if not isinstance(value, str) else value
            cursor.execute(
                "INSERT OR REPLACE INTO user_facts (key, value, updated_at) VALUES (?, ?, ?)",
                (key, val_str, time.time())
            )
            conn.commit()

    def get_user_fact(self, key: str, default: Any = None) -> Any:
        """Get user key-value fact."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT value FROM user_facts WHERE key = ?", (key,))
            row = cursor.fetchone()
            if row:
                try:
                    return json.loads(row[0])
                except Exception:
                    return row[0]
            return default
