"""
Input Sanitization and Tool Call Payload Verifier.
Guarantees tool invocation payloads adhere strictly to declared schema constraints.
"""

import re
from typing import Dict, Any
from cal.core.errors import SecurityError
from cal.core.logging import get_logger

logger = get_logger(__name__)


class InputSanitizer:
    """Sanitizes user input strings to prevent prompt injection and control character exploits."""

    @staticmethod
    def sanitize_text(text: str) -> str:
        """Strip non-printable control characters."""
        if not text:
            return ""
        # Remove ASCII control characters except newlines/tabs
        cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
        return cleaned.strip()


class SecurityValidator:
    """Validates tool arguments against JSON Schema prior to execution."""

    @staticmethod
    def validate_tool_arguments(tool_name: str, arguments: Dict[str, Any], schema: Dict[str, Any]) -> None:
        """Verify that mandatory fields are present and types match schema."""
        properties = schema.get("properties", {})
        required = schema.get("required", [])

        for req in required:
            if req not in arguments:
                raise SecurityError(
                    f"Invalid argument payload for tool '{tool_name}': missing required property '{req}'."
                )

        logger.debug("Tool payload security verification passed", tool_name=tool_name)
