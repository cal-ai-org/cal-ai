"""
Cal Assistant Primary Application Orchestrator.
Hooks together all core event-driven voice assistant subsystems.
"""

import asyncio
from pathlib import Path
from typing import Dict, Any

from cal.core.bus import EventBus, Event
from cal.core.di import Container
from cal.core.lifecycle import LifecycleManager
from cal.core.state import StateManager
from cal.core.registry import ServiceRegistry
from cal.core.metrics import TelemetryCollector
from cal.core.logging import setup_logging, get_logger
from cal.configuration.loader import ConfigLoader, CalConfig

from cal.audio.mic import MicrophoneManager
from cal.audio.speaker import SpeakerManager
from cal.audio.dsp import DSPEngine
from cal.audio.pipeline import AudioPipeline
from cal.audio.interruption import SpeechInterruptionHandler

from cal.wakeword.manager import WakeWordManager
from cal.vad.manager import VADManager
from cal.stt.manager import STTManager
from cal.tts.manager import TTSManager

from cal.llm.tool_calling import ToolRegistry
from cal.llm.router import LLMRouter
from cal.llm.base import ChatMessage

from cal.memory.manager import MemoryManager
from cal.context.manager import ContextManager
from cal.permissions.sandbox import PermissionSandbox

from cal.plugins.registry import PluginRegistry
from cal.plugins.loader import PluginLoader

from cal.scheduler.manager import SchedulerManager
from cal.telemetry.collector import SystemTelemetryManager
from cal.security.secrets import SecretsManager

from cal.networking.api import APIHandler
from cal.networking.server import APIServer
from cal.api.web import get_dashboard_html

logger = get_logger(__name__)


