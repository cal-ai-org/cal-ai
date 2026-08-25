"""
Example Custom VAD Plugin.
Demonstrates implementing the VADPlugin interface for speech/silence detection.
"""

import struct
from cal.plugins.sdk import VADPlugin
from cal.vad.base import VADResult
from cal.audio.base import AudioFrame


class ExamplePeakVADPlugin(VADPlugin):
    name = "ExamplePeakVAD"
    description = "Peak audio sample energy threshold VAD engine."

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.threshold = self.config.get("peak_threshold", 1500)

    def set_threshold(self, threshold: float) -> None:
        self.threshold = threshold

    async def process_frame(self, frame: AudioFrame) -> VADResult:
        if not frame.data:
            return VADResult(is_speech=False, confidence=0.0, frame=frame)

        num_samples = len(frame.data) // 2
        samples = struct.unpack(f"<{num_samples}h", frame.data)
        peak = max(abs(s) for s in samples) if samples else 0

        is_speech = peak >= self.threshold
        confidence = min(1.0, peak / max(self.threshold, 1))
        return VADResult(is_speech=is_speech, confidence=confidence, frame=frame)
