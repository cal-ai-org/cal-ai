"""
Adaptive Energy / RMS VAD Engine.
Lightweight offline VAD requiring no C-dependencies.
"""

from cal.vad.base import AbstractVADEngine, VADResult
from cal.audio.base import AudioFrame
from cal.audio.dsp import DSPEngine


class EnergyVADEngine(AbstractVADEngine):
    """Energy-based VAD calculating RMS power of audio samples."""

    def __init__(self, threshold: float = 0.02) -> None:
        self.threshold = threshold

    def set_threshold(self, threshold: float) -> None:
        self.threshold = threshold

    async def process_frame(self, frame: AudioFrame) -> VADResult:
        if not frame.data:
            return VADResult(is_speech=False, confidence=0.0, frame=frame)

        rms = DSPEngine.calculate_rms(frame.data)
        is_speech = rms >= self.threshold
        confidence = min(1.0, rms / max(self.threshold, 0.001))

        return VADResult(is_speech=is_speech, confidence=confidence, frame=frame)
