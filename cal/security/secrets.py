"""
Secure Secrets and Key Storage Manager.
"""

import os
from typing import Dict, Optional
from cal.core.logging import get_logger

logger = get_logger(__name__)


class SecretsManager:
    """Provides secure access to API keys and tokens with masked logging."""

    def __init__(self) -> None:
        self._secrets: Dict[str, str] = {}

    def set_secret(self, name: str, value: str) -> None:
        """Store secret in memory."""
        self._secrets[name] = value
        logger.info("Secret registered", key_name=name)

    def get_secret(self, name: str, default: Optional[str] = None) -> Optional[str]:
        """Fetch secret from internal store or environment variable."""
        if name in self._secrets:
            return self._secrets[name]
        env_val = os.environ.get(name) or os.environ.get(f"CAL_{name.upper()}")
        return env_val if env_val is not None else default
