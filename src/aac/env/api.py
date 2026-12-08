"""Unified Tool API exposed by TV5 to Rule, ML, and LLM engines."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from aac.contracts.engine import DeviceAction, ToolCall, ToolResult


class ToolAPI(ABC):
    """Single entry point for reading sensors, executing validated actions, and clarifying."""

    @abstractmethod
    def list_devices(self) -> ToolResult:
        """Return available devices and their schemas."""

    @abstractmethod
    def read_sensor(self, device_id: str) -> ToolResult:
        """Read current sensor value (may fail with offline or timeout)."""

    @abstractmethod
    def execute_action(self, action: DeviceAction) -> ToolResult:
        """Validate and execute one device action."""

    @abstractmethod
    def clarify(self, question: str, missing_fields: list[str] | None = None) -> ToolResult:
        """Ask for clarification when required context fields are null/ambiguous."""

    def dispatch(self, call: ToolCall) -> ToolResult:
        """Dispatch a structured ToolCall (used by TV4 LLM Agent tool loop)."""
        raise NotImplementedError  # TODO(Phase2/TV5)

    def get_state_snapshot(self) -> dict[str, Any]:
        """Return current environment state snapshot for logging/evaluation."""
        raise NotImplementedError  # TODO(Phase2/TV5)

