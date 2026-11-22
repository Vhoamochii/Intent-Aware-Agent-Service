"""Ground-truth environment (ROADMAP §3.2, §3.3).

Holds the true state theta* and the evolving resource state R_t. Executing a
call (i, c, p) lets the agent pick its mode, samples o ~ O(· | theta*), and
charges a StepCost:
    c_net   = (request + response bytes) * |p|, plus retries caused by link loss
    latency = path latency both ways + processing time at the agent
    usage   = the mode's resource usage at the agent
"""

from __future__ import annotations

import random

from aac.algorithms.base import Action, ControllerState, ProblemInstance, StepCost
from aac.model.agent import Observation
from aac.model.capability import Hypothesis


class Environment:
    def __init__(self, instance: ProblemInstance, true_hypothesis: Hypothesis, rng: random.Random) -> None:
        self.instance = instance
        self.true_hypothesis = true_hypothesis
        self.rng = rng

    @staticmethod
    def sample_true_hypothesis(instance: ProblemInstance, rng: random.Random) -> Hypothesis:
        """Draw theta* from the task prior P0."""
        raise NotImplementedError  # TODO(M1)

    def execute(self, action: Action, state: ControllerState) -> tuple[Observation, StepCost]:
        """Run the call (i, c, p): return the observation and its StepCost."""
        raise NotImplementedError  # TODO(M1)
