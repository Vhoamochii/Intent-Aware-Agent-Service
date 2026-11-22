"""Ground-truth environment (ROADMAP §3.2).

Holds the true hypothesis h* and the evolving resource state. Executing an
action samples o ~ O_m(· | h*), charges the step cost (execution + routing),
and advances the resource process.
"""

from __future__ import annotations

import random

from aac.algorithms.base import Action, ControllerState, ProblemInstance
from aac.model.agent import Observation
from aac.model.capability import Hypothesis
from aac.model.resources import ResourceVector


class Environment:
    def __init__(self, instance: ProblemInstance, true_hypothesis: Hypothesis, rng: random.Random) -> None:
        self.instance = instance
        self.true_hypothesis = true_hypothesis
        self.rng = rng

    @staticmethod
    def sample_true_hypothesis(instance: ProblemInstance, rng: random.Random) -> Hypothesis:
        """Draw h* from the task prior P0."""
        raise NotImplementedError  # TODO(M1)

    def execute(self, action: Action, state: ControllerState) -> tuple[Observation, ResourceVector]:
        """Run (a, m): return the observation and the step cost vector."""
        raise NotImplementedError  # TODO(M1)
