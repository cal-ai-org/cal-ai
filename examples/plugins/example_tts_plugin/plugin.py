"""
Example Custom TTS Engine Plugin.
Demonstrates implementing the TTSPlugin interface to plug in custom speech synthesis models.
"""

import math
import struct
from cal.plugins.sdk import TTSPlugin
from cal.tts.base import TTSResult
from cal.audio.base import AudioStreamSpec


class ExampleChimeTTSPlugin(TTSPlugin):
    name = "ExampleChimeTTS"
    description = "Harmonic waveform synthesizer speech engine."

    async def synthesize(self, text: str, voice: str | None = None) -> TTSResult:
        sample_rate = self.config.get("sample_rate", 16000)
        spec = AudioStreamSpec(sample_rate=sample_rate, channels=1, chunk_size=1024)
        word_count = max(1, len(text.split()))
        duration = max(0.4, word_count * 0.3)
        num_samples = int(spec.sample_rate * duration)

        samples = []
        base_freq = self.config.get("pitch_frequency", 440)
        for i in range(num_samples):
            val = int(5000.0 * math.sin(2 * math.pi * base_freq * i / spec.sample_rate))
            samples.append(val)

        audio_data = struct.pack(f"<{num_samples}h", *samples)
        return TTSResult(audio_data=audio_data, spec=spec, duration_seconds=duration)
