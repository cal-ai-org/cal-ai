"""
Service Registry for Cal.
Maintains a dynamic registry of active services and subsystems for lookup across modules.
"""

from typing import Dict, Any, Type, TypeVar
from cal.core.logging import get_logger

logger = get_logger(__name__)

T = TypeVar("T")


class ServiceRegistry:
    """Named service registry for accessing running subsystem singletons."""

    def __init__(self) -> None:
        self._services: Dict[str, Any] = {}

    def register(self, name: str, service_instance: Any) -> None:
        """Register a service under a unique string key."""
        self._services[name] = service_instance
        logger.debug("Service registered", service_name=name)

    def get(self, name: str) -> Any:
        """Retrieve registered service by name."""
        if name not in self._services:
            raise KeyError(f"Service '{name}' is not registered in ServiceRegistry.")
        return self._services[name]

    def has(self, name: str) -> bool:
        """Check if service is registered."""
        return name in self._services

    def unregister(self, name: str) -> bool:
        """Unregister a service."""
        if name in self._services:
            del self._services[name]
            return True
        return False
