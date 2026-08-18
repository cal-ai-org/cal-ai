"""
Context Manager Subsystem.
Tracks current task, active tools, active conversation topic, user preferences, and interruptions.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List
from cal.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class ConversationContext:
    current_topic: str = "general"
    active_task: str | None = None
    interrupted_task: str | None = None
    user_preferences: Dict[str, Any] = field(default_factory=dict)
    temporary_scratchpad: Dict[str, Any] = field(default_factory=dict)


class ContextManager:
    """Manages system interaction context state across turns."""

    def __init__(self) -> None:
        self._context = ConversationContext()

    @property
    def context(self) -> ConversationContext:
        return self._context

    def set_topic(self, topic: str) -> None:
        self._context.current_topic = topic
        logger.debug("Context topic updated", topic=topic)

    def set_active_task(self, task: str) -> None:
        self._context.active_task = task
        logger.debug("Active task set", task=task)

    def record_interruption(self) -> None:
        if self._context.active_task:
            self._context.interrupted_task = self._context.active_task
            self._context.active_task = None
            logger.info("Recorded task interruption", interrupted_task=self._context.interrupted_task)

    def clear_interruption(self) -> None:
        self._context.interrupted_task = None

    def get_context_dict(self) -> Dict[str, Any]:
        """Export context dictionary for LLM system prompt formatting."""
        return {
            "current_topic": self._context.current_topic,
            "active_task": self._context.active_task or "None",
            "interrupted_task": self._context.interrupted_task or "None",
            "user_preferences": self._context.user_preferences,
            "user_name": self._context.user_preferences.get("user_name", "User"),
            "location": self._context.user_preferences.get("location", "New York")
        }
