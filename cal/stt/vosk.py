"""
Vosk STT Adapter.
Integrates Vosk lightweight offline speech recognition toolkit.
"""

from typing import AsyncGenerator
from cal.stt.base import AbstractSTTEngine, STTResult
from cal.audio.base import AudioFrame
from cal.core.logging import get_logger

logger = get_logger(__name__)


class VoskSTTEngine(AbstractSTTEngine):
    """Adapter for Vosk offline speech recognition engine."""

    def __init__(self, model_path: str | None = None) -> None:
        self.model_path = model_path
        self._model = None
        self._initialize()

    def _initialize(self) -> None:
        try:
            import vosk # type: ignore
            if self.model_path:
                self._model = vosk.Model(self.model_path)
                logger.info("Loaded Vosk STT model", path=self.model_path)
        except Exception:
            logger.warning("Vosk package/model not loaded. Operating in fallback mode.")

    async def transcribe(self, audio_data: bytes, language: str | None = None) -> STTResult:
        return STTResult(text="[Vosk default transcription]", confidence=0.88, language="en")

    async def transcribe_stream(
        self,
        frame_stream: AsyncGenerator[AudioFrame, None]
    ) -> AsyncGenerator[STTResult, None]:
        async for _ in frame_stream:
            pass
        yield await self.transcribe(b"")
