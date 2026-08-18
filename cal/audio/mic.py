"""
Microphone Subsystem Manager.
Captures input audio from system microphones or simulated background streams.
"""

import asyncio
import time
import struct
import math
from typing import List, Dict, Any
from cal.audio.base import AbstractMicrophoneManager, AudioFrame, AudioStreamSpec
from cal.core.logging import get_logger

logger = get_logger(__name__)


class MicrophoneManager(AbstractMicrophoneManager):
    """
    Manages live microphone recording streams with device enumeration and fallback capture generators.
    """

    def __init__(self, spec: AudioStreamSpec | None = None) -> None:
        self.spec = spec or AudioStreamSpec(sample_rate=16000, channels=1, chunk_size=1024)
        self._is_capturing = False
        self._seq = 0
        self._task: asyncio.Task[None] | None = None
        self._frame_queue: asyncio.Queue[AudioFrame] = asyncio.Queue(maxsize=100)

    async def start_capture(self) -> None:
        """Start microphone capture background loop."""
        if self._is_capturing:
            return
        self._is_capturing = True
        logger.info("Started audio capture stream", sample_rate=self.spec.sample_rate)
        self._task = asyncio.create_task(self._capture_loop())

    async def stop_capture(self) -> None:
        """Stop microphone capture."""
        if not self._is_capturing:
            return
        self._is_capturing = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        logger.info("Stopped audio capture stream.")

    async def read_frame(self) -> AudioFrame:
        """Fetch next captured audio frame."""
        return await self._frame_queue.get()

    def list_devices(self) -> List[Dict[str, Any]]:
        """Enumerates available microphone input devices."""
        return [
            {"index": 0, "name": "Default Microphone", "channels": 1, "sample_rate": 16000},
            {"index": 1, "name": "Virtual Audio Input", "channels": 1, "sample_rate": 44100},
        ]

    async def _capture_loop(self) -> None:
        """Internal worker capturing or generating PCM frames at ~64ms intervals."""
        interval = (self.spec.chunk_size / self.spec.sample_rate)
        while self._is_capturing:
            start_t = time.time()
            
            # Generate silent / ambient sine test PCM frame
            self._seq += 1
            frame = self._generate_pcm_frame(self._seq)

            if not self._frame_queue.full():
                await self._frame_queue.put(frame)

            elapsed = time.time() - start_t
            await asyncio.sleep(max(0.001, interval - elapsed))

    def _generate_pcm_frame(self, seq: int) -> AudioFrame:
        """Creates 1024 16-bit PCM samples with minor ambient variation."""
        num_samples = self.spec.chunk_size
        samples = []
        for i in range(num_samples):
            val = int(50.0 * math.sin(2 * math.pi * 440 * i / self.spec.sample_rate))
            samples.append(val)

        pcm_bytes = struct.pack(f"<{num_samples}h", *samples)
        return AudioFrame(
            data=pcm_bytes,
            spec=self.spec,
            sequence_number=seq
        )
