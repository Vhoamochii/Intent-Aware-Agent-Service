"""Smart Room device registry (TV5)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class DeviceSpec:
    """Schema of one Smart Room device or sensor."""

    device_id: str
    device_type: str  # e.g., light, fan, temp_sensor, pir_sensor, light_sensor
    zone: str | None = None
    allowed_operations: tuple[str, ...] = ()
    constraints: dict[str, Any] = field(default_factory=dict)


class DeviceRegistry:
    """Tracks registered devices and validates existence/operations."""

    def __init__(self, devices: list[DeviceSpec] | None = None) -> None:
        self._devices: dict[str, DeviceSpec] = {d.device_id: d for d in (devices or [])}

    def get(self, device_id: str) -> DeviceSpec | None:
        return self._devices.get(device_id)

    def list_ids(self) -> tuple[str, ...]:
        return tuple(self._devices.keys())

    def register(self, spec: DeviceSpec) -> None:
        raise NotImplementedError  # TODO(Phase2/TV5)

