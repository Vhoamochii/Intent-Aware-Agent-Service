"""JSONL dataset loader for Track A, Track B, and separate hidden ground truth (TV2)."""

from __future__ import annotations

from pathlib import Path

from aac.contracts.task import GroundTruth, TaskInput


def load_tasks_jsonl(path: str | Path) -> list[TaskInput]:
    """Load engine-visible task records (Track A or Track B) from a JSONL file."""
    raise NotImplementedError  # TODO(Phase1/TV2)


def load_ground_truth_jsonl(path: str | Path) -> dict[str, GroundTruth]:
    """Load hidden ground truth keyed by task_id (for TV2 IndependentEvaluator only)."""
    raise NotImplementedError  # TODO(Phase1/TV2)

