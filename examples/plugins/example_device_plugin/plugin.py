"""
Example Custom Device Plugin.
Demonstrates implementing the DevicePlugin interface to plug in new hardware and IoT device types.
"""

from typing import Dict, Any
from cal.plugins.sdk import DevicePlugin
from cal.devices.base import AbstractDevice, DeviceType


class SmartThermostatDevice(AbstractDevice):
    def __init__(self, device_id: str, name: str) -> None:
        super().__init__(device_id, name, DeviceType.SENSOR)
        self.temperature = 72

    async def connect(self) -> bool:
        self.state.is_connected = True
        return True

    async def disconnect(self) -> None:
        self.state.is_connected = False

    async def get_status(self) -> Dict[str, Any]:
        return {"connected": self.state.is_connected, "temperature": self.temperature}


class ExampleThermostatPlugin(DevicePlugin):
    name = "ExampleThermostat"
    description = "Smart thermostat integration."

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        name = self.config.get("device_name", "Smart Thermostat")
        self._device = SmartThermostatDevice(device_id="thermo_01", name=name)

    def get_device(self) -> AbstractDevice:
        return self._device
