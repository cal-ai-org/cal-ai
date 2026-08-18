"""
STT Engine Router and Manager.
Routes speech-to-text calls to active engine adapters and emits transcript events.
"""

from typing import Dict, AsyncGenerator
from cal.stt.base import AbstractSTTEngine, STTResult
from cal.stt.mock_stt import MockSTTEngine
from cal.stt.faster_whisper import FasterWhisperSTTEngine
from cal.stt.whisper_cpp import WhisperCppSTTEngine
from cal.stt.vosk import VoskSTTEngine
from cal.stt.openai_stt import OpenAIWhisperSTTEngine
from cal.stt.deepgram import DeepgramSTTEngine
from cal.audio.base import AudioFrame
from cal.core.bus import EventBus, Event
from cal.core.logging import get_logger

logger = get_logger(__name__)


class STTManager:
    """Manages STT engine registrations, engine routing, and transcription event emission."""

    def __init__(self, event_bus: EventBus) -> None:
        self.event_bus = event_bus
        self._engines: Dict[str, AbstractSTTEngine] = {
            "mock": MockSTTEngine(),
            "faster_whisper": FasterWhisperSTTEngine(),
            "whisper_cpp": WhisperCppSTTEngine(),
            "vosk": VoskSTTEngine(),
            "openai": OpenAIWhisperSTTEngine(),
            "deepgram": DeepgramSTTEngine(),
        }
        self._active_engine_name = "mock"

    @property
    def active_engine(self) -> AbstractSTTEngine:
        return self._engines[self._active_engine_name]

    def register_engine(self, name: str, engine: AbstractSTTEngine) -> None:
        """Register custom or third-party STT engine."""
        self._engines[name] = engine
        logger.info("Registered STT engine", engine_name=name)

    def set_engine(self, name: str) -> None:
        """Hot swap active STT engine."""
        if name not in self._engines:
            raise ValueError(f"STT engine '{name}' is not registered.")
        self._active_engine_name = name
        logger.info("Switched active STT engine", active_engine=name)

    async def transcribe(self, audio_data: bytes, language: str | None = None) -> STTResult:
        """Transcribe batch audio data and publish transcript.ready event."""
        result = await self.active_engine.transcribe(audio_data, language=language)
        if result.text.strip():
            logger.info("STT transcription complete", text=result.text, confidence=result.confidence)
            await self.event_bus.publish(Event(
                name="transcript.ready",
                payload={"text": result.text, "confidence": result.confidence, "language": result.language}
            ))
        return result

    async def transcribe_stream(
        self,
        frame_stream: AsyncGenerator[AudioFrame, None]
    ) -> AsyncGenerator[STTResult, None]:
        """Stream transcription generator."""
        async for result in self.active_engine.transcribe_stream(frame_stream):
            if result.text.strip():
                await self.event_bus.publish(Event(
                    name="transcript.partial" if not result.is_final else "transcript.ready",
                    payload={"text": result.text, "is_final": result.is_final}
                ))
            yield result
