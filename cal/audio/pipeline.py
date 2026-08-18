"""
Streaming Audio Pipeline Orchestrator.
Routes PCM audio frames through DSP, VAD, Wake Word detector, and Event Bus.
"""

import asyncio
from cal.audio.base import AudioFrame
from cal.audio.mic import MicrophoneManager
from cal.audio.dsp import DSPEngine
from cal.core.bus import EventBus, Event
from cal.core.logging import get_logger

logger = get_logger(__name__)


class AudioPipeline:
    """
    Asynchronous streaming audio pipeline connecting microphone capture,
    signal conditioning, and event publishing.
    """

    def __init__(
        self,
        mic_manager: MicrophoneManager,
        dsp_engine: DSPEngine,
        event_bus: EventBus
    ) -> None:
        self.mic = mic_manager
        self.dsp = dsp_engine
        self.event_bus = event_bus
        self._running = False
        self._worker_task: asyncio.Task[None] | None = None

    async def start(self) -> None:
        """Start mic capture and frame processing worker."""
        if self._running:
            return
        self._running = True
        await self.mic.start_capture()
        self._worker_task = asyncio.create_task(self._pipeline_loop())
        logger.info("Audio streaming pipeline active.")

    async def stop(self) -> None:
        """Stop audio pipeline processing."""
        if not self._running:
            return
        self._running = False
        await self.mic.stop_capture()
        if self._worker_task:
            self._worker_task.cancel()
            try:
                await self._worker_task
            except asyncio.CancelledError:
                pass
        logger.info("Audio streaming pipeline stopped.")

    async def _pipeline_loop(self) -> None:
        """Continuously pulls frames, applies DSP, and broadcasts audio.frame events."""
        while self._running:
            try:
                raw_frame = await self.mic.read_frame()
                
                # DSP conditioning
                aec_frame = self.dsp.apply_echo_cancellation(raw_frame)
                ns_frame = self.dsp.apply_noise_suppression(aec_frame)

                # Broadcast audio.frame to Event Bus
                await self.event_bus.publish(Event(
                    name="audio.frame",
                    payload={"frame": ns_frame, "raw_data": ns_frame.data, "spec": ns_frame.spec}
                ))
            except Exception as exc:
                logger.error("Audio pipeline processing error", error=str(exc))
                await asyncio.sleep(0.01)
