# ROADMAP: Adaptive IoT Agent Composition

> Đây là file định hướng và là nguồn tham chiếu chính cho skeleton trong `src/aac/`. File gồm: bài toán, mô hình, hướng thuật toán, thực nghiệm, lộ trình và các câu hỏi còn mở. Khi có quyết định mới thì cập nhật file này trước, sau đó mới sửa code.
>
> Trạng thái: **M0 (skeleton)**. Tạo ngày 2026-11-22. Cập nhật cùng ngày theo góp ý của GVHD (mục 0), theo mục tiêu nghiên cứu và metric mới (mục 1), và theo mô hình hình thức mới (mục 3). Interface trong `src/aac/` và config S1 đã đổi theo mô hình mới nhưng chưa có logic, xem §3.7.
>
> Bản giải thích đơn giản cho người chưa biết về đề tài: [explanation.md](explanation.md).

---

## 0. Góp ý của GVHD và hệ quả

| # | Góp ý | Hệ quả cho đề tài | Sửa ở |
|---|---|---|---|
| G1 | Làm simulation trước. Hardware làm sau, dùng thiết bị Dat đang giữ | M1–M5 chỉ chạy trên simulator. Hardware tách thành M6 | §7 |
| G2 | Chọn scenario mà rule-based thông thường làm chưa tốt. Nhóm tự đề xuất | Smart irrigation chỉ còn là ví dụ minh hoạ. Cần chọn scenario chính theo tiêu chí | §4.1, §9 |
| G3 | Mục tiêu là chứng minh agentic IoT tốt hơn cách hiện tại (rule-based) hoặc ML | Baseline chính là static (B0), reactive / rule-based (R0) và learning-based (R1), khớp với RQ3 | §1, §5, §6 |
| G4 | Không phải lúc nào cũng tốt hơn, nên phải phân tích và chọn scenario phù hợp | Thực nghiệm phải chỉ ra cả vùng thắng lẫn vùng thua (H4) | §4.1, §6 |
| G5 | LLM tập trung vào reasoning, giúp phân tích tình trạng smart home chính xác hơn hoặc nhanh hơn. Chỉ chọn 1–2 metric để tối ưu | LLM là thành phần reasoning, không làm planner. **Đã chốt 2 metric: Orchestration Cost và Task Success Rate** (§1) | §3.3, §5, §6 |

**Cách nhóm hiểu "agentic IoT" (cần xác nhận với thầy).** Hệ thống gồm:
- các IoT agent tự trị (agent-native);
- một router chọn hỏi agent nào và qua đường mạng nào, dựa vào intent của task và các quan sát đã có (A3/A4);
- một LLM reasoning, chỉ được gọi khi bằng chứng còn mơ hồ.

**Claim phải đặt cho đúng.** Không claim thắng mọi baseline ở cả hai metric. Claim là **trade-off giữa Orchestration Cost và TSR tốt hơn** (RQ3):
- so với static chaining và ML dùng mọi sensor: TSR tương đương nhưng cost thấp hơn, vì ca dễ thì dừng sớm và dữ liệu còn mới thì dùng lại;
- so với rule-based: TSR cao hơn ở ca mơ hồ hoặc khi tài nguyên biến động, với cost chấp nhận được. Ở tình huống đơn giản, rule-based có thể vừa rẻ hơn vừa đúng (H4).

---

## 1. Bài toán, mục tiêu và câu hỏi nghiên cứu

Đề tài chuyển giao ý tưởng từ **Service Function Chaining (SFC)**, **shortest-path routing** và **constrained optimization** sang bài toán chọn và ghép các IoT agent tự trị.

**Mục tiêu nghiên cứu.** *To design an intent-aware and context-adaptive service composition mechanism for agent-native IoT networks that minimizes orchestration overhead while maintaining reliable task completion under dynamic environmental and resource constraints.*

| Cụm từ trong mục tiêu | Nghĩa trong đề tài | Ở đâu |
|---|---|---|
| intent-aware | Composition dựa trên goal `g` của task, không dựa trên một chuỗi dịch vụ cho trước | §3.1 |
| context-adaptive | Bước sau phụ thuộc context `x_t`: belief, lịch sử quan sát, tài nguyên mạng và độ mới của dữ liệu | §3.2 |
| agent-native IoT network | Agent tự trị. Router chỉ yêu cầu capability, agent tự chọn cách làm | §3.5 |
| orchestration overhead | Chi phí truyền thông `C_net` (byte × số link) | §3.3 |
| reliable task completion | `P(TaskSuccess) ≥ ρ` | §3.3 |
| dynamic environmental and resource constraints | Môi trường thay đổi nên dữ liệu cũ dần; tài nguyên `R_t` thay đổi theo thời gian | §3.2 |

**Metric (đã chốt, theo G5).**
1. **Task Success Rate (TSR)** là metric chất lượng chính, đóng vai trò ràng buộc `≥ ρ`.
2. **Orchestration Cost** đo bằng `C_net` (§3.3), là đại lượng cần tối thiểu dưới ràng buộc TSR.

Khi thực nghiệm, luôn báo cáo cả hai metric trên cùng một tập task.

So với SFC thông thường, bài toán có ba điểm khác:
1. Một agent có thể **tự chọn giữa nhiều mode**. Các mode khác nhau về chi phí và độ chính xác.
2. **Quan sát ở bước trước có thể thay đổi capability cần dùng ở bước sau.** Ví dụ: nếu cảm biến mưa xác nhận mưa lớn thì không cần hỏi tiếp cảm biến độ ẩm. Nếu chưa đủ chắc thì router mới gọi thêm một nhóm sensor khác.
3. **Dữ liệu có hạn dùng.** Quan sát còn mới thì dùng lại được mà không tốn message. Quan sát đã cũ thì có thể không còn đúng với môi trường hiện tại.

Vì vậy lời giải là một **policy / contingent plan** (một cây quyết định), không phải một chuỗi cố định.

| RQ | Câu hỏi | Giả thuyết | Kiểm chứng |
|---|---|---|---|
| RQ1 | How can autonomous IoT agents be dynamically composed based on task intent and intermediate observations? | Adaptive composition giảm các lời gọi service không cần thiết so với static chaining | H1: A3/A4 so với B0 (§6) |
| RQ2 | How can routing decisions account for information freshness, uncertainty, and resource constraints? | Routing có xét freshness và uncertainty cải thiện hiệu quả điều phối trong môi trường động | H2: so với các bản ablation bỏ AoI, bỏ uncertainty, bỏ `R_t` (§6) |
| RQ3 | How does the proposed approach compare with static, reactive, and learning-based composition strategies? | Phương pháp đề xuất đạt trade-off tốt hơn giữa chi phí và tỷ lệ hoàn thành tác vụ trong những điều kiện được khảo sát | H3, H4: so với B0, R0, R1 (§6) |

**Câu hỏi phụ về thuật toán** (không phải RQ chính, dùng để biện luận cho A3/A4):
- Thuật toán exact (A2, A3) chịu được tới quy mô nào? (H5)
- Bounded search (A4) có optimality gap bao nhiêu so với exact (B3), và có đủ nhanh cho real-time không? (H6)

