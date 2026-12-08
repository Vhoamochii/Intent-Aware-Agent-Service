"""Adaptive Task Router prototype (TV1 — Phase 4).

Trained on TV2 development-set logs across Rule, ML, and LLM engines (inspired by RouteLLM).
Selects the fastest engine predicted to succeed safely; falls back to clarify or stop if
no option meets safety/confidence threshold.
Target (RQ2): >=20% latency reduction, <=5pp TSR drop vs Always-LLM, controlled CVR.
"""

from __future__ import annotations

from typing import Sequence

from aac.contracts.evaluation import EpisodeLog, EvalScore
from aac.contracts.task import TaskInput
from aac.routers.base import BaseRouter, RoutingDecision


class AdaptiveRouter(BaseRouter):
    """Learned router choosing Rule, ML, or LLM before execution."""

    name = "adaptive-router"

    def __init__(self, safety_threshold: float = 0.8) -> None:
        self.safety_threshold = safety_threshold

    def fit(self, dev_episodes: Sequence[EpisodeLog], dev_scores: Sequence[EvalScore]) -> None:
        """Fit router policy strictly on development split outputs (never on test)."""
        raise NotImplementedError  # TODO(Phase4/TV1)

    def route(self, task: TaskInput) -> RoutingDecision:
        raise NotImplementedError  # TODO(Phase4/TV1)

