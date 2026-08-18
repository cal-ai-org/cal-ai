"""
Dependency Injection Container for Cal.
Supports singleton and transient lifetime management with interface-to-implementation mapping.
"""

from typing import Type, TypeVar, Any, Dict, Callable
from cal.core.errors import DependencyInjectionError
from cal.core.logging import get_logger

logger = get_logger(__name__)

T = TypeVar("T")


class Container:
    """Type-safe Inversion of Control (IoC) Dependency Injection Container."""

    def __init__(self) -> None:
        self._singletons: Dict[Type[Any], Any] = {}
        self._factories: Dict[Type[Any], Callable[[], Any]] = {}
        self._transients: Dict[Type[Any], Callable[[], Any]] = {}

    def register_singleton(self, interface: Type[T], instance_or_factory: T | Callable[[], T]) -> None:
        """Register a singleton instance or lazy factory."""
        if callable(instance_or_factory) and not isinstance(instance_or_factory, type):
            self._factories[interface] = instance_or_factory
        else:
            self._singletons[interface] = instance_or_factory
        logger.debug("Registered singleton dependency", interface=interface.__name__)

    def register_transient(self, interface: Type[T], factory: Callable[[], T]) -> None:
        """Register a transient factory created fresh upon each resolution."""
        self._transients[interface] = factory
        logger.debug("Registered transient dependency", interface=interface.__name__)

    def resolve(self, interface: Type[T]) -> T:
        """Resolve an instance for the requested interface class."""
        # 1. Existing singleton
        if interface in self._singletons:
            return self._singletons[interface]

        # 2. Lazy singleton factory
        if interface in self._factories:
            instance = self._factories[interface]()
            self._singletons[interface] = instance
            del self._factories[interface]
            return instance

        # 3. Transient factory
        if interface in self._transients:
            return self._transients[interface]()

        raise DependencyInjectionError(f"No registration found for dependency interface: '{interface.__name__}'")

    def has(self, interface: Type[Any]) -> bool:
        """Check if interface is registered."""
        return (
            interface in self._singletons
            or interface in self._factories
            or interface in self._transients
        )

    def clear(self) -> None:
        """Clear all registered dependencies."""
        self._singletons.clear()
        self._factories.clear()
        self._transients.clear()
