"""
Unit tests for Plugin System & Loader.
"""

import pytest
import asyncio
from cal.core.bus import EventBus
from cal.llm.tool_calling import ToolRegistry
from cal.permissions.sandbox import PermissionSandbox
from cal.plugins.registry import PluginRegistry
from cal.plugins.loader import PluginLoader


def test_plugin_discovery_and_loading():
    async def _run():
        bus = EventBus()
        tools = ToolRegistry()
        sandbox = PermissionSandbox()
        reg = PluginRegistry()
        loader = PluginLoader(reg, tools, sandbox, bus)

        plugins = await loader.discover_and_load_all(plugins_directory="plugins")
        assert len(plugins) >= 5
        assert reg.get("Weather") is not None or reg.get("weather") is not None

    asyncio.run(_run())