**Đóng góp dự kiến (nháp):**
- **C1. Formulation.** Mô hình hoá intent-aware, context-adaptive composition thành bài toán tối thiểu `E[C_net]` dưới ràng buộc TSR, trên đồ thị trạng thái mở rộng theo belief (AND-OR graph), như một tổng quát hoá của SFC. Mô hình có xét độ mới của thông tin (AoI).
- **C2. Thuật toán.** Một thuật toán exact có ràng buộc budget và deadline (A2 và A3), và một heuristic bounded search (A4) có replanning khi tài nguyên hoặc độ mới của dữ liệu thay đổi. Router cũng quyết định khi nào đáng gọi LLM reasoning (§5).
- **C3. Đánh giá.** Simulator và benchmark trên scenario chính (§4.1), so sánh với static, reactive (rule-based) và learning-based, kèm phân tích các vùng mà phương pháp đề xuất không thắng.

---

## 2. So sánh SFC với Adaptive Agent Composition

| Chiều so sánh | SFC truyền thống | Đề tài này |
|---|---|---|
| Đơn vị chức năng | VNF, mỗi VNF làm một chức năng cố định | Agent tự trị có nhiều mode, mỗi mode có chi phí và độ chính xác khác nhau |
| Yêu cầu | Chuỗi VNF có thứ tự cho trước | Goal `g` (intent) của task. Không cho trước cần capability nào, theo thứ tự nào |
| Cấu trúc lời giải | Một path (placement + routing) | Policy / contingent plan (cây quyết định) |
| Thông tin | Tất định: output của VNF không làm đổi chuỗi | Outcome quan sát ngẫu nhiên và có thể đã cũ, làm đổi capability cần ở bước sau |
| Tài nguyên | Thường coi là tĩnh trong một lần đặt | Động: pin, tải và băng thông (`R_t`) thay đổi theo thời gian |
| Mục tiêu | Thường là tối thiểu chi phí tài nguyên hoặc latency của chuỗi | Tối thiểu `E[C_net]` (byte × link), với ràng buộc TSR, an toàn, budget và deadline |
| Điều kiện dừng | Đi hết chuỗi | Đủ chắc để quyết định (`conf ≥ ρ`) và đủ an toàn |
| Phần kế thừa được | | Shortest path để routing giữa các agent, RCSP cho budget và deadline, layered graph để mở rộng trạng thái |

**Liên hệ quan trọng.** Trong SFC, layered graph có mỗi lớp ứng với "đã xử lý xong k VNF". Đây chính là một state-expanded graph. Ở đề tài này, mỗi lớp được thay bằng **context** (belief, lịch sử, tài nguyên), và cạnh được thay bằng cặp AND/OR để biểu diễn outcome ngẫu nhiên.

---

## 3. Mô hình hình thức (bản nháp)

Tên trong ngoặc là vị trí tương ứng trong code. Một số ký hiệu cũ đã đổi tên để không trùng với ký hiệu mới. Bảng đối chiếu ở §3.7.

### 3.1 Thành phần
- **Mạng** `G = (V, E)`. Mỗi link có latency, bandwidth và độ tin cậy (xác suất mất gói), có thể thay đổi theo thời gian. Path `p` là một dãy link, và `|p|` là số link của nó. Giả định hiện tại: router đặt ở controller node, nên mọi request đi từ đó (§9). (`model/network.py: Network.shortest_path, Network.path_latency`)
- **Capability**: một tập hữu hạn `𝒦`, phần tử là `c`. Ví dụ: `sense.rain`, `reason.situation`. (`model/capability.py: Capability`)
- **Task** `T = (g, 𝒞, B, D)`. (`model/capability.py: TaskSpec`, các field `goal`, `budget`, `deadline`, `rho`, `epsilon`, `is_unsafe`)
  - `g`: goal cần đạt (intent). Trong mô hình, goal được cụ thể hoá thành:
    - tập trạng thái ẩn `Θ` của môi trường, với prior `P0`;
    - tập hành động cuối `Y`;
    - quy tắc đúng `y*: Θ → Y`.

    Task thành công khi hành động cuối đúng với trạng thái thật.
  - `𝒞`: các điều kiện và ràng buộc cần thoả. Gồm ngưỡng TSR `ρ`, ngưỡng an toàn `ε` (§3.3), và các hành động không an toàn ứng với từng trạng thái.
  - `B`: resource budget (năng lượng, băng thông...).
  - `D`: deadline.
- **Agent** `i ∈ 𝒜` đặt tại node `v_i ∈ V` và cung cấp một số capability. Với mỗi capability `c`, agent có một hoặc nhiều mode `σ`. Mỗi mode có:
  - kích thước request và response (byte), dùng để tính `C_net`;
  - mức tiêu tốn tài nguyên (năng lượng, compute) và thời gian xử lý;
  - observation model `O_{i,c,σ}(o | θ) = P(o | θ)`.

  (`model/agent.py: Agent`. Mode là `Behavior`, với các field `request_bytes`, `response_bytes`, `latency`, `usage`, `observation_model`)
- **LLM** cũng là một agent, có capability `reason.situation`. LLM được gọi qua mạng nên cũng tốn `C_net` (§5).
- **Tài nguyên.** `R_t` là trạng thái tài nguyên mạng tại thời điểm t: pin và tải của từng agent, băng thông và độ tin cậy của từng link. Agent hoặc link không đủ tài nguyên thì không dùng được ở thời điểm đó. (`model/resources.py`: `R_t` là `ResourceSnapshot`, do `ResourceProcess.snapshot(t)` trả về. `ResourceVector` gồm năng lượng và compute)

### 3.2 Context, routing decision, transition
- **Context** `x_t = (b_t, H_t, R_t)`, trong đó: (`algorithms/base.py: ControllerState`, các field `belief`, `history`, `resources`. Thêm `consumed` và `t` để kiểm tra `B` và `D`)
  - `b_t ∈ Δ(Θ)`: belief về trạng thái môi trường;
  - `H_t`: lịch sử quan sát và các capability đã thực thi, kèm thời điểm của từng quan sát;
  - `R_t`: trạng thái tài nguyên mạng hiện tại.
- **Độ mới của dữ liệu.** Cảm biến có thể trả về thông tin không chính xác hoặc đã cũ. Độ mới được đo bằng Age of Information: `AoI_i(t) = t − u_i`, với `u_i` là thời điểm tạo mẫu dữ liệu gần nhất của nguồn `i` mà router đã nhận. (`ControllerState.sample_times`, `ControllerState.aoi`)
  - **Mô hình đề xuất** (chờ chốt ở §9): trạng thái môi trường có thể đổi theo thời gian, nên quan sát càng cũ thì càng ít giá trị. Khi `AoI` lớn, observation model của quan sát đó tiến dần về phân bố đều, tức là không còn mang thông tin.
  - **Hệ quả.** Dùng lại quan sát còn mới thì không tốn message. Hỏi lại thì tốn `C_net` nhưng có dữ liệu mới. Router phải cân nhắc trade-off này (RQ2).
