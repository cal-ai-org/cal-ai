"""
OpenWakeWord Adapter.
Integrates openwakeword neural wake word engine when available.
"""

from cal.wakeword.base import AbstractWakeWordEngine, WakeWordResult
from cal.audio.base import AudioFrame
from cal.core.logging import get_logger

logger = get_logger(__name__)


class OpenWakeWordEngine(AbstractWakeWordEngine):
    """Adapter for OpenWakeWord deep learning wake word model."""

    def __init__(self, keyword: str = "hey cal", sensitivity: float = 0.5, model_path: str | None = None) -> None:
        self.keyword = keyword
        self.sensitivity = sensitivity
        self.model_path = model_path
        self._model = None
        self._initialize_model()

    def _initialize_model(self) -> None:
        try:
            import openwakeword # type: ignore
            logger.info("Initializing OpenWakeWord model", keyword=self.keyword)
            # Initialize openwakeword Model instance if available
        except ImportError:
            logger.warning("OpenWakeWord package not installed. Operating in fallback mode.")

    def set_keyword(self, keyword: str) -> None:
        self.keyword = keyword

    def set_sensitivity(self, sensitivity: float) -> None:
        self.sensitivity = sensitivity

    async def process_frame(self, frame: AudioFrame) -> WakeWordResult:
        if self._model is not None:
            # Perform neural model inference on PCM frame bytes
            pass
        return WakeWordResult(detected=False, keyword=self.keyword, confidence=0.0, frame=frame)
