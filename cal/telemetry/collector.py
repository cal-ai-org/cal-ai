"""
Telemetry Subsystem Collector.
Subscribes to system events to calculate sub-component latency pipelines automatically.
"""

import time
from typing import Dict
from cal.core.bus import EventBus, Event
from cal.core.metrics import TelemetryCollector
from cal.core.logging import get_logger

logger = get_logger(__name__)


class SystemTelemetryManager:
    """Listens to system lifecycle events to record performance metrics automatically."""

    def __init__(self, event_bus: EventBus, metrics_collector: TelemetryCollector) -> None:
        self.event_bus = event_bus
        self.metrics = metrics_collector
        self._timestamps: Dict[str, float] = {}
        self._subscribe_events()

    def _subscribe_events(self) -> None:
        self.event_bus.subscribe("vad.speech_ended", self._on_vad_ended)
        self.event_bus.subscribe("transcript.ready", self._on_stt_ready)
        self.event_bus.subscribe("llm.started", self._on_llm_start)
        self.event_bus.subscribe("llm.finished", self._on_llm_finish)
        self.event_bus.subscribe("tts.started", self._on_tts_start)
        self.event_bus.subscribe("tts.finished", self._on_tts_finish)

    async def _on_vad_ended(self, event: Event) -> None:
        self._timestamps["stt_start"] = time.time()

    async def _on_stt_ready(self, event: Event) -> None:
        if "stt_start" in self._timestamps:
            latency = (time.time() - self._timestamps["stt_start"]) * 1000.0
            self.metrics.record_latency("stt", latency)
            logger.debug("Telemetry recorded STT latency", latency_ms=round(latency, 2))

    async def _on_llm_start(self, event: Event) -> None:
        self._timestamps["llm_start"] = time.time()

    async def _on_llm_finish(self, event: Event) -> None:
        if "llm_start" in self._timestamps:
            latency = (time.time() - self._timestamps["llm_start"]) * 1000.0
            self.metrics.record_latency("llm", latency)
            logger.debug("Telemetry recorded LLM latency", latency_ms=round(latency, 2))

    async def _on_tts_start(self, event: Event) -> None:
        self._timestamps["tts_start"] = time.time()

    async def _on_tts_finish(self, event: Event) -> None:
        if "tts_start" in self._timestamps:
            latency = (time.time() - self._timestamps["tts_start"]) * 1000.0
            self.metrics.record_latency("tts", latency)
            logger.debug("Telemetry recorded TTS latency", latency_ms=round(latency, 2))
