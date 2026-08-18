"""
Permissions Sandbox and Access Enforcer.
Enforces privilege boundaries for plugins and tool executions.
"""

from typing import Dict, Set
from cal.core.errors import PermissionDeniedError
from cal.core.logging import get_logger

logger = get_logger(__name__)

KNOWN_PERMISSIONS = {
    "microphone",
    "filesystem",
    "internet",
    "clipboard",
    "notifications",
    "camera",
    "location"
}


class PermissionSandbox:
    """Enforces configurable plugin security permissions."""

    def __init__(self, granted_permissions: Dict[str, bool] | None = None) -> None:
        self._granted: Dict[str, bool] = {perm: True for perm in KNOWN_PERMISSIONS}
        if granted_permissions:
            self._granted.update(granted_permissions)

    def set_permission(self, permission: str, granted: bool) -> None:
        """Configure permission state."""
        self._granted[permission] = granted
        logger.info("Updated sandbox permission", permission=permission, granted=granted)

    def is_granted(self, permission: str) -> bool:
        """Check if permission is granted."""
        return self._granted.get(permission, False)

    def check_permission(self, permission: str, plugin_name: str = "Unknown") -> None:
        """Assert permission is granted, raising PermissionDeniedError if forbidden."""
        if not self.is_granted(permission):
            logger.warning(f"Permission denied for plugin '{plugin_name}': '{permission}'")
            raise PermissionDeniedError(
                f"Plugin '{plugin_name}' requested permission '{permission}' which is disabled by system policy."
            )
