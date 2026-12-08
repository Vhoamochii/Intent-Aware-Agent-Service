"""Automated benchmark runner (TV5).

Responsibilities:
- Reset environment state before every task.
- Rotate engine execution order and repeat up to 3 times on the shared benchmark machine.
- Measure end-to-end latency with time.perf_counter() (including router, tool, fallback).
- Measure Peak RAM and CPU Time via psutil (imported lazily).
- Record full execution trace, tokens, and tool calls, then invoke TV2 IndependentEvaluator.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Sequence

from aac.contracts.evaluation import EpisodeLog, EvalScore
from aac.contracts.task import GroundTruth, TaskInput
from aac.env.simulator import FaultConfig, SmartRoomSimulator

if TYPE_CHECKING:
    from aac.engines.base import BaseEngine
    from aac.eval.evaluator import IndependentEvaluator
    from aac.routers.base import BaseRouter


class BenchmarkRunner:
    """Coordinates reproducible execution of engines and routers against the simulator."""

    def __init__(
        self,
        simulator: SmartRoomSimulator,
        evaluator: IndependentEvaluator | None = None,
        timeout_s: float = 30.0,
    ) -> None:
        self.simulator = simulator
        self.evaluator = evaluator
        self.timeout_s = timeout_s

    def run_task(
        self,
        task: TaskInput,
        engine: BaseEngine,
        ground_truth: GroundTruth | None = None,
        router: BaseRouter | None = None,
        faults: FaultConfig | None = None,
        repeat_index: int = 0,
    ) -> tuple[EpisodeLog, EvalScore | None]:
        """Run one task end-to-end and optionally grade it via TV2 Evaluator."""
        raise NotImplementedError  # TODO(Phase2/TV5)

    def run_suite(
        self,
        tasks: Sequence[TaskInput],
        engines: Sequence[BaseEngine],
        ground_truths: dict[str, GroundTruth],
        repeats: int = 1,
        swap_order: bool = True,
        out_dir: str | Path | None = None,
    ) -> list[tuple[EpisodeLog, EvalScore]]:
        """Execute a benchmark split across engines with reset, order swapping, and logging."""
        raise NotImplementedError  # TODO(Phase2/TV5)

