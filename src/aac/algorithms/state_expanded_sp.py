"""A1: State-expanded shortest path (ROADMAP §5, A1).

Deterministic relaxation: ignore observation outcomes and only aim to cover
Required(x_0). State-graph node = (v, S) with S ⊆ K the covered capabilities.
Edge = call (i, c, p): S -> S ∪ {c}, weight = C_net of the call.
Dijkstra / A* from (v0, ∅) to any (·, S ⊇ Required).

With a central router (current assumption, ROADMAP §9) v stays at the
controller node, so the search is effectively over S.
Size ~ O(|V| * 2^|K|): practical for small |K|. Equivalent to SFC when the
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
