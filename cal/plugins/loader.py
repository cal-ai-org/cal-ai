"""
Plugin Loader and Hot-Swapping Engine.
Discovers plugin directories containing manifest.json, validates permissions, and loads/unloads dynamically.
"""

import importlib.util
import json
import sys
from pathlib import Path
from typing import Dict, Any, List
from cal.plugins.sdk import Plugin, PluginManifest
from cal.plugins.registry import PluginRegistry
from cal.llm.tool_calling import ToolRegistry
from cal.permissions.sandbox import PermissionSandbox
from cal.core.bus import EventBus, Event
from cal.core.errors import PluginError
from cal.core.logging import get_logger

logger = get_logger(__name__)


class PluginLoader:
    """Discovers, validates, hot-loads, and unloads plugins at runtime."""

    def __init__(
        self,
        registry: PluginRegistry,
        tool_registry: ToolRegistry,
        permission_sandbox: PermissionSandbox,
        event_bus: EventBus
    ) -> None:
        self.registry = registry
        self.tool_registry = tool_registry
        self.sandbox = permission_sandbox
        self.event_bus = event_bus

    async def discover_and_load_all(self, plugins_directory: str | Path = "plugins") -> List[Plugin]:
        """Scan directory and load all valid plugins."""
        plugins_dir = Path(plugins_directory)
        if not plugins_dir.exists():
            logger.warning("Plugins directory does not exist", path=str(plugins_dir))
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
                        logger.error("Failed to load plugin", directory=plugin_folder.name, error=str(exc))

        return loaded_plugins

    async def load_plugin_from_dir(self, plugin_dir: Path) -> Plugin:
        """Load single plugin from directory path."""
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
            if isinstance(obj, type) and issubclass(obj, Plugin) and obj is not Plugin:
                plugin_class = obj
                break

        if not plugin_class:
            raise PluginError(f"No Plugin subclass found in {entry_path}")

        instance: Plugin = plugin_class(manifest=manifest, event_bus=self.event_bus)
        await instance.on_load()

        self.registry.register(instance)

        # Register plugin tool handler in LLM Tool Registry
        tool_schema = {
            "type": "object",
            "properties": {},
            "required": []
        }
        if hasattr(instance, "tool_schema"):
            tool_schema = getattr(instance, "tool_schema")

        self.tool_registry.register_tool(
            name=manifest.name.lower(),
            description=manifest.description,
            parameters_schema=tool_schema,
            handler=instance.execute
        )

        await self.event_bus.publish(Event(name="plugin.loaded", payload={"name": manifest.name}))
        logger.info("Hot-loaded plugin successfully", plugin_name=manifest.name)
        return instance

    async def unload_plugin(self, plugin_name: str) -> bool:
        """Hot-unload plugin by name."""
        plugin = self.registry.get(plugin_name)
        if not plugin:
            return False

        await plugin.on_unload()
        self.registry.unregister(plugin_name)
        await self.event_bus.publish(Event(name="plugin.unloaded", payload={"name": plugin_name}))
        logger.info("Hot-unloaded plugin successfully", plugin_name=plugin_name)
        return True
