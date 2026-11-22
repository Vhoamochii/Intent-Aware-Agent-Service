# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project status

Research prototype (package `aac`, Python >= 3.10). The research objective is an intent-aware, context-adaptive service composition mechanism for agent-native IoT networks. It should minimize orchestration overhead while keeping task completion reliable under dynamic environment and resource constraints. It carries over ideas from Service Function Chaining (SFC), shortest-path routing, and constrained optimization.

**The two metrics are fixed:**
- Orchestration Cost `C_net = Σ size(m)·|p_m|` (byte × link, counting discovery, requests, responses, retries, and LLM calls);
- Task Success Rate (TSR).

The objective is to minimize `E[C_net]` subject to TSR ≥ ρ, P(unsafe) ≤ ε, usage ≤ B, and latency ≤ D (ROADMAP §3.3). Always report both metrics on the same task set.

**The code lags the docs.** `src/aac/` still implements the older model: `TaskSpec(hypotheses, decisions, delta)`, `Action(agent_id, behavior)`, and weighted resource-vector cost. The ROADMAP §3 model is newer: task `T = (g, 𝒞, B, D)`, context `x_t = (b_t, H_t, R_t)` with Age of Information, action `a_t = (i, c, p)`, and cost `C_net`. ROADMAP §3.7 maps old symbols and code names to the new ones and lists the code changes, which are scheduled from M1. Notation clashes to watch: in the new docs `ρ` is the TSR threshold (it used to mean consumed resources), `D` is the deadline (it used to mean the decision set), and `H_t` is the history (it used to mean the hypothesis set, now `Θ`).

The repo is at **milestone M0 (skeleton)**. Nearly every function body is `raise NotImplementedError  # TODO(Mx)`, where `Mx` is the milestone that owns it (M1–M5, or `extension`). Implement only what the current milestone needs; the "done" criteria for each milestone are in `docs/ROADMAP.md` §7.

**Advisor direction (ROADMAP §0, G1–G5).** These override the original SFC-centric framing:
- Simulation only through M5; hardware is M6.
- RQ3 compares against static (B0), reactive / rule-based (R0), and learning-based (R1) strategies. B1–B3 are for algorithm analysis and RQ2 ablations.
- Results must also show where the proposed method does *not* win (H4).
- The LLM is a reasoning component for situation assessment, not the planner. The proposed integration is an LLM agent `reason.situation` with edge and cloud modes, invoked only when VoI justifies its `C_net`.
- The main scenario is not chosen yet (candidates in ROADMAP §4.1). Smart irrigation (§4.2) is a placeholder example.

## Commands

```bash
pip install -e ".[dev]"                                     # install with pytest
pytest -q                                                   # all tests (M0: import smoke test only)
pytest -q "tests/test_smoke.py::test_import[aac.model.belief]"   # single parametrized test
python experiments/run_experiment.py --config experiments/configs/smart_irrigation.yaml \
    [--composers B0-static-sfc B1-greedy-coverage] [--episodes N] [--seed S] [--out results]
```

`pyproject.toml` sets `pythonpath = ["src"]`, so pytest works without an install. `run_experiment.py` raises `NotImplementedError` until M1. No linter or formatter is configured.

## ROADMAP is the source of truth

`docs/ROADMAP.md` is the design document. Per its header, **update ROADMAP first when a modelling or algorithm decision changes, then update the code.** Module docstrings cite ROADMAP sections (e.g. `ROADMAP §3.2`), and ROADMAP §3 names the code location of each math symbol. Keep the two in sync.

ROADMAP §9 lists open design questions. Examples: the main scenario, the exact TaskSuccess / UnsafeAction definitions, how AoI degrades observations, where message sizes come from, explicit path choice vs shortest-hop, how the LLM is integrated (L1/L2/L3), M-ctrl vs M-auto. Do not settle these silently in code; ask the user.

The docs (README, ROADMAP, proposal outline, `docs/explanation.md`) are in Vietnamese. `explanation.md` is a plain-language explainer for non-experts; keep it free of formulas. Code, docstrings, and comments are in English.

## Architecture (current code)

The key modelling point: unlike SFC, the solution is a **policy / contingent plan** (a decision tree), not a fixed chain. Observations change which capabilities are still needed (e.g. "heavy rain" means soil sensors are no longer needed).

