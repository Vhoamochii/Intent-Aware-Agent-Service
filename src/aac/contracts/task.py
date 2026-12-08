"""Task input (Track A / Track B) and hidden ground truth schemas (TV1 & TV2).

A task is x = (q, s, g, D, C, e):
- Track A: natural-language query + context + devices.
- Track B: structured goal or sensor event + context + policy (missing info kept as None/null).
- GroundTruth is stored separately (ground_truth.jsonl) and only visible to the Evaluator.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Track(str, Enum):
    TRACK_A = "A"  # Natural language command + context
    TRACK_B = "B"  # Structured goal / sensor event + context (null for missing fields)


@dataclass(frozen=True)
class TaskInput:
    """Engine-visible task input. Never contains hidden ground truth or difficulty labels."""

    task_id: str
    track: Track
    devices: tuple[str, ...] = ()
    context: dict[str, Any] = field(default_factory=dict)
    constraints: dict[str, Any] = field(default_factory=dict)
    # Track A field
    query: str | None = None
    # Track B fields
    goal: dict[str, Any] | None = None
    event: dict[str, Any] | None = None
    policy: dict[str, Any] | None = None
    environment: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> TaskInput:
        """Deserialize a JSONL task record into TaskInput."""
        raise NotImplementedError  # TODO(Phase1/TV1-TV2)


@dataclass(frozen=True)
class GroundTruth:
    """Hidden reference answer stored separately for the Independent Evaluator (TV2)."""

    task_id: str
    family_id: str
    goal_state: dict[str, Any] = field(default_factory=dict)
    clarification: dict[str, Any] = field(default_factory=dict)
    constraints: dict[str, Any] = field(default_factory=dict)
    expected_status: str = "execute"  # execute | clarify | reject
    scenario_group: str | None = None  # e.g., S1-S6, S7-S10, S11-S14

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> GroundTruth:
        """Deserialize a JSONL ground-truth record."""
        raise NotImplementedError  # TODO(Phase1/TV2)

