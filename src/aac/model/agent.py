"""Autonomous IoT agents and their behaviors (ROADMAP §3.1, §3.5).

An agent a is hosted at node v_a and exposes several behaviors (modes). Each
behavior m = (c_m, kappa_m, O_m) provides one capability at a cost vector and
with an observation model P(o | h, m).

Autonomy modelling (ROADMAP §3.5):
    M-ctrl (default, M1-M3): the controller picks (agent, behavior).
    M-auto (extension): the controller requests a capability; the agent picks
        its behavior via a local policy P(m | a, c, r_t(a)).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Hashable, Mapping, Sequence

from aac.model.capability import Hypothesis
from aac.model.resources import ResourceVector

Observation = Hashable


@dataclass(frozen=True)
class Behavior:
    """One mode m of an agent.

    Attributes:
        name: Mode name, e.g. "quick", "precise".
        capability: c_m, the capability name this mode provides.
        cost: kappa_m, execution cost (energy, latency, compute).
        observation_model: O_m, mapping h -> {o: P(o | h, m)}.
    """

    name: str
    capability: str
    cost: ResourceVector
    observation_model: Mapping[Hypothesis, Mapping[Observation, float]]


@dataclass
class Agent:
    """An autonomous IoT agent a hosted at node v_a with behavior set M_a."""

    agent_id: str
    host_node: Hashable
    behaviors: Sequence[Behavior]

    def available_behaviors(self, availability: ResourceVector) -> list[Behavior]:
        """Behaviors m with kappa_m <= r_t(a) (dynamic availability)."""
        raise NotImplementedError  # TODO(M1)

    def choose_behavior(self, capability: str, availability: ResourceVector) -> Behavior:
        """Local behavior policy for the M-auto extension (ROADMAP §3.5)."""
        raise NotImplementedError  # TODO(extension)
