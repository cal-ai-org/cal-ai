"""
Example Custom STT Engine Plugin.
Demonstrates implementing the STTPlugin interface to plug in third-party or local speech-to-text models.
"""

from typing import AsyncGenerator
from cal.plugins.sdk import STTPlugin
from cal.stt.base import STTResult
from cal.audio.base import AudioFrame


class ExampleFastSTTPlugin(STTPlugin):
    name = "ExampleFastSTT"
    description = "Custom high-speed speech-to-text engine."

    async def transcribe(self, audio_data: bytes, language: str | None = None) -> STTResult:
        model_tag = self.config.get("model_tag", "v1-turbo")
        return STTResult(
            text=f"Transcription by {self.name} [{model_tag}]: Speech decoded accurately.",
            confidence=0.98,
            language=language or "en",
            is_final=True
        )

    async def transcribe_stream(
        self,
        frame_stream: AsyncGenerator[AudioFrame, None]
    ) -> AsyncGenerator[STTResult, None]:
        async for _ in frame_stream:
            pass
        yield await self.transcribe(b"")
