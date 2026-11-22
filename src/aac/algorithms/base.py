"""Common interface shared by every composer (A1-A4, B0-B2).

A Composer turns a ProblemInstance and the current ControllerState into a
Policy. A Policy maps a state to the next Action, or None meaning
"stop and output the best decision".
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Hashable, Mapping

from aac.model.agent import Agent, Observation
from aac.model.belief import Belief
from aac.model.capability import TaskSpec
from aac.model.network import Network
from aac.model.resources import ResourceProcess, ResourceVector


@dataclass(frozen=True)
class Action:
    """Invoke behavior `behavior` of agent `agent_id`."""

    agent_id: str
    behavior: str


@dataclass
class ControllerState:
    """s = (v, b, rho, t) from ROADMAP §3.2.

    Attributes:
        location: v, node of the last invoked agent (start: controller node).
        belief: b over hypotheses.
        consumed: rho, resources consumed so far.
        t: Current time step.
        history: (action, observation) pairs executed so far in this episode.
    """

    location: Hashable
    belief: Belief
    consumed: ResourceVector
    t: int = 0
    history: tuple[tuple[Action, Observation], ...] = ()


@dataclass
class ProblemInstance:
    """Everything a composer needs to plan."""

    task: TaskSpec
    network: Network
    agents: Mapping[str, Agent]
    budget: ResourceVector
    cost_weights: ResourceVector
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
