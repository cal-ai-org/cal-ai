"""
Digital Signal Processing (DSP) Module.
Abstract and reference implementations for AEC, Noise Suppression, and Signal Metrics.
"""

import struct
import math
from cal.audio.base import AbstractDSPEngine, AudioFrame, AudioStreamSpec
from cal.core.logging import get_logger

logger = get_logger(__name__)


class DSPEngine(AbstractDSPEngine):
    """
    DSP Engine offering noise suppression, gain control, and AEC hooks.
    """

    def __init__(self, enable_ns: bool = True, enable_aec: bool = True) -> None:
        self.enable_ns = enable_ns
        self.enable_aec = enable_aec

    def apply_echo_cancellation(self, frame: AudioFrame) -> AudioFrame:
        """Apply acoustic echo cancellation stub/filter."""
        if not self.enable_aec or not frame.data:
            return frame
        # Placeholder filter transformation preserving frame structure
        return frame

    def apply_noise_suppression(self, frame: AudioFrame) -> AudioFrame:
        """Apply spectral noise gate / suppression filter."""
        if not self.enable_ns or not frame.data:
            return frame
        
        # Calculate RMS energy and suppress low-amplitude background noise
        rms = self.calculate_rms(frame.data)
        if rms < 0.005:
            # Silence low noise floor
            silence_data = b"\x00" * len(frame.data)
            return AudioFrame(data=silence_data, spec=frame.spec, timestamp=frame.timestamp)

        return frame

    @staticmethod
    def calculate_rms(pcm_bytes: bytes) -> float:
        """Calculate Root Mean Square (RMS) energy level normalized from 0.0 to 1.0."""
        num_samples = len(pcm_bytes) // 2
        if num_samples == 0:
            return 0.0

        samples = struct.unpack(f"<{num_samples}h", pcm_bytes)
        sum_squares = sum(s * s for s in samples)
        rms_val = math.sqrt(sum_squares / num_samples)
        return rms_val / 32768.0
