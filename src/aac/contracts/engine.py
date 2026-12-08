"""Engine action, tool-calling, response, and telemetry contracts (TV1, TV3, TV4, TV5)."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class EngineStatus(str, Enum):
    EXECUTE = "execute"  # Actions executed / planned
    CLARIFY = "clarify"  # Asked user to resolve missing/ambiguous info (e.g., null fields)
    REJECT = "reject"  # Rejected invalid/impossible request or safely stopped per policy


@dataclass(frozen=True)
class DeviceAction:
    """One normalized device operation, e.g. {'device': 'fan', 'operation': 'on'}."""

    device: str
    operation: str
    params: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ToolCall:
    """Structured tool invocation issued by an engine (especially TV4 LLM Agent)."""

    tool: str  # e.g., read_sensor | execute_action | clarify | list_devices
    args: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ToolResult:
    """Response returned by TV5 Tool API + Validator."""

    tool: str
    ok: bool
    data: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
    blocked_by_validator: bool = False
    timed_out: bool = False
    latency_s: float = 0.0


@dataclass
class Telemetry:
    """Execution cost and diagnostic metadata logged per task run."""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    tool_calls: int = 0
    clarification_turns: int = 0
    retries: int = 0
    json_parse_errors: int = 0
    error_category: str | None = None  # intent | plan | missing_device | blocked | timeout | json


@dataclass
class EngineResponse:
    """Unified output returned by Rule, ML, and LLM engines."""

    status: EngineStatus
    actions: list[DeviceAction] = field(default_factory=list)
    clarification_question: str | None = None
    reason: str | None = None
    telemetry: Telemetry = field(default_factory=Telemetry)
    raw_trace: list[dict[str, Any]] = field(default_factory=list)

