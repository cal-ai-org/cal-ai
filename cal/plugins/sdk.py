"""
Cal Universal Plugin SDK.
Defines base classes, manifest schemas, and lifecycle hooks for building Cal plugins across all subsystems:
Skills, STT, TTS, Wake Word, VAD, LLM, Memory, and Devices.
"""

from abc import ABC, abstractmethod
from enum import Enum
from pathlib import Path
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional, AsyncGenerator

from cal.core.bus import EventBus
from cal.core.logging import get_logger
from cal.audio.base import AudioFrame, AudioStreamSpec
from cal.wakeword.base import AbstractWakeWordEngine, WakeWordResult
from cal.vad.base import AbstractVADEngine, VADResult
from cal.stt.base import AbstractSTTEngine, STTResult
from cal.tts.base import AbstractTTSEngine, TTSResult
from cal.llm.base import AbstractLLMProvider, ChatMessage, LLMResponse
from cal.memory.semantic import AbstractVectorStore, VectorRecord
from cal.devices.base import AbstractDevice

logger = get_logger(__name__)


class PluginType(str, Enum):
    SKILL = "skill"
    STT = "stt"
    TTS = "tts"
    WAKEWORD = "wakeword"
    VAD = "vad"
    LLM = "llm"
    MEMORY = "memory"
    DEVICE = "device"
    CUSTOM = "custom"


class PluginManifest(BaseModel):
    """Plugin manifest.json schema representation."""
    model_config = {"protected_namespaces": ()}
    name: str
    version: str = "1.0.0"
    description: str = ""
    author: str = "Unknown"
    entrypoint: str = "plugin.py"
    plugin_type: str = "skill"
    engine_id: Optional[str] = None
    provides: List[str] = Field(default_factory=list)
    permissions: List[str] = Field(default_factory=list)
    dependencies: List[str] = Field(default_factory=list)
    config_defaults: Dict[str, Any] = Field(default_factory=dict)


class Plugin(ABC):
    """Abstract Base Class for all Cal Voice Assistant Plugins."""

    name: str = "BasePlugin"
    description: str = "Base plugin description"
    version: str = "1.0.0"
    permissions: List[str] = []

    def __init__(
        self,
        manifest: PluginManifest,
        event_bus: EventBus,
        config: Dict[str, Any] | None = None
    ) -> None:
        self.manifest = manifest
        self.event_bus = event_bus
        self.config = config or {}
        self.logger = get_logger(f"plugin.{manifest.name}")

    async def on_load(self) -> None:
        """Lifecycle hook invoked when plugin is loaded into memory."""
        pass

    async def on_unload(self) -> None:
        """Lifecycle hook invoked when plugin is unloaded from memory."""
        pass

    async def execute(self, arguments: Dict[str, Any]) -> Any:
        """Default execute hook for tool execution."""
        return {"status": "ok", "message": f"Plugin {self.name} executed"}


class SkillPlugin(Plugin):
    """Specialized base class for Tool/Action plugins."""

    tool_schema: Dict[str, Any] = {
        "type": "object",
        "properties": {},
        "required": []
    }

    @abstractmethod
    async def execute(self, arguments: Dict[str, Any]) -> Any:
        """Execute primary tool/skill action."""
        pass


class STTPlugin(Plugin, AbstractSTTEngine):
    """Specialized base class for pluggable Speech-To-Text engines."""

    @abstractmethod
    async def transcribe(self, audio_data: bytes, language: str | None = None) -> STTResult:
        """Transcribe batch raw audio bytes."""
        pass

    async def transcribe_stream(
        self,
        frame_stream: AsyncGenerator[AudioFrame, None]
    ) -> AsyncGenerator[STTResult, None]:
        """Stream transcription generator fallback."""
        async for _ in frame_stream:
            pass
        yield await self.transcribe(b"")


class TTSPlugin(Plugin, AbstractTTSEngine):
    """Specialized base class for pluggable Text-To-Speech engines."""

    @abstractmethod
    async def synthesize(self, text: str, voice: str | None = None) -> TTSResult:
        """Synthesize batch speech from text."""
        pass

    async def synthesize_stream(
        self,
        text: str,
        voice: str | None = None
    ) -> AsyncGenerator[AudioFrame, None]:
        """Stream audio frame synthesis generator fallback."""
        res = await self.synthesize(text, voice)
        spec = res.spec or AudioStreamSpec(sample_rate=16000, channels=1, chunk_size=1024)
        chunk_bytes = spec.chunk_size * 2
        total_len = len(res.audio_data)

        for offset in range(0, total_len, chunk_bytes):
            chunk = res.audio_data[offset : offset + chunk_bytes]
            if len(chunk) < chunk_bytes:
                chunk += b"\x00" * (chunk_bytes - len(chunk))
            yield AudioFrame(data=chunk, spec=spec)


class WakeWordPlugin(Plugin, AbstractWakeWordEngine):
    """Specialized base class for pluggable Wake Word detection engines."""

    @abstractmethod
    async def process_frame(self, frame: AudioFrame) -> WakeWordResult:
        """Process frame and return wake word result."""
        pass

    def set_keyword(self, keyword: str) -> None:
        pass

    def set_sensitivity(self, sensitivity: float) -> None:
        pass


class VADPlugin(Plugin, AbstractVADEngine):
    """Specialized base class for pluggable Voice Activity Detection engines."""

    @abstractmethod
    async def process_frame(self, frame: AudioFrame) -> VADResult:
        """Process frame and return VAD result."""
        pass

    def set_threshold(self, threshold: float) -> None:
        pass


class LLMPlugin(Plugin, AbstractLLMProvider):
    """Specialized base class for pluggable LLM and Reasoning providers."""

    @abstractmethod
    async def generate(
        self,
        messages: List[ChatMessage],
        tools: List[Dict[str, Any]] | None = None,
        temperature: float = 0.7,
        max_tokens: int = 500,
    ) -> LLMResponse:
        """Generate response from LLM provider."""
        pass

    async def generate_stream(
        self,
        messages: List[ChatMessage],
        tools: List[Dict[str, Any]] | None = None,
        temperature: float = 0.7,
        max_tokens: int = 500,
    ) -> AsyncGenerator[str, None]:
        """Generate streaming token text response."""
        res = await self.generate(messages, tools, temperature, max_tokens)
        words = res.content.split()
        for word in words:
            yield word + " "


class MemoryPlugin(Plugin, AbstractVectorStore):
    """Specialized base class for pluggable Semantic Vector Memory backends."""

    @abstractmethod
    def add(self, doc_id: str, text: str, metadata: Dict[str, Any] | None = None) -> None:
        """Add text document to vector store."""
        pass

    @abstractmethod
    def search(self, query: str, top_k: int = 5) -> List[VectorRecord]:
        """Search vector store for top_k relevant records."""
        pass

    @abstractmethod
    def delete(self, doc_id: str) -> bool:
        """Delete document by ID."""
        pass


class DevicePlugin(Plugin):
    """Specialized base class for pluggable hardware and IoT devices."""

    @abstractmethod
    def get_device(self) -> AbstractDevice:
        """Return the device instance provided by this plugin."""
        pass
