"""Network topology and routing cost (ROADMAP §3.1).

G = (V, E) with per-link latency and bandwidth. d(u, v) is the shortest-path
latency, used as the routing cost of moving from the last invoked agent's node
to the next one (the "chaining" part inherited from SFC).

networkx is imported lazily inside methods so the skeleton imports without deps.
"""

from __future__ import annotations

from typing import Hashable

Node = Hashable


class Network:
    """Wrapper around a networkx graph with a cached shortest-path distance."""

    def __init__(self) -> None:
        self._graph = None  # TODO(M1): networkx.Graph
        self._dist_cache: dict[tuple[Node, Node], float] = {}

    def add_link(self, u: Node, v: Node, latency: float, bandwidth: float) -> None:
        """Add an undirected link with latency and bandwidth attributes."""
        raise NotImplementedError  # TODO(M1)

    def distance(self, u: Node, v: Node) -> float:
        """d(u, v): shortest-path latency between two nodes (cached)."""
        raise NotImplementedError  # TODO(M1)

    def invalidate_cache(self) -> None:
        """Clear cached distances after link state changes (dynamic network)."""
        raise NotImplementedError  # TODO(M4)
