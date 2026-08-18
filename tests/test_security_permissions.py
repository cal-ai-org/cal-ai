"""
Unit tests for Security & Permission Sandbox.
"""

import pytest
from cal.permissions.sandbox import PermissionSandbox
from cal.security.validation import InputSanitizer
from cal.core.errors import PermissionDeniedError


def test_permission_sandbox():
    sandbox = PermissionSandbox({"camera": False})
    assert sandbox.is_granted("microphone") is True
    assert sandbox.is_granted("camera") is False

    with pytest.raises(PermissionDeniedError):
        sandbox.check_permission("camera", plugin_name="TestCam")


def test_input_sanitizer():
    raw_text = "Hello\x00World\x07!"
    clean_text = InputSanitizer.sanitize_text(raw_text)
    assert clean_text == "HelloWorld!"
