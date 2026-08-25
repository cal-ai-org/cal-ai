"""
VAD Manager and State Tracker.
Monitors speech continuity, handles speech start/end transitions, and emits VAD events.
"""

import time
from typing import Dict
from cal.vad.base import AbstractVADEngine, VADResult
from cal.vad.energy import EnergyVADEngine
from cal.vad.webrtc import WebRTCVADEngine
from cal.vad.silero import SileroVADEngine
from cal.audio.base import AudioFrame
from cal.core.bus import EventBus, Event
from cal.core.logging import get_logger

logger = get_logger(__name__)


class VADManager:
    """Manages active VAD engine and emits speech lifecycle events."""

    def __init__(self, event_bus: EventBus, silence_duration_ms: int = 800) -> None:
        self.event_bus = event_bus
        self.silence_duration_ms = silence_duration_ms
        self._engines: Dict[str, AbstractVADEngine] = {
            "energy": EnergyVADEngine(),
            "webrtc": WebRTCVADEngine(),
            "silero": SileroVADEngine(),
        }
        self._active_engine = "energy"
        self._is_speaking = False
        self._last_speech_time = 0.0

    @property
    def active_engine(self) -> AbstractVADEngine:
        return self._engines[self._active_engine]

    def register_engine(self, name: str, engine: AbstractVADEngine) -> None:
        """Register a new or custom VAD engine."""
        self._engines[name] = engine
        logger.info(f"Registered VAD engine: '{name}'")

    def set_engine(self, name: str) -> None:
        if name not in self._engines:
            raise ValueError(f"VAD engine '{name}' is not registered.")
        self._active_engine = name
        logger.info("Switched active VAD engine", engine=name)

    async def process_frame(self, frame: AudioFrame) -> VADResult:
        result = await self.active_engine.process_frame(frame)
        now = time.time()

        if result.is_speech:
            self._last_speech_time = now
            if not self._is_speaking:
                self._is_speaking = True
                logger.info("Speech STARTED detected by VAD.")
                await self.event_bus.publish(Event(name="vad.speech_started", payload={"timestamp": now}))
        else:
            if self._is_speaking:
                elapsed_ms = (now - self._last_speech_time) * 1000
                if elapsed_ms >= self.silence_duration_ms:
                    self._is_speaking = False
                    logger.info("Speech ENDED detected by VAD.", silence_duration_ms=round(elapsed_ms, 1))
                    await self.event_bus.publish(Event(
                        name="vad.speech_ended",
                        payload={"timestamp": now, "duration_ms": elapsed_ms}
                    ))

        return result
