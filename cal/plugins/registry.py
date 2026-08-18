"""
Plugin Registry for Cal.
Tracks loaded plugin instances and metadata.
"""

from typing import Dict, List
from cal.plugins.sdk import Plugin
from cal.core.logging import get_logger

logger = get_logger(__name__)


class PluginRegistry:
    """Registry maintaining active loaded plugins."""

    def __init__(self) -> None:
        self._plugins: Dict[str, Plugin] = {}

    def register(self, plugin: Plugin) -> None:
        self._plugins[plugin.manifest.name] = plugin
        logger.info("Plugin registered", plugin_name=plugin.manifest.name, version=plugin.manifest.version)

    def unregister(self, plugin_name: str) -> bool:
        if plugin_name in self._plugins:
            del self._plugins[plugin_name]
            logger.info("Plugin unregistered", plugin_name=plugin_name)
            return True
        return False

    def get(self, plugin_name: str) -> Plugin | None:
        return self._plugins.get(plugin_name)

    def list_plugins(self) -> List[Dict[str, str]]:
        return [
            {
                "name": p.manifest.name,
                "version": p.manifest.version,
                "description": p.manifest.description,
                "permissions": ", ".join(p.manifest.permissions)
            }
            for p in self._plugins.values()
        ]
