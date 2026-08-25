"""
Universal Plugin Loader and Hot-Swapping Engine.
Discovers plugin directories containing manifest.json, validates permissions, and loads/unloads dynamically,
auto-registering plugins with appropriate subsystems (Skills, STT, TTS, WakeWord, VAD, LLM, Memory, Devices).
"""

import importlib.util
import json
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional

from cal.plugins.sdk import (
    Plugin,
    PluginManifest,
    PluginType,
    SkillPlugin,
    STTPlugin,
    TTSPlugin,
    WakeWordPlugin,
    VADPlugin,
    LLMPlugin,
    MemoryPlugin,
    DevicePlugin,
)
from cal.plugins.registry import PluginRegistry
from cal.llm.tool_calling import ToolRegistry
from cal.permissions.sandbox import PermissionSandbox
from cal.core.bus import EventBus, Event
from cal.core.errors import PluginError
from cal.core.logging import get_logger

# Optional Subsystem Managers for Auto-Registration
from cal.stt.manager import STTManager
from cal.tts.manager import TTSManager
from cal.wakeword.manager import WakeWordManager
from cal.vad.manager import VADManager
from cal.llm.router import LLMRouter
from cal.memory.manager import MemoryManager

logger = get_logger(__name__)


class PluginLoader:
    """Discovers, validates, hot-loads, and unloads plugins at runtime across all subsystems."""

    def __init__(
        self,
        registry: PluginRegistry,
        tool_registry: ToolRegistry,
        permission_sandbox: PermissionSandbox,
        event_bus: EventBus,
        stt_manager: Optional[STTManager] = None,
        tts_manager: Optional[TTSManager] = None,
        wakeword_manager: Optional[WakeWordManager] = None,
        vad_manager: Optional[VADManager] = None,
        llm_router: Optional[LLMRouter] = None,
        memory_manager: Optional[MemoryManager] = None,
    ) -> None:
        self.registry = registry
        self.tool_registry = tool_registry
        self.sandbox = permission_sandbox
        self.event_bus = event_bus
        self.stt_manager = stt_manager
        self.tts_manager = tts_manager
        self.wakeword_manager = wakeword_manager
        self.vad_manager = vad_manager
        self.llm_router = llm_router
        self.memory_manager = memory_manager

    async def discover_and_load_all(self, plugins_directory: str | Path = "plugins") -> List[Plugin]:
        """Scan directory and load all valid plugins."""
        plugins_dir = Path(plugins_directory)
        if not plugins_dir.exists():
            logger.warning(f"Plugins directory does not exist: '{plugins_dir}'")
            return []

        loaded_plugins: List[Plugin] = []
        for plugin_folder in plugins_dir.iterdir():
            if plugin_folder.is_dir():
                manifest_path = plugin_folder / "manifest.json"
                if manifest_path.exists():
                    try:
                        plugin = await self.load_plugin_from_dir(plugin_folder)
                        if plugin:
                            loaded_plugins.append(plugin)
                    except Exception as exc:
                        logger.error(f"Failed to load plugin from '{plugin_folder.name}': {exc}", exc_info=True)

        return loaded_plugins

    async def load_plugin_from_dir(self, plugin_dir: Path) -> Plugin:
        """Load single plugin from directory path and register with matching subsystems."""
        manifest_path = plugin_dir / "manifest.json"
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest_data = json.load(f)

        manifest = PluginManifest(**manifest_data)

        # Check permissions in sandbox
        for perm in manifest.permissions:
            self.sandbox.check_permission(perm, plugin_name=manifest.name)

        entry_path = plugin_dir / manifest.entrypoint
        if not entry_path.exists():
            raise PluginError(f"Plugin entrypoint '{manifest.entrypoint}' not found in {plugin_dir}")

        module_name = f"plugin_{manifest.name.lower()}"
        spec = importlib.util.spec_from_file_location(module_name, entry_path)
        if not spec or not spec.loader:
            raise PluginError(f"Failed to create module spec for plugin {manifest.name}")

        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)

        # Search for Plugin subclass
        plugin_class = None
        for obj in module.__dict__.values():
            if isinstance(obj, type) and issubclass(obj, Plugin) and obj not in (
                Plugin,
                SkillPlugin,
                STTPlugin,
                TTSPlugin,
                WakeWordPlugin,
                VADPlugin,
                LLMPlugin,
                MemoryPlugin,
                DevicePlugin,
            ):
                plugin_class = obj
                break

        if not plugin_class:
            raise PluginError(f"No Plugin subclass found in {entry_path}")

        instance: Plugin = plugin_class(manifest=manifest, event_bus=self.event_bus)
        await instance.on_load()

        self.registry.register(instance)

        # Subsystem Auto-Wiring
        engine_id = manifest.engine_id or manifest.name.lower()

        # 1. STT Plugin
        if isinstance(instance, STTPlugin) and self.stt_manager:
            self.stt_manager.register_engine(engine_id, instance)
            logger.info(f"Registered STT Engine from plugin: '{engine_id}'")

        # 2. TTS Plugin
        if isinstance(instance, TTSPlugin) and self.tts_manager:
            self.tts_manager.register_engine(engine_id, instance)
            logger.info(f"Registered TTS Engine from plugin: '{engine_id}'")

        # 3. Wake Word Plugin
        if isinstance(instance, WakeWordPlugin) and self.wakeword_manager:
            self.wakeword_manager.register_engine(engine_id, instance)
            logger.info(f"Registered WakeWord Engine from plugin: '{engine_id}'")

        # 4. VAD Plugin
        if isinstance(instance, VADPlugin) and self.vad_manager:
            self.vad_manager.register_engine(engine_id, instance)
            logger.info(f"Registered VAD Engine from plugin: '{engine_id}'")

        # 5. LLM Plugin
        if isinstance(instance, LLMPlugin) and self.llm_router:
            self.llm_router.register_provider(engine_id, instance)
            logger.info(f"Registered LLM Provider from plugin: '{engine_id}'")

        # 6. Memory Plugin
        if isinstance(instance, MemoryPlugin) and self.memory_manager:
            self.memory_manager.vector_store = instance
            logger.info(f"Registered Vector Store from plugin: '{engine_id}'")

        # 7. Skill / Tool Plugin (default if execute/tool_schema provided)
        if isinstance(instance, SkillPlugin) or hasattr(instance, "tool_schema") or manifest.plugin_type == "skill":
            tool_schema = getattr(instance, "tool_schema", {
                "type": "object",
                "properties": {},
                "required": []
            })
            self.tool_registry.register_tool(
                name=manifest.name.lower(),
                description=manifest.description,
                parameters_schema=tool_schema,
                handler=instance.execute
            )

        await self.event_bus.publish(Event(
            name="plugin.loaded",
            payload={"name": manifest.name, "type": manifest.plugin_type, "engine_id": engine_id}
        ))
        logger.info(f"Hot-loaded plugin successfully: '{manifest.name}' (type: {manifest.plugin_type})")
        return instance

    async def unload_plugin(self, plugin_name: str) -> bool:
        """Hot-unload plugin by name and unregister from subsystem managers."""
        plugin = self.registry.get(plugin_name)
        if not plugin:
            return False

        await plugin.on_unload()
        self.registry.unregister(plugin_name)
        
        # Deregistration from tool registry
        self.tool_registry._tools.pop(plugin_name.lower(), None)
        self.tool_registry._handlers.pop(plugin_name.lower(), None)

        await self.event_bus.publish(Event(name="plugin.unloaded", payload={"name": plugin_name}))
        logger.info(f"Hot-unloaded plugin successfully: '{plugin_name}'")
        return True
