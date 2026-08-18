"""
Cal Core module exports.
"""

from cal.core.bus import EventBus, Event
from cal.core.di import Container
from cal.core.lifecycle import LifecycleManager, LifecycleState
from cal.core.state import StateManager
from cal.core.registry import ServiceRegistry
from cal.core.metrics import TelemetryCollector
from cal.core.logging import setup_logging, get_logger
from cal.core.errors import CalError

__all__ = [
    "EventBus",
    "Event",
    "Container",
    "LifecycleManager",
    "LifecycleState",
    "StateManager",
    "ServiceRegistry",
    "TelemetryCollector",
    "setup_logging",
    "get_logger",
    "CalError",
]
