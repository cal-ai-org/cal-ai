"""
System Lifecycle Manager for Cal.
Controls startup, runtime state machine, hook execution, and graceful shutdown sequence.
"""

import asyncio
from enum import Enum, auto
from typing import Callable, Awaitable, List
from dataclasses import dataclass
from cal.core.logging import get_logger

logger = get_logger(__name__)

LifecycleHook = Callable[[], Awaitable[None]] | Callable[[], None]


class LifecycleState(Enum):
    UNINITIALIZED = auto()
    INITIALIZING = auto()
    STARTING = auto()
    RUNNING = auto()
    STOPPING = auto()
    STOPPED = auto()


@dataclass
class HookRegistration:
    name: str
    func: LifecycleHook
    priority: int = 0


class LifecycleManager:
    """Manages whole-system lifecycle transitions and ordered async hook execution."""

    def __init__(self) -> None:
        self._state = LifecycleState.UNINITIALIZED
        self._startup_hooks: List[HookRegistration] = []
        self._shutdown_hooks: List[HookRegistration] = []

    @property
    def state(self) -> LifecycleState:
        return self._state

    def register_startup_hook(self, name: str, hook: LifecycleHook, priority: int = 0) -> None:
        """Register hook to run on system startup (higher priority runs first)."""
        self._startup_hooks.append(HookRegistration(name=name, func=hook, priority=priority))
        self._startup_hooks.sort(key=lambda h: h.priority, reverse=True)

    def register_shutdown_hook(self, name: str, hook: LifecycleHook, priority: int = 0) -> None:
        """Register hook to run on system shutdown (higher priority runs first)."""
        self._shutdown_hooks.append(HookRegistration(name=name, func=hook, priority=priority))
        self._shutdown_hooks.sort(key=lambda h: h.priority, reverse=True)

    async def initialize(self) -> None:
        """Move state to INITIALIZING."""
        logger.info("Initializing system lifecycle...")
        self._state = LifecycleState.INITIALIZING

    async def start(self) -> None:
        """Execute startup hooks and set state to RUNNING."""
        if self._state not in (LifecycleState.INITIALIZING, LifecycleState.UNINITIALIZED):
            return

        self._state = LifecycleState.STARTING
        logger.info("Executing startup hooks...")

        for reg in self._startup_hooks:
            logger.debug("Executing startup hook", name=reg.name)
            try:
                res = reg.func()
                if asyncio.iscoroutine(res) or isinstance(res, Awaitable):
                    await res
            except Exception as exc:
                logger.error("Startup hook failed", name=reg.name, error=str(exc), exc_info=True)
                raise

        self._state = LifecycleState.RUNNING
        logger.info("Cal Voice Assistant is fully RUNNING.")

    async def stop(self) -> None:
        """Execute shutdown hooks and set state to STOPPED."""
        if self._state in (LifecycleState.STOPPING, LifecycleState.STOPPED):
            return

        self._state = LifecycleState.STOPPING
        logger.info("Initiating graceful system shutdown...")

        for reg in self._shutdown_hooks:
            logger.debug("Executing shutdown hook", name=reg.name)
            try:
                res = reg.func()
                if asyncio.iscoroutine(res) or isinstance(res, Awaitable):
                    await res
            except Exception as exc:
                logger.error("Shutdown hook error", name=reg.name, error=str(exc))

        self._state = LifecycleState.STOPPED
        logger.info("Cal system stopped.")
