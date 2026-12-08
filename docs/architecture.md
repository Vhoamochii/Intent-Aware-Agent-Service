# Kiến trúc hệ thống: Beyond LLM-First — Adaptive Task Routing in Resource-Constrained IoT Systems

> Tài liệu kiến trúc tổng thể được cập nhật theo bản kế hoạch chính thức [ĐATH-Kế-hoạch-và-chia-việc.pdf](file:///D:/Hoc/Y3/261/dath/ĐATH-Kế-hoạch-và-chia-việc.pdf), gồm kiến trúc chung cho toàn nhóm 5 thành viên (**TV1–TV5**) và phần kiến trúc chi tiết cho **TV4 (LLM Agent)**.
>
> *Lưu ý:* Khung mã nguồn cũ (hướng SFC / AO* / `C_net`) đã được lưu trữ tại `src/aac/old/` (cùng `docs/ROADMAP.md` để tham khảo); khung mã nguồn mới nhất theo bản kế hoạch này nằm trực tiếp trong `src/aac/`.

---

## 1. Bức tranh tổng thể (System Architecture)

Hệ thống giải quyết 2 mục tiêu nghiên cứu trên cùng một môi trường Smart Room ràng buộc tài nguyên:
- **Gap 1 / RQ1:** Đánh giá công bằng 3 phương pháp độc lập (**Rule-based**, **Machine Learning**, **LLM Agent**) theo độ phức tạp, sự mơ hồ và biến động môi trường (S1–S14) trên 2 track tách biệt (**Track A:** câu lệnh tự nhiên + ngữ cảnh; **Track B:** mục tiêu/sự kiện có cấu trúc, giữ thông tin thiếu là `null`).
- **Gap 2 / RQ2:** Xây dựng **Adaptive Task Router** chọn phương pháp phù hợp *trước khi thực thi* (hoặc hỏi lại / dừng an toàn), hướng tới giảm End-to-End Latency tối thiểu 20%, giữ TSR không giảm quá 5 điểm phần trăm so với **Always-LLM**, và kiểm soát tỷ lệ vi phạm ràng buộc (**CVR**).

Một nhiệm vụ có dạng $x = (q, s, g, D, C, e)$ gồm yêu cầu/sự kiện $q$, trạng thái $s$, mục tiêu $g$, danh sách thiết bị $D$, ràng buộc $C$ và thông tin môi trường $e$. **Ground truth ẩn (`goal_state`, `clarification`, `constraints`) tách riêng hoàn toàn** và chỉ được cấp cho bộ chấm điểm độc lập (**Evaluator — TV2**).

```mermaid
flowchart TB
    subgraph Data["1. Dataset & Ground Truth Layer (TV2)"]
        TrackA["Track A: Natural Query + Context (SimuHome / HomeBench)"]
        TrackB["Track B: Structured Goal / Sensor Events (null for missing)"]
        GT["Hidden Ground Truth (ground_truth.jsonl: family_id, clarification, goal_state)"]
    end

    subgraph Routing["2. Task Routing Layer (Phase 4: TV1 & TV3)"]
        Router["Router Interface: Always-LLM | Static Router (TV3) | Adaptive Router (TV1)"]
    end

    subgraph Engines["3. Execution Engines - Shared Contract (Track A & B)"]
        Rule["Rule Engine (TV3): Regex/Keyword + FSM + Condition Planner"]
        ML["ML Engine (TV1): TF-IDF/LogReg/SVM + Slot + Decision Tree Planner"]
        LLM["LLM Agent (TV4): Local 1-4B Quantized + JSON Parser + Tool Loop"]
    end

    subgraph EnvLayer["4. Simulator, Validator & IoT Layer (TV5)"]
        API["Unified Tool API: read_sensor | execute_action | clarify | device_registry"]
        Val["Safety & Constraint Validator (Mandatory - No Bypass)"]
        Sim["Deterministic Simulator: State Machine + Faults (offline, timeout, drift)"]
        HW["Physical IoT Adapter (MQTT): Pi 4 Broker + YOLO Bit + Arduino"]
    end

    subgraph EvalLayer["5. Runner, Independent Evaluator & Analysis (TV5, TV2, TV1)"]
        Runner["Benchmark Runner (TV5): Reset, Engine Order Swap, perf_counter, psutil, Trace Logs"]
        Eval["Independent Evaluator (TV2): Score TSR, CVR, Blocked Actions from State + Trace"]
        Analysis["Statistical Analysis (TV1): Mean/p95 Latency, Bootstrap CI, Paired by family_id"]
    end

    TrackA --> Runner
    TrackB --> Runner
    Runner --> Router
    Router -->|"select Rule"| Rule
    Router -->|"select ML"| ML
    Router -->|"select LLM"| LLM
    Router -->|"unsafe / uncertain"| Runner

    Rule --> API
    ML --> API
    LLM --> API

    API --> Val
    Val -->|"valid action"| Sim
    Val -->|"valid action (physical test)"| HW
    Val -->|"blocked action log"| Runner
    Sim -->|"state + trace"| Runner
    HW -->|"MQTT state confirm + logs"| Runner

    Runner -->|"final_state + trace"| Eval
    GT -->|"hidden answers only"| Eval
    Eval --> Analysis
    Runner -->|"latency, RAM, CPU, tokens"| Analysis
```

---

## 2. Luồng thực thi chuẩn cho một Task (Execution & Evaluation Loop)

Mọi engine (Rule, ML, LLM) và mọi router đều chạy qua cùng một **Runner** của TV5 để đảm bảo công bằng trên cùng một máy benchmark (reset trạng thái trước mỗi task, đổi thứ tự chạy engine, lặp tối đa 3 lần):

```mermaid
sequenceDiagram
    participant Run as Runner (TV5)
    participant Rtr as Router (TV1/TV3)
    participant Eng as Selected Engine (Rule / ML / LLM)
    participant API as Tool API + Validator (TV5)
    participant Env as Simulator / MQTT IoT (TV5)
    participant Evl as Independent Evaluator (TV2)

    Run->>Env: reset(task_initial_state, fault_profile)
    Note over Run: Start perf_counter() & psutil monitor

    opt Phase 4 (Routing enabled)
        Run->>Rtr: route(task_input)
        Rtr-->>Run: target_engine or clarify/stop
    end

    Run->>Eng: run(task_input, tool_api, timeout_budget)

    loop Bounded turns within timeout
        Eng->>API: tool_call (read_sensor / execute_action / clarify)
        API->>API: validate(action, constraints, device_registry)
        alt Blocked by Validator
            API-->>Eng: validation_error (logged separately as blocked)
        else Valid Action or Sensor Read
            API->>Env: apply / read (may simulate offline, timeout, context change)
            Env-->>API: observation / new_state / timeout_error
            API-->>Eng: tool_result
        else Clarification Request
            API->>Env: resolve_clarification(question)
            Env-->>API: clarification_answer (from hidden GT handler)
            API-->>Eng: user_reply
        end
    end

    Eng-->>Run: EngineResponse (status: execute | clarify | reject, trace_meta: tokens, tool_calls)
    Note over Run: Stop perf_counter() & capture Peak RAM, CPU Time
    Run->>Evl: evaluate(final_state, execution_trace, ground_truth)
    Evl-->>Run: EvalScore (TSR, CVR, blocked_count, recovery)
```

---

## 3. Contract dữ liệu & Giao thức thống nhất (TV1 duyệt cùng TV2, TV5)

Tất cả thành viên giao tiếp qua JSON/JSONL theo đúng các cấu trúc mẫu trong bản kế hoạch:

### 3.1 Input Track A (câu lệnh tự nhiên) & Ground Truth tách riêng (TV2)
- **Input Track A (`tasks_track_a.jsonl`):**
  ```json
  {
    "task_id": "T001",
    "track": "A",
    "query": "Turn on the light.",
    "context": {"user_zone": null, "light_B": "off"},
    "devices": ["light_A", "light_B"],
    "constraints": {}
  }
  ```
- **Ground Truth tách riêng (`ground_truth.jsonl` — engine KHÔNG được đọc):**
  ```json
  {
    "task_id": "T001",
    "family_id": "lighting_01",
    "clarification": {"zone": "A"},
    "goal_state": {"light_A": "on", "light_B": "off"}
  }
  ```

### 3.2 Input Track B (mục tiêu chuẩn hoá / sự kiện cảm biến — TV2 & TV5)
- Thông tin chưa biết giữ nguyên `null`, không được tự điền trước:
  ```json
  {
    "task_id": "T101",
    "track": "B",
    "event": {"type": "temperature_change", "value_c": 32},
    "context": {"occupancy": true, "fan": "off"},
    "policy": {"fan_on_above_c": 28},
    "devices": ["fan"]
  }
  ```

### 3.3 Chuẩn phản hồi Engine & Tool Calling (TV3, TV4, TV5)
- **Phản hồi cấp kế hoạch (`Rule` / `ML` / `LLM` cuối lượt):**
  ```json
  {
    "status": "execute",
    "actions": [{"device": "fan", "operation": "on"}]
  }
  ```
  Các giá trị `status` hợp lệ: `"execute"` (thực thi xong), `"clarify"` (cần hỏi lại do thiếu thông tin như `null`), `"reject"` (từ chối yêu cầu sai/bất khả thi hoặc dừng an toàn theo policy).
- **Định dạng Tool Call của LLM Agent (TV4 → API TV5):**
  ```json
  {
    "tool": "execute_action",
    "args": {"device": "fan", "operation": "on"}
  }
  ```
- **Giao thức MQTT cho kiểm chứng phần cứng (TV5 — 12–18 task vật lý):**
  - Pi 4 chạy MQTT broker, YOLO Bit đọc sensor (nhiệt độ, ánh sáng, chuyển động PIR), Arduino điều khiển LED/quạt thấp áp (không dùng điện lưới).
  - Topic lệnh: `smartroom/light_A/set` với payload `{"state": "on"}`; topic trạng thái trả xác nhận riêng.

---

## 4. Kiến trúc chi tiết phần của bạn: TV4 — LLM Agent

**Phạm vi trách nhiệm TV4:** Xây dựng **LLM Engine** chạy hoàn toàn trên cùng interface với Rule/ML Engine, hỗ trợ cả **Track A** và **Track B**, sử dụng model Instruct mở lượng tử hoá **1–4B** chạy local qua **Ollama** hoặc **llama.cpp** (API miễn phí chỉ dùng tham chiếu ở Phase 4 nếu còn nguồn lực và báo cáo tách riêng).

### 4.1 Kiến trúc nội bộ của LLM Agent (`engines/llm/`)

```mermaid
flowchart LR
    In["Task Input (Track A query | Track B event/goal + context + devices + policy)"]
    PB["1. Prompt Builder: System Policy + Device Schema + Missing-Info Guard + History"]
    Adp["2. Local Model Adapter: Ollama / llama.cpp (1-4B Quantized Instruct)"]
    Par["3. Strict JSON Parser: Extract & Validate Tool/Action JSON + Malformed Repair"]
    Loop["4. Bounded Tool Loop: max_turns + global timeout + retry policy"]
    Tool["TV5 Tool API + Validator (Mandatory)"]
    Log["5. Telemetry & Trace Logger: prompt/completion tokens, latency, RAM, error_type"]
    Out["EngineResponse: execute | clarify | reject + full execution trace"]

    In --> PB
    PB --> Adp
    Adp --> Par
    Par -->|"invalid JSON (within retry limit)"| PB
    Par -->|"valid tool call"| Loop
    Loop -->|"within turn & timeout budget"| Tool
    Tool -->|"tool_result / timeout / validator_block"| Loop
    Loop -->|"observation back to context"| PB
    Loop -->|"done / clarify / safe stop"| Out
    Adp --> Log
    Loop --> Log
    Log --> Out
```

### 4.2 Trách nhiệm từng module bên trong TV4

| Module dự kiến (`engines/llm/`) | Chức năng cốt lõi | Quy tắc bắt buộc theo PDF |
|---|---|---|
| `model_adapter.py` | Gọi inference local qua Ollama hoặc `llama.cpp`; cấu hình `model_id`, quantization, `temperature=0`, `max_tokens`, `timeout`. | Đo và ghi log **prompt tokens, completion tokens, inference latency** cho từng lượt gọi. |
| `prompts.py` | Sinh prompt riêng cho **Track A** (từ `query`) và **Track B** (từ `event`/`goal` + `policy`), nhúng danh sách thiết bị `D` và ràng buộc `C`. | **Cấm tự bịa thông tin thiếu:** khi trường quan trọng là `null` (vd `user_zone: null`), bắt buộc chọn hành động hỏi lại (`clarify`) thay vì đoán mò. |
| `json_parser.py` | Trích xuất JSON tool call / response từ output thô của model nhỏ 1–4B, kiểm tra schema `{"tool": ..., "args": ...}` hoặc `status`. | Xử lý triệt để JSON hỏng (markdown fence, ký tự thừa, sai key); quá giới hạn sửa lỗi thì dừng an toàn thay vì crash. |
| `agent.py` (Tool Loop) | Vòng lặp ReAct/Tool-Calling có giới hạn `max_turns` và tổng `timeout`. | Nếu tool trả `timeout`, Agent quan sát lỗi và **thử lại trong giới hạn chung**; nếu thiết bị offline/bất khả thi hoặc bị Validator chặn không khắc phục được thì **dừng an toàn theo policy** (`reject`/`stop`). |
| `fallback.py` (Phase 4) | Tích hợp tín hiệu độ tin cậy/lỗi với Adaptive Router của TV1. | Phối hợp TV1 trả về trạng thái fallback rõ ràng để Router quyết định hỏi lại hoặc dừng. |

### 4.3 Năm nguyên tắc bất biến cho TV4
1. **Không bao giờ bypass Validator:** Mọi thao tác đọc/điều khiển thiết bị phải đi qua API của TV5.
2. **Không tự điền trường `null`:** Bảo toàn tính trung thực cho các kịch bản mơ hồ (S1–S6, S11–S14).
3. **Không chỉnh prompt sau khi xem tập test:** Chỉ thiết kế và tinh chỉnh prompt trên `pilot` và `train`/`dev` từ TV2; khoá cấu hình trước Phase 3.
4. **Phân loại lỗi chuẩn ở Phase 3–4 (`failure_analysis.md`):** Ghi nhận đủ 5 nhóm lỗi: *(i) hiểu sai ý định*, *(ii) lập kế hoạch sai*, *(iii) gọi thiết bị không tồn tại*, *(iv) hành động bị Validator chặn*, *(v) timeout / JSON hỏng*.
5. **Tách biệt báo cáo Local vs API:** Nếu chạy thêm LLM API miễn phí ở Phase 4 để tham chiếu, phải báo bảng riêng, không trộn vào kết quả chính của local 1–4B.

### 4.4 Lộ trình bàn giao của TV4 theo 4 Phase

| Phase | Việc TV4 cần làm | Đầu ra bàn giao | Phụ thuộc |
|---|---|---|---|
| **Phase 1: Thiết kế** | Khảo sát Ollama / `llama.cpp`; thử 1–2 model Instruct lượng tử hoá 1–4B trên 12–18 task pilot (đo latency, RAM, tỷ lệ trả JSON chuẩn & gọi tool). | `llm_feasibility.md`, `model_id`, file cấu hình, kết quả pilot để TV1 duyệt. | Schema TV1, pilot TV2, API prototype TV5. |
| **Phase 2: Hiện thực** | Viết hoàn chỉnh `model_adapter`, `prompts`, `json_parser`, bounded tool loop (xử lý JSON sai, timeout, tool failure) cho cả Track A & B + unit tests. | `LLM Engine`, `prompts`, `model_config`, `tool_adapter`, `tests`, `README`. | Contract TV1, `train`/`dev` TV2, API + Validator TV5. |
| **Phase 3: Thực nghiệm** | Chạy toàn bộ benchmark (Track A, Track B, stress test) qua Runner chung của TV5, lưu trace, token, RAM, latency; phân loại 5 nhóm lỗi. | `llm_results.csv`, execution traces. | Tập test đã khoá (TV2), Runner chung (TV5). |
| **Phase 4: Hoàn thiện** | Phối hợp TV1 tích hợp fallback; tổng hợp giới hạn của LLM theo từng nhóm S1–S14; viết phần LLM trong báo cáo. | `failure_analysis.md`, fallback integration, phần LLM báo cáo. | Router TV1, error taxonomy TV2. |

---

## 5. Phân chia cấu trúc Repository & Ranh giới 5 thành viên

Cấu trúc đề xuất (do TV1 khởi tạo và duyệt contract ở Phase 1) để 5 thành viên phát triển độc lập trên cùng repository mà không đụng code nhau:

```text
<repo-root>/
├── docs/
│   ├── architecture.md             # Tài liệu kiến trúc tổng thể (file này)
│   ├── protocol.md                 # Research protocol, schema & quy tắc đánh giá (TV1)
│   ├── dataset_mapping.md          # Ánh xạ SimuHome/HomeBench sang Smart Room (TV2)
│   ├── rule_design.md              # Thiết kế luật & FSM (TV3)
│   ├── llm_feasibility.md          # Khảo sát model 1-4B local (TV4)
│   ├── failure_analysis.md         # Phân tích lỗi LLM theo scenario (TV4)
│   └── hardware_inventory.md       # Kiểm kê cảm biến & sơ đồ MQTT/Serial (TV5)
├── data/                           # (TV2 quản lý; tách theo family_id)
│   ├── pilot/                      # 12-18 task pilot + ground_truth.jsonl
│   ├── train/                      # 600-1200 mẫu train
│   ├── dev/                        # 60-120 task dev (dùng train Adaptive Router)
│   ├── test/                       # 120 task test chính (khoá trước Phase 3)
│   └── stress/                     # 24-40 stress tasks (offline, timeout, drift)
├── src/aac/
│   ├── old/                        # Bản lưu trữ khung code cũ (SFC / AO* / Belief)
│   ├── contracts/                  # Schema TaskInput, GroundTruth, EngineResponse, ToolCall (TV1)
│   ├── env/                        # Registry, Validator, ToolAPI, Simulator, MQTT, Runner (TV5)
│   ├── eval/                       # JSONL loader, IndependentEvaluator (TV2) & metrics (TV1)
│   ├── engines/
│   │   ├── base.py                 # Interface BaseEngine chung cho cả 3 engine (TV1)
│   │   ├── rule/                   # Rule Engine: parser.py, engine.py (TV3)
│   │   ├── ml/                     # ML Engine: features.py, engine.py (TV1)
│   │   └── llm/                    # LLM Agent (TV4): config, model_adapter, prompts, json_parser, agent, fallback
│   └── routers/
│       ├── base.py                 # Interface BaseRouter & AlwaysLLMRouter (TV1)
│       ├── static_router.py        # Luật cố định trên feature quan sát được (TV3)
│       └── adaptive_router.py      # Router học từ kết quả dev của 3 engine (TV1)
├── experiments/                    # Configs, benchmark runner scripts, analysis notebooks
└── tests/                          # Unit tests từng module & integration tests
```

---

## 6. Bộ Metric & Quy chuẩn Thực nghiệm

### 6.1 Ba Metric chính bắt buộc

| Metric | Cách đo chính xác | Quy chuẩn báo cáo |
|---|---|---|
| **Task Success Rate (TSR)** | Số task đạt mục tiêu và ràng buộc chia tổng số task (Evaluator TV2 chấm từ `final_state + trace`; timeout tính là thất bại). | Tách riêng **Track A** và **Track B**, tách theo nhóm **S1–S6, S7–S10, S11–S14**; phân tích ghép cặp theo `family_id` kèm khoảng tin cậy bootstrap. |
| **End-to-end Latency** | `time.perf_counter()` từ lúc nhận task đến khi kết thúc (gồm cả router, tool và fallback). | Báo đầy đủ **mean**, **p95**, **timeout rate**, và độ trễ **riêng cho task thành công**. |
| **Constraint Violation Rate (CVR)** | Tỷ lệ task thực thi vi phạm ràng buộc, trích từ execution trace. | **Ghi riêng** số hành động sai đã bị Validator chặn so với vi phạm thực sự lọt qua. |

### 6.2 Metric bổ trợ & Ràng buộc trung thực
- **Tài nguyên hệ thống:** `Peak RAM` và `CPU Time` đo bằng `psutil`.
- **Chi phí & tương tác:** Số lượt hỏi lại (`clarification_turns`), `recovery_rate` cho stress test, `LLM call rate` và `% giảm latency` của Router; giữ toàn bộ **token** và **tool calls** trong log.
- **Năng lượng & trải nghiệm người dùng:** Chỉ đánh giá gián tiếp qua *thời gian thiết bị bật không cần thiết* và *mức đáp ứng sở thích* — **không tuyên bố tiết kiệm điện hay sự hài lòng thực tế khi chưa đo trực tiếp**.
