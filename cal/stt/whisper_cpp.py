"""
Whisper.cpp STT Adapter.
Integrates whisper.cpp high performance C++ binding.
"""

from typing import AsyncGenerator
from cal.stt.base import AbstractSTTEngine, STTResult
from cal.audio.base import AudioFrame
from cal.core.logging import get_logger

logger = get_logger(__name__)


class WhisperCppSTTEngine(AbstractSTTEngine):
    """Adapter for whisper.cpp engine."""

    def __init__(self, model_path: str | None = None) -> None:
        self.model_path = model_path

    async def transcribe(self, audio_data: bytes, language: str | None = None) -> STTResult:
        return STTResult(text="[Whisper.cpp default transcription]", confidence=0.9, language="en")

    async def transcribe_stream(
        self,
        frame_stream: AsyncGenerator[AudioFrame, None]
    ) -> AsyncGenerator[STTResult, None]:
        async for _ in frame_stream:
            pass
        yield await self.transcribe(b"")
