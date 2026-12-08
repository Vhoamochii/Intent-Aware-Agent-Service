"""Capabilities and task specification (ROADMAP §3.1, §3.4).

Task T = (g, C, B, D). The goal g (intent) is made concrete as a decision
problem: latent environment states Theta with prior P0, final actions Y, and
the correct action y*(theta). The task succeeds when the final action matches
the true state. Unlike SFC there is no fixed chain: which capabilities are
still required is a *function of the current context* (ROADMAP §3.4).

The code keeps the names `hypotheses` (= Theta) and `decisions` (= Y), see
ROADMAP §3.7.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Callable, Hashable, Mapping, Sequence

from aac.model.resources import ResourceVector

if TYPE_CHECKING:
    from aac.model.agent import Agent
    from aac.model.belief import Belief

Hypothesis = Hashable
Decision = Hashable


@dataclass(frozen=True)
class Capability:
    """An abstract capability c in K, e.g. "sense.rain", "reason.situation"."""

    name: str
    description: str = ""


@dataclass
class TaskSpec:
    """Task T = (g, C, B, D) from ROADMAP §3.1.

    Attributes:
        name: Task identifier.
        goal: g, the intent in words (e.g. "irrigate only when needed").
        hypotheses: Theta, latent environment states (e.g. (rain_level, soil_state)).
        prior: P0 over Theta.
        decisions: Y, the possible final actions (e.g. {"irrigate", "skip"}).
        correct_decision: y*: Theta -> Y, the right action in each state.
        budget: B, hard bound on ResourceUsage along every branch.
        deadline: D, hard bound on TaskLatency (ms).
        rho: TSR threshold; stop only when decision confidence >= rho.
        epsilon: Max probability that the chosen final action is unsafe.
        is_unsafe: (theta, y) -> True if action y is unsafe in state theta.
            None means no action is ever unsafe.
        relevant_capabilities: Capabilities that can inform this task at all.
    """

    name: str
    goal: str
    hypotheses: Sequence[Hypothesis]
    prior: Mapping[Hypothesis, float]
    decisions: Sequence[Decision]
    correct_decision: Callable[[Hypothesis], Decision]
    budget: ResourceVector
    deadline: float
    rho: float = 0.95
    epsilon: float = 0.05
    is_unsafe: Callable[[Hypothesis, Decision], bool] | None = None
    relevant_capabilities: frozenset[str] = frozenset()

    def required_capabilities(self, belief: Belief, agents: Mapping[str, Agent]) -> frozenset[str]:
        """Required(x_t): capabilities whose new observation could still change the decision.

        `belief` is expected to already discount stale observations (AoI, model
        open in ROADMAP §9), so a source whose data has aged regains VoI and
        shows up here again. Empty set means the router can stop (ROADMAP §3.4).
        """
        raise NotImplementedError  # TODO(M1): VoI > 0 test per capability
