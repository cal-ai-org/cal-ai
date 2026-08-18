"""
Asynchronous Typed Event Bus for Cal.
Enables completely decoupled, event-driven inter-subsystem communication.
"""

import asyncio
import fnmatch
import uuid
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Awaitable, Dict, List
from cal.core.logging import get_logger
from cal.core.errors import EventBusError

logger = get_logger(__name__)

EventHandler = Callable[["Event"], Awaitable[None]] | Callable[["Event"], None]


@dataclass(frozen=True)
class Event:
    """Immutable event container."""
    name: str
    payload: Dict[str, Any] = field(default_factory=dict)
    sender: str = "system"
    timestamp: float = field(default_factory=time.time)
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    trace_id: str = field(default_factory=lambda: str(uuid.uuid4()))


@dataclass
class Subscription:
    pattern: str
    handler: EventHandler
    priority: int = 0
    filter_fn: Callable[[Event], bool] | None = None
    sub_id: str = field(default_factory=lambda: str(uuid.uuid4()))


class EventBus:
    """
    Central Asynchronous Event Bus supporting wildcard topic filtering,
    handler priorities, error isolation, and typed event propagation.
    """

    def __init__(self) -> None:
        self._subscriptions: List[Subscription] = []
        self._lock = asyncio.Lock()
        self._history: List[Event] = []
        self._max_history = 100

    def subscribe(
        self,
        pattern: str,
        handler: EventHandler,
        priority: int = 0,
        filter_fn: Callable[[Event], bool] | None = None
    ) -> str:
        """
        Subscribe to event pattern (e.g. 'audio.frame', 'wakeword.*', '*').
        Returns subscription ID for unsubscribing.
        """
        sub = Subscription(pattern=pattern, handler=handler, priority=priority, filter_fn=filter_fn)
        self._subscriptions.append(sub)
        # Keep subscriptions sorted by priority (higher priority first)
        self._subscriptions.sort(key=lambda s: s.priority, reverse=True)
        logger.debug("Subscribed to event pattern", pattern=pattern, sub_id=sub.sub_id)
        return sub.sub_id

    def unsubscribe(self, sub_id: str) -> bool:
        """Unsubscribe by subscription ID."""
        initial_len = len(self._subscriptions)
        self._subscriptions = [s for s in self._subscriptions if s.sub_id != sub_id]
        return len(self._subscriptions) < initial_len

    async def publish(self, event: Event) -> None:
        """
        Publish an event asynchronously to all matching handlers.
        Handlers execute concurrently according to priority order.
        """
        matching_subs = [
            s for s in self._subscriptions
            if fnmatch.fnmatch(event.name, s.pattern)
            and (s.filter_fn is None or s.filter_fn(event))
        ]

        if not matching_subs:
            logger.debug("No handlers matched event", event_name=event.name)
            return

        self._record_history(event)

        for sub in matching_subs:
            try:
                res = sub.handler(event)
                if asyncio.iscoroutine(res) or isinstance(res, Awaitable):
                    await res
            except Exception as exc:
                logger.error(
                    "Error executing event handler",
                    event_name=event.name,
                    sub_id=sub.sub_id,
                    error=str(exc),
                    exc_info=True
                )

    def publish_nowait(self, event: Event) -> None:
        """Fire-and-forget publish scheduled on the active asyncio event loop."""
        try:
            loop = asyncio.get_running_loop()
            loop.create_task(self.publish(event))
        except RuntimeError:
            asyncio.run(self.publish(event))

    def _record_history(self, event: Event) -> None:
        self._history.append(event)
        if len(self._history) > self._max_history:
            self._history.pop(0)

    def get_history(self) -> List[Event]:
        """Return recently recorded events for telemetry/debugging."""
        return list(self._history)
