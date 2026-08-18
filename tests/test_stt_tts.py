"""
Unit tests for STT and TTS Engines.
"""

import pytest
import asyncio
from cal.core.bus import EventBus
from cal.stt.manager import STTManager
from cal.tts.manager import TTSManager


def test_stt_transcription():
    async def _run():
        bus = EventBus()
        stt = STTManager(bus)
        res = await stt.transcribe(b"dummy_pcm_bytes")
        assert res.text != ""
        assert res.confidence > 0.5

    asyncio.run(_run())


def test_tts_synthesis():
    async def _run():
        bus = EventBus()
        tts = TTSManager(bus)
        res = await tts.speak("Testing TTS engine output.")
        assert len(res.audio_data) > 0
        assert res.duration_seconds > 0

    asyncio.run(_run())
