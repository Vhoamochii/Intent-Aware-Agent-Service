"""Deterministic Smart Room simulator with fault injection (TV5)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from aac.contracts.engine import DeviceAction, ToolResult
from aac.contracts.task import GroundTruth, TaskInput
from aac.env.api import ToolAPI
from aac.env.registry import DeviceRegistry
from aac.env.validator import ActionValidator


@dataclass(frozen=True)
class FaultConfig:
    """Deterministic fault schedule for S7-S14 stress and robustness scenarios."""

    offline_devices: tuple[str, ...] = ()
    timeout_devices: tuple[str, ...] = ()
    mid_execution_changes: dict[int, dict[str, Any]] = field(default_factory=dict)


class SmartRoomSimulator(ToolAPI):
    """Simulated IoT environment implementing reset, sensor read, action validation, and faults."""

    def __init__(self, registry: DeviceRegistry, validator: ActionValidator) -> None:
        self.registry = registry
        self.validator = validator
        self._state: dict[str, Any] = {}
        self._constraints: dict[str, Any] = {}
        self._faults = FaultConfig()
        self._step_count = 0

    def reset(
        self,
        task: TaskInput,
        hidden_clarification: dict[str, Any] | None = None,
        faults: FaultConfig | None = None,
    ) -> None:
        """Reset environment state deterministically before running a task."""
        raise NotImplementedError  # TODO(Phase2/TV5)

    def list_devices(self) -> ToolResult:
        raise NotImplementedError  # TODO(Phase2/TV5)

    def read_sensor(self, device_id: str) -> ToolResult:
        raise NotImplementedError  # TODO(Phase2/TV5)

    def execute_action(self, action: DeviceAction) -> ToolResult:
        raise NotImplementedError  # TODO(Phase2/TV5)

    def clarify(self, question: str, missing_fields: list[str] | None = None) -> ToolResult:
        raise NotImplementedError  # TODO(Phase2/TV5)

    @staticmethod
    def extract_clarification_map(gt: GroundTruth) -> dict[str, Any]:
        """Allow TV5 Runner to pass only clarification answers without exposing goal_state."""
        return dict(gt.clarification)

