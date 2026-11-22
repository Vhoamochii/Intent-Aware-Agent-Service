"""Resource vectors, budgets and dynamic availability (ROADMAP §3.1).

Budget B bounds the total consumption rho along every branch of a policy.
Availability r_t(a) (battery, load) changes over time and restricts which
behaviors an agent can run at time t.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class ResourceVector:
    """k-dimensional resource quantity (cost, consumption, budget or availability)."""

    energy: float = 0.0
    latency: float = 0.0
    compute: float = 0.0

    def __add__(self, other: ResourceVector) -> ResourceVector:
        raise NotImplementedError  # TODO(M1)

    def fits_within(self, bound: ResourceVector) -> bool:
        """Component-wise self <= bound."""
        raise NotImplementedError  # TODO(M1)

    def scalarize(self, weights: ResourceVector) -> float:
        """w . kappa, the scalar cost used by the search algorithms."""
        raise NotImplementedError  # TODO(M1)


class ResourceProcess(ABC):
    """Dynamic availability r_t(a): battery drain, load, agents going offline.

    Open question (ROADMAP §9): Markov process vs trace-driven.
    """

    @abstractmethod
    def availability(self, agent_id: str, t: int) -> ResourceVector:
        """r_t(a) for agent a at time t."""

    @abstractmethod
    def step(self, t: int, consumed: dict[str, ResourceVector]) -> None:
        """Advance the process one tick given what each agent consumed."""
