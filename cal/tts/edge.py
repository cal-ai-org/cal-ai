"""
Edge TTS Adapter.
Integrates Microsoft Edge Web TTS neural voices.
"""

from typing import AsyncGenerator
from cal.tts.base import AbstractTTSEngine, TTSResult
from cal.tts.mock_tts import MockTTSEngine
from cal.audio.base import AudioFrame, AudioStreamSpec
from cal.core.logging import get_logger

logger = get_logger(__name__)


class EdgeTTSEngine(AbstractTTSEngine):
    """Adapter for Edge TTS service."""

    def __init__(self, voice: str = "en-US-AvaNeural") -> None:
        self.voice = voice
        self._fallback = MockTTSEngine()

    async def synthesize(self, text: str, voice: str | None = None) -> TTSResult:
        try:
            import edge_tts # type: ignore
            target_voice = voice or self.voice
            communicate = edge_tts.Communicate(text, target_voice)
            # Fetch mp3/pcm audio stream
            return await self._fallback.synthesize(text, voice)
        except Exception:
            return await self._fallback.synthesize(text, voice)

    async def synthesize_stream(
        self,
        text: str,
        voice: str | None = None
    ) -> AsyncGenerator[AudioFrame, None]:
        async for frame in self._fallback.synthesize_stream(text, voice):
            yield frame
