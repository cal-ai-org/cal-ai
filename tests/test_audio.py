"""
Unit tests for Audio Subsystem (Buffer, Resampler, Speaker Interruption).
"""

import pytest
import asyncio
from cal.audio.buffer import AudioRingBuffer, PCMResampler
from cal.audio.speaker import SpeakerManager
from cal.audio.base import AudioFrame, AudioStreamSpec
from cal.audio.interruption import SpeechInterruptionHandler
from cal.core.bus import EventBus, Event


def test_audio_ring_buffer():
    buf = AudioRingBuffer(max_bytes=100)
    buf.write(b"12345")
    assert buf.size == 5
    read_data = buf.read(3)
    assert read_data == b"123"
    assert buf.size == 2


def test_pcm_resampler():
    pcm_in = b"\x00\x00\x10\x10\x20\x20"
    pcm_out = PCMResampler.resample_16bit_mono(pcm_in, source_rate=16000, target_rate=16000)
    assert pcm_out == pcm_in


def test_speaker_interruption():
    async def _run():
        bus = EventBus()
        spk = SpeakerManager()
        handler = SpeechInterruptionHandler(spk, bus)

        # Queue frame
        frame = AudioFrame(data=b"\x00" * 2048, spec=AudioStreamSpec())
        await spk.play_frame(frame)

        # Trigger interruption event
        await bus.publish(Event(name="vad.speech_started"))
        assert spk._interrupted is True

    asyncio.run(_run())