- **Routing decision.** Tại mỗi bước, router chọn `a_t = (i, c, p)`. Trong đó `i` là agent được chọn, `c` là capability cần gọi, và `p` là network path để truy cập agent. Router cũng có thể chọn `STOP(y)`, tức là dừng và thực hiện hành động cuối `y`. (`Action(agent_id, capability, path)`, với `path = None` nghĩa là path ít hop nhất. Policy trả về `None` thay cho action nghĩa là dừng)
- **Transition.** Agent trả về observation `o_{t+1}`, rồi context được cập nhật thành `x_{t+1} = F(x_t, a_t, o_{t+1})`. Cụ thể:
  - belief: `b_{t+1}(θ) ∝ b_t(θ) · O(o_{t+1} | θ)`. Xác suất ra mỗi outcome là `P(o | b_t, a_t) = Σ_θ b_t(θ) O(o | θ)`. (`Belief.update`, `Belief.predictive`)
  - lịch sử: thêm `(a_t, o_{t+1}, t+1)` vào `H_t`;
  - tài nguyên: `R_{t+1}` tính theo tiêu tốn của bước vừa rồi và theo diễn biến của mạng.

  Sau đó router có thể thay đổi tập capability cần thực thi (§3.4).
- **Dừng** khi đủ chắc và đủ an toàn:
  - độ tin cậy ở mức quyết định: `conf(b) = max_y Σ_{θ: y*(θ)=y} b(θ) ≥ ρ` (`Belief.decision_confidence`, `should_stop`);
  - và xác suất hành động `y` được chọn là không an toàn: `Σ_{θ: y không an toàn khi θ} b(θ) ≤ ε` (`Belief.unsafe_probability`).

### 3.3 Mục tiêu và mô hình chi phí
```
min_π  E[ C_net(T; π) ]
s.t.   P(TaskSuccess | π)  ≥ ρ
       P(UnsafeAction | π) ≤ ε
       ResourceUsage       ≤ B
       TaskLatency         ≤ D
```
Trong đó `π` là chính sách routing và composition.

**Chi phí truyền thông (Orchestration Cost):**
```
C_net(T) = Σ_{m ∈ M_T} size(m) · |p_m|
```
Ở đây `M_T` là tập message truyền qua mạng để thực hiện task, còn `|p_m|` là số link mà message `m` đi qua. Công thức đo byte-link communication cost, gồm discovery, request tới agent, response, retry và các lần gọi LLM qua mạng.

**TSR là metric chất lượng chính. `C_net` là đại lượng tối ưu dưới ràng buộc TSR.**

Ghi chú:
- Trong code, mỗi lần gọi trả về một `StepCost` (`c_net`, `latency`, `usage`, `retries`), và `EpisodeResult` cộng dồn các giá trị này cho cả episode.
- Khi đo TSR trong thực nghiệm, episode trễ hạn `D` hoặc vượt budget `B` được tính là thất bại (đề xuất, chờ chốt ở §9).
- `ResourceUsage ≤ B` và `TaskLatency ≤ D` là ràng buộc cứng trên mọi nhánh của policy. Các biến thể (§9): chance constraint, hoặc dạng Lagrangian `E[C_net] + λ·P(fail)`.
- Link mất gói thì phải retry, và retry cộng thêm vào `C_net`. Vì vậy path ít hop nhất chưa chắc là path có `C_net` kỳ vọng nhỏ nhất.

### 3.4 "Capability cần ở bước sau" là một hàm của context
`Required(x_t) = { c ∈ 𝒦 : có agent i và mode σ cung cấp c mà quan sát mới từ đó còn có thể làm đổi quyết định }`. Nói cách khác, VoI của lần gọi đó dương. Capability đã có quan sát còn mới (AoI nhỏ) thì có thể không cần gọi lại. (`TaskSpec.required_capabilities(belief, agents)`)

- **Ví dụ mưa lớn.** Sau khi cảm biến mưa báo mưa lớn, belief dồn vào các trạng thái `{heavy, *}`. Hành động "không tưới" đạt ngưỡng `ρ`, nên `Required(x_t) = ∅` và không cần gọi soil moisture.
- **Ví dụ chưa chắc.** Nếu belief chưa đạt ngưỡng thì `Required(x_t)` vẫn chứa `sense.soil_moisture` và `forecast.weather`, nên router gọi thêm nhóm sensor khác.
- **Ví dụ dữ liệu cũ.** Dự báo thời tiết lấy 10 phút trước vẫn dùng được, nên không phải gọi `weather_api` lần nữa. Nếu lấy từ 3 giờ trước thì coi như đã cũ, và `forecast.weather` quay lại `Required`.

### 3.5 Mức độ tự trị của agent
- Routing decision `a_t = (i, c, p)` chỉ chọn capability, không chọn mode. Điều này khớp với **(M-auto)**: router yêu cầu capability `c` từ agent `i`, và agent tự chọn mode `σ` theo local policy `P(σ | i, c, R_t)`. Ví dụ: pin yếu thì chọn mode `quick`. Lựa chọn này thêm một chance node trước khi có outcome. Đây là cách hiểu sát với "agent-native".
- **(M-ctrl)** là trường hợp đặc biệt: mỗi mode được công bố như một capability riêng (ví dụ `sense.rain.quick` và `sense.rain.precise`), và router chọn trực tiếp. Cách này dễ cài đặt hơn, có thể dùng ở M1–M3 (chờ chốt ở §9).

### 3.6 Tính chất cần chứng minh hoặc kiểm tra
- Trường hợp tất định (mỗi lần gọi chỉ có một outcome) với ràng buộc `B` và `D` quy về RCSP: tìm đường có `C_net` nhỏ nhất với ràng buộc tài nguyên. RCSP là NP-hard theo nghĩa yếu, nên A2 có độ phức tạp pseudo-polynomial. *[cần kiểm chứng]*
- Bài toán adaptive tổng quát chứa optimal decision tree nên là NP-hard. Điều này giải thích vì sao cần heuristic hoặc bounded search. *[cần kiểm chứng]*
- Khi quan sát noiseless hoặc có cấu trúc phù hợp, có thể liên hệ với adaptive submodularity: greedy (B2/EC²) có bound dạng log. *[cần kiểm chứng]*
- Khi môi trường không đổi trong một episode, AoI không ảnh hưởng gì và mô hình quay về trường hợp không xét freshness. Đây là ablation tự nhiên cho RQ2.

### 3.7 Đối chiếu ký hiệu: mới, cũ và code
Interface trong `src/aac/` đã đổi theo mô hình mới, cùng với config S1 (§4.2). Thân hàm vẫn là `NotImplementedError`; logic làm từ M1. Bảng này ghi ký hiệu nào đã đổi và tên tương ứng trong code.

