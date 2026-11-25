# Kiến trúc hệ thống: Adaptive IoT Agent Composition (`aac`)

> Tài liệu kiến trúc tổng thể của dự án, tổng hợp từ [ROADMAP.md](ROADMAP.md) và khung mã nguồn trong `src/aac/`. Tài liệu này phản ánh các quyết định đã chốt cho scenario mô phỏng chính **C1 (Phát hiện cháy thật vs báo động giả)** và 8 lựa chọn mô hình mặc định.

---

## 1. Bức tranh tổng thể (System Architecture)

Hệ thống được thiết kế theo kiến trúc **điều phối tập trung tại Edge Controller (`controller_node`) + các IoT Agent tự trị + LLM Reasoning chọn lọc (L1)**:

1. **Tầng Bài toán & Cấu hình (Task & Scenario):** Đọc cấu hình YAML (`configs/*.yaml`) qua `sim/scenario.py` để tạo `ProblemInstance` chứa `TaskSpec` ($g, \Theta, P_0, Y, y^*, B, D, \rho, \varepsilon$), đồ thị mạng `Network`, tập `Agent`, và tiến trình tài nguyên `ResourceProcess`.
2. **Tầng Ngữ cảnh & Niềm tin (Context & Belief Engine):** Duy trì `ControllerState` ($b_t, H_t, R_t, u_i, \text{consumed}, t$). `Belief` cập nhật phân phối xác suất hậu nghiệm theo Bayes và kiểm tra điều kiện dừng (`should_stop`: độ tin cậy $\ge \rho$ và xác suất `UnsafeAction` $\le \varepsilon$). Quan sát cũ (AoI $t - u_i$ lớn) bị suy giảm hàm mũ về phân bố đều để phản ánh độ mất giá thông tin.
3. **Tầng Điều phối / Lập kế hoạch (Composer / Router):** Mọi thuật toán (`A1`–`A4`, `B0`–`B2`, `R0`, `R1`) cùng cài đặt interface `Composer.plan(instance, state) -> Policy`. Tại mỗi bước, `Policy.next_action(state)` trả về `Action(agent_id, capability, path)` hoặc `None` (dừng và chọn hành động cuối $y$).
4. **Tầng Mạng & Tài nguyên (Network & Resource Layer):** `Network` quản lý đồ thị $G=(V,E)$, đường đi ít hop nhất (`shortest_path`) và độ trễ (`path_latency`). `ResourceProcess` sinh `ResourceSnapshot` ($R_t$) theo mô hình Markov (`markov_battery`: pin giảm và nhiễu/mất gói biến động theo thời gian).
5. **Tầng Agent tự trị & LLM Reasoning:** Mỗi thiết bị/dịch vụ là một `Agent` đặt tại node $v_i$, cung cấp một hoặc nhiều `Behavior` (mode). LLM **không làm planner**, mà được mô hình hoá như một agent có capability `reason.situation` (2 mode `edge` / `cloud`), chỉ được router gọi khi Value of Information (VoI) đủ bù chi phí mạng $C_{\text{net}}$.
6. **Tầng Thực thi & Đánh giá (Execution & Evaluation):** `sim/runner.py` (`run_episode`) điều phối vòng lặp giữa `Policy` và `Environment` (giữ trạng thái thật $\theta^*$, lấy mẫu quan sát $o$ và tính `StepCost`). Kết quả từng tập hợp qua `EpisodeResult` để tính TSR và $C_{\text{net}}$ trong `eval/metrics.py` và vẽ biểu đồ trong `eval/plots.py`. Khi lên phần cứng (M6), chỉ cần thay lớp thực thi `Environment` bằng adapter giao tiếp thật (`MQTT`/`CoAP`/`HTTP`) mà không đổi `Composer`.

