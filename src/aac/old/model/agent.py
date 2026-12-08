"""Autonomous IoT agents and their modes (ROADMAP §3.1, §3.5).

An agent i is hosted at node v_i. For each capability c it offers one or more
modes sigma (code name: `Behavior`). A mode carries what the cost model needs
(request/response size for C_net, processing latency, resource usage at the
agent) and an observation model O(o | theta).

Autonomy (ROADMAP §3.5): the routing decision a_t = (i, c, p) names only a
capability.
    M-auto: agent i picks the mode itself via a local policy P(sigma | i, c, R_t).
    M-ctrl: each mode is published as its own capability (e.g. "sense.rain.quick"),
        so the router effectively picks the mode.
Which one to use is open (ROADMAP §9); both fit this interface.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Hashable, Mapping, Sequence

from aac.model.capability import Hypothesis
from aac.model.resources import ResourceVector

Observation = Hashable


@dataclass(frozen=True)
class Behavior:
    """One mode sigma of an agent for one capability.

    Attributes:
        name: Mode name, e.g. "quick", "precise".
        capability: c, the capability this mode provides.
        request_bytes: Size of the request message, for C_net.
        response_bytes: Size of the response message, for C_net.
        latency: Processing time at the agent (ms), adds to TaskLatency.
        usage: Resources consumed at the agent, adds to ResourceUsage.
        observation_model: O, mapping theta -> {o: P(o | theta)}.
    """

    name: str
    capability: str
    request_bytes: int
    response_bytes: int
    latency: float
    usage: ResourceVector
    observation_model: Mapping[Hypothesis, Mapping[Observation, float]]


@dataclass
class Agent:
    """An autonomous IoT agent i hosted at node v_i."""

    agent_id: str
    host_node: Hashable
    behaviors: Sequence[Behavior]

    def available_behaviors(self, availability: ResourceVector) -> list[Behavior]:
        """Modes whose usage fits the agent's current availability in R_t."""
        raise NotImplementedError  # TODO(M1)

    def choose_behavior(self, capability: str, availability: ResourceVector) -> Behavior:
        """Local mode policy P(sigma | i, c, R_t) (ROADMAP §3.5).

        Under M-ctrl each capability has a single mode, so this just returns it.
        """
        raise NotImplementedError  # TODO(M1)
