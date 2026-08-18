"""
WebRTC VAD Adapter.
Wraps webrtcvad library when available.
"""

from cal.vad.base import AbstractVADEngine, VADResult
from cal.audio.base import AudioFrame
from cal.core.logging import get_logger

logger = get_logger(__name__)


class WebRTCVADEngine(AbstractVADEngine):
    """Adapter for WebRTC Voice Activity Detection."""

    def __init__(self, mode: int = 3, threshold: float = 0.5) -> None:
        self.mode = mode
        self.threshold = threshold
        self._vad = None
        self._initialize()

    def _initialize(self) -> None:
        try:
            import webrtcvad # type: ignore
            self._vad = webrtcvad.Vad(self.mode)
            logger.info("WebRTC VAD engine initialized", mode=self.mode)
        except ImportError:
            logger.warning("webrtcvad package not installed. Operating in fallback mode.")

    def set_threshold(self, threshold: float) -> None:
        self.threshold = threshold

    async def process_frame(self, frame: AudioFrame) -> VADResult:
        if self._vad is not None and frame.data:
            try:
                is_speech = self._vad.is_speech(frame.data, frame.spec.sample_rate)
                return VADResult(is_speech=is_speech, confidence=1.0 if is_speech else 0.0, frame=frame)
            except Exception:
                pass
        return VADResult(is_speech=False, confidence=0.0, frame=frame)
