"""
Structured Logging Subsystem for Cal.
Provides unified, thread-safe, colored console and structured JSON logging.
"""

import sys
import logging
from typing import Any

try:
    import structlog
    HAS_STRUCTLOG = True
except ImportError:
    HAS_STRUCTLOG = False


class StructuredLoggerAdapter:
    """Wraps standard logging.Logger to accept structlog-style key-value kwargs."""

    def __init__(self, logger: logging.Logger) -> None:
        self._logger = logger

    def _format(self, msg: str, kwargs: dict[str, Any]) -> str:
        if not kwargs:
            return msg
        kv_pairs = " ".join(f"{k}={v}" for k, v in kwargs.items())
        return f"{msg} | {kv_pairs}"

    def debug(self, msg: str, **kwargs: Any) -> None:
        exc_info = kwargs.pop("exc_info", False)
        self._logger.debug(self._format(msg, kwargs), exc_info=exc_info)

    def info(self, msg: str, **kwargs: Any) -> None:
        exc_info = kwargs.pop("exc_info", False)
        self._logger.info(self._format(msg, kwargs), exc_info=exc_info)

    def warning(self, msg: str, **kwargs: Any) -> None:
        exc_info = kwargs.pop("exc_info", False)
        self._logger.warning(self._format(msg, kwargs), exc_info=exc_info)

    def error(self, msg: str, **kwargs: Any) -> None:
        exc_info = kwargs.pop("exc_info", False)
        self._logger.error(self._format(msg, kwargs), exc_info=exc_info)

    def exception(self, msg: str, **kwargs: Any) -> None:
        self._logger.exception(self._format(msg, kwargs))


def setup_logging(level: str = "INFO", format_type: str = "console", file_path: str | None = None) -> None:
    """Configures system-wide logging with colored console or JSON formatting."""
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    
    handlers: list[logging.Handler] = [logging.StreamHandler(sys.stdout)]
    if file_path:
        from pathlib import Path
        Path(file_path).parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(file_path, encoding="utf-8")
        handlers.append(file_handler)

    logging.basicConfig(
        level=numeric_level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=handlers,
        force=True
    )

    if HAS_STRUCTLOG:
        renderer = (
            structlog.dev.ConsoleRenderer(colors=True)
            if format_type == "console"
            else structlog.processors.JSONRenderer()
        )
        structlog.configure(
            processors=[
                structlog.stdlib.add_log_level,
                structlog.stdlib.add_logger_name,
                structlog.processors.TimeStamper(fmt="iso"),
                structlog.processors.StackInfoRenderer(),
                structlog.processors.format_exc_info,
                renderer,
            ],
            context_class=dict,
            logger_factory=structlog.stdlib.LoggerFactory(),
            wrapper_class=structlog.stdlib.BoundLogger,
            cache_logger_on_first_use=True,
        )


def get_logger(name: str) -> Any:
    """Returns a logger instance bound with the given module name."""
    if HAS_STRUCTLOG:
        return structlog.get_logger(name)
    return StructuredLoggerAdapter(logging.getLogger(name))
