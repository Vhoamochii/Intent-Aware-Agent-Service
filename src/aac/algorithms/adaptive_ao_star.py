"""A3: Adaptive service-chain composition via AO* on belief states (ROADMAP §5, A3).

AND-OR graph:
    OR-node  = context x_t = (b_t, H_t, R_t): choose a call or STOP.
    AND-node = call (i, c, p): children are outcomes o weighted by P(o | b_t, a_t).
Minimizes E[C_net]. AO* (LAO* if cycles appear) with an admissible heuristic;
branches that would break B or D are pruned using A2. Contexts are memoized
via Belief.key() plus rounded AoI. Output is a ContingentPlan (decision tree),
see the example in ROADMAP §4.2.

Run to convergence with h admissible and no belief discretization this is the
exact reference B3 for optimality-gap measurements.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from aac.algorithms.base import Action, Composer, ControllerState, Policy, ProblemInstance
from aac.model.agent import Observation


@dataclass
class PlanNode:
    """One node of a contingent plan: an action and its outcome branches (or a leaf STOP)."""

    action: Action | None  # None = STOP
    children: dict[Observation, PlanNode] = field(default_factory=dict)
    expected_c_net: float = 0.0


class ContingentPlan(Policy):
    """Policy that walks a PlanNode tree following observed outcomes."""

    def __init__(self, root: PlanNode) -> None:
        self.root = root

    def next_action(self, state: ControllerState) -> Action | None:
        raise NotImplementedError  # TODO(M3): walk root following state.history outcomes

    def render(self) -> str:
        """ASCII tree for inspection and for the proposal figures."""
        raise NotImplementedError  # TODO(M3)


def admissible_heuristic(instance: ProblemInstance, state: ControllerState) -> float:
    """Lower bound on remaining expected C_net from `state` (0 is valid)."""
    raise NotImplementedError  # TODO(M3)


class AOStarComposer(Composer):
    name = "A3-ao-star"

    def __init__(self, belief_precision: int | None = 3) -> None:
        self.belief_precision = belief_precision  # None = exact (B3)

    def plan(self, instance: ProblemInstance, state: ControllerState) -> Policy:
        raise NotImplementedError  # TODO(M3)
