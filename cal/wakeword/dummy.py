"""
Dummy/Simulated Wake Word Engine.
Used for testing and offline environments without openwakeword or picovoice installed.
"""

from cal.wakeword.base import AbstractWakeWordEngine, WakeWordResult
from cal.audio.base import AudioFrame
from cal.core.logging import get_logger

logger = get_logger(__name__)


class DummyWakeWordEngine(AbstractWakeWordEngine):
    """Simulated wake word engine triggering wake events on programmatic flags or simulated frames."""

    def __init__(self, keyword: str = "hey cal", sensitivity: float = 0.5) -> None:
        self.keyword = keyword
        self.sensitivity = sensitivity
        self._trigger_next = False

    def set_keyword(self, keyword: str) -> None:
        self.keyword = keyword

    def set_sensitivity(self, sensitivity: float) -> None:
        self.sensitivity = sensitivity

    def trigger_wake(self) -> None:
        """Manually trigger wake word detection for the next frame."""
        self._trigger_next = True

    async def process_frame(self, frame: AudioFrame) -> WakeWordResult:
        if self._trigger_next:
            self._trigger_next = False
            logger.info("Dummy wake word engine triggered!", keyword=self.keyword)
            return WakeWordResult(detected=True, keyword=self.keyword, confidence=0.99, frame=frame)

        return WakeWordResult(detected=False, keyword=self.keyword, confidence=0.0, frame=frame)
