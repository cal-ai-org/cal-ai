"""
Concrete Hardware and IoT Device Implementations.
Microphone, Speaker, Bluetooth, Camera, Smart Light, and Smart Switch.
"""

from typing import Dict, Any
from cal.devices.base import AbstractDevice, DeviceType
from cal.core.logging import get_logger

logger = get_logger(__name__)


class MicrophoneDevice(AbstractDevice):
    def __init__(self, device_id: str = "mic_0", name: str = "Primary Mic") -> None:
        super().__init__(device_id, name, DeviceType.MICROPHONE)

    async def connect(self) -> bool:
        self.state.is_connected = True
        logger.info("Microphone connected", name=self.state.name)
        return True

    async def disconnect(self) -> None:
        self.state.is_connected = False

    async def get_status(self) -> Dict[str, Any]:
        return {"muted": False, "volume": 1.0, "sample_rate": 16000}


class SpeakerDevice(AbstractDevice):
    def __init__(self, device_id: str = "spk_0", name: str = "Main Speaker") -> None:
        super().__init__(device_id, name, DeviceType.SPEAKER)

    async def connect(self) -> bool:
        self.state.is_connected = True
        logger.info("Speaker connected", name=self.state.name)
        return True

    async def disconnect(self) -> None:
        self.state.is_connected = False

    async def get_status(self) -> Dict[str, Any]:
        return {"volume": 0.8, "muted": False}


class BluetoothDevice(AbstractDevice):
    def __init__(self, device_id: str = "bt_0", name: str = "Bluetooth Controller") -> None:
        super().__init__(device_id, name, DeviceType.BLUETOOTH)

    async def connect(self) -> bool:
        self.state.is_connected = True
        return True

    async def disconnect(self) -> None:
        self.state.is_connected = False

    async def get_status(self) -> Dict[str, Any]:
        return {"paired_devices": ["Headset Pro", "Cal Remote"]}


class CameraDevice(AbstractDevice):
    def __init__(self, device_id: str = "cam_0", name: str = "Webcam") -> None:
        super().__init__(device_id, name, DeviceType.WEBCAM)

    async def connect(self) -> bool:
        self.state.is_connected = True
        return True

    async def disconnect(self) -> None:
        self.state.is_connected = False

    async def get_status(self) -> Dict[str, Any]:
        return {"streaming": False, "resolution": "1080p"}


class SmartLightDevice(AbstractDevice):
    def __init__(self, device_id: str = "light_0", name: str = "Living Room Light") -> None:
        super().__init__(device_id, name, DeviceType.SMART_LIGHT)
        self.is_on = False
        self.brightness = 100
        self.color = "warm_white"

    async def connect(self) -> bool:
        self.state.is_connected = True
        return True

    async def disconnect(self) -> None:
        self.state.is_connected = False

    async def toggle(self, state: bool | None = None) -> bool:
        self.is_on = not self.is_on if state is None else state
        logger.info("Smart Light state toggled", light=self.state.name, is_on=self.is_on)
        return self.is_on

    async def get_status(self) -> Dict[str, Any]:
        return {"is_on": self.is_on, "brightness": self.brightness, "color": self.color}


class SmartSwitchDevice(AbstractDevice):
    def __init__(self, device_id: str = "switch_0", name: str = "Main Smart Switch") -> None:
        super().__init__(device_id, name, DeviceType.SMART_SWITCH)
        self.is_on = False

    async def connect(self) -> bool:
        self.state.is_connected = True
        return True

    async def disconnect(self) -> None:
        self.state.is_connected = False

    async def toggle(self, state: bool | None = None) -> bool:
        self.is_on = not self.is_on if state is None else state
        return self.is_on

    async def get_status(self) -> Dict[str, Any]:
        return {"is_on": self.is_on}
