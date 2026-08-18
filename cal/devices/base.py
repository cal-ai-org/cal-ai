"""
Abstract Device Framework.
Defines common lifecycle and capabilities for all hardware and IoT devices.
"""

from abc import ABC, abstractmethod
from enum import Enum, auto
from dataclasses import dataclass, field
from typing import Dict, Any


class DeviceType(Enum):
    MICROPHONE = auto()
    SPEAKER = auto()
    BLUETOOTH = auto()
    WEBCAM = auto()
    SMART_LIGHT = auto()
    SMART_SWITCH = auto()
    SENSOR = auto()


@dataclass
class DeviceState:
    device_id: str
    name: str
    device_type: DeviceType
    is_connected: bool = True
    properties: Dict[str, Any] = field(default_factory=dict)


class AbstractDevice(ABC):
    def __init__(self, device_id: str, name: str, device_type: DeviceType) -> None:
        self.state = DeviceState(device_id=device_id, name=name, device_type=device_type)

    @abstractmethod
    async def connect(self) -> bool:
        """Establish connection with physical or virtual device."""
        pass

    @abstractmethod
    async def disconnect(self) -> None:
        """Disconnect device."""
        pass

    @abstractmethod
    async def get_status(self) -> Dict[str, Any]:
        """Fetch current hardware state/telemetry."""
        pass