class CalAssistant:
    """Main voice assistant service orchestrator."""

    def __init__(self, config_path: str | Path | None = None) -> None:
        self.config_loader = ConfigLoader(config_path)
        self.config: CalConfig = self.config_loader.load()

        setup_logging(
            level=self.config.logging.level,
            format_type=self.config.logging.format,
            file_path=self.config.logging.file_path
        )

        # Core Infrastructure Singletons
        self.event_bus = EventBus()
        self.container = Container()
        self.lifecycle = LifecycleManager()
        self.state_manager = StateManager()
        self.service_registry = ServiceRegistry()
        self.telemetry = TelemetryCollector()
        self.secrets_manager = SecretsManager()

        # Audio Subsystems
        self.mic_manager = MicrophoneManager()
        self.speaker_manager = SpeakerManager()
        self.dsp_engine = DSPEngine()
        self.audio_pipeline = AudioPipeline(self.mic_manager, self.dsp_engine, self.event_bus)
        self.interruption_handler = SpeechInterruptionHandler(self.speaker_manager, self.event_bus)

        # Speech Engines
        self.wakeword_manager = WakeWordManager(self.event_bus)
        self.vad_manager = VADManager(self.event_bus, silence_duration_ms=self.config.vad.silence_duration_ms)
        self.stt_manager = STTManager(self.event_bus)
        self.tts_manager = TTSManager(self.event_bus)

        # Apply Configured Speech Engines
        self.wakeword_manager.set_engine(self.config.wakeword.engine)
        self.vad_manager.set_engine(self.config.vad.engine)
        self.stt_manager.set_engine(self.config.stt.engine)
        self.tts_manager.set_engine(self.config.tts.engine)

        # LLM & Tools
        self.tool_registry = ToolRegistry()
        self.llm_router = LLMRouter(self.event_bus, self.tool_registry)
        self.llm_router.set_provider(self.config.llm.provider)

        # Memory & Context
        self.memory_manager = MemoryManager(
            short_term_capacity=self.config.memory.short_term_capacity,
            sqlite_db_path=self.config.memory.sqlite_path
        )
        self.context_manager = ContextManager()
        self.context_manager.context.user_preferences["user_name"] = self.config.context.user_name
        self.context_manager.context.user_preferences["location"] = self.config.context.location

        # Security & Permissions
        self.permission_sandbox = PermissionSandbox({
            "microphone": self.config.permissions.microphone,
            "filesystem": self.config.permissions.filesystem,
            "internet": self.config.permissions.internet,
            "clipboard": self.config.permissions.clipboard,
            "notifications": self.config.permissions.notifications,
            "camera": self.config.permissions.camera,
            "location": self.config.permissions.location,
        })

        # Plugins
        self.plugin_registry = PluginRegistry()
        self.plugin_loader = PluginLoader(
            registry=self.plugin_registry,
            tool_registry=self.tool_registry,
            permission_sandbox=self.permission_sandbox,
            event_bus=self.event_bus
        )

        # Scheduler & Telemetry
        self.scheduler = SchedulerManager()
        self.telemetry_manager = SystemTelemetryManager(self.event_bus, self.telemetry)

        # Web API & Server
        self.api_handler = APIHandler(
            get_status_fn=self.state_manager.snapshot,
            get_plugins_fn=self.plugin_registry.list_plugins,
            interact_fn=self.interact,
            get_metrics_fn=self.telemetry.get_system_stats,
        )
        self.web_server = APIServer(
            host=self.config.networking.host,
            port=self.config.networking.port,
            api_handler=self.api_handler,
            html_content=get_dashboard_html()
        )

        # Register Event Bus Listeners
        self._subscribe_core_events()

    def _subscribe_core_events(self) -> None:
        self.event_bus.subscribe("transcript.ready", self._on_transcript_ready)

    async def initialize(self) -> None:
        """Initialize all assistant components."""
        await self.lifecycle.initialize()

        # Service Registry Registrations
        self.service_registry.register("bus", self.event_bus)
        self.service_registry.register("state", self.state_manager)
        self.service_registry.register("llm", self.llm_router)
        self.service_registry.register("memory", self.memory_manager)
        self.service_registry.register("plugins", self.plugin_registry)

        # Load plugins
        await self.plugin_loader.discover_and_load_all()

    async def start(self) -> None:
        """Start Cal assistant processing loops and servers."""
        await self.initialize()

        # Register Lifecycle Startup Hooks
        if self.config.networking.enable_dashboard:
            self.lifecycle.register_startup_hook("web_server", self.web_server.start)

        self.lifecycle.register_startup_hook("audio_pipeline", self.audio_pipeline.start)
        self.lifecycle.register_startup_hook("speaker", self.speaker_manager.start)

        await self.lifecycle.start()
        await self.state_manager.set("assistant_state", "idle")

    async def stop(self) -> None:
        """Stop all assistant operations gracefully."""
        self.lifecycle.register_shutdown_hook("audio_pipeline", self.audio_pipeline.stop)
        if self.config.networking.enable_dashboard:
            self.lifecycle.register_shutdown_hook("web_server", self.web_server.stop)

        await self.lifecycle.stop()
        await self.state_manager.set("assistant_state", "stopped")

    async def interact(self, text_prompt: str) -> str:
        """
        Direct text or transcribed speech interaction pipeline.
        Processes user query through Short-Term Memory -> Context -> LLM Router -> TTS -> Output.
        """
        session_id = "default_session"
        await self.state_manager.set("assistant_state", "thinking")

        # Record user input in memory
        self.memory_manager.add_interaction(session_id, "user", text_prompt)

        # Build prompt context
        messages = self.memory_manager.short_term.get_messages()
        context_dict = self.context_manager.get_context_dict()

        # Generate LLM response with tool execution
        response_text = await self.llm_router.generate_response(messages, context_dict)

        # Record assistant response in memory
        self.memory_manager.add_interaction(session_id, "assistant", response_text)

        # Synthesize TTS response audio
        await self.state_manager.set("assistant_state", "speaking")
        await self.tts_manager.speak(response_text)
        await self.state_manager.set("assistant_state", "idle")

        return response_text

    async def _on_transcript_ready(self, event: Event) -> None:
        text = event.payload.get("text", "")
        if text:
            logger.info("Processing speech transcript", transcript=text)
            await self.interact(text)
