"""
Hierarchical Configuration Loader with Live Reloading and Environment Variable Overrides.
"""

import os
import yaml
from pathlib import Path
from typing import Any, Dict, Callable
from pydantic import BaseModel, Field
from cal.core.errors import ConfigurationError
from cal.core.logging import get_logger

logger = get_logger(__name__)


class SystemConfig(BaseModel):
    name: str = "Cal"
    environment: str = "development"
    debug: bool = True


class LoggingConfig(BaseModel):
    level: str = "INFO"
    format: str = "console"
    file_path: str | None = None


class AudioConfig(BaseModel):
    sample_rate: int = 16000
    channels: int = 1
    chunk_size: int = 1024
    format: str = "int16"
    input_device_index: int | None = None
    output_device_index: int | None = None


class WakeWordConfig(BaseModel):
    model_config = {"protected_namespaces": ()}
    engine: str = "dummy"
    keyword: str = "hey cal"
    sensitivity: float = 0.5
    model_path: str | None = None


class VADConfig(BaseModel):
    engine: str = "energy"
    threshold: float = 0.02
    silence_duration_ms: int = 800


class STTConfig(BaseModel):
    engine: str = "mock"
    language: str = "en"
    api_key: str | None = None
    model: str = "base"


class TTSConfig(BaseModel):
    engine: str = "mock"
    voice: str = "en-US-AvaNeural"
    speed: float = 1.0
    api_key: str | None = None


class LLMConfig(BaseModel):
    provider: str = "mock"
    model: str = "gpt-4o-mini"
    temperature: float = 0.7
    max_tokens: int = 500
    api_key: str | None = None
    base_url: str | None = None


class MemoryConfig(BaseModel):
    sqlite_path: str = "cal_memory.db"
    short_term_capacity: int = 20
    semantic_backend: str = "builtin"


class ContextConfig(BaseModel):
    user_name: str = "User"
    assistant_name: str = "Cal"
    location: str = "New York"


class PermissionsConfig(BaseModel):
    microphone: bool = True
    filesystem: bool = True
    internet: bool = True
    clipboard: bool = True
    notifications: bool = True
    camera: bool = False
    location: bool = True


class NetworkingConfig(BaseModel):
    host: str = "127.0.0.1"
    port: int = 8080
    enable_api: bool = True
    enable_dashboard: bool = True


class CalConfig(BaseModel):
    system: SystemConfig = Field(default_factory=SystemConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    audio: AudioConfig = Field(default_factory=AudioConfig)
    wakeword: WakeWordConfig = Field(default_factory=WakeWordConfig)
    vad: VADConfig = Field(default_factory=VADConfig)
    stt: STTConfig = Field(default_factory=STTConfig)
    tts: TTSConfig = Field(default_factory=TTSConfig)
    llm: LLMConfig = Field(default_factory=LLMConfig)
    memory: MemoryConfig = Field(default_factory=MemoryConfig)
    context: ContextConfig = Field(default_factory=ContextConfig)
    permissions: PermissionsConfig = Field(default_factory=PermissionsConfig)
    networking: NetworkingConfig = Field(default_factory=NetworkingConfig)
    plugins: Dict[str, Any] = Field(default_factory=dict)


class ConfigLoader:
    """Loads, merges, and monitors configuration files."""

    def __init__(self, config_path: str | Path | None = None) -> None:
        self.config_path = Path(config_path) if config_path else Path("config/cal.yaml")
        self._config: CalConfig = CalConfig()
        self._reload_listeners: list[Callable[[CalConfig], None]] = []

    def load(self) -> CalConfig:
        """Load configuration from file, environment variables, and defaults."""
        data: Dict[str, Any] = {}

        if self.config_path.exists():
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    content = yaml.safe_load(f)
                    if isinstance(content, dict):
                        data = content
            except Exception as exc:
                raise ConfigurationError(f"Failed to parse config YAML at {self.config_path}: {exc}")
        else:
            logger.warning("Config file not found, using default configuration", path=str(self.config_path))

        # Apply environment overrides (e.g. CAL_LLM__API_KEY)
        self._apply_env_overrides(data)

        self._config = CalConfig(**data)
        return self._config

    @property
    def config(self) -> CalConfig:
        return self._config

    def register_reload_listener(self, listener: Callable[[CalConfig], None]) -> None:
        self._reload_listeners.append(listener)

    def reload(self) -> CalConfig:
        """Reload configuration from disk and trigger reload listeners."""
        logger.info("Reloading configuration...", path=str(self.config_path))
        new_config = self.load()
        for listener in self._reload_listeners:
            try:
                listener(new_config)
            except Exception as exc:
                logger.error("Error executing config reload listener", error=str(exc))
        return new_config

    def _apply_env_overrides(self, data: Dict[str, Any]) -> None:
        prefix = "CAL_"
        for key, value in os.environ.items():
            if key.startswith(prefix):
                parts = key[len(prefix):].lower().split("__")
                target = data
                for part in parts[:-1]:
                    target = target.setdefault(part, {})
                target[parts[-1]] = value