| Khái niệm | Ký hiệu mới | Ký hiệu cũ | Trong code |
|---|---|---|---|
| Task | `T = (g, 𝒞, B, D)` | `τ = (H, P0, D, π*, δ)` | `TaskSpec(name, goal, hypotheses, prior, decisions, correct_decision, budget, deadline, rho, epsilon, is_unsafe, relevant_capabilities)` |
| Trạng thái ẩn của môi trường | `Θ`, `θ` | `H`, `h` | Giữ tên `TaskSpec.hypotheses`, `Hypothesis` |
| Hành động cuối | `Y`, `y*(θ)` | `D`, `π*(h)` | Giữ tên `decisions`, `correct_decision` |
| Ngưỡng thành công | `ρ` | `1−δ` | `TaskSpec.rho` |
| Ngưỡng an toàn | `ε` | (chưa có) | `TaskSpec.epsilon`, `TaskSpec.is_unsafe`, `Belief.unsafe_probability` |
| Budget, deadline | `B`, `D` | `B` (latency nằm trong `B`) | `TaskSpec.budget`, `TaskSpec.deadline` (trước đây ở `ProblemInstance.budget`) |
| Tài nguyên đã dùng | `ResourceUsage` | `ρ` | `ControllerState.consumed`, `EpisodeResult.consumed` |
| Capability | `𝒦`, `c` | `C`, `c` | `Capability` |
| Agent | `i ∈ 𝒜`, node `v_i` | `a ∈ A`, node `v_a` | `Agent` |
| Mode của agent | `σ` | behavior `m` | `Behavior(name, capability, request_bytes, response_bytes, latency, usage, observation_model)` |
| Context | `x_t = (b_t, H_t, R_t)` | `s = (v, b, ρ, t)` | `ControllerState(belief, history, resources, sample_times, consumed, t)` và `aoi()` |
| Tài nguyên mạng | `R_t` | `r_t(a)` | `ResourceSnapshot(agents, link_loss)`, do `ResourceProcess.snapshot(t)` trả về |
| Routing decision | `a_t = (i, c, p)` | `(a, m)` | `Action(agent_id, capability, path)` |
| Path | `p`, `\|p\|` | `d(u, v)` | `Network.shortest_path`, `Network.path_latency`. Số link là `len(path) − 1` |
| Chi phí một lần gọi | `size(m)·\|p_m\|` | `w·κ + d(v, v_a)` | `StepCost(c_net, latency, usage, retries)` |
| Hệ số dominance xấp xỉ (A2) | `η` | `ε` | Giữ tên tham số `eps` |
| Metric | TSR, `C_net` | success rate, `E[cost]` | `EpisodeResult(correct, unsafe, c_net, latency, consumed, budget_violated, deadline_violated, retries, ...)` |

**Quyết định khi sửa code (nhóm xem lại):**
- **Bỏ `ControllerState.location`** (node của agent vừa gọi). Với router tập trung ở controller node (giả định hiện tại, §9), mọi request đều đi từ đó, nên không cần theo dõi vị trí. Nếu chuyển sang chuỗi agent-tới-agent hoặc controller phân tán thì phải thêm lại.
- **`ResourceVector` chỉ còn năng lượng và compute.** Latency không còn là tài nguyên: nó được cộng vào `t` và so với deadline `D`.
- **Bỏ `cost_weights`** (trọng số để scalarize chi phí), vì mục tiêu giờ chỉ còn `C_net`.
- **Không chốt câu hỏi mở nào trong §9:**
  - `Action.path = None` dùng path ít hop nhất, nhưng vẫn cho phép truyền path tường minh;
  - cả M-auto lẫn M-ctrl đều biểu diễn được (§3.5);
  - `EpisodeResult` lưu riêng `correct`, `budget_violated` và `deadline_violated`, nên vẫn chọn được định nghĩa TSR sau.

---

## 4. Scenario

### 4.1 Chọn scenario chính (theo G2, G4)

Scenario chính phải là trường hợp rule-based làm chưa tốt, và nhóm phải giải thích được vì sao. Smart irrigation (§4.2) được giữ làm ví dụ minh hoạ và để viết unit test. Nó chưa chắc là scenario chính, vì luật "tưới khi đất khô và không mưa" đã khá tốt nếu sensor tin cậy.

**Tiêu chí: chỗ rule-based hoặc ML yếu, và phương pháp đề xuất có thể thắng**

| Mã | Tiêu chí | Vì sao rule-based / ML yếu | Phương pháp đề xuất giúp gì |
|---|---|---|---|
| K1 | Bằng chứng mơ hồ hoặc mâu thuẫn | Một ngưỡng trên một sensor dễ báo sai | Hỏi thêm agent khi chưa chắc (VoI > 0). LLM tổng hợp các bằng chứng |
| K2 | Quyết định phụ thuộc ngữ cảnh (giờ, thói quen, lịch, dự báo dạng text) | Số luật tăng theo tổ hợp, khó viết đủ | LLM reasoning dùng ngữ cảnh và common sense |
| K3 | Tài nguyên động: sensor offline, pin yếu, link nghẽn | Luật gắn cứng với từng sensor. ML bị thiếu feature | Chọn agent hoặc path thay thế, replan (A4) |
| K4 | Hỏi agent tốn nhiều message: dữ liệu lớn (ảnh camera), nguồn ở xa nhiều hop, LLM trên cloud | Hỏi hết thì tốn, hỏi ít thì dễ sai | Chỉ hỏi khi cần, dừng sớm ở ca dễ |
| K5 | Môi trường đổi nhanh, dữ liệu nhanh cũ | Luật dùng giá trị gần nhất bất kể đã cũ hay chưa, hoặc poll định kỳ nên tốn message | Xét AoI: dữ liệu còn mới thì dùng lại, đã cũ thì hỏi lại |
| K6 | Ít dữ liệu gán nhãn, sự kiện hiếm | ML khó học | Không cần train. LLM có sẵn kiến thức chung |
| K7 | Khả thi | | Mô phỏng được, và sau này chạy được trên thiết bị Dat đang giữ |

**Khi nào phương pháp đề xuất khó thắng** (phải phân tích theo G4):
- một sensor tin cậy là đủ để quyết định;
- môi trường đổi chậm và mạng ổn định, nên chuỗi cố định cũng ít tốn;
- deadline ngắn hơn latency của LLM (cỡ trăm ms đến vài giây);
- dữ liệu train nhiều, phân phối ổn định và luôn đủ sensor, nên ML rất mạnh;
- tình huống an toàn cần luật đơn giản, kiểm định được.

**Ứng viên** (đánh giá sơ bộ, chờ nhóm chốt):

| Ứng viên | Θ (trạng thái ẩn) | Sensor / agent | Rule-based sai ở đâu | Điểm mạnh | Rủi ro |
|---|---|---|---|---|---|
| C1. Báo cháy: cháy thật hay nấu ăn / hơi nước | {cháy, nấu ăn, hơi nước, nhiễu sensor} | khói, nhiệt độ (tốc độ tăng), gas/CO, smart plug bếp, motion bếp, độ ẩm phòng tắm, camera | Ngưỡng khói báo động giả khi nấu ăn hoặc tắm | K1, K2, K6 rõ. TaskSuccess dễ định nghĩa. Bỏ sót cháy thật là UnsafeAction tự nhiên. Camera và LLM tốn message nên chỉ gọi khi mơ hồ (K4) | Hệ thống không được làm giảm khả năng báo cháy thật. Khó thử cháy thật trên hardware |
| C2. Phát hiện có người trong phòng (đèn, điều hoà) | {vắng, có người hoạt động, có người ngồi yên/ngủ} | PIR, cảm biến cửa, smart plug (TV/PC), CO2, độ ồn, Wi-Fi điện thoại, camera | PIR không thấy người ngồi yên nên tắt đèn sai | Dễ làm hardware. K1, K3, K4, K5 rõ | ML làm tốt nếu đủ dữ liệu và đủ sensor, nên khó thắng ML về TSR |
| C3. Phát hiện bất thường khi người già ở một mình (ngã, bất động lâu) | {bình thường, ngủ, ngã, ...} | motion các phòng, cảm biến giường, cửa, smart plug, mic, camera | Ngưỡng bất động cố định báo sai hoặc báo trễ | K2, K4 (riêng tư), K6 rất rõ | Khó có ground truth, khó thử trên hardware, nhạy cảm |
| C0. Smart irrigation (hiện tại) | §4.2 | §4.2 | Luật đơn giản đã khá tốt | Đã có config và ví dụ | K1, K2 yếu |