**Core loop** (`sim/runner.py: run_episode`): plan → act → observe → Bayes-update the belief → replan if `composer.should_replan()` → stop and decide.

**Shared interface** (`algorithms/base.py`); every algorithm conforms to it:
- `ProblemInstance`: task, network, agents, budget `B`, cost weights `w`, resource process, controller node.
- `ControllerState`: `s = (v, b, ρ, t)` plus `history` of `(Action, Observation)` pairs. Field names: `location`, `belief`, `consumed`, `t`.
- `Composer.plan(instance, state) -> Policy`; `Policy.next_action(state) -> Action | None`, where `None` means STOP and output the best decision.
- `Action(agent_id, behavior)` selects one behavior (mode) of one agent.

**Model** (`model/`):
- `capability.py`: `TaskSpec` `τ = (H, P0, D, π*, δ)`. `required_capabilities(belief, agents)` depends on the belief (VoI > 0 test), not a fixed list.
- `agent.py`: `Agent` hosted at a node with several `Behavior`s. Each behavior has a capability, a cost `ResourceVector` (κ), and an observation model `h -> {o: P(o|h)}`.
- `belief.py`: `Belief` over hypotheses (Bayes update, predictive distribution, `key()` for memoization). Stopping is **decision-level** confidence: `max_d Σ_{h: π*(h)=d} b(h) ≥ 1−δ`, not hypothesis-level.
- `resources.py`: `ResourceVector(energy, latency, compute)`, used for cost, consumption, budget, and availability alike. `ResourceProcess` gives the dynamic availability `r_t(a)`. A behavior is runnable only if κ ≤ `r_t(a)`.
- `network.py`: routing cost `d(u, v)` is shortest-path latency, added to the latency component of each step's cost.

**Composers** (`algorithms/`). The `name` attribute is the ID used in YAML `composers:` lists:

| ID | Module | Notes |
|---|---|---|
| B0 `B0-static-sfc` | `static_sfc.py` | set cover + routing order, runs the whole chain regardless of observations |
| B1 `B1-greedy-coverage`, B2 `B2-myopic-voi` | `greedy.py` | adaptive but one-step myopic |
| A1 `A1-state-expanded-sp` | `state_expanded_sp.py` | Dijkstra over `(v, S⊆C)`; deterministic relaxation |
| A2 `A2-budgeted-label-setting` | `budgeted_search.py` | RCSP label-setting with (ε-)Pareto dominance |
| A3 `A3-ao-star` | `adaptive_ao_star.py` | AO* on an AND-OR belief graph → `ContingentPlan` |
| A4 `A4-bounded-lookahead` | `bounded_rollout.py` | depth-k expectimax + beam, receding horizon; overrides `should_replan` |

Dependencies between algorithms:
- A2's `min_feasible_cost` is reused by A3 and A4 for budget-feasibility pruning and as a heuristic.
- A4 evaluates its leaves with A3's `admissible_heuristic` or with a B2 rollout.
- **B3 (exact reference)** is A3 run with `AOStarComposer(belief_precision=None)`.
- R0 (rule-based, M1) and R1 (ML, M2) are planned baselines with no module yet. B4 (LLM-only ReAct) is an optional ablation.

The budget is a hard constraint on **every branch** of the policy.

**Sim and eval:**
- `sim/environment.py` holds the true hypothesis `h*` and samples observations.
- `sim/scenario.py` builds instances from `experiments/configs/*.yaml`. S1 smart irrigation is the running example (ROADMAP §4); S2 is synthetic.
- `eval/metrics.py` aggregates mean ± CI95. Experiments use fixed seeds.

## Conventions

- Every module starts with `from __future__ import annotations`. Cross-imports among `capability`, `agent`, and `belief` go under `TYPE_CHECKING` to avoid import cycles.
- Heavy deps (`networkx`, `yaml`, `matplotlib`) are imported **lazily inside functions**, so every module stays importable without them.
- When adding a module, add it to `MODULES` in `tests/test_smoke.py`. Unit tests start at M1 (e.g. Bayes update and stopping rule; A1 vs brute force and A2 dominance at M2).
