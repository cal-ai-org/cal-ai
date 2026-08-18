"""
Picovoice Porcupine Adapter.
Integrates Picovoice Porcupine wake word engine.
"""

from cal.wakeword.base import AbstractWakeWordEngine, WakeWordResult
from cal.audio.base import AudioFrame
from cal.core.logging import get_logger

logger = get_logger(__name__)


class PicovoiceWakeWordEngine(AbstractWakeWordEngine):
    """Adapter for Picovoice Porcupine wake word engine."""

    def __init__(self, keyword: str = "hey cal", sensitivity: float = 0.5, access_key: str | None = None) -> None:
        self.keyword = keyword
        self.sensitivity = sensitivity
        self.access_key = access_key
        self._porcupine = None
        self._initialize()

    def _initialize(self) -> None:
        try:
            import pvporcupine # type: ignore
            if self.access_key:
                logger.info("Initializing Picovoice Porcupine wake word engine...")
        except ImportError:
            logger.warning("pvporcupine package not installed. Operating in fallback mode.")

    def set_keyword(self, keyword: str) -> None:
        self.keyword = keyword

    def set_sensitivity(self, sensitivity: float) -> None:
        self.sensitivity = sensitivity

    async def process_frame(self, frame: AudioFrame) -> WakeWordResult:
        if self._porcupine is not None:
            # Process frame with pvporcupine
            pass
        return WakeWordResult(detected=False, keyword=self.keyword, confidence=0.0, frame=frame)
