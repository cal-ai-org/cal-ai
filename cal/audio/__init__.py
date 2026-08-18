"""
Cal Audio Subsystem Exports.
"""

from cal.audio.base import (
    AudioFrame,
    AudioStreamSpec,
    AbstractMicrophoneManager,
    AbstractSpeakerManager,
    AbstractDSPEngine,
)
from cal.audio.buffer import AudioRingBuffer, PCMResampler
from cal.audio.mic import MicrophoneManager
from cal.audio.speaker import SpeakerManager
from cal.audio.dsp import DSPEngine
from cal.audio.pipeline import AudioPipeline
from cal.audio.interruption import SpeechInterruptionHandler

__all__ = [
    "AudioFrame",
    "AudioStreamSpec",
    "AbstractMicrophoneManager",
    "AbstractSpeakerManager",
    "AbstractDSPEngine",
    "AudioRingBuffer",
    "PCMResampler",
    "MicrophoneManager",
    "SpeakerManager",
    "DSPEngine",
    "AudioPipeline",
    "SpeechInterruptionHandler",
]
