"""
Speaker Subsystem Manager.
Controls audio playback queue, streaming speaker output, and instant cancellation flushes.
"""

import asyncio
from typing import AsyncGenerator, List, Dict, Any
from cal.audio.base import AbstractSpeakerManager, AudioFrame, AudioStreamSpec
from cal.core.logging import get_logger

logger = get_logger(__name__)


class SpeakerManager(AbstractSpeakerManager):
    """
    Manages speaker output playback queue with instant interruption flush support.
    """

    def __init__(self, spec: AudioStreamSpec | None = None) -> None:
        self.spec = spec or AudioStreamSpec(sample_rate=16000, channels=1, chunk_size=1024)
        self._playback_queue: asyncio.Queue[AudioFrame] = asyncio.Queue()
        self._is_playing = False
        self._interrupted = False
        self._playback_task: asyncio.Task[None] | None = None

    async def start(self) -> None:
        """Start the background playback consumer worker."""
        if self._playback_task is None or self._playback_task.done():
            self._playback_task = asyncio.create_task(self._worker())

    async def play_frame(self, frame: AudioFrame) -> None:
        """Queue an audio frame for playback."""
        await self._playback_queue.put(frame)
        await self.start()

    async def play_stream(self, stream: AsyncGenerator[AudioFrame, None]) -> None:
        """Stream multiple audio frames into speaker output."""
        self._interrupted = False
        try:
            async for frame in stream:
                if self._interrupted:
                    logger.info("Playback interrupted during stream generation.")
                    break
                await self.play_frame(frame)
        except Exception as exc:
            logger.error("Error streaming audio to speaker", error=str(exc))

    async def interrupt(self) -> None:
        """Flush playback queue and immediately stop active speaker output."""
        self._interrupted = True
        logger.info("Speaker playback interrupted! Flushing queue...")
        while not self._playback_queue.empty():
            try:
                self._playback_queue.get_nowait()
                self._playback_queue.task_done()
            except asyncio.QueueEmpty:
                break
        self._is_playing = False

    def list_devices(self) -> List[Dict[str, Any]]:
        """List output audio devices."""
        return [
            {"index": 0, "name": "Default Speaker", "channels": 2, "sample_rate": 48000},
            {"index": 1, "name": "Headphones Output", "channels": 2, "sample_rate": 44100},
        ]

    async def _worker(self) -> None:
        """Background loop consuming frames from the queue."""
        while True:
            frame = await self._playback_queue.get()
            if self._interrupted:
                self._playback_queue.task_done()
                continue

            self._is_playing = True
            try:
                # Simulate playback timing based on chunk size and sample rate
                duration = len(frame.data) / (frame.spec.sample_rate * frame.spec.sample_width * frame.spec.channels)
                await asyncio.sleep(min(duration, 0.05))
            except Exception as exc:
                logger.error("Playback frame rendering error", error=str(exc))
            finally:
                self._is_playing = False
                self._playback_queue.task_done()
