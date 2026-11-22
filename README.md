# Adaptive IoT Agent Composition

Đề tài thiết kế cơ chế **ghép dịch vụ (service composition)** cho mạng IoT gồm các agent tự trị. Cơ chế này hiểu được intent của task và thích nghi theo context, nhằm giảm chi phí điều phối mà vẫn hoàn thành task một cách đáng tin cậy khi môi trường và tài nguyên thay đổi. Hướng tiếp cận là chuyển giao ý tưởng từ Service Function Chaining, shortest-path routing và constrained optimization.

> **Mục tiêu.** *To design an intent-aware and context-adaptive service composition mechanism for agent-native IoT networks that minimizes orchestration overhead while maintaining reliable task completion under dynamic environmental and resource constraints.*
>
> **Metric.** Orchestration Cost (`C_net`, byte × link) và Task Success Rate (TSR). Tối thiểu cost dưới ràng buộc TSR.

| RQ | Câu hỏi |
|---|---|
| RQ1 | How can autonomous IoT agents be dynamically composed based on task intent and intermediate observations? |
| RQ2 | How can routing decisions account for information freshness, uncertainty, and resource constraints? |
| RQ3 | How does the proposed approach compare with static, reactive, and learning-based composition strategies? |

Theo góp ý của GVHD: LLM chỉ dùng cho reasoning; chọn scenario smart home mà rule-based làm chưa tốt; chỉ ra cả những trường hợp phương pháp đề xuất không thắng; làm simulation trước, hardware sau. Xem ROADMAP §0.

Giải thích đơn giản cho người chưa biết về đề tài: **[docs/explanation.md](docs/explanation.md)**.

Trạng thái hiện tại là **M0 (skeleton)**: các module mới có interface và docstring, chưa có logic. Định hướng chi tiết nằm trong **[docs/ROADMAP.md](docs/ROADMAP.md)**.

## Cấu trúc

```
docs/
  ROADMAP.md            file định hướng: mô hình, thuật toán, thực nghiệm, lộ trình
  explanation.md        giải thích đề tài cho người ngoài ngành
  proposal_outline.md   khung đề cương (viết ở M5)
src/aac/
  model/                capability, agent/behavior, network, resources, belief
  algorithms/           base interface, baselines B0–B2, thuật toán A1–A4
  sim/                  scenario, environment, episode runner
  eval/                 metrics, plots
experiments/
  configs/              file YAML cho từng kịch bản
  run_experiment.py     CLI chạy thực nghiệm
tests/                  smoke test (M0), unit test (từ M1)
```

| ID | Thuật toán | Module |
|---|---|---|
| A1 | State-expanded shortest path | `algorithms/state_expanded_sp.py` |
| A2 | Budgeted graph search (RCSP label-setting) | `algorithms/budgeted_search.py` |
| A3 | Adaptive composition (AO* trên belief) | `algorithms/adaptive_ao_star.py` |
| A4 | Bounded DP và replanning | `algorithms/bounded_rollout.py` |
| B0–B2 | Static SFC, greedy, myopic VoI | `algorithms/static_sfc.py`, `algorithms/greedy.py` |
| R0, R1 | Reactive (rule-based), learning-based (ML): baseline chính của RQ3 | chưa có module (M1, M2) |

## Chạy

```bash
pip install -e ".[dev]"   # cần Python >= 3.10
pytest -q                 # ở M0 chỉ kiểm tra import
```
