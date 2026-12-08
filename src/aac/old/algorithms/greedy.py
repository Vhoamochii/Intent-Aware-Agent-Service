"""B1/B2: greedy baselines (ROADMAP §5, Baselines).

B1 GreedyCoverageComposer: each step pick the call (i, c, p) maximizing
    (# newly covered required capabilities) / C_net, stop via should_stop.
    It ignores uncertainty, so it doubles as the noUncertainty ablation (RQ2).
B2 MyopicVoIComposer: each step pick the call maximizing
    (expected one-step reduction in decision error) / C_net.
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
