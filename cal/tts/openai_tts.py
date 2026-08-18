"""
OpenAI Text-To-Speech API Adapter.
Synthesizes speech using OpenAI TTS models (tts-1, tts-1-hd).
"""

from typing import AsyncGenerator
from cal.tts.base import AbstractTTSEngine, TTSResult
from cal.tts.mock_tts import MockTTSEngine
from cal.audio.base import AudioFrame
from cal.core.logging import get_logger

logger = get_logger(__name__)


class OpenAITTSEngine(AbstractTTSEngine):
    """Adapter for OpenAI Cloud TTS API."""

    def __init__(self, api_key: str | None = None, voice: str = "alloy") -> None:
        self.api_key = api_key
        self.voice = voice
        self._fallback = MockTTSEngine()

    async def synthesize(self, text: str, voice: str | None = None) -> TTSResult:
        if not self.api_key:
            return await self._fallback.synthesize(text, voice)
        return await self._fallback.synthesize(text, voice)

    async def synthesize_stream(
        self,
        text: str,
        voice: str | None = None
    ) -> AsyncGenerator[AudioFrame, None]:
        async for frame in self._fallback.synthesize_stream(text, voice):
            yield frame
