"""
Mock / Fallback Offline STT Engine.
Simulates speech recognition without external dependencies for quick testing.
"""

from typing import AsyncGenerator
from cal.stt.base import AbstractSTTEngine, STTResult
from cal.audio.base import AudioFrame
from cal.core.logging import get_logger

logger = get_logger(__name__)


class MockSTTEngine(AbstractSTTEngine):
    """Fallback STT engine returning simulated transcriptions or queued text."""

    def __init__(self) -> None:
        self._preset_response: str | None = None

    def set_next_transcript(self, text: str) -> None:
        """Set expected transcription output for testing."""
        self._preset_response = text

    async def transcribe(self, audio_data: bytes, language: str | None = None) -> STTResult:
        text = self._preset_response or "Hello Cal, what is the weather today?"
        self._preset_response = None
        logger.info("Mock STT transcribed audio", text=text)
        return STTResult(text=text, confidence=0.98, language=language or "en", is_final=True)

    async def transcribe_stream(
        self,
        frame_stream: AsyncGenerator[AudioFrame, None]
    ) -> AsyncGenerator[STTResult, None]:
        async for _ in frame_stream:
            pass
        yield await self.transcribe(b"")
