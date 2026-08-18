"""
Voice Activity Detection (VAD) Interface and Datatypes.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from cal.audio.base import AudioFrame


@dataclass
class VADResult:
    is_speech: bool
    confidence: float
    frame: AudioFrame | None = None


class AbstractVADEngine(ABC):
    @abstractmethod
    async def process_frame(self, frame: AudioFrame) -> VADResult:
        """Evaluate if frame contains human voice activity."""
        pass

    @abstractmethod
    def set_threshold(self, threshold: float) -> None:
        """Update speech sensitivity threshold."""
        pass
