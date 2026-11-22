"""Discrete belief over hypotheses and the stopping rule (ROADMAP §3.2).

b in Delta(H). After invoking behavior m and observing o:
    b'(h) ∝ b(h) * O_m(o | h)
Stop when decision-level confidence
    conf(b) = max_d sum_{h: pi*(h) = d} b(h) >= 1 - delta.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Mapping

from aac.model.capability import Decision, Hypothesis

if TYPE_CHECKING:
    from aac.model.agent import Behavior, Observation
    from aac.model.capability import TaskSpec


class Belief:
    """Discrete probability distribution over hypotheses H."""

    def __init__(self, probs: Mapping[Hypothesis, float]) -> None:
        self.probs = dict(probs)

    def update(self, behavior: Behavior, observation: Observation) -> Belief:
        """Bayes update b -> b' after observing o from behavior m."""
        raise NotImplementedError  # TODO(M1)

    def predictive(self, behavior: Behavior) -> dict[Observation, float]:
        """P(o | b, m) = sum_h b(h) O_m(o | h): branch weights of an AND-node."""
        raise NotImplementedError  # TODO(M1)

    def decision_confidence(self, task: TaskSpec) -> tuple[Decision, float]:
        """Best decision d and its confidence sum_{h: pi*(h)=d} b(h)."""
        raise NotImplementedError  # TODO(M1)

    def key(self, precision: int = 3) -> tuple:
        """Discretized, hashable key for memoization in AO*/DP (ROADMAP §9)."""
        raise NotImplementedError  # TODO(M3)


def should_stop(belief: Belief, task: TaskSpec) -> bool:
    """True when decision confidence >= 1 - delta."""
    raise NotImplementedError  # TODO(M1)