**Đã chốt:** C1 được chọn làm scenario chính cho mô phỏng (khớp nhất với G2):
- báo động giả là điểm yếu đã biết của rule-based;
- `UnsafeAction` (bỏ sót cháy thật) được định nghĩa tự nhiên trên hành động cuối `y`;
- camera và LLM tốn message, nên lợi ích của việc "chỉ hỏi khi cần" thấy rõ.

Smart irrigation (§4.2) được giữ làm ví dụ minh hoạ và unit test. C2 là phương án dự phòng nếu sau này chuyển sang thử nghiệm hardware (M6).

### 4.2 Ví dụ minh hoạ: smart irrigation

- **Trạng thái ẩn** `Θ = {heavy, light, none} × {dry, wet}`, gồm 6 trạng thái.
- **Hành động cuối** `Y = {irrigate, skip}`. Hành động đúng `y*(θ)` là `irrigate` khi và chỉ khi `soil = dry` và `rain ≠ heavy`.
- **Task.** Goal `g` là "tưới đúng lúc cần". Ví dụ về `𝒞`: `ρ = 0.95`, và tưới khi đang mưa lớn là hành động không an toàn (gây úng). `B` và `D` lấy từ config.

| Agent | Node | Mode | Capability | Chi phí message (định tính) | Observation model (định tính) |
|---|---|---|---|---|---|
| `rain_1` | edge-1 | `quick` | `sense.rain` | response nhỏ, 1 hop từ controller | phân biệt có/không mưa, hay nhầm heavy với light |
| `rain_1` | edge-1 | `precise` | `sense.rain` | response nhỏ, 1 hop, xử lý lâu hơn | phân biệt đủ 3 mức |
| `soil_1..3` | field-1..3 | `read` | `sense.soil_moisture` | response nhỏ, 2 hop. Mỗi sensor còn mức pin khác nhau | dry/wet có nhiễu |
| `weather_api` | cloud | `forecast` | `forecast.weather` | response vừa, đi qua Internet. Dữ liệu cập nhật theo chu kỳ nên có AoI | dự báo mức mưa |
| `camera_1` | edge-2 | `classify` | `vision.ground_wetness` | xử lý tại chỗ thì response nhỏ nhưng tốn compute; gửi ảnh đi xử lý thì response lớn | mặt đất ướt/khô, tương quan với cả mưa và đất |

Config `experiments/configs/smart_irrigation.yaml` đã có:
- kích thước message của từng mode;
- tỉ lệ mất gói của từng link;
- đường lên cloud gồm 3 link (edge-0 → gateway → isp → cloud), tổng latency vẫn 80 ms như trước.

Các số đều là bản nháp, sẽ hiệu chỉnh ở M1. Với path ít hop nhất từ controller, chi phí một lần gọi (chưa tính retry) như sau:

| Lần gọi | Số link | `C_net` (byte × link) | Latency (ms) |
|---|---|---|---|
| `rain_1.quick` / `rain_1.precise` | 1 | 48 | 20 / 50 |
| `soil_1..3.read` | 2 | 96 | 65–85 |
| `camera_1.classify` | 1 | 96 | 70 |
| `weather_api.forecast` | 3 | 6912 | 360 |

Một lần gọi dự báo trên cloud tốn gấp 70 đến 140 lần một lần đọc sensor. Vì vậy dùng lại dự báo còn mới (AoI nhỏ) giảm `C_net` rõ rệt. Mọi lần gọi đơn lẻ đều nằm trong deadline 500 ms.

**Contingent plan minh hoạ** (đích ở M3 là A3 sinh ra được cây dạng này):
```
rain_1.quick
├─ o=heavy   → conf(skip) ≥ ρ → STOP(skip)                 # mưa lớn: không hỏi độ ẩm
├─ o=none    → soil_1.read
│              ├─ o=dry → STOP(irrigate)
│              └─ o=wet → STOP(skip)
└─ o=unclear → rain_1.precise   (hoặc dùng lại dự báo nếu AoI còn nhỏ)
               └─ ...  → soil_2.read → ...                   # chưa chắc: gọi thêm nhóm sensor
```

**Tình huống tài nguyên động.**
- Pin của `soil_1` cạn giữa episode, nên `soil_1` không còn dùng được. Policy phải chuyển sang `soil_2`.
- Link edge-1 — field-1 bị nghẽn (mất gói cao), nên retry làm `C_net` tăng. Router chuyển sang `soil_3`, đi qua nhánh edge-2.

Đây là tiêu chí kiểm tra của M4.

**Tình huống dữ liệu cũ.** `weather_api` đã được gọi 10 phút trước, nên dùng lại kết quả và không tốn message. Nếu lần gọi đó đã cách 3 giờ, router phải chọn giữa gọi lại `weather_api` và hỏi sensor tại chỗ.

---

## 5. Hướng thuật toán

Ánh xạ 4 hướng ban đầu sang module:
- "State-expanded shortest path" là **A1**.
- "Budgeted graph search" là **A2**.
- "Adaptive service-chain composition" là **A3**.
- "Dynamic programming hoặc heuristic có bounded search" là **A4**.

Trong mọi thuật toán, chi phí của một lần gọi `(i, c, p)` là `C_net` kỳ vọng của lần gọi đó: (kích thước request + response) × `|p|`, cộng phần retry. Latency và tài nguyên tiêu tốn được theo dõi riêng để kiểm tra `D` và `B`.

### A1. State-expanded shortest path (`algorithms/state_expanded_sp.py`)
- **Ý tưởng.** Dùng relaxation tất định: bỏ qua outcome và chỉ đặt mục tiêu phủ `Required(x_0)`.
  - Mỗi node của đồ thị trạng thái là `(v, S ⊆ 𝒦)`.
  - Mỗi cạnh là một lần gọi `(i, c, p)`, thêm `c` vào `S`, với trọng số là `C_net` của lần gọi.
  - Chạy Dijkstra/A* từ `(v0, ∅)` đến một node bất kỳ có `S ⊇ Required`.
- **Độ phức tạp.** Khoảng `O(|V|·2^|𝒦|)` node. Chỉ khả thi khi `|𝒦|` nhỏ (dự kiến tối đa khoảng 15).
- **Ghi chú.** Với router tập trung (giả định hiện tại, §9), `v` luôn là controller node, nên thực chất A1 tìm trên `S`. `v` chỉ có ý nghĩa nếu chuyển sang chuỗi agent-tới-agent hoặc controller phân tán.
- **Vai trò.** Làm nền cho A2. Khi thứ tự bị cố định, A1 tương đương SFC nên là cầu nối với SFC.

### A2. Budgeted graph search (`algorithms/budgeted_search.py`)
- **Ý tưởng.** Giải RCSP bằng label-setting. Mỗi nhãn gồm `(state, C_net, latency, ResourceUsage)`.
  - Loại các nhãn bị Pareto-dominated.
  - Một nhãn chỉ khả thi nếu `latency ≤ D` và `ResourceUsage ≤ B`.
  - Dùng dominance xấp xỉ với hệ số `η` (gộp các nhãn rơi vào cùng ô `(1+η)`) để giới hạn số nhãn, đổi lại kết quả chỉ là xấp xỉ.
