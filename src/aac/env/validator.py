"""Mandatory safety and constraint validator (TV5). No engine may bypass this layer."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from aac.contracts.engine import DeviceAction
from aac.env.registry import DeviceRegistry


@dataclass(frozen=True)
class ValidationResult:
    valid: bool
    reason: str | None = None
    violated_constraint: str | None = None


class ActionValidator:
    """Checks every device action against device registry, state, and task constraints."""

    def __init__(self, registry: DeviceRegistry) -> None:
        self.registry = registry

    def validate(
        self,
        action: DeviceAction,
        state: dict[str, Any],
        constraints: dict[str, Any],
    ) -> ValidationResult:
        """Return whether `action` is allowed; invalid actions are blocked and logged separately."""
        raise NotImplementedError  # TODO(Phase2/TV5)

