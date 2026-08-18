"""
Wake Word Engine Interface and Datatypes.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from cal.audio.base import AudioFrame


@dataclass
class WakeWordResult:
    detected: bool
    keyword: str
    confidence: float
    frame: AudioFrame | None = None


class AbstractWakeWordEngine(ABC):
    @abstractmethod
    async def process_frame(self, frame: AudioFrame) -> WakeWordResult:
        """Process audio frame and return wake word detection result."""
        pass

    @abstractmethod
    def set_keyword(self, keyword: str) -> None:
        """Update active wake word target keyword."""
        pass

    @abstractmethod
    def set_sensitivity(self, sensitivity: float) -> None:
        """Update wake word threshold sensitivity (0.0 to 1.0)."""
        pass