- **Độ phức tạp.** Pseudo-polynomial theo `B` và `D` khi rời rạc hoá. Với dominance xấp xỉ, số nhãn đa thức theo `1/η`. *[cần kiểm chứng]*
- **Vai trò.**
  - Chọn path `p`: path ít hop nhất có thể bị nghẽn hoặc trễ quá `D`.
  - Được A3 và A4 dùng lại để kiểm tra tính khả thi về budget và deadline, và để làm heuristic.

### A3. Adaptive service-chain composition (`algorithms/adaptive_ao_star.py`)
- **Ý tưởng.** Tìm kiếm trên AND-OR graph.
  - OR-node là context `x_t` và là nơi chọn action.
  - AND-node là action `(i, c, p)`. Các con của nó là outcome `o`, có trọng số `P(o | b_t, a_t)`.
  - Mục tiêu là tối thiểu `E[C_net]`. Lá là `STOP(y)` thoả điều kiện dừng ở §3.2.
  - Chạy AO* (hoặc LAO* nếu đồ thị có vòng) với heuristic admissible `h(x)`. Ví dụ: `C_net` nhỏ nhất của một lần gọi có thể đưa `conf` lên `≥ ρ` trong trường hợp tốt nhất, hoặc đơn giản là `h = 0`.
  - Cắt các nhánh vi phạm `B` hoặc `D` bằng A2.
  - Memoize theo `Belief.key()` (belief đã rời rạc hoá) cùng với AoI đã làm tròn.
- **Output.** Một `ContingentPlan`.
- **Độ phức tạp.** Tăng theo hàm mũ của độ sâu, nên chỉ khả thi cho instance nhỏ đến vừa.
- **Vai trò.** Khi `h` admissible và không rời rạc hoá belief, A3 cho lời giải tối ưu và được dùng làm **B3**.

### A4. Bounded DP / heuristic (`algorithms/bounded_rollout.py`)
- **Ý tưởng.**
  - Chạy expectimax giới hạn độ sâu `k`, giữ beam width `W` trên belief.
  - Giá trị ở lá được ước lượng bằng heuristic của A3 hoặc bằng rollout của B2.
  - Áp dụng receding horizon: chỉ thực thi action đầu tiên, quan sát, rồi lập kế hoạch lại.
  - Kích hoạt replan khi:
    - `R_t` thay đổi vượt ngưỡng (agent hết pin, link nghẽn);
    - AoI của một nguồn quan trọng vượt ngưỡng;
    - gặp observation có xác suất thấp.

    Cơ chế replan này giống arXiv:2607.12662.
- **Độ phức tạp.** Cỡ `(|A|·|M|·|O|)^k` trong trường hợp xấu, nhưng bị chặn bởi `W`.
- **Vai trò.** Dùng cho real-time và cho instance lớn.

### LLM reasoning (theo G5, cách tích hợp là đề xuất)
- **Vai trò.** Phân tích tình trạng: suy ra trạng thái ẩn `θ` từ các quan sát đã thu, nhất là khi bằng chứng mâu thuẫn hoặc cần ngữ cảnh.
- **LLM không làm gì.** LLM không chọn agent và không điều khiển thiết bị. Việc đó do router (A3/A4) làm, vì SimuHome cho thấy LLM agent làm kém ở workflow scheduling (§8.1).
- **Chi phí.** Prompt và response của LLM lớn hơn nhiều so với một số đo cảm biến. LLM trên cloud còn ở xa, tức là nhiều hop. Vì vậy mỗi lần gọi LLM tốn `C_net` đáng kể và router chỉ gọi khi đáng.

| Cách | Mô tả | Ưu | Nhược |
|---|---|---|---|
| **L1 (đề xuất)** | LLM là một agent có capability `reason.situation`, với 2 mode: model nhỏ ở edge (gần, rẻ, kém chính xác hơn) và model lớn trên cloud (xa, tốn, chính xác hơn). Input là các quan sát đã có, output là đánh giá trạng thái. Router chỉ gọi LLM khi VoI đủ bù `C_net` | Dùng lại nguyên khung agent, mode và cost ở §3. Ca dễ không tốn chi phí LLM | Output của LLM phụ thuộc các quan sát trước, không độc lập có điều kiện theo `θ` như sensor, nên phải mô hình hoá xấp xỉ |
| L2 | LLM thay bước cập nhật belief: mỗi bước đưa toàn bộ quan sát cho LLM để ra belief | Ý tưởng đơn giản | Gọi LLM ở mọi bước nên `C_net` và latency cao. Xác suất do LLM đưa ra thường calibrate kém |
| L3 | LLM chạy offline: từ mô tả thiết bị và luật nhà, sinh `Θ`, `y*` và observation model. Runtime dùng planner hình thức | Runtime rẻ | Không giúp phân tích tình trạng lúc chạy, xa ý G5 |

**Intent.** Trong simulation, goal `g` được cho ở dạng có cấu trúc. Mở rộng (tuỳ chọn): cho LLM dịch intent viết bằng ngôn ngữ tự nhiên thành task `T` (§9).

**Mô phỏng LLM (đề xuất).** Trong simulation, coi LLM như một bộ phân loại có nhiễu. Độ chính xác, latency và kích thước prompt/response được hiệu chỉnh từ một tập nhỏ lời gọi LLM thật trên mô tả tình huống dạng text. Thêm một thí nghiệm nhỏ có LLM thật trong vòng lặp để kiểm chứng.

### Baselines
RQ3 so sánh với ba nhóm chiến lược: **static (B0), reactive (R0) và learning-based (R1)**. B1–B3 dùng để phân tích thuật toán.

| ID | Nhóm | Module | Mô tả |
|---|---|---|---|
| B0 | Static | `static_sfc.py` | Static chaining kiểu SFC: chọn trước tập agent phủ toàn bộ capability liên quan với chi phí nhỏ nhất (set cover + routing), rồi gọi hết bất kể observation |
| R0 | Reactive | chưa có (M1) | Rule-based: luật if-then theo sự kiện, với ngưỡng cố định trên một tập sensor cố định (kiểu automation của Home Assistant). Thường subscribe hoặc poll sensor định kỳ, nên vẫn tốn message cả khi không cần. Để so sánh công bằng, ngưỡng được tinh chỉnh trên cùng tập dữ liệu train với R1 |
| R1 | Learning-based | chưa có (M2) | Bộ phân loại (decision tree, random forest) train offline trên dữ liệu sinh từ simulator, mỗi lần quyết định dùng mọi sensor. Biến thể tuỳ chọn: policy học bằng RL để chọn agent cần hỏi. Lưu ý: decision tree học được cũng là một contingent plan, nhưng là plan tĩnh: không tính `C_net`, không xét AoI, không thích nghi khi sensor offline và cần dữ liệu gán nhãn |
| B1 | Phân tích | `greedy.py: GreedyCoverageComposer` | Mỗi bước chọn lần gọi có tỉ lệ capability mới trên `C_net` lớn nhất, dừng theo `should_stop`. Không xét uncertainty, nên cũng là ablation cho RQ2 |
| B2 | Phân tích | `greedy.py: MyopicVoIComposer` | Mỗi bước chọn lần gọi có mức giảm lỗi quyết định kỳ vọng trên `C_net` lớn nhất, chỉ nhìn một bước. Liên hệ với greedy EC² |
| B3 | Phân tích | A3 chạy tới hội tụ | Chỉ dùng cho instance nhỏ, để đo optimality gap |
| B4 | Ablation (tuỳ chọn) | | LLM-only (ReAct): LLM vừa chọn agent vừa quyết định. Dùng để cho thấy vì sao LLM nên tập trung vào reasoning (G5) |

