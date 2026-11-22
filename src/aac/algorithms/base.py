"""Common interface shared by every composer (A1-A4, B0-B2, R0-R1).

A Composer turns a ProblemInstance and the current ControllerState (context
x_t) into a Policy. A Policy maps a state to the next Action a_t = (i, c, p),
or None meaning "stop and take the best final action".
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Hashable, Mapping

from aac.model.agent import Agent, Observation
from aac.model.belief import Belief
from aac.model.capability import TaskSpec
from aac.model.network import Network, Path
from aac.model.resources import ResourceProcess, ResourceSnapshot, ResourceVector


@dataclass(frozen=True)
class Action:
    """Routing decision a_t = (i, c, p) from ROADMAP §3.2.

    Attributes:
        agent_id: i, the agent to call.
        capability: c, the capability requested. The agent picks the mode
            (M-auto), unless modes are published as separate capabilities (M-ctrl).
        path: p, network path from the controller node to the agent's node.
            None means the network's fewest-hop path (open question, ROADMAP §9).
    """

    agent_id: str
    capability: str
    path: Path | None = None


@dataclass(frozen=True)
class StepCost:
    """What one call costs, as charged by the environment (ROADMAP §3.3).

    Attributes:
        c_net: Byte-link cost sum size(m) * |p_m| of the request, the response
            and any retries.
        latency: Time the call took (ms): path latency both ways plus processing.
        usage: Resources consumed at the agent.
        retries: Retransmissions caused by link loss.
    """

    c_net: float
    latency: float
    usage: ResourceVector
    retries: int = 0


@dataclass
class ControllerState:
    """Context x_t = (b_t, H_t, R_t) from ROADMAP §3.2, plus what B and D are checked against.

    Attributes:
        belief: b_t over environment states.
        history: H_t, (action, observation, receive time) triples so far.
        resources: R_t, the latest resource snapshot (None before the first read).
        sample_times: u_i per source agent: generation time of the latest sample
            received from it. Negative for data cached before the task started.
        consumed: ResourceUsage so far, checked against the budget B.
        t: Time since the task started (ms), i.e. TaskLatency so far, checked
            against the deadline D.
    """

    belief: Belief
    history: tuple[tuple[Action, Observation, float], ...] = ()
    resources: ResourceSnapshot | None = None
    sample_times: dict[str, float] = field(default_factory=dict)
    consumed: ResourceVector = ResourceVector()
    t: float = 0.0

    def aoi(self, agent_id: str) -> float:
        """AoI_i(t) = t - u_i for source `agent_id`; inf if never sampled."""
        raise NotImplementedError  # TODO(M1)


@dataclass
class ProblemInstance:
    """Everything a composer needs to plan. Budget B and deadline D live in `task`."""

    task: TaskSpec
    network: Network
    agents: Mapping[str, Agent]
    resources: ResourceProcess
    controller_node: Hashable


class Policy(ABC):
    """Decision rule produced by a composer."""

    @abstractmethod
    def next_action(self, state: ControllerState) -> Action | None:
        """Next action to execute, or None to stop and decide."""


class Composer(ABC):
    """Builds a Policy for an instance from a given state."""

    name: str = "composer"

    @abstractmethod
    def plan(self, instance: ProblemInstance, state: ControllerState) -> Policy:
        """Compute a policy starting from `state`."""

    def should_replan(self, instance: ProblemInstance, state: ControllerState) -> bool:
        """Whether the runner must call plan() again (overridden by A4)."""
        return False
