"""ML Engine (TV1): intent/slot classifier (Track A) and action decision model (Track B).

scikit-learn is imported lazily inside fit/predict methods so the skeleton imports cleanly.
"""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

from aac.contracts.engine import EngineResponse
from aac.contracts.task import GroundTruth, TaskInput
from aac.engines.base import BaseEngine
from aac.env.api import ToolAPI


class MLEngine(BaseEngine):
    """Traditional ML engine (TF-IDF + LogReg/SVM for Track A; Decision Tree for Track B)."""

    name = "ml-engine"

    def __init__(self, model_path: str | Path | None = None) -> None:
        self.model_path = Path(model_path) if model_path else None

    def fit(self, tasks: Sequence[TaskInput], ground_truths: dict[str, GroundTruth]) -> None:
        """Train Track A and Track B classifiers strictly on TV2 train/dev splits."""
        raise NotImplementedError  # TODO(Phase2/TV1)

    def run(self, task: TaskInput, api: ToolAPI, timeout_s: float = 30.0) -> EngineResponse:
        """Predict intent/slots or structured action and execute strictly via TV5 ToolAPI."""
        raise NotImplementedError  # TODO(Phase2/TV1)

