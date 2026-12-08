"""Statistical metrics aggregation for Gap 1 & Gap 2 (TV1).

Primary metrics:
- TSR (mean + bootstrap CI)
- End-to-end Latency (mean, p95, timeout rate, success-only mean)
- CVR (+ separate blocked_by_validator count)

Auxiliary metrics:
- Peak RAM & CPU Time (psutil)
- Clarification turns, recovery rate, LLM call rate, latency reduction vs Always-LLM
- Paired analysis grouped by family_id
"""

from __future__ import annotations

from typing import Sequence

from aac.contracts.evaluation import AggregateMetrics, EpisodeLog, EvalScore


def bootstrap_ci(
    values: Sequence[float],
    n_resamples: int = 1000,
    alpha: float = 0.05,
    seed: int = 0,
) -> tuple[float, float]:
    """Compute percentile bootstrap confidence interval."""
    raise NotImplementedError  # TODO(Phase3/TV1)


def summarize_runs(
    episodes: Sequence[EpisodeLog],
    scores: Sequence[EvalScore],
    always_llm_latency_s: float | None = None,
) -> AggregateMetrics:
    """Aggregate TSR, mean/p95/success-only latency, CVR, RAM/CPU, and router metrics."""
    raise NotImplementedError  # TODO(Phase3/TV1)


def paired_family_comparison(
    scores_a: Sequence[EvalScore],
    scores_b: Sequence[EvalScore],
) -> dict[str, float]:
    """Paired statistical comparison aligned by task family_id."""
    raise NotImplementedError  # TODO(Phase3/TV1)