```mermaid
flowchart TB
    subgraph Input["1. Task & Scenario Layer"]
        YAML["experiments/configs/*.yaml"] --> Scenario["sim/scenario.py - ProblemInstance"]
        Scenario --> Task["model/capability.py - TaskSpec (g, Theta, Y, B, D, rho, epsilon)"]
    end

    subgraph Controller["2. Edge Controller (controller_node)"]
        State["algorithms/base.py - ControllerState (belief, history, resources, sample_times, consumed, t)"]
        Belief["model/belief.py - Belief (Bayes update, AoI decay, should_stop)"]
        Composer["algorithms/* - Composer -> Policy (A1-A4, B0-B2, R0-R1)"]
        Runner["sim/runner.py - run_episode loop"]
        State <--> Belief
        State --> Composer
        Composer -->|"Action(i, c, p) or None (STOP)"| Runner
        Runner -->|"cập nhật b_t, H_t, u_i, consumed, t"| State
    end

    subgraph Infra["3. Network & Resource Layer"]
        Net["model/network.py - Network (shortest_path, path_latency)"]
        Res["model/resources.py - ResourceProcess (markov_battery) -> R_t"]
    end

    subgraph Agents["4. Autonomous Agents & LLM Layer"]
        IoT["model/agent.py - IoT Agents (Behavior modes, local policy)"]
        LLM["LLM Agent (L1) - capability: reason.situation (edge / cloud)"]
    end

    subgraph Eval["5. Execution & Evaluation Layer"]
        Env["sim/environment.py - Environment (theta*, sample o, StepCost)"]
        Metrics["eval/metrics.py & eval/plots.py - TSR, C_net, CI95, Pareto plots"]
    end

    Scenario --> State
    Net --> Composer
    Net --> Env
    Res -->|"R_t snapshot"| State
    Res -->|"R_t dynamics"| Env
    Runner -->|"execute(action, state)"| Env
    Env -->|"chọn mode & lấy mẫu o"| IoT
    Env -->|"gọi khi VoI > C_net"| LLM
    Env -->|"Observation o + StepCost"| Runner
    Runner -->|"EpisodeResult"| Metrics
```

---

## 2. Các quyết định kiến trúc đã chốt (Architectural Decisions)

