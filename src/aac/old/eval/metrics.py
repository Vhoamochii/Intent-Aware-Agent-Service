"""Metrics (ROADMAP §6).

Primary, always reported on the same task set:
    Task Success Rate (TSR) and Orchestration Cost (mean C_net per task).
Secondary: latency vs D, ResourceUsage vs B, UnsafeAction rate, #calls,
#unnecessary calls, #retries, planning time, optimality gap vs B3.
"""

from __future__ import annotations

from typing import Sequence

from aac.sim.runner import EpisodeResult


def summarize(results: Sequence[EpisodeResult]) -> dict[str, float]:
    """Aggregate episode results into mean and CI95 of each metric (TSR and C_net first)."""
    raise NotImplementedError  # TODO(M1)


def optimality_gap(cost: float, exact_cost: float) -> float:
    """Relative gap (cost - exact) / exact in C_net against the B3 reference."""
    raise NotImplementedError  # TODO(M3)
