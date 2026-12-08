"""Discrete belief over environment states and the stopping rule (ROADMAP §3.2).

b_t in Delta(Theta). After a call returns observation o:
    b_{t+1}(theta) ∝ b_t(theta) * O(o | theta)
Stop when the router is sure enough and safe enough:
    conf(b) = max_y sum_{theta: y*(theta) = y} b(theta) >= rho
    sum_{theta: y unsafe in theta} b(theta) <= epsilon   (y = the best action)

Stale observations (AoI) are to be discounted in the belief. The exact model
is open (ROADMAP §3.2, §9) and lands in M3.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Mapping

from aac.model.capability import Decision, Hypothesis

if TYPE_CHECKING:
    from aac.model.agent import Behavior, Observation
    from aac.model.capability import TaskSpec


class Belief:
    """Discrete probability distribution over environment states Theta."""

    def __init__(self, probs: Mapping[Hypothesis, float]) -> None:
        self.probs = dict(probs)

    def update(self, behavior: Behavior, observation: Observation) -> Belief:
        """Bayes update b -> b' after observing o from mode `behavior`."""
        raise NotImplementedError  # TODO(M1)

    def predictive(self, behavior: Behavior) -> dict[Observation, float]:
        """P(o | b, sigma) = sum_theta b(theta) O(o | theta): branch weights of an AND-node."""
        raise NotImplementedError  # TODO(M1)

    def decision_confidence(self, task: TaskSpec) -> tuple[Decision, float]:
        """Best action y and its confidence sum_{theta: y*(theta)=y} b(theta)."""
        raise NotImplementedError  # TODO(M1)

    def unsafe_probability(self, decision: Decision, task: TaskSpec) -> float:
        """P(action `decision` is unsafe) = sum_{theta: is_unsafe(theta, y)} b(theta)."""
        raise NotImplementedError  # TODO(M1)

    def key(self, precision: int = 3) -> tuple:
        """Discretized, hashable key for memoization in AO*/DP (ROADMAP §9)."""
        raise NotImplementedError  # TODO(M3)


def should_stop(belief: Belief, task: TaskSpec) -> bool:
    """True when conf(b) >= rho and the best action's unsafe probability <= epsilon."""
    raise NotImplementedError  # TODO(M1)
