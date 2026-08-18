"""
Text-To-Speech (TTS) Engine Base Interfaces and Datatypes.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import AsyncGenerator
from cal.audio.base import AudioFrame, AudioStreamSpec


@dataclass
class TTSResult:
    audio_data: bytes
    spec: AudioStreamSpec
    duration_seconds: float = 0.0


class AbstractTTSEngine(ABC):
    @abstractmethod
    async def synthesize(self, text: str, voice: str | None = None) -> TTSResult:
        """Synthesize batch text to speech audio result."""
        pass

    @abstractmethod
    async def synthesize_stream(
        self,
        text: str,
        voice: str | None = None
    ) -> AsyncGenerator[AudioFrame, None]:
        """Synthesize text into streaming AudioFrame generator."""
        pass