---

## 6. Thiết kế thực nghiệm

**Chỉ simulation ở M1–M5 (G1).** Hardware để M6.

**Kịch bản.**
- S1: scenario chính chọn theo §4.1 (tạm thời là smart irrigation ở §4.2). Instance nhỏ, giải exact được.
- S2: synthetic có thể mở rộng. Dùng random geometric graph, sinh ngẫu nhiên N agent, `|𝒦|` và `|Θ|`.

| Tham số quét | Miền giá trị (dự kiến) |
|---|---|
| Số agent | 5 → 200 |
| \|𝒦\| | 3 → 15 |
| \|Θ\| | 4 → 64 |
| Độ chặt budget `β = B / ResourceUsage(B0)` | 0.3 → 1.5 |
| Deadline `D` | từ chặt (ngắn hơn latency của LLM cloud) tới rộng |
| Độ biến động tài nguyên | tốc độ hao pin, xác suất agent offline, mức nghẽn và mất gói của link |
| Tốc độ thay đổi của môi trường | chậm → nhanh (quyết định mức ảnh hưởng của AoI) |
| Nhiễu sensor (accuracy) | 0.6 → 0.99 |
| Độ mơ hồ của tình huống (tỉ lệ ca có bằng chứng mâu thuẫn) | 0 → 0.5 |
| Lượng dữ liệu train cho R1 | ít → nhiều |
| LLM: độ chính xác, latency, kích thước prompt/response | theo giá trị hiệu chỉnh từ LLM thật (§5) |

**Metric chính (đã chốt):**
1. **Task Success Rate (TSR)** = số task thành công / tổng số task. Task thành công khi hành động cuối đúng với trạng thái thật. Đề xuất: task trễ hạn `D` hoặc vượt `B` cũng tính là thất bại.
2. **Orchestration Cost** = `C_net` trung bình mỗi task (byte × link), gồm discovery, request, response, retry và gọi LLM.

**Metric phụ** (chỉ báo cáo, không tối ưu), trong `eval/metrics.py`:
- latency so với `D`, và `ResourceUsage` so với `B`;
- tỉ lệ UnsafeAction so với `ε`;
- số lời gọi agent, số lời gọi không cần thiết, số retry;
- thời gian lập kế hoạch;
- optimality gap so với B3.

"Lời gọi không cần thiết" (đề xuất): lời gọi mà nếu bỏ đi thì hành động cuối vẫn như cũ. Trong simulation có thể đo bằng cách chạy lại episode với cùng các observation, chỉ bỏ lời gọi đó.

**Ablation cho RQ2.**
- **noAoI**: coi mọi dữ liệu là mới, không bao giờ hỏi lại. Dự kiến TSR giảm khi môi trường đổi nhanh.
- **alwaysFresh**: luôn hỏi lại, không dùng lại dữ liệu cũ. Dự kiến `C_net` tăng.
- **shortestHop**: luôn đi path ít hop nhất, không xét `R_t`. Dự kiến retry nhiều khi link nghẽn.
- **noUncertainty**: chọn agent theo độ phủ capability, không theo belief (B1).

**Giả thuyết.**
- **H1 (RQ1).** Ở cùng mức TSR (`≥ ρ`), A3/A4 có ít lời gọi không cần thiết hơn và `C_net` thấp hơn B0.
- **H2 (RQ2).** Trong môi trường động (tài nguyên thay đổi, dữ liệu cũ dần), A3/A4 có `C_net` thấp hơn hoặc TSR cao hơn các bản ablation ở trên.
- **H3 (RQ3).** Trên mặt phẳng (`C_net`, TSR), A3/A4 có trade-off tốt hơn B0, R0 và R1, tức là nằm gần Pareto front hơn.
- **H4 (RQ3, theo G4).** Có những vùng tham số mà R0 hoặc R1 thắng hoặc hoà. Ví dụ: sensor rất chính xác, tình huống đơn giản, môi trường đổi chậm, deadline ngắn hơn latency của LLM, hoặc dữ liệu train nhiều và ổn định. Thực nghiệm phải chỉ ra ranh giới của các vùng này.
- **H5 (câu hỏi phụ).** Xác định được ngưỡng quy mô mà A3 exact còn khả thi. Chỉ đo, chưa đặt kỳ vọng số.
- **H6 (câu hỏi phụ).** A4 có gap nhỏ so với B3, trong khi runtime nhỏ hơn A3 nhiều bậc.

**Quy trình.**
- Cố định seed. Mỗi cấu hình chạy ít nhất N episode và báo cáo mean ± CI95.
- TSR và `C_net` luôn được báo cáo trên cùng một tập task.
- Kết quả chính là biểu đồ `C_net` theo TSR, mỗi phương pháp là một điểm, hoặc một đường khi quét `ρ`.
- Config đặt trong `experiments/configs/*.yaml`, chạy qua `experiments/run_experiment.py`.

---

## 7. Lộ trình (milestone)

| Mốc | Nội dung | Tiêu chí "xong" |
|---|---|---|
| **M0** | Skeleton và ROADMAP | Cây thư mục đúng, mọi module import được, smoke test pass |
| **M1** | Chốt scenario chính (§4.1). Cài đặt logic cho model (interface đã đổi theo §3.7), sim (đếm message, hop và retry cho `C_net`), B0, B1, R0 | Chạy end-to-end được 1 episode trên scenario chính với B0/B1/R0. TSR và `C_net` được đo và ghi log. Có unit test cho Bayes update, điều kiện dừng (`ρ`, `ε`) và cách tính `C_net` |
| **M2** | A1, A2 (chọn path với ràng buộc `D`, `B`), R1. Hiệu chỉnh mô hình LLM từ lời gọi thật | A1 cho kết quả khớp brute-force trên instance nhỏ. A2 không bao giờ trả lời vi phạm `B` hoặc `D`. Có test cho dominance. R1 train được trên dữ liệu simulator. Có bảng độ chính xác, latency và kích thước message của LLM edge/cloud |
| **M3** | A3 (và B3), tích hợp LLM reasoning (L1), đưa AoI vào belief | `ContingentPlan` có nhánh dừng sớm ở ca dễ (như "mưa lớn → dừng" ở §4.2) và nhánh gọi LLM ở ca mơ hồ. Ở cùng TSR, `E[C_net]` ≤ B0. Khớp exhaustive expectimax trên instance nhỏ |
| **M4** | A4 và replanning động (theo `R_t` và AoI) | Khi một sensor cạn pin hoặc một link nghẽn giữa episode (như §4.2), policy chuyển sang agent hoặc path khác mà không vi phạm `B`, `D`. Dữ liệu quá cũ thì được hỏi lại |
| **M5** | Thực nghiệm và đề cương | Đủ bảng và biểu đồ cho H1–H6, gồm biểu đồ `C_net` theo TSR so với B0, R0, R1. `docs/proposal_outline.md` được viết thành đề cương hoàn chỉnh |
| **M6** | Hardware (sau simulation, G1) | Chạy lại scenario chính trên thiết bị Dat đang giữ. Ít nhất một ca mơ hồ chạy được trên thiết bị thật và cho kết quả cùng xu hướng với simulation |

