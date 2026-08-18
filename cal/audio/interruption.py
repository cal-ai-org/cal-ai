"""
Speech Interruption & Barge-in Handler.
Monitors user speech activity while TTS audio is playing and triggers immediate speaker cancellation.
"""

from cal.audio.speaker import SpeakerManager
from cal.core.bus import EventBus, Event
from cal.core.logging import get_logger

logger = get_logger(__name__)


class SpeechInterruptionHandler:
    """Listens for user speech triggers while assistant is speaking to cancel output instantly."""

    def __init__(self, speaker_manager: SpeakerManager, event_bus: EventBus) -> None:
        self.speaker_manager = speaker_manager
        self.event_bus = event_bus
        self._setup_listeners()

    def _setup_listeners(self) -> None:
        # Subscribe to speech activity and wake word detections
        self.event_bus.subscribe("vad.speech_started", self._handle_speech_detected)
        self.event_bus.subscribe("wakeword.detected", self._handle_speech_detected)

    async def _handle_speech_detected(self, event: Event) -> None:
        """Triggered when user speaks during active assistant output."""
        logger.info("Speech interruption detected! Cancelling active speaker playback.")
        await self.speaker_manager.interrupt()
        await self.event_bus.publish(Event(name="audio.interrupted", payload={"trigger": event.name}))
