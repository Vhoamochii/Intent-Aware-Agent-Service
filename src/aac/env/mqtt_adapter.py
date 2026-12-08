"""Physical IoT MQTT adapter for 12-18 hardware verification tasks (TV5).

Hardware stack per plan:
- Raspberry Pi 4 running MQTT broker
- YOLO Bit reading sensors (temperature, light, PIR)
- Arduino controlling low-voltage LED / small fan (no mains AC)
- Command topic example: smartroom/light_A/set -> {'state': 'on'}
- State topic returns execution confirmation.

paho-mqtt is imported lazily so this module imports cleanly without hardware deps.
"""

from __future__ import annotations

from dataclasses import dataclass

from aac.contracts.engine import DeviceAction, ToolResult
from aac.env.api import ToolAPI
from aac.env.registry import DeviceRegistry
from aac.env.validator import ActionValidator


@dataclass(frozen=True)
class MQTTConfig:
    broker_host: str = "localhost"
    broker_port: int = 1883
    topic_prefix: str = "smartroom"
    ack_timeout_s: float = 3.0


class MQTTIoTAdapter(ToolAPI):
    """ToolAPI implementation backed by MQTT topics and physical confirmation logs."""

    def __init__(self, config: MQTTConfig, registry: DeviceRegistry, validator: ActionValidator) -> None:
        self.config = config
        self.registry = registry
        self.validator = validator

    def connect(self) -> None:
        raise NotImplementedError  # TODO(Phase3/TV5)

    def list_devices(self) -> ToolResult:
        raise NotImplementedError  # TODO(Phase3/TV5)

    def read_sensor(self, device_id: str) -> ToolResult:
        raise NotImplementedError  # TODO(Phase3/TV5)

    def execute_action(self, action: DeviceAction) -> ToolResult:
        raise NotImplementedError  # TODO(Phase3/TV5)

    def clarify(self, question: str, missing_fields: list[str] | None = None) -> ToolResult:
        raise NotImplementedError  # TODO(Phase3/TV5)

