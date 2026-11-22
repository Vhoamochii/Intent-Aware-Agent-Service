"""Capabilities and task specification (ROADMAP §3.1, §3.4).

Unlike SFC, a task is not a fixed ordered chain of functions. It is a decision
problem: pick d in D so that P(correct) >= 1 - delta. Which capabilities are
still required is a *function of the current belief*.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Callable, Hashable, Mapping, Sequence

if TYPE_CHECKING:
    from aac.model.agent import Agent
    from aac.model.belief import Belief

Hypothesis = Hashable
Decision = Hashable


@dataclass(frozen=True)
class Capability:
    """An abstract capability c in C, e.g. "sense.rain", "forecast.weather"."""

    name: str
    description: str = ""


@dataclass
class TaskSpec:
    """Task tau = (H, P0, D, pi*, delta).

    Attributes:
        name: Task identifier.
        hypotheses: H, latent environment states (e.g. (rain_level, soil_state)).
        prior: P0 over H.
        decisions: D, the possible final decisions (e.g. {"irrigate", "skip"}).
        correct_decision: pi*: H -> D, the right decision under each hypothesis.
        delta: Allowed error; stop when decision confidence >= 1 - delta.
        relevant_capabilities: Capabilities that can inform this task at all.
    """

    name: str
    hypotheses: Sequence[Hypothesis]
    prior: Mapping[Hypothesis, float]
    decisions: Sequence[Decision]
    correct_decision: Callable[[Hypothesis], Decision]
    delta: float = 0.05
    relevant_capabilities: frozenset[str] = frozenset()

    def required_capabilities(self, belief: Belief, agents: Mapping[str, Agent]) -> frozenset[str]:
        """Required(b): capabilities whose observation could still change the decision.

        Empty set means the controller can stop (ROADMAP §3.4).
        """
        raise NotImplementedError  # TODO(M1): VoI > 0 test per capability
