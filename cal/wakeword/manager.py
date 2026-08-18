"""
Wake Word Manager and Hot-Swapping System.
Allows dynamically switching wake word detection engines at runtime.
"""

from typing import Dict
from cal.wakeword.base import AbstractWakeWordEngine, WakeWordResult
from cal.wakeword.dummy import DummyWakeWordEngine
from cal.wakeword.openwakeword import OpenWakeWordEngine
from cal.wakeword.picovoice import PicovoiceWakeWordEngine
from cal.audio.base import AudioFrame
from cal.core.bus import EventBus, Event
from cal.core.logging import get_logger

logger = get_logger(__name__)


class WakeWordManager:
    """Manages wake word engine instances and handles runtime engine hot-swapping."""

    def __init__(self, event_bus: EventBus) -> None:
        self.event_bus = event_bus
        self._engines: Dict[str, AbstractWakeWordEngine] = {
            "dummy": DummyWakeWordEngine(),
            "openwakeword": OpenWakeWordEngine(),
            "picovoice": PicovoiceWakeWordEngine(),
        }
        self._active_engine_name = "dummy"

    @property
    def active_engine(self) -> AbstractWakeWordEngine:
        return self._engines[self._active_engine_name]

    def register_engine(self, name: str, engine: AbstractWakeWordEngine) -> None:
        """Register a new or custom wake word engine."""
        self._engines[name] = engine
        logger.info("Registered wake word engine", engine_name=name)

    def set_engine(self, name: str) -> None:
        """Hot swap active wake word engine."""
        if name not in self._engines:
            raise ValueError(f"Wake word engine '{name}' is not registered.")
        self._active_engine_name = name
        logger.info("Hot-swapped wake word engine", active_engine=name)

    async def process_frame(self, frame: AudioFrame) -> WakeWordResult:
        """Process frame through active wake word engine and publish event on detection."""
        result = await self.active_engine.process_frame(frame)
        if result.detected:
            logger.info("WAKE WORD DETECTED!", keyword=result.keyword, confidence=result.confidence)
            await self.event_bus.publish(Event(
                name="wakeword.detected",
                payload={"keyword": result.keyword, "confidence": result.confidence}
            ))
        return result
