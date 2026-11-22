"""A1: State-expanded shortest path (ROADMAP §5, A1).

Deterministic relaxation: ignore observation outcomes and only aim to cover
Required(b0). State-graph node = (v, S) with S ⊆ C the covered capabilities.
Edge = invoke (a, m): S -> S ∪ {c_m}, weight w·kappa_m + d(v, v_a).
Dijkstra / A* from (v0, ∅) to any (·, S ⊇ Required).

Size ~ O(|V| * 2^|C|): practical for small |C|. Equivalent to SFC when the
capability order is fixed, which makes it the bridge to SFC.
"""

from __future__ import annotations

from typing import Hashable

from aac.algorithms.base import Composer, ControllerState, Policy, ProblemInstance

StateNode = tuple[Hashable, frozenset[str]]  # (v, covered capabilities)


def build_state_graph(instance: ProblemInstance, required: frozenset[str]):
    """Build (or lazily expose) the (v, S) state-expanded graph."""
    raise NotImplementedError  # TODO(M2)


class StateExpandedSPComposer(Composer):
    name = "A1-state-expanded-sp"

    def plan(self, instance: ProblemInstance, state: ControllerState) -> Policy:
        raise NotImplementedError  # TODO(M2)
