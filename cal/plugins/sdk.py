"""
Cal Plugin SDK.
Defines base class, manifest schemas, and lifecycle hooks for building Cal plugins.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from cal.core.bus import EventBus
from cal.core.logging import get_logger

logger = get_logger(__name__)


class PluginManifest(BaseModel):
    """Plugin manifest.json schema representation."""
    name: str
    version: str = "1.0.0"
    description: str = ""
    author: str = "Unknown"
    entrypoint: str = "plugin.py"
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

    @abstractmethod
    async def execute(self, arguments: Dict[str, Any]) -> Any:
        """Execute primary plugin action/tool capability."""
        pass
