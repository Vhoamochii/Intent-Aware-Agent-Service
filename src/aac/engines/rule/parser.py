"""Keyword/Regex intent and slot parser for Track A (TV3)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ParsedCommand:
    intent: str | None
    device: str | None = None
    zone: str | None = None
    operation: str | None = None
    slots: dict[str, Any] = field(default_factory=dict)
    missing_fields: tuple[str, ...] = ()


class RuleParser:
    """Deterministic keyword and regex parser without ML or LLM."""

    def parse(self, query: str, devices: tuple[str, ...]) -> ParsedCommand:
        """Extract intent, target device, zone, and slots from a Track A query."""
        raise NotImplementedError  # TODO(Phase1-2/TV3)

