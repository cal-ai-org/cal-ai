"""
Cal Core Error Hierarchy.
Defines all domain-specific exception types across the assistant framework.
"""

class CalError(Exception):
    """Base exception class for all Cal framework errors."""
    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}

    def __str__(self) -> str:
        if self.details:
            return f"{self.message} | Details: {self.details}"
        return self.message


class ConfigurationError(CalError):
    """Raised when configuration is invalid or missing required values."""
    pass


class EventBusError(CalError):
    """Raised when event publishing or subscription fails."""
    pass


class DependencyInjectionError(CalError):
    """Raised when dependency resolution fails or circular dependency is detected."""
    pass


class PluginError(CalError):
    """Raised during plugin lifecycle, loading, or execution failure."""
    pass


class AudioError(CalError):
    """Raised during microphone capture or speaker playback failures."""
    pass


class WakeWordError(CalError):
    """Raised when wake word detection engine fails."""
    pass


class VADError(CalError):
    """Raised during Voice Activity Detection processing."""
    pass


class STTError(CalError):
    """Raised when Speech-To-Text transcription fails."""
    pass


class TTSError(CalError):
    """Raised when Text-To-Speech synthesis fails."""
    pass


class LLMError(CalError):
    """Raised when LLM invocation or stream generation fails."""
    pass


class MemoryError(CalError):
    """Raised during short-term, long-term, or semantic vector memory operations."""
    pass


class PermissionDeniedError(CalError):
    """Raised when a plugin attempts an unauthorized action."""
    pass


class SecurityError(CalError):
    """Raised when security validation or secret store checks fail."""
    pass


class DeviceError(CalError):
    """Raised during hardware device management or execution."""
    pass


class SchedulerError(CalError):
    """Raised during task scheduling or execution failures."""
    pass
