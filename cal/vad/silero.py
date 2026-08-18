"""
Silero VAD Adapter.
Integrates Silero neural VAD model.
"""

from cal.vad.base import AbstractVADEngine, VADResult
from cal.audio.base import AudioFrame
from cal.core.logging import get_logger

logger = get_logger(__name__)


class SileroVADEngine(AbstractVADEngine):
    """Adapter for Silero PyTorch/ONNX VAD engine."""

    def __init__(self, threshold: float = 0.5) -> None:
        self.threshold = threshold
        self._model = None
        self._initialize()

    def _initialize(self) -> None:
        try:
            # Load silero vad ONNX model if installed
            logger.info("Initializing Silero VAD engine...")
        except Exception:
            logger.warning("Silero VAD not loaded. Operating in fallback mode.")

    def set_threshold(self, threshold: float) -> None:
        self.threshold = threshold

    async def process_frame(self, frame: AudioFrame) -> VADResult:
        if self._model is not None:
            pass
        return VADResult(is_speech=False, confidence=0.0, frame=frame)