---

## 8. Tài liệu tham khảo

### 8.1 Do người dùng cung cấp (đã đọc trang abstract/HTML)
1. N. Agrawal, R. Mayer. *LLM-Based Agents on the Edge: A Survey of Privacy, Scalability, Heterogeneity, and Autonomy.* IJCAI 2026 (Survey Track), pp. 7722–7730. https://ijcai.org/proceedings/2026/858
   **Vai trò:** motivation. Agent chạy trên edge bị giới hạn tài nguyên và dị thể. Paper không có thuật toán chọn hay ghép agent.
2. G. Seo et al. *SimuHome: A Temporal- and Environment-Aware Benchmark for Smart Home LLM Agents.* ICLR 2026. https://arxiv.org/abs/2509.24282
   **Vai trò:** bằng chứng thực nghiệm rằng LLM agent làm kém ở workflow scheduling và khi feedback bị trễ. Điều này ủng hộ việc dùng controller có observation model tường minh.
3. Q. Zhu. *Internet of Agentic Things: Networked AI Agents for Closed-Loop IoT Orchestration.* arXiv 2026. https://arxiv.org/abs/2607.12662
   **Vai trò:** công trình gần nhất. Paper có formulation workflow-control hai tầng, dùng DP và replan theo ngưỡng lệch quan sát. Paper chưa có thuật toán composition cụ thể và chưa có thực nghiệm, nên đó là gap của đề tài này.

### 8.2 Mốc kinh điển cần tra cứu *[cần kiểm chứng: trích từ trí nhớ]*
- D. Bhamare et al. "A survey on service function chaining." *J. Network and Computer Applications*, 2016.
- S. Irnich, G. Desaulniers. "Shortest path problems with resource constraints." In *Column Generation*, Springer, 2005.
- E. A. Hansen, S. Zilberstein. "LAO*: A heuristic search algorithm that finds solutions with loops." *Artificial Intelligence*, 2001.
- D. Golovin, A. Krause. "Adaptive submodularity: Theory and applications in active learning and stochastic optimization." *JAIR*, 2011.
- D. Golovin, A. Krause, D. Ray. "Near-optimal Bayesian active learning with noisy observations" (EC²). *NeurIPS*, 2010.
- L. P. Kaelbling, M. L. Littman, A. R. Cassandra. "Planning and acting in partially observable stochastic domains." *Artificial Intelligence*, 1998.
- L. Zeng et al. "QoS-aware middleware for web services composition." *IEEE TSE*, 2004.

### 8.3 Trích dẫn lấy từ paper IoAT (chưa đọc)
- Yang & Zhu: incentive-compatible distributed teaming dưới ràng buộc về capability, locality và kinh tế (ref [35] trong 2607.12662).
- Zhang et al.: agent-driven orchestration cho next-generation networks (ref [37]).
- Zhu: Internet of Agentic AI framework (ref [41]).

---

## 9. Câu hỏi còn mở

**Đã chốt:**
- [x] Có đưa LLM vào không? Có, theo G5: LLM nằm trong hệ thống với vai trò reasoning. LLM-only (B4) chỉ còn là ablation tuỳ chọn.
- [x] Hai metric chính? **Orchestration Cost (`C_net`) và Task Success Rate.** Tối thiểu `C_net` dưới ràng buộc TSR `≥ ρ` (§3.3).
- [x] Phạm vi phần cứng hiện tại: tập trung chạy mô phỏng (chưa cần danh sách thiết bị vật lý để chốt scenario mô phỏng).
- [x] Định nghĩa TaskSuccess: `correct` đúng với `y*(θ*)` **và** không vi phạm `D`, `B`. Task trễ hạn `D` hoặc vượt budget `B` tính là thất bại.
- [x] Khi không thể đạt `ρ` trong `B` và `D`: dừng với quyết định MAP và tính là thất bại (không dùng chế độ "abstain").
- [x] Intent `g`: dùng dạng có cấu trúc mặc định (`TaskSpec` với `hypotheses`, `prior`, `decisions`, `correct_decision`).
- [x] Ngưỡng an toàn `ε = 0.001` (rất chặt).
- [x] Scenario chính thuần mô phỏng: **C1 (Phát hiện cháy thật vs báo động giả do nấu ăn / hơi nước)** (§4.1). Smart irrigation (§4.2) giữ làm ví dụ minh hoạ và unit test.

**Về scenario và task (còn cần làm rõ):**
- [ ] Làm rõ ánh xạ `UnsafeAction` trong mô hình: với C1, `is_unsafe(θ, y)` tự nhiên là **bỏ sót cháy thật** (chọn không báo động khi `θ = cháy`). Nếu muốn tính thêm hành động trung gian (như chọn agent không đủ điều kiện hoặc xử lý sai output) vào `UnsafeAction` thì cần bổ sung vào `StepCost` / `EpisodeResult` và §3.3.

**Về mô hình (đã chốt mặc định cho simulation):**
- [x] AoI ảnh hưởng tới quan sát: suy giảm hàm mũ theo thời gian tiến dần về phân bố đều (mất dần thông tin khi `AoI` lớn).
- [x] Kích thước message `size(m)`: ước lượng theo loại dữ liệu + header cố định (số đo sensor nhỏ, ảnh/prompt LLM lớn) trong simulation.
- [x] Path `p`: mặc định dùng path ít hop nhất (`Action.path = None`); chỉ chọn path tường minh qua A2 khi link nghẽn hoặc mất gói cao.
- [x] Ràng buộc `B` và `D`: cứng trên mọi nhánh của policy (khớp với định nghĩa TaskSuccess ở trên).
- [x] Mức tự trị của agent: dùng `(M-ctrl)` ở M1–M2 cho dễ cài đặt và kiểm thử, chuyển sang `(M-auto)` ở M3–M4.
- [x] Mô hình tài nguyên động `R_t`: dùng mô hình Markov (`markov_battery`, pin tụt và nhiễu theo bước); có thể bổ sung trace-driven ở M5 nếu cần.
- [x] Mức rời rạc hoá belief (`Belief.key(precision)`): giữ mặc định `precision = 3` (giảm xuống `2` nếu không gian trạng thái quá lớn ở M3).
- [x] Vị trí controller: tập trung tại Edge (`controller_node`, giữ thiết kế hiện tại không dùng `ControllerState.location`).

**Về baseline và LLM:**
- [ ] LLM vào mô hình theo cách nào (L1/L2/L3, §5)? Dùng model nào cho edge và cho cloud? Mô phỏng LLM bằng mô hình nhiễu đã hiệu chỉnh hay gọi LLM thật?
- [ ] R1 (learning-based) là classifier dùng mọi sensor, hay policy học bằng RL? Dữ liệu lấy từ simulator hay từ dataset smart home công khai (ví dụ CASAS, UCI Occupancy)? *[cần kiểm chứng]*

**Khác:**
- [ ] Ngôn ngữ cuối cùng cho đề cương/paper: tiếng Việt hay tiếng Anh?
- [ ] Xác nhận với thầy cách nhóm hiểu "agentic IoT" (§0) và mục tiêu nghiên cứu mới (§1).
