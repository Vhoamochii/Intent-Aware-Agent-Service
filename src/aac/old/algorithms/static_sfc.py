"""B0: Static chaining baseline, SFC-style (ROADMAP §5, Baselines).

Pre-selects a set of calls (agent, capability) covering all relevant
capabilities at minimum C_net (set cover + routing), then executes the whole
chain regardless of observations. This is the "static" strategy of RQ3.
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
