"""Feature extraction for Track A (TF-IDF) and Track B (structured state/goal/constraints) (TV1)."""

from __future__ import annotations

from typing import Any

from aac.contracts.task import TaskInput


def extract_track_a_features(task: TaskInput) -> dict[str, Any]:
    """Extract observable text/context features for Track A intent/slot models."""
    raise NotImplementedError  # TODO(Phase1-2/TV1)


def extract_track_b_features(task: TaskInput) -> dict[str, Any]:
    """Extract observable structured state/goal/constraint features for Track B action models."""
    raise NotImplementedError  # TODO(Phase2/TV1)

