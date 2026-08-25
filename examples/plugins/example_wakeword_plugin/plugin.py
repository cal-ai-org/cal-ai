"""
Example Custom Wake Word Plugin.
Demonstrates implementing the WakeWordPlugin interface for custom neural or pattern wake word detectors.
"""

from cal.plugins.sdk import WakeWordPlugin
from cal.wakeword.base import WakeWordResult
from cal.audio.base import AudioFrame


class ExamplePatternWakeWordPlugin(WakeWordPlugin):
    name = "ExamplePatternWakeWord"
    description = "Pattern matching wake word detector."

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.keyword = self.config.get("keyword", "hey assistant")
        self.sensitivity = self.config.get("sensitivity", 0.65)
        self._trigger_next = False

    def set_keyword(self, keyword: str) -> None:
        self.keyword = keyword

    def set_sensitivity(self, sensitivity: float) -> None:
        self.sensitivity = sensitivity

    def trigger_wake(self) -> None:
        self._trigger_next = True

    async def process_frame(self, frame: AudioFrame) -> WakeWordResult:
        if self._trigger_next:
            self._trigger_next = False
            return WakeWordResult(detected=True, keyword=self.keyword, confidence=0.99, frame=frame)
        return WakeWordResult(detected=False, keyword=self.keyword, confidence=0.0, frame=frame)
