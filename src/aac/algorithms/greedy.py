"""B1/B2: greedy baselines (ROADMAP §5, Baselines).

B1 GreedyCoverageComposer: each step pick (a, m) maximizing
    (# newly covered required capabilities) / cost, stop via should_stop.
B2 MyopicVoIComposer: each step pick (a, m) maximizing
    (expected one-step reduction in decision error) / cost.
    Related to EC^2 / adaptive-submodular greedy.
Both are adaptive (re-evaluated every step) but myopic (one-step lookahead).
"""

from __future__ import annotations

from aac.algorithms.base import Composer, ControllerState, Policy, ProblemInstance


class GreedyCoverageComposer(Composer):
    name = "B1-greedy-coverage"

    def plan(self, instance: ProblemInstance, state: ControllerState) -> Policy:
        raise NotImplementedError  # TODO(M1)


class MyopicVoIComposer(Composer):
    name = "B2-myopic-voi"

    def plan(self, instance: ProblemInstance, state: ControllerState) -> Policy:
        raise NotImplementedError  # TODO(M2)
