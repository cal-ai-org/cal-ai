"""
Cal Text-To-Speech Subsystem Exports.
"""

from cal.tts.base import AbstractTTSEngine, TTSResult
from cal.tts.mock_tts import MockTTSEngine
from cal.tts.edge import EdgeTTSEngine
from cal.tts.openai_tts import OpenAITTSEngine
from cal.tts.pyttsx import PyttsxTTSEngine
from cal.tts.manager import TTSManager

__all__ = [
    "AbstractTTSEngine",
    "TTSResult",
    "MockTTSEngine",
    "EdgeTTSEngine",
    "OpenAITTSEngine",
    "PyttsxTTSEngine",
    "TTSManager",
]
