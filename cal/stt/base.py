"""
Speech-To-Text (STT) Base Definitions and Interfaces.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import AsyncGenerator
from cal.audio.base import AudioFrame


@dataclass
class STTResult:
    text: str
    confidence: float = 1.0
    language: str = "en"
    is_final: bool = True
    words: list[dict] = field(default_factory=list)


class AbstractSTTEngine(ABC):
    @abstractmethod
    async def transcribe(self, audio_data: bytes, language: str | None = None) -> STTResult:
        """Transcribe batch raw audio bytes to text."""
        pass

    @abstractmethod
    async def transcribe_stream(
        self,
        frame_stream: AsyncGenerator[AudioFrame, None]
    ) -> AsyncGenerator[STTResult, None]:
        """Transcribe streaming audio frames yielding real-time intermediate/final results."""
        pass
