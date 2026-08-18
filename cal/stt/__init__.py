"""
Cal Speech-To-Text Subsystem Exports.
"""

from cal.stt.base import AbstractSTTEngine, STTResult
from cal.stt.mock_stt import MockSTTEngine
from cal.stt.faster_whisper import FasterWhisperSTTEngine
from cal.stt.whisper_cpp import WhisperCppSTTEngine
from cal.stt.vosk import VoskSTTEngine
from cal.stt.openai_stt import OpenAIWhisperSTTEngine
from cal.stt.deepgram import DeepgramSTTEngine
from cal.stt.manager import STTManager

__all__ = [
    "AbstractSTTEngine",
    "STTResult",
    "MockSTTEngine",
    "FasterWhisperSTTEngine",
    "WhisperCppSTTEngine",
    "VoskSTTEngine",
    "OpenAIWhisperSTTEngine",
    "DeepgramSTTEngine",
    "STTManager",
]
