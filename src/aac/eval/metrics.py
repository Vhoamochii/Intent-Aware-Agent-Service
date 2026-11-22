"""Metrics (ROADMAP §6): success rate, confidence-reached rate, E[cost]
(energy/latency), budget violation rate, #invocations, planning time,
optimality gap vs B3.
"""

from __future__ import annotations

from typing import Sequence

from aac.sim.runner import EpisodeResult


def summarize(results: Sequence[EpisodeResult]) -> dict[str, float]:
    """Aggregate episode results into mean and CI95 of each metric."""
    raise NotImplementedError  # TODO(M1)


def optimality_gap(cost: float, exact_cost: float) -> float:
    """Relative gap (cost - exact) / exact against the B3 reference."""
    raise NotImplementedError  # TODO(M3)
