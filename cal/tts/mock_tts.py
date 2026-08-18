"""
Mock / Fallback Offline TTS Synthesizer.
Synthesizes valid 16kHz PCM audio frames locally without external dependencies.
"""

import struct
import math
import asyncio
from typing import AsyncGenerator
from cal.tts.base import AbstractTTSEngine, TTSResult
from cal.audio.base import AudioFrame, AudioStreamSpec
from cal.core.logging import get_logger

logger = get_logger(__name__)


class MockTTSEngine(AbstractTTSEngine):
    """Local PCM tone synthesizer generating speech-like audio signals."""

    def __init__(self, spec: AudioStreamSpec | None = None) -> None:
        self.spec = spec or AudioStreamSpec(sample_rate=16000, channels=1, chunk_size=1024)

    async def synthesize(self, text: str, voice: str | None = None) -> TTSResult:
        logger.info("Mock TTS synthesizing text", text=text[:50])
        # Estimate duration based on word count (~3 words per second)
        word_count = max(1, len(text.split()))
        duration = max(0.5, word_count * 0.35)
        num_samples = int(self.spec.sample_rate * duration)

        samples = []
        for i in range(num_samples):
            # Synthesize voice pitch harmonic
            val = int(4000.0 * math.sin(2 * math.pi * 220 * i / self.spec.sample_rate))
            samples.append(val)

        audio_data = struct.pack(f"<{num_samples}h", *samples)
        return TTSResult(audio_data=audio_data, spec=self.spec, duration_seconds=duration)

    async def synthesize_stream(
        self,
        text: str,
        voice: str | None = None
    ) -> AsyncGenerator[AudioFrame, None]:
        res = await self.synthesize(text, voice)
        chunk_bytes = self.spec.chunk_size * 2
        total_len = len(res.audio_data)

        for offset in range(0, total_len, chunk_bytes):
            chunk = res.audio_data[offset : offset + chunk_bytes]
            if len(chunk) < chunk_bytes:
                chunk += b"\x00" * (chunk_bytes - len(chunk))
            yield AudioFrame(data=chunk, spec=self.spec)
            await asyncio.sleep(self.spec.chunk_size / self.spec.sample_rate)
