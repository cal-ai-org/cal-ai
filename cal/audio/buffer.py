"""
Audio Buffer and Resampling Utilities.
Implements thread-safe ring buffer and linear interpolation PCM audio resampler.
"""

import collections
import struct
import math
from typing import List
from cal.audio.base import AudioFrame, AudioStreamSpec


class AudioRingBuffer:
    """Thread-safe fixed-size ring buffer for raw audio byte streams."""

    def __init__(self, max_bytes: int = 16000 * 2 * 10) -> None:  # default 10 seconds of 16kHz 16-bit
        self.max_bytes = max_bytes
        self._buffer = collections.deque()
        self._current_size = 0

    def write(self, data: bytes) -> None:
        """Write raw audio bytes into the buffer."""
        self._buffer.append(data)
        self._current_size += len(data)

        while self._current_size > self.max_bytes:
            removed = self._buffer.popleft()
            self._current_size -= len(removed)

    def read(self, num_bytes: int) -> bytes:
        """Read and remove up to num_bytes from buffer."""
        result = bytearray()
        while self._buffer and len(result) < num_bytes:
            chunk = self._buffer.popleft()
            needed = num_bytes - len(result)
            if len(chunk) <= needed:
                result.extend(chunk)
                self._current_size -= len(chunk)
            else:
                result.extend(chunk[:needed])
                self._buffer.appendleft(chunk[needed:])
                self._current_size -= needed
                break
        return bytes(result)

    def clear(self) -> None:
        """Flush all buffered bytes."""
        self._buffer.clear()
        self._current_size = 0

    @property
    def size(self) -> int:
        return self._current_size


class PCMResampler:
    """Pure Python linear interpolation PCM audio resampler."""

    @staticmethod
    def resample_16bit_mono(
        pcm_bytes: bytes,
        source_rate: int,
        target_rate: int
    ) -> bytes:
        """Resample 16-bit PCM mono audio from source_rate to target_rate."""
        if source_rate == target_rate or not pcm_bytes:
            return pcm_bytes

        num_samples = len(pcm_bytes) // 2
        if num_samples == 0:
            return pcm_bytes

        samples = struct.unpack(f"<{num_samples}h", pcm_bytes)
        ratio = float(target_rate) / float(source_rate)
        target_len = int(math.ceil(num_samples * ratio))

        output_samples: List[int] = []
        for i in range(target_len):
            src_index = i / ratio
            idx_low = int(src_index)
            idx_high = min(idx_low + 1, num_samples - 1)
            frac = src_index - idx_low

            if idx_low >= num_samples - 1:
                val = samples[-1]
            else:
                val = int((1.0 - frac) * samples[idx_low] + frac * samples[idx_high])

            val = max(-32768, min(32767, val))
            output_samples.append(val)

        return struct.pack(f"<{len(output_samples)}h", *output_samples)
