# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project status

Research prototype (package `aac`, Python >= 3.10). The research objective is an intent-aware, context-adaptive service composition mechanism for agent-native IoT networks. It should minimize orchestration overhead while keeping task completion reliable under dynamic environment and resource constraints. It carries over ideas from Service Function Chaining (SFC), shortest-path routing, and constrained optimization.

**The two metrics are fixed:**
- Orchestration Cost `C_net = Σ size(m)·|p_m|` (byte × link, counting discovery, requests, responses, retries, and LLM calls);
- Task Success Rate (TSR).

The objective is to minimize `E[C_net]` subject to TSR ≥ ρ, P(unsafe) ≤ ε, usage ≤ B, and latency ≤ D (ROADMAP §3.3). Always report both metrics on the same task set.

**Docs vs code naming.** The interfaces in `src/aac/` and the S1 config follow the ROADMAP §3 model:
- task `T = (g, 𝒞, B, D)`;
- context `x_t = (b_t, H_t, R_t)` with Age of Information;
- action `a_t = (i, c, p)`;
- cost `C_net`.

ROADMAP §3.7 maps every math symbol to its code name and lists the design choices made in code (no `location`, `ResourceVector` without latency, no `cost_weights`). Notation clashes to watch:
- `ρ` is the TSR threshold (`TaskSpec.rho`), while consumed resources are `consumed`;
- `D` is the deadline, while the action set stays `decisions` in code;
- `H_t` is the history, while the environment-state set `Θ` stays `hypotheses` in code;
- a "mode" σ in the docs is `Behavior` in code.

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

## Architecture

The key modelling point: unlike SFC, the solution is a **policy / contingent plan** (a decision tree), not a fixed chain. Observations change which capabilities are still needed (e.g. "heavy rain" means soil sensors are no longer needed), and fresh cached data can be reused instead of re-querying.

**Core loop** (`sim/runner.py: run_episode`): plan → call → observe → update the context → replan if `composer.should_replan()` → stop and take the final action.

**Shared interface** (`algorithms/base.py`); every algorithm conforms to it:
- `ProblemInstance`: task, network, agents, resource process, controller node. Budget and deadline live in `task`.
- `ControllerState` is the context x_t. Fields:
  - `belief`;
  - `history` of `(Action, Observation, receive_time)`;
  - `resources` (a `ResourceSnapshot`, i.e. R_t);
  - `sample_times` (u_i per source, for `aoi()`);
  - `consumed` (checked against B) and `t` in ms (checked against D).
- `Action(agent_id, capability, path=None)`: the agent picks its mode. `path=None` means the fewest-hop path from the controller node.
- `StepCost(c_net, latency, usage, retries)` is what `Environment.execute` charges per call.
- `Composer.plan(instance, state) -> Policy`; `Policy.next_action(state) -> Action | None`, where `None` means STOP and take the best final action.

**Model** (`model/`):
- `capability.py`: `TaskSpec` with `goal`, `hypotheses` (Θ), `prior`, `decisions` (Y), `correct_decision` (y*), `budget`, `deadline`, `rho`, `epsilon`, `is_unsafe`. `required_capabilities(belief, agents)` depends on the belief (VoI > 0 test), not a fixed list.
- `agent.py`: `Agent` hosted at a node with several `Behavior`s (modes). Each mode has a capability, `request_bytes`/`response_bytes` (for C_net), `latency`, `usage` (a `ResourceVector`), and an observation model `θ -> {o: P(o|θ)}`. `choose_behavior` is the agent's local mode policy.
- `belief.py`: `Belief` (Bayes update, predictive distribution, `unsafe_probability`, `key()` for memoization). Stopping is **decision-level**: `max_y Σ_{θ: y*(θ)=y} b(θ) ≥ ρ` and the best action's unsafe probability ≤ ε.
- `resources.py`: `ResourceVector(energy, compute)` for usage, budget, and availability. Latency is *not* a resource; it is tracked in `t` vs the deadline. `ResourceProcess.snapshot(t)` returns R_t (`ResourceSnapshot`: per-agent availability and per-link loss).
- `network.py`: `shortest_path` (fewest hops, cached) and `path_latency`. `|p| = len(path) - 1` links; C_net charges `size(m)·|p|` per message.

**Composers** (`algorithms/`). The `name` attribute is the ID used in YAML `composers:` lists:

| ID | Module | Notes |
|---|---|---|
| B0 `B0-static-sfc` | `static_sfc.py` | set cover + routing order, runs the whole chain regardless of observations |
| B1 `B1-greedy-coverage`, B2 `B2-myopic-voi` | `greedy.py` | adaptive but one-step myopic |
| A1 `A1-state-expanded-sp` | `state_expanded_sp.py` | Dijkstra over `(v, S⊆C)`; deterministic relaxation |
| A2 `A2-budgeted-label-setting` | `budgeted_search.py` | RCSP label-setting over (C_net, latency, consumed) with approximate Pareto dominance (`eps` = η in docs) |
| A3 `A3-ao-star` | `adaptive_ao_star.py` | AO* on an AND-OR belief graph → `ContingentPlan` |
| A4 `A4-bounded-lookahead` | `bounded_rollout.py` | depth-k expectimax + beam, receding horizon; overrides `should_replan` |

Dependencies between algorithms:
- A2's `min_feasible_cost` is reused by A3 and A4 for budget-feasibility pruning and as a heuristic.
- A4 evaluates its leaves with A3's `admissible_heuristic` or with a B2 rollout.
- **B3 (exact reference)** is A3 run with `AOStarComposer(belief_precision=None)`.
- R0 (rule-based, M1) and R1 (ML, M2) are planned baselines with no module yet. B4 (LLM-only ReAct) is an optional ablation.

Budget B and deadline D are hard constraints on **every branch** of the policy.

**Sim and eval:**
- `sim/environment.py` holds the true state θ*, samples observations, and charges a `StepCost` per call (bytes × hops plus retries from link loss).
- `sim/scenario.py` builds instances from `experiments/configs/*.yaml`. Smart irrigation is the S1 placeholder (ROADMAP §4.2); S2 is synthetic.
- `EpisodeResult` keeps `correct`, `budget_violated`, and `deadline_violated` separate because the exact TaskSuccess definition is still open.
- `eval/metrics.py` aggregates mean ± CI95, with TSR and C_net first. Experiments use fixed seeds.

## Conventions

- Every module starts with `from __future__ import annotations`. Cross-imports among `capability`, `agent`, and `belief` go under `TYPE_CHECKING` to avoid import cycles.
- Heavy deps (`networkx`, `yaml`, `matplotlib`) are imported **lazily inside functions**, so every module stays importable without them.
- When adding a module, add it to `MODULES` in `tests/test_smoke.py`. Unit tests start at M1 (e.g. Bayes update and stopping rule; A1 vs brute force and A2 dominance at M2).
