"""Resource vectors, budget and the dynamic resource state R_t (ROADMAP §3.1).

ResourceUsage (energy, compute) is bounded by the budget B on every branch of
a policy. Latency is not a resource here: it is checked against the deadline D
separately. R_t holds per-agent availability (battery, load) and per-link loss;
it changes over time and decides which agents and links are usable at time t.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Hashable, Mapping


@dataclass(frozen=True)
class ResourceVector:
    """Resource quantity: usage, budget or availability."""

    energy: float = 0.0
    compute: float = 0.0

    def __add__(self, other: ResourceVector) -> ResourceVector:
        raise NotImplementedError  # TODO(M1)

    def fits_within(self, bound: ResourceVector) -> bool:
        """Component-wise self <= bound."""
        raise NotImplementedError  # TODO(M1)


@dataclass(frozen=True)
class ResourceSnapshot:
    """R_t: resource state of the network at time t.

    Attributes:
        agents: agent_id -> current availability (battery, load headroom).
        link_loss: (u, v) link -> current loss probability. Drives the expected
            number of retries, which add to C_net.
    """

    agents: Mapping[str, ResourceVector]
    link_loss: Mapping[tuple[Hashable, Hashable], float]


class ResourceProcess(ABC):
    """Dynamics of R_t: battery drain, load, agents going offline, link loss.

    Open question (ROADMAP §9): Markov process vs trace-driven.
    """

    @abstractmethod
    def snapshot(self, t: float) -> ResourceSnapshot:
        """R_t at time t (ms since the task started)."""

    @abstractmethod
    def step(self, t: float, consumed: dict[str, ResourceVector]) -> None:
        """Advance the process to time t given what each agent consumed."""
