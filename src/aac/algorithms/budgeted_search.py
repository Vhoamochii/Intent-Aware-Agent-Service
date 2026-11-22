"""A2: Budgeted graph search, i.e. resource-constrained shortest path (ROADMAP §5, A2).

Label-setting over the state-expanded graph. A label carries (node, C_net,
latency, consumed resources). Labels that are Pareto-dominated, or violate
latency <= D or consumed <= B, are pruned. Approximate dominance (bucket labels
in (1+eta) cells; `eps` in code) bounds the label count at the price of
approximation.

Also picks the path p under D and B, and is reused by A3/A4 as a feasibility
check and a heuristic.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Hashable

from aac.algorithms.base import Action, Composer, ControllerState, Policy, ProblemInstance
from aac.model.resources import ResourceVector


@dataclass(frozen=True)
class Label:
    node: Hashable
    c_net: float
    latency: float
    consumed: ResourceVector
    action: Action | None = None
    parent: Label | None = None


def dominates(a: Label, b: Label, eps: float = 0.0) -> bool:
    """True if label a (eps-)dominates label b on C_net, latency and every resource."""
    raise NotImplementedError  # TODO(M2)


def min_feasible_cost(instance: ProblemInstance, state: ControllerState, required: frozenset[str]) -> float:
    """Smallest C_net that covers `required` within B and D (inf if none). Used by A3/A4."""
    raise NotImplementedError  # TODO(M2)


class BudgetedLabelSettingComposer(Composer):
    name = "A2-budgeted-label-setting"

    def __init__(self, eps: float = 0.0) -> None:
        self.eps = eps

    def plan(self, instance: ProblemInstance, state: ControllerState) -> Policy:
        raise NotImplementedError  # TODO(M2)
