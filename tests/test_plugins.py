"""
Unit tests for Plugin System, Universal Plugin SDK, and Subsystem Auto-Wiring.
"""

import pytest
import asyncio
from pathlib import Path
from cal.core.bus import EventBus
from cal.llm.tool_calling import ToolRegistry
from cal.permissions.sandbox import PermissionSandbox
from cal.plugins.registry import PluginRegistry
from cal.plugins.loader import PluginLoader
from cal.stt.manager import STTManager
from cal.tts.manager import TTSManager
from cal.wakeword.manager import WakeWordManager
from cal.vad.manager import VADManager
from cal.llm.router import LLMRouter
from cal.memory.manager import MemoryManager


def test_standard_plugin_discovery_and_loading():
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


def test_universal_plugin_subsystem_auto_wiring():
    async def _run():
        bus = EventBus()
        tools = ToolRegistry()
        sandbox = PermissionSandbox()
        reg = PluginRegistry()

        stt_mgr = STTManager(bus)
        tts_mgr = TTSManager(bus)
        ww_mgr = WakeWordManager(bus)
        vad_mgr = VADManager(bus)
        llm_router = LLMRouter(bus, tools)
        mem_mgr = MemoryManager()

        loader = PluginLoader(
            registry=reg,
            tool_registry=tools,
            permission_sandbox=sandbox,
            event_bus=bus,
            stt_manager=stt_mgr,
            tts_manager=tts_mgr,
            wakeword_manager=ww_mgr,
            vad_manager=vad_mgr,
            llm_router=llm_router,
            memory_manager=mem_mgr,
        )

        example_plugins = await loader.discover_and_load_all(plugins_directory="examples/plugins")
        assert len(example_plugins) >= 7

        # Verify STT Plugin auto-registered with STTManager
        assert "example_fast_stt" in stt_mgr._engines

        # Verify TTS Plugin auto-registered with TTSManager
        assert "example_chime_tts" in tts_mgr._engines

        # Verify WakeWord Plugin auto-registered with WakeWordManager
        assert "example_pattern_wakeword" in ww_mgr._engines

        # Verify VAD Plugin auto-registered with VADManager
        assert "example_peak_vad" in vad_mgr._engines

        # Verify LLM Plugin auto-registered with LLMRouter
        assert "example_specialist_llm" in llm_router._providers

        # Verify Skill Plugin auto-registered with ToolRegistry
        assert "example_skill" in tools._tools

    asyncio.run(_run())
