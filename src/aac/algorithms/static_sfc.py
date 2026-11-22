"""B0: Static SFC baseline (ROADMAP §5, Baselines).

Pre-selects a set of (agent, behavior) covering all relevant capabilities at
minimum cost (set cover + shortest-path routing order), then executes the whole
chain regardless of observations. Represents classic SFC-style composition.
"""

from __future__ import annotations

from aac.algorithms.base import Action, Composer, ControllerState, Policy, ProblemInstance


class FixedChainPolicy(Policy):
    """Executes a precomputed chain of actions in order, ignoring observations."""

    def __init__(self, chain: list[Action]) -> None:
        self.chain = chain

    def next_action(self, state: ControllerState) -> Action | None:
        raise NotImplementedError  # TODO(M1)


class StaticSFCComposer(Composer):
    name = "B0-static-sfc"

    def plan(self, instance: ProblemInstance, state: ControllerState) -> Policy:
        raise NotImplementedError  # TODO(M1): set cover + routing order
