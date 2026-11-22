"""Network topology, paths and hop counts (ROADMAP §3.1, §3.3).

G = (V, E). Each link has latency, bandwidth and a base loss probability
(the current loss comes from R_t). A path p is a sequence of nodes and |p| is
its number of links, i.e. len(p) - 1. C_net charges size(m) * |p_m| per
message, so hop count drives the cost, while path latency counts towards the
deadline D.

Assumption (ROADMAP §9): a central router at the controller node sends every
request, so p runs from the controller node to the agent's host node.

networkx is imported lazily inside methods so the skeleton imports without deps.
"""

from __future__ import annotations

from typing import Hashable

Node = Hashable
Path = tuple[Node, ...]


class Network:
    """Wrapper around a networkx graph with cached fewest-hop paths."""

    def __init__(self) -> None:
        self._graph = None  # TODO(M1): networkx.Graph
        self._path_cache: dict[tuple[Node, Node], Path] = {}

    def add_link(self, u: Node, v: Node, latency: float, bandwidth: float, loss: float = 0.0) -> None:
        """Add an undirected link: latency (ms), bandwidth (Mbps), base loss probability."""
        raise NotImplementedError  # TODO(M1)

    def shortest_path(self, u: Node, v: Node) -> Path:
        """Fewest-hop path from u to v (cached). Default p when an Action gives none."""
        raise NotImplementedError  # TODO(M1)

    def path_latency(self, path: Path) -> float:
        """Sum of link latencies along `path` (ms)."""
        raise NotImplementedError  # TODO(M1)

    def invalidate_cache(self) -> None:
        """Clear cached paths after link state changes (dynamic network)."""
        raise NotImplementedError  # TODO(M4)
