"""
Cal Device Framework Exports.
"""

from cal.devices.base import AbstractDevice, DeviceType, DeviceState
from cal.devices.implementations import (
    MicrophoneDevice,
    SpeakerDevice,
    BluetoothDevice,
    CameraDevice,
    SmartLightDevice,
    SmartSwitchDevice,
)

__all__ = [
    "AbstractDevice",
    "DeviceType",
    "DeviceState",
    "MicrophoneDevice",
    "SpeakerDevice",
    "BluetoothDevice",
    "CameraDevice",
    "SmartLightDevice",
    "SmartSwitchDevice",
]
