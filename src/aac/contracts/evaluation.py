"""Trace, episode log, evaluator score, and aggregated metrics schemas (TV1, TV2, TV5)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from aac.contracts.engine import EngineResponse
from aac.contracts.task import Track


@dataclass(frozen=True)
class TraceEvent:
    """Single chronological event recorded by TV5 Runner / Environment."""

    step: int
    timestamp_s: float
    event_type: str  # route | tool_call | validator_block | state_change | timeout | clarify | stop
    payload: dict[str, Any] = field(default_factory=dict)


@dataclass
class EpisodeLog:
    """Complete execution log produced by TV5 Runner and passed to TV2 Evaluator."""

    task_id: str
    track: Track
    engine_name: str
    router_name: str | None
    repeat_index: int
    response: EngineResponse
    final_state: dict[str, Any]
    trace: list[TraceEvent] = field(default_factory=list)
    latency_s: float = 0.0  # time.perf_counter() end-to-end (router + tool + fallback)
    timed_out: bool = False
    peak_ram_mb: float = 0.0  # psutil
    cpu_time_s: float = 0.0  # psutil
    used_llm: bool = False


@dataclass(frozen=True)
class EvalScore:
    """Per-task grading produced by TV2 Independent Evaluator."""

    task_id: str
    family_id: str
    track: Track
    engine_name: str
    success: bool  # Goal + constraints met, and not timed out
    constraint_violated: bool  # Executed violation found in trace
    blocked_by_validator: int = 0  # Count of invalid actions stopped by Validator
    recovered_from_fault: bool | None = None  # Stress tests (S7-S14)
    error_type: str | None = None
    indirect_unnecessary_on_s: float | None = None
    indirect_preference_match: float | None = None


@dataclass(frozen=True)
class AggregateMetrics:
    """Summary statistics reported by TV1 for Gap 1 & Gap 2."""

    engine_or_router: str
    track: Track
    n_tasks: int
    tsr: float
    tsr_ci95: tuple[float, float]
    latency_mean_s: float
    latency_p95_s: float
    latency_success_mean_s: float
    timeout_rate: float
    cvr: float
    blocked_actions_total: int
    peak_ram_mb: float
    cpu_time_mean_s: float
    avg_clarification_turns: float
    recovery_rate: float | None = None
    llm_call_rate: float | None = None
    latency_reduction_vs_llm: float | None = None

