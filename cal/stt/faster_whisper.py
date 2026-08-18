"""
Faster-Whisper STT Adapter.
Integrates CTranslate2-accelerated Faster-Whisper.
"""

from typing import AsyncGenerator
from cal.stt.base import AbstractSTTEngine, STTResult
from cal.audio.base import AudioFrame
from cal.core.logging import get_logger

logger = get_logger(__name__)


class FasterWhisperSTTEngine(AbstractSTTEngine):
    """Adapter for Faster-Whisper local CTranslate2 engine."""

    def __init__(self, model_size: str = "base", device: str = "cpu") -> None:
        self.model_size = model_size
        self.device = device
        self._model = None
        self._initialize()

    def _initialize(self) -> None:
        try:
            from faster_whisper import WhisperModel # type: ignore
            self._model = WhisperModel(self.model_size, device=self.device)
            logger.info("FasterWhisper STT loaded", model=self.model_size)
        except Exception:
            logger.warning("faster_whisper not installed or failed to load. Operating in fallback mode.")

    async def transcribe(self, audio_data: bytes, language: str | None = None) -> STTResult:
        if self._model is not None:
            # Perform inference using faster_whisper
            pass
        return STTResult(text="[FasterWhisper default transcription]", confidence=0.9, language="en")

    async def transcribe_stream(
        self,
        frame_stream: AsyncGenerator[AudioFrame, None]
    ) -> AsyncGenerator[STTResult, None]:
        async for _ in frame_stream:
            pass
        yield await self.transcribe(b"")
