"""
TTS Engine Manager and Router.
Controls synthesis dispatching and publishes TTS event notifications.
"""

from typing import Dict, AsyncGenerator
from cal.tts.base import AbstractTTSEngine, TTSResult
from cal.tts.mock_tts import MockTTSEngine
from cal.tts.edge import EdgeTTSEngine
from cal.tts.openai_tts import OpenAITTSEngine
from cal.tts.pyttsx import PyttsxTTSEngine
from cal.audio.base import AudioFrame
from cal.core.bus import EventBus, Event
from cal.core.logging import get_logger

logger = get_logger(__name__)


class TTSManager:
    """Manages active TTS engine and broadcasts speech events."""

    def __init__(self, event_bus: EventBus) -> None:
        self.event_bus = event_bus
        self._engines: Dict[str, AbstractTTSEngine] = {
            "mock": MockTTSEngine(),
            "edge": EdgeTTSEngine(),
            "openai": OpenAITTSEngine(),
            "pyttsx": PyttsxTTSEngine(),
        }
        self._active_engine_name = "mock"

    @property
    def active_engine(self) -> AbstractTTSEngine:
        return self._engines[self._active_engine_name]

    def register_engine(self, name: str, engine: AbstractTTSEngine) -> None:
        self._engines[name] = engine
        logger.info("Registered TTS engine", engine=name)

    def set_engine(self, name: str) -> None:
        if name not in self._engines:
            raise ValueError(f"TTS engine '{name}' is not registered.")
        self._active_engine_name = name
        logger.info("Switched active TTS engine", engine=name)

    async def speak(self, text: str, voice: str | None = None) -> TTSResult:
        """Synthesize batch speech and emit tts.started & tts.finished events."""
        logger.info("Starting TTS speech synthesis...", text=text[:50])
        await self.event_bus.publish(Event(name="tts.started", payload={"text": text}))
        
        result = await self.active_engine.synthesize(text, voice)
        
        await self.event_bus.publish(Event(
            name="tts.finished",
            payload={"text": text, "duration_seconds": result.duration_seconds}
        ))
        return result

    async def speak_stream(
        self,
        text: str,
        voice: str | None = None
    ) -> AsyncGenerator[AudioFrame, None]:
        """Stream TTS audio frames with event notifications."""
        await self.event_bus.publish(Event(name="tts.started", payload={"text": text}))
        async for frame in self.active_engine.synthesize_stream(text, voice):
            yield frame
        await self.event_bus.publish(Event(name="tts.finished", payload={"text": text}))
