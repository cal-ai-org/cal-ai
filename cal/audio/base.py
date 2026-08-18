"""
Audio Engine Base Definitions and Interfaces.
"""

import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import AsyncGenerator, List, Dict, Any


@dataclass
class AudioStreamSpec:
    sample_rate: int = 16000
    channels: int = 1
    sample_width: int = 2  # 2 bytes = 16-bit PCM
    chunk_size: int = 1024


@dataclass
class AudioFrame:
    data: bytes
    spec: AudioStreamSpec
    timestamp: float = field(default_factory=time.time)
    sequence_number: int = 0


class AbstractMicrophoneManager(ABC):
    @abstractmethod
    async def start_capture(self) -> None:
        """Start capturing audio from the input device."""
        pass

    @abstractmethod
    async def stop_capture(self) -> None:
        """Stop audio capture."""
        pass

    @abstractmethod
    async def read_frame(self) -> AudioFrame:
        """Read a single audio frame."""
        pass

    @abstractmethod
    def list_devices(self) -> List[Dict[str, Any]]:
        """List available input audio devices."""
        pass


class AbstractSpeakerManager(ABC):
    @abstractmethod
    async def play_frame(self, frame: AudioFrame) -> None:
        """Queue or play an audio frame."""
        pass

    @abstractmethod
    async def play_stream(self, stream: AsyncGenerator[AudioFrame, None]) -> None:
        """Play a stream of audio frames."""
        pass

    @abstractmethod
    async def interrupt(self) -> None:
        """Immediately stop playback and flush playback queue."""
        pass

    @abstractmethod
    def list_devices(self) -> List[Dict[str, Any]]:
        """List available output audio devices."""
        pass


class AbstractDSPEngine(ABC):
    @abstractmethod
    def apply_echo_cancellation(self, frame: AudioFrame) -> AudioFrame:
        """Process frame through Acoustic Echo Cancellation (AEC)."""
        pass

    @abstractmethod
    def apply_noise_suppression(self, frame: AudioFrame) -> AudioFrame:
        """Process frame through Noise Suppression (NS)."""
        pass
