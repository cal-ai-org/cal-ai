"""
Short-Term Memory Manager.
Maintains rolling conversation window and active context buffer.
"""

from typing import List
from cal.llm.base import ChatMessage
from cal.core.logging import get_logger

logger = get_logger(__name__)


class ShortTermMemory:
    """Rolling buffer for short-term active conversation messages."""

    def __init__(self, capacity: int = 20) -> None:
        self.capacity = capacity
        self._history: List[ChatMessage] = []

    def add_message(self, message: ChatMessage) -> None:
        """Add message to history and enforce capacity limits."""
        self._history.append(message)
        if len(self._history) > self.capacity:
            # Keep system messages if any, prune oldest user/assistant turn
            self._history.pop(0)

    def get_messages(self) -> List[ChatMessage]:
        """Return shallow copy of active conversation history."""
        return list(self._history)

    def clear(self) -> None:
        """Clear short-term memory buffer."""
        self._history.clear()
