"""
Global State Manager for Cal.
Provides observable state management with async notifications.
"""

import asyncio
from typing import Any, Dict, List, Callable, Awaitable
from cal.core.logging import get_logger

logger = get_logger(__name__)

StateListener = Callable[[str, Any, Any], Awaitable[None]] | Callable[[str, Any, Any], None]


class StateManager:
    """Thread-safe, observable global state container."""

    def __init__(self) -> None:
        self._state: Dict[str, Any] = {}
        self._listeners: Dict[str, List[StateListener]] = {}
        self._global_listeners: List[StateListener] = []
        self._lock = asyncio.Lock()

    async def set(self, key: str, value: Any) -> None:
        """Set a state property and notify observers if changed."""
        async with self._lock:
            old_value = self._state.get(key)
            if old_value == value:
                return
            self._state[key] = value

        logger.debug("State updated", key=key, old_value=old_value, new_value=value)
        await self._notify(key, old_value, value)

    def get(self, key: str, default: Any = None) -> Any:
        """Get state value by key."""
        return self._state.get(key, default)

    def snapshot(self) -> Dict[str, Any]:
        """Return shallow copy of all current state."""
        return dict(self._state)

    def subscribe(self, key: str | None, listener: StateListener) -> None:
        """Subscribe to specific key or all state changes if key is None."""
        if key is None:
            self._global_listeners.append(listener)
        else:
            if key not in self._listeners:
                self._listeners[key] = []
            self._listeners[key].append(listener)

    async def _notify(self, key: str, old_val: Any, new_val: Any) -> None:
        listeners = list(self._global_listeners) + list(self._listeners.get(key, []))
        for listener in listeners:
            try:
                res = listener(key, old_val, new_val)
                if asyncio.iscoroutine(res) or isinstance(res, Awaitable):
                    await res
            except Exception as exc:
                logger.error("Error in state change listener", key=key, error=str(exc))