Bảng dưới đây ghi nhận các ràng buộc kiến trúc đã chốt trong [ROADMAP §0, §3, §9](ROADMAP.md#L488-L515) để toàn bộ mã nguồn từ M1 trở đi tuân thủ thống nhất:

| Hạng mục | Quyết định đã chốt | Hệ quả thiết kế trong `src/aac/` |
|---|---|---|
| **Phạm vi thực thi (G1)** | Thuần mô phỏng ở M1–M5; phần cứng tách sang M6 | Không phụ thuộc driver thiết bị thật ở M1–M5; tách biệt logic `Composer` khỏi `Environment` |
| **Scenario chính (§4.1)** | **C1: Phát hiện cháy thật vs báo động giả** (nấu ăn / hơi nước / lỗi sensor) | Bổ sung config C1 vào `experiments/configs/`; giữ `smart_irrigation.yaml` làm ví dụ và unit test |
| **Intent & Goal** | Cấu trúc mặc định (`TaskSpec`) | Không dùng parser ngôn ngữ tự nhiên cho `goal` ở giai đoạn hiện tại |
| **Định nghĩa `TaskSuccess`** | Đúng `y*(θ*)` **và** không vượt budget `B`, không trễ deadline `D` | `EpisodeResult` tách `correct`, `budget_violated`, `deadline_violated`; TSR tính thành công khi cả 3 đều thoả |
| **Khi không đạt `ρ` trong `B, D`** | Dừng với quyết định MAP và tính là thất bại | Không thiết kế cơ chế `abstain` (từ chối trả lời) |
| **Ngưỡng an toàn `ε`** | `ε = 0.001` (rất chặt) | Kiểm tra `unsafe_probability <= 0.001` trong `should_stop`; với C1, `UnsafeAction` mặc định là bỏ sót cháy thật |
| **Vai trò LLM (G5, L1)** | LLM chỉ làm reasoning (`reason.situation`), không làm planner | Mô hình hoá LLM như một `Agent` có 2 mode (`edge` / `cloud`) chịu chi phí `C_net` và `latency` |
| **Vị trí Controller** | Tập trung tại Edge (`controller_node`) | Không cần theo dõi vị trí di chuyển của router (`ControllerState.location` đã bỏ) |
| **Mức tự trị Agent** | `M-ctrl` ở M1–M2, chuyển sang `M-auto` ở M3–M4 | Ở M1–M2 tách mode thành capability riêng nếu cần; từ M3 `Agent.choose_behavior` tự chọn mode theo `R_t` |
| **Chọn đường mạng `path p`** | Mặc định ít hop nhất (`Action.path = None`); A2 đổi đường khi link nghẽn | `Network.shortest_path` làm mặc định; A2 dùng label-setting để né link mất gói cao / trễ lớn |
| **Ràng buộc `B` và `D`** | Cứng trên mọi nhánh của policy | Mọi nhánh vượt `B` hoặc `D` bị cắt tỉa trong A2/A3/A4 |
| **Độ mới dữ liệu (AoI)** | Suy giảm hàm mũ tiến dần về phân bố đều | Quan sát quá hạn mất dần trọng số trong `Belief`, khiến `Required(x_t)` kích hoạt hỏi lại |
| **Kích thước message `size(m)`** | Ước lượng theo loại dữ liệu + header cố định | Khai báo trực tiếp `request_bytes` và `response_bytes` trên từng `Behavior` trong YAML |
| **Tài nguyên động `R_t`** | Tiến trình Markov (`markov_battery`) | Cài đặt lớp con của `ResourceProcess` mô phỏng hao pin có nhiễu và biến động mất gói link |
| **Rời rạc hoá Belief (A3)** | `Belief.key(precision=3)` | Dùng cho memoization trên AND-OR graph ở M3 (có thể hạ xuống `2` nếu cần tăng tốc) |

---

## 3. Luồng điều khiển một Episode (Control Loop)

Vòng lặp thực thi trong [runner.py](file:///D:/Hoc/Y3/261/dath/adaptive-iot-agent-composition/src/aac/sim/runner.py) tách biệt hoàn toàn **bước lập kế hoạch (`Composer`)**, **bước tương tác môi trường (`Environment`)**, và **bước cập nhật ngữ cảnh (`ControllerState`)**:

```mermaid
sequenceDiagram
    participant R as sim/runner.py
    participant C as Composer / Policy
    participant E as Environment (theta*, R_t)
    participant A as Agent (Behavior)
    participant S as ControllerState & Belief

    R->>C: plan(instance, state_0)
    C-->>R: policy

    loop While steps < max_steps
        R->>C: policy.next_action(state)
        alt action is None (STOP)
            C-->>R: None
            Note over R,S: Lấy best decision y = MAP(belief), đối chiếu y*(theta*), is_unsafe, B, D -> EpisodeResult
        else action = Action(agent_id, capability, path)
            C-->>R: Action
            R->>E: execute(action, state)
            E->>A: choose_behavior(capability, availability)
            A-->>E: Behavior sigma & sample o ~ O(. | theta*)
            E-->>R: (o, StepCost(c_net, latency, usage, retries))
            R->>S: cập nhật belief, history, sample_times, consumed, t, R_t
            R->>C: should_replan(instance, state)
            opt Replan == True (ví dụ A4 khi R_t hoặc AoI vượt ngưỡng)
                R->>C: plan(instance, state)
                C-->>R: updated policy
            end
        end
    end
```

---

## 4. Kiến trúc Module, Contract dữ liệu & Quan hệ giữa các thuật toán

### 4.1 Quan hệ kế thừa và tái sử dụng giữa các Composer

```mermaid
flowchart LR
    Base["algorithms/base.py - Composer & Policy"]

    subgraph Baselines["Baselines (RQ3 & Ablations)"]
        B0["static_sfc.py - B0: Static SFC"]
        B1["greedy.py - B1: Greedy Coverage"]
        B2["greedy.py - B2: Myopic VoI"]
        R0["(M1) R0: Rule-based"]
        R1["(M2) R1: Learning-based"]
    end

    subgraph Proposed["Proposed Algorithms"]
        A1["state_expanded_sp.py - A1: State-Expanded SP"]
        A2["budgeted_search.py - A2: Budgeted Label-Setting (RCSP)"]
        A3["adaptive_ao_star.py - A3: AO* on Belief (B3 if exact)"]
        A4["bounded_rollout.py - A4: Bounded Lookahead + Replan"]
    end

    Base --> B0
    Base --> B1
    Base --> B2
    Base --> R0
    Base --> R1
    Base --> A1
    Base --> A2
    Base --> A3
    Base --> A4

    A1 -.->|"state graph (v, S)"| A2
    A2 -->|"min_feasible_cost (prune B, D)"| A3
    A2 -->|"check B, D"| A4
    A3 -->|"admissible_heuristic"| A4
    B2 -.->|"optional leaf eval"| A4
```

### 4.2 Contract dữ liệu cốt lõi (`src/aac/`)

| Kiểu dữ liệu | Định nghĩa tại | Vai trò kiến trúc |
|---|---|---|
| `TaskSpec` | [capability.py](file:///D:/Hoc/Y3/261/dath/adaptive-iot-agent-composition/src/aac/model/capability.py) | Chứa $g, \Theta, P_0, Y, y^*, B, D, \rho, \varepsilon, \text{is\_unsafe}$ và `required_capabilities()` |
| `Agent` / `Behavior` | [agent.py](file:///D:/Hoc/Y3/261/dath/adaptive-iot-agent-composition/src/aac/model/agent.py) | Biểu diễn node cung cấp capability, kích thước gói tin, độ trễ, tiêu thụ và $O(o \mid \theta)$ |
| `ProblemInstance` | [base.py](file:///D:/Hoc/Y3/261/dath/adaptive-iot-agent-composition/src/aac/algorithms/base.py) | Gói toàn bộ dữ liệu bất biến của bài toán (`task`, `network`, `agents`, `resources`, `controller_node`) |
| `ControllerState` | [base.py](file:///D:/Hoc/Y3/261/dath/adaptive-iot-agent-composition/src/aac/algorithms/base.py) | Context $x_t$ gồm `belief`, `history`, `resources` ($R_t$), `sample_times` ($u_i$), `consumed`, `t` |
| `Action` | [base.py](file:///D:/Hoc/Y3/261/dath/adaptive-iot-agent-composition/src/aac/algorithms/base.py) | Quyết định routing $a_t = (i, c, p)$; `path=None` tương ứng path ít hop nhất |
| `StepCost` | [base.py](file:///D:/Hoc/Y3/261/dath/adaptive-iot-agent-composition/src/aac/algorithms/base.py) | Chi phí từng bước do `Environment.execute` tính: `c_net`, `latency`, `usage`, `retries` |
| `EpisodeResult` | [runner.py](file:///D:/Hoc/Y3/261/dath/adaptive-iot-agent-composition/src/aac/sim/runner.py) | Đầu ra thô của 1 episode để `eval/metrics.py` tính TSR và $C_{\text{net}}$ trung bình |

---

## 5. Ánh xạ kiến trúc vào Scenario chính C1 (Báo cháy thật vs báo động giả)

Với lựa chọn **C1**, kiến trúc phân tầng chi phí – độ tin cậy được hiện thực hoá tự nhiên qua 3 nhóm agent từ rẻ đến đắt:

- **Không gian trạng thái $\Theta$:** `{fire, cooking, steam, sensor_fault}` (có thể mở rộng thêm biến ngữ cảnh như thời gian/hoạt động).
- **Hành động cuối $Y$:** `{alarm, ignore}`.
- **Hành động nguy hiểm (`is_unsafe`):** `ignore` khi $\theta = \text{fire}$ (bỏ sót cháy thật), bị khống chế bởi ngưỡng chặt $\varepsilon = 0.001$.
- **Phân tầng Agent & Capability:**

| Tầng chi phí | Nhóm Agent / Capability | Vai trò trong kiến trúc thích nghi |
|---|---|---|
| **Tầng 1 — Rẻ, gần Edge** | Cảm biến khói, nhiệt độ (tốc độ tăng), độ ẩm phòng tắm, smart plug bếp, motion bếp (`sense.*`) | Gọi trước với $C_{\text{net}}$ rất nhỏ; các ca rõ ràng (không có khói, hoặc hơi nước phòng tắm rõ rệt) đạt $\rho$ và dừng sớm |
| **Tầng 2 — Trung bình** | Cảm biến CO/gas đa kênh hoặc mode `precise` | Gọi khi tầng 1 còn mơ hồ (ví dụ có khói nhưng nhiệt độ tăng chậm) |
| **Tầng 3 — Đắt, tốn băng thông / nhiều hop** | Camera (`vision.camera`), LLM edge/cloud (`reason.situation`) | Chỉ được router gọi khi các sensor rẻ cho bằng chứng mâu thuẫn (ví dụ: khói cao + plug bếp đang bật + có người ở bếp) và VoI đủ bù $C_{\text{net}}$ |

> **Lưu ý từ §9:** Nếu bạn muốn mở rộng `UnsafeAction` sang cả lỗi trung gian (ví dụ chọn nhầm agent đang cạn pin/lỗi hoặc xử lý sai output) ngoài hành động cuối $y$, cần thêm cờ kiểm tra ở `StepCost` / `EpisodeResult` trước khi cài đặt `metrics.py`.

---

## 6. Các mảnh ghép cần bổ sung trong `src/aac/` theo Milestone

| Thành phần | Trạng thái hiện tại | Việc cần làm & Milestone |
|---|---|---|
| **Config & Generator cho C1** | Chưa có file YAML cho C1 | Tạo `experiments/configs/fire_detection.yaml` và hàm dựng trong [scenario.py](file:///D:/Hoc/Y3/261/dath/adaptive-iot-agent-composition/src/aac/sim/scenario.py) (**M1**) |
| **Baseline `R0` (Rule-based)** | Chưa có file module | Thêm `src/aac/algorithms/rule_based.py` (cài `Composer` + thêm vào `MODULES` ở [test_smoke.py](file:///D:/Hoc/Y3/261/dath/adaptive-iot-agent-composition/tests/test_smoke.py)) (**M1**) |
| **Tiến trình tài nguyên `markov_battery`** | Mới có abstract class `ResourceProcess` | Cài lớp con `MarkovBatteryProcess` trong [resources.py](file:///D:/Hoc/Y3/261/dath/adaptive-iot-agent-composition/src/aac/model/resources.py) (**M1**) |
| **Baseline `R1` (Learning-based)** | Chưa có file module | Thêm `src/aac/algorithms/learning_based.py` (train classifier/tree trên dữ liệu simulator) (**M2**) |
| **AoI decay trong `Belief`** | `Belief` chưa nhận `sample_times`/`t` | Bổ sung cơ chế suy giảm hàm mũ theo AoI khi tính/cập nhật belief và trong `TaskSpec.required_capabilities` (**M3**) |
| **LLM Reasoning Agent (`L1`)** | Mới có đặc tả trong `ROADMAP §5` | Dùng `Agent` + 2 `Behavior` (`edge` / `cloud`), hiệu chỉnh bảng accuracy/latency/bytes từ lời gọi LLM thật (**M2–M3**) |
| **Tầng Hardware Adapter** | Chưa có (chủ đích để sau simulation) | Tách interface `AgentTransport` khỏi `Environment.execute` để cắm thiết bị thật qua MQTT/CoAP/HTTP (**M6**) |
