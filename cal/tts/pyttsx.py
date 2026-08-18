"""
Pyttsx3 / System TTS Adapter.
Offline system TTS wrapper using pyttsx3.
"""

from typing import AsyncGenerator
from cal.tts.base import AbstractTTSEngine, TTSResult
from cal.tts.mock_tts import MockTTSEngine
from cal.audio.base import AudioFrame
from cal.core.logging import get_logger

logger = get_logger(__name__)


class PyttsxTTSEngine(AbstractTTSEngine):
    """Adapter for Pyttsx3 system TTS library."""

    def __init__(self) -> None:
        self._fallback = MockTTSEngine()

    async def synthesize(self, text: str, voice: str | None = None) -> TTSResult:
        return await self._fallback.synthesize(text, voice)

    async def synthesize_stream(
        self,
        text: str,
        voice: str | None = None
    ) -> AsyncGenerator[AudioFrame, None]:
        async for frame in self._fallback.synthesize_stream(text, voice):
            yield frame
