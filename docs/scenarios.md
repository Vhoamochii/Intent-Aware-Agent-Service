# Thiết kế Scenarios Chi Tiết trên Edge Devices (Trọng tâm C2 & Mở rộng C1, C3)

> Tài liệu này mở rộng mục §4.1 của [ROADMAP.md](ROADMAP.md), định nghĩa chi tiết các scenario ứng viên theo đúng chuẩn mô hình hình thức ($T = (g, \mathcal{C}, B, D)$).
>
> **Cập nhật định hướng:** Tập trung trọng tâm vào **Scenario C2 (Smart Room Environment & Occupancy Control)** sử dụng hệ sinh thái Edge Devices (ESP32 / Raspberry Pi) với bộ 4 cảm biến vật lý thực tế: **PIR,** $\text{CO}_2$**, Light, Temp**, kèm theo **Edge LLM Reasoning**. Các kịch bản **C1 (Fire Detection)** và **C3 (Elderly Anomaly Detection)** được làm rõ thêm để mở rộng phạm vi đánh giá.

## Tổng quan: Khi nào cần `llm_reasoning` & Tại sao Agentic IoT vượt trội hơn Rule-based?

### 1. Khi nào hệ thống cần gọi `llm_reasoning`?

Trong kiến trúc đề xuất (L1 tại §5 của `ROADMAP.md`), **LLM đóng vai trò là bộ suy luận tình huống (Situation Reasoner), không làm bộ lập kế hoạch (Planner)**. Router (A3/A4) chỉ kích hoạt `llm_reasoning` khi **Giá trị thông tin (VoI) đủ lớn để bù đắp chi phí mạng/tính toán**, cụ thể trong 3 trường hợp:

1. **Bằng chứng cảm biến mâu thuẫn (Conflicting Evidence):** Các cảm biến trả về tín hiệu trái ngược nhau về mặt vật lý (ví dụ: `PIR` báo không có người, nhưng `CO2` vẫn cao và `Temp` giảm đột ngột).

2. **Cần suy luận ngữ cảnh & độ trễ vật lý (Temporal & Contextual Reasoning):** Cần kết hợp kiến thức đời thường (common sense) và độ mới của dữ liệu (**AoI**). Ví dụ: khí $\text{CO}_2$ không thể giảm ngay lập tức sau khi người rời phòng, hoặc ánh sáng tăng lúc 12h trưa là do nắng chứ không phải do bật đèn.

3. **Biên độ rủi ro an toàn cao (**$\text{P}(\text{UnsafeAction}) > \epsilon$**):** Khi xác suất rơi vào trạng thái nguy hiểm vượt ngưỡng cho phép, hệ thống cần một bước xác nhận ngữ cảnh sâu trước khi ra quyết định cuối.

*Lưu ý:* Với **Case bình thường** (tín hiệu rõ ràng) và **Case mơ hồ nhẹ** (chỉ cần hỏi thêm 1–2 cảm biến rẻ tiền là đủ đạt ngưỡng $\rho$), hệ thống **tuyệt đối không gọi LLM** để tiết kiệm chi phí $C_{\text{net}}$ và đảm bảo độ trễ thấp.

### 2. Bảng so sánh: Agentic IoT (Đề xuất) vs. Rule-based truyền thống (R0)

| Tiêu chí | Rule-based truyền thống (R0: `if-then`) | Agentic IoT (A3/A4 + Edge LLM) | 
| ----- | ----- | ----- | 
| **Cách hỏi cảm biến** | **Tĩnh / Định kỳ (Polling):** Hỏi tất cả cảm biến theo chu kỳ cố định bất kể tình huống dễ hay khó $\rightarrow$ Lãng phí băng thông và pin. | **Thích nghi (Adaptive):** Hỏi từng bước theo VoI. Ca dễ dừng ngay sau 1 cảm biến rẻ tiền (giảm mạnh $C_{\text{net}}$). | 
| **Xử lý mâu thuẫn** | **Dễ báo sai:** Dựa trên ngưỡng cứng đơn lẻ (ví dụ: `PIR == 0` sau 10 phút $\rightarrow$ tắt đèn, làm tắt nhầm khi người ngồi đọc sách). | **Suy luận ngữ cảnh:** Khi thấy mâu thuẫn, chủ động gọi thêm cảm biến chéo và kích hoạt `llm_reasoning` để hiểu bản chất vật lý. | 
| **Độ mới dữ liệu (AoI)** | Coi mọi số đo gần nhất là đúng, hoặc phải poll liên tục để giữ dữ liệu mới. | Theo dõi `AoI_i(t)`: dữ liệu còn mới thì tái sử dụng miễn phí ($C_{\text{net}} = 0$), dữ liệu cũ mới hỏi lại. | 
| **Thích nghi phần cứng** | **Gắn cứng (Hard-coded):** Một cảm biến hết pin hoặc mất kết nối Wi-Fi là luật bị treo hoặc chạy sai. | **Tự phục hồi (Replanning):** Cảm biến $\text{CO}_2$ yếu pin hoặc link nghẽn $\rightarrow$ A4 tự chuyển sang cảm biến lân cận hoặc đổi mode tiết kiệm pin. | 

## Scenario C2 (Trọng tâm): Quản lý Môi trường & Hiện diện Phòng thông minh (Edge Devices)

### 1. Tham chiếu phần cứng & Thông số thực tế (Hardware Datasheet Baseline)

Hệ thống mô phỏng dựa trên mạng lưới các node vi điều khiển **ESP32-S3** (giao tiếp MQTT/CoAP qua Wi-Fi cục bộ) kết nối về **Edge Gateway (Raspberry Pi 5 - 8GB RAM)** chạy mô hình ngôn ngữ nhỏ tại biên (`Phi-3-mini` / `Llama-3.2-3B` lượng tử hóa 4-bit):

* **Cảm biến chuyển động (PIR) – HC-SR501 / AM312:**

  * *Đặc tính:* Cực kỳ tiết kiệm điện, phản hồi tức thì, nhưng "mù" với người ngồi yên.

  * *Thông số thực tế:* Dòng tiêu thụ $\approx 50\,\mu\text{A}$ (chế độ chờ) – $1.5\,\text{mA}$ (đo), thời gian đọc $\approx 10\text{ ms}$, gói tin MQTT nhỏ ($24\text{ B}$ req / $16\text{ B}$ res).

* **Cảm biến ánh sáng (Light) – BH1750 (Digital Lux Sensor):**

  * *Đặc tính:* Đo cường độ ánh sáng (1 – 65535 lx) qua I2C, phân biệt được ánh sáng tự nhiên ban ngày và đèn phòng.

  * *Thông số thực tế:* Dòng tiêu thụ $\approx 0.12\,\text{mA}$, thời gian đo chuẩn (High-Res mode) $\approx 120\text{ ms}$ (hoặc $16\text{ ms}$ ở Low-Res mode).

* **Cảm biến nhiệt độ & độ ẩm (Temp) – SHT31 / DHT22:**

  * *Đặc tính:* Đo nhiệt độ phòng chính xác ($\pm 0.2^\circ\text{C}$ với SHT31), phản ánh thân nhiệt tỏa ra hoặc luồng gió điều hòa/cửa sổ.

  * *Thông số thực tế:* Dòng tiêu thụ $\approx 0.6\,\text{mA}$, thời gian chuyển đổi đo $\approx 15\text{ ms}$.

* **Cảm biến** $\text{CO}_2$ **– Sensirion SCD41 (Photoacoustic) / MH-Z19C (NDIR):**

  * *Đặc tính:* Đo chính xác nồng độ $\text{CO}_2$ (400 – 5000 ppm) để phát hiện người ngồi yên, **nhưng tốn pin nhất** do phải kích xung quang âm / đèn hồng ngoại, và có **độ trễ vật lý** (khí $\text{CO}_2$ khuếch tán chậm).

  * *Thông số thực tế:* Dòng tiêu thụ đỉnh lên tới $15 - 40\,\text{mA}$ (gấp \~30 lần PIR/Temp), thời gian lấy mẫu $\approx 50 - 100\text{ ms}$.

* **Edge LLM Reasoning – Raspberry Pi 5 (Local Inference):**

  * *Đặc tính:* Chạy trực tiếp trên `edge-0` (0 hop mạng ngoài), không tốn băng thông Internet nhưng tiêu tốn CPU/RAM và thời gian suy luận ($\approx 250 - 400\text{ ms}$ cho prompt ngắn \~200 token).3. thiết kế scenarios sử dụng Edge Devices để mô phỏng, kiểu environment

    Thiết bị IoT liên quan đến cảm biến PIR, CO2, Light, Temp

    \- Case bình thường

    \- Case thông tin không rõ ràng

    \- Case sensor gửi thông tin mâu thuẫn

    \- Case large scale

### 2. Mô hình bài toán hình thức ($T = (g, \mathcal{C}, B, D)$)

* **Trạng thái ẩn (**$\Theta$**):** $\Theta = \{\text{empty}, \text{active}, \text{sedentary}\}$, gồm 3 trạng thái:

  * `empty`: Phòng hoàn toàn trống.

  * `active`: Có người đang đi lại, sinh hoạt.

  * `sedentary`: Có người đang ngồi yên làm việc, đọc sách hoặc ngủ.

* **Hành động cuối (**$Y$**):** $Y = \{\text{keep\_on}, \text{eco\_adjust}, \text{turn\_off}\}$ (Giữ nguyên đèn & điều hòa / Chỉnh điều hòa tiết kiệm nhưng giữ đèn / Tắt toàn bộ thiết bị).

* **Quy tắc đúng (**$y^*(\theta)$**):**

  * `keep_on` khi $\theta = \text{active}$;

  * `eco_adjust` khi $\theta = \text{sedentary}$;

  * `turn_off` khi $\theta = \text{empty}$.

* **Ràng buộc (**$\mathcal{C}, B, D$**):**

  * Ngưỡng tin cậy: $\rho = 0.95$.

  * *UnsafeAction:* Chọn `turn_off` khi $\theta \in \{\text{active}, \text{sedentary}\}$ (tắt nhầm đèn/điều hòa khi có người), với ngưỡng rủi ro $\epsilon = 0.05$.

  * Budget $B$: `energy = 10.0` (đơn vị chuẩn hóa mJ/mWh cho 1 chu kỳ quyết định), `compute = 6.0`.

  * Deadline $D = 800\text{ ms}$.

### 3. Danh sách Agent và Mode trên Edge

| Agent (Edge Node) | Node | Mode ($\sigma$) | Capability ($c$) | Chi phí Năng lượng & Mạng | Observation model (định tính) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| `pir_edge` (AM312) | `esp32-zone1` | `read` | `sense.motion` | Cực thấp (`energy: 0.1`), 40B, 1 hop | Nhạy với người đi lại; báo `no_motion` khi người ngồi yên | 
| `light_edge` (BH1750) | `esp32-zone1` | `quick_lux` | `sense.ambient_light` | Thấp (`energy: 0.2`), 40B, 1 hop | Đo nhanh cường độ sáng (16ms), sai số $\pm 10\%$ | 
| `light_edge` (BH1750) | `esp32-zone1` | `hires_lux` | `sense.ambient_light` | Trung bình (`energy: 0.4`), 48B, 1 hop | Đo chính xác mức sáng (120ms), phân biệt đèn nhân tạo vs nắng | 
| `temp_edge` (SHT31) | `esp32-zone2` | `read` | `sense.temperature` | Thấp (`energy: 0.25`), 40B, 1 hop | Đo nhiệt độ & tốc độ biến thiên nhiệt độ phòng | 
| `co2_edge` (SCD41) | `esp32-zone2` | `single_shot` | `sense.co2` | **Cao** (`energy: 2.2`), 56B, 1 hop | Đo $\text{CO}_2$ chính xác nhưng rất tốn pin và có trễ vật lý | 
| `llm_edge` (RPi 5) | `edge-0` | `reason_local` | `reason.situation` | Compute cao (`compute: 3.5`), 0 hop | Tổng hợp ngữ cảnh đa cảm biến & AoI ngay tại Edge Gateway | 

### 4. Bảng chi phí mạng ($C_{\text{net}}$) và Độ trễ thực tế (chưa tính retry)

| Lần gọi `(agent.mode)` | Số link ($\lvert p \rvert$) | Kích thước (Req + Res) | $C_{\text{net}}$ (byte $\times$ link) | Energy Usage | Latency (ms) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| `pir_edge.read` | 1 | 40 B | **40** | 0.10 | 15 | 
| `light_edge.quick_lux` | 1 | 40 B | **40** | 0.20 | 22 | 
| `temp_edge.read` | 1 | 40 B | **40** | 0.25 | 20 | 
| `co2_edge.single_shot` | 1 | 56 B | **56** | **2.20** | 85 | 
| `light_edge.hires_lux` | 1 | 48 B | **48** | 0.40 | 125 | 
| `llm_edge.reason_local` | 0 (local) | 512 B | **0** *(tốn compute)* | 1.80 | 320 | 

*Nhận xét:* Một lần kích hoạt `co2_edge.single_shot` tốn năng lượng gấp **22 lần** `pir_edge.read`, còn `llm_edge.reason_local` tốn **320 ms** xử lý (chiếm 40% deadline $D$). Do đó, thuật toán phải tránh gọi cả hai nếu không thực sự cần thiết.

### 5. Contingent Plan minh họa (A3/A4)

```
pir_edge.read
├─ o = motion_detected → conf(keep_on) ≥ 0.95 → STOP(keep_on)          # Rõ ràng: dừng ngay, tiết kiệm pin CO2 & LLM
└─ o = no_motion       → temp_edge.read & light_edge.quick_lux         # Mơ hồ: hỏi 2 cảm biến rẻ tiền trước
                         ├─ temp ổn định & đèn đang bật → co2_edge.single_shot
                         │                                ├─ CO2 cao (AoI mới) → STOP(eco_adjust)  # Người đang ngồi yên
                         │                                └─ CO2 thấp          → STOP(turn_off)    # Phòng trống
                         └─ Mâu thuẫn (CO2 cao nhưng Temp giảm đột ngột / Light tăng vọt)
                            → llm_edge.reason_local (xét AoI & vật lý) → STOP(turn_off / eco_adjust)

```

### 6. Chi tiết 4 Cases & Giải thích dễ hiểu

* **Case 2.1: Bình thường (Người đang đi lại hoạt động)**

  * **Mô tả kỹ thuật:** $\theta = \text{active}$. Router gọi `pir_edge.read` $\rightarrow$ nhận `motion_detected`. Belief cập nhật $\text{conf}(\text{keep\_on}) = 0.97 \ge 0.95 \rightarrow \text{STOP}(\text{keep\_on})$. Tổng $C_{\text{net}} = 40$, năng lượng tiêu thụ $0.10$, độ trễ $15\text{ ms}$. **Không gọi `CO2`, `Light`, `Temp` hay `LLM`.**

  * **Giải thích dễ hiểu:** Cảm biến chuyển động vừa thấy người bước đi trong phòng là hệ thống chốt ngay phương án giữ điện. Cách làm cũ (rule-based) thường bắt tất cả các cảm biến $\text{CO}_2$, ánh sáng, nhiệt độ phải đo và gửi dữ liệu về cùng lúc, rất tốn pin cho cảm biến $\text{CO}_2$. Ở đây hệ thống hỏi đúng 1 cảm biến rẻ nhất rồi dừng ngay.

* **Case 2.2: Thông tin không rõ ràng (Người ngồi yên đọc sách / làm việc tập trung)**

  * **Mô tả kỹ thuật:** $\theta = \text{sedentary}$. `pir_edge.read` báo `no_motion` suốt 15 phút. Độ tin cậy chưa đạt $\rho$. Router ưu tiên hỏi các cảm biến rẻ trước: `light_edge.quick_lux` (thấy mức sáng ổn định 350 lux) và `temp_edge.read` ($25.5^\circ\text{C}$, không giảm). Cuối cùng mới gọi `co2_edge.single_shot` để xác nhận (thấy $\text{CO}_2 = 880\text{ ppm}$). Hệ thống đạt $\text{conf}(\text{eco\_adjust}) = 0.96 \ge 0.95 \rightarrow \text{STOP}(\text{eco\_adjust})$ mà **vẫn chưa cần gọi `llm_edge`**.

  * **Giải thích dễ hiểu:** Khi bạn ngồi yên đọc sách, cảm biến chuyển động không thấy gì nên dễ tưởng phòng trống và tắt đèn sai (điểm yếu kinh điển của nhà thông minh truyền thống). Hệ thống nhận ra sự mập mờ này nên đi kiểm tra nhẹ ánh sáng và nhiệt độ phòng trước, thấy có dấu hiệu duy trì ổn định mới gọi cảm biến $\text{CO}_2$ vào xác nhận lần cuối, từ đó giữ đèn sáng và chỉnh điều hòa sang chế độ êm dịu.

* **Case 2.3: Sensor gửi thông tin mâu thuẫn (Chủ nhà mở cửa sổ đi ra ngoài,** $\text{CO}_2$ **chưa kịp giảm) — *Cần `llm_reasoning`***

  * **Mô tả kỹ thuật:** $\theta = \text{empty}$. `pir_edge` báo `no_motion`, `co2_edge` vẫn báo cao ($920\text{ ppm}$), nhưng `temp_edge` báo nhiệt độ tụt nhanh ($25^\circ\text{C} \rightarrow 21.5^\circ\text{C}$) và `light_edge` báo độ rọi tăng vọt lên $1200\text{ lux}$. Các tín hiệu mâu thuẫn gay gắt. Router kích hoạt **`llm_edge.reason_local`** kèm thông tin AoI. LLM suy luận: *"Nhiệt độ giảm nhanh kèm ánh sáng tự nhiên tăng mạnh cho thấy cửa sổ vừa được mở; khí* $\text{CO}_2$ *cao là dữ liệu tàn dư chưa kịp khuếch tán (AoI trễ vật lý) trong khi PIR im lặng"* $\rightarrow$ Kết luận $\theta = \text{empty}$ và ra lệnh `turn_off`. Tổng độ trễ $455\text{ ms} < 800\text{ ms}$.

  * **Giải thích dễ hiểu:** Đây là lúc các cảm biến "cãi nhau": cảm biến $\text{CO}_2$ bảo vẫn có người thở, nhưng cảm biến nhiệt độ lại bảo phòng lạnh đi đột ngột và ánh sáng chói lên. Luật thông thường (`if-then`) sẽ bị rối loạn hoặc giữ điều hòa chạy suốt ngày gây lãng phí điện. Hệ thống bèn gọi bộ não AI tại biên (`llm_edge`) vào phân tích. AI hiểu quy luật tự nhiên: người dùng đã mở cửa sổ cho thoáng khí rồi đi ra ngoài, khí $\text{CO}_2$ cần thời gian mới bay hết. Nhờ đó AI quyết định tắt toàn bộ điều hòa và đèn.

* **Case 2.4: Quy mô lớn (Tòa nhà văn phòng 30 phòng với 120 Edge Nodes & Cạn pin** $\text{CO}_2$**)**

  * **Mô tả kỹ thuật:** Mạng gồm 30 phòng (120 cảm biến trên các node ESP32). Tại phòng số 12, pin của `co2_edge` giảm xuống mức nguy hiểm (`battery < 15%`), đồng thời nhiễu Wi-Fi làm `loss_prob` tăng lên `0.25`. Thuật toán **A4 (Bounded Rollout + Replanning)** tự động loại bỏ `co2_edge` khỏi tập hành động khả thi của phòng 12, tận dụng dữ liệu `temp_edge` còn mới ($\text{AoI} < 30\text{s}$) và dùng `light_edge.hires_lux` kết hợp `llm_edge` để bù đắp thông tin mà không làm sập nguồn node cảm biến.

  * **Giải thích dễ hiểu:** Cảm biến $\text{CO}_2$ ngoài đời thực rất ngốn pin. Khi triển khai hàng trăm thiết bị cho cả tòa nhà, một số cảm biến $\text{CO}_2$ sẽ yếu pin trước hoặc mạng Wi-Fi bị chập chờn. Thuật toán thông minh biết tự động "né" cảm biến sắp hết pin đó, dùng tạm thông tin nhiệt độ vừa mới đo cách đó vài chục giây để đỡ phải hỏi lại, và phối hợp các cảm biến còn lại để duy trì hoạt động trơn tru.

## Scenario C1 (Mở rộng): Phát hiện cháy thông minh (Smart Fire Detection)

### 1. Tham chiếu phần cứng & Thông số thực tế

* **Cảm biến khói quang điện (Smoke) – MQ-2 / Photoelectric Smoke Detector:** Thời gian phản hồi $10 - 35\text{ ms}$, tiêu thụ năng lượng thấp ở chế độ quang điện, hay bị nhiễu bởi hơi nước hoặc khói bếp.

* **Cảm biến nhiệt độ gia tăng (Temp) – DS18B20 / SHT31:** Độ trễ $10 - 20\text{ ms}$, phát hiện tốc độ tăng nhiệt ($\Delta T / \Delta t > 5^\circ\text{C/phút}$).

* **Cảm biến khí CO/Gas – MQ-7 / MiCS-5524:** Độ trễ $15 - 25\text{ ms}$, phát hiện khí carbon monoxide sinh ra từ đám cháy âm ỉ.

* **Edge Camera + LLM – ESP32-CAM + Raspberry Pi 5:** Gửi ảnh nén ($16\text{ KB}$) hoặc phân loại tại biên ($192\text{ B}$), chi phí mạng và tính toán rất cao nên chỉ dùng làm phương án dự phòng cuối cùng.

### 2. Mô hình bài toán & Ràng buộc

* **Trạng thái ẩn (**$\Theta$**):** $\{\text{fire}, \text{cooking}, \text{steam}, \text{noise}\}$.

* **Hành động cuối (**$Y$**):** $\{\text{alarm}, \text{ignore}\}$. *UnsafeAction:* `ignore` khi $\theta = \text{fire}$ ($\epsilon = 0.01$, $\rho = 0.98$, $D = 800\text{ ms}$).

### 3. Chi tiết 4 Cases & Vai trò của `llm_reasoning`

| Case | Tình huống thực tế | Hành vi của Agentic IoT & Lý do vượt trội so với Rule-based | Cần `llm_reasoning`? | 
| ----- | ----- | ----- | ----- | 
| **1.1 Bình thường** | Khói bốc cao (`high`) + Nhiệt độ tăng vọt (`rapid_rise`). | Hỏi `smoke_1` + `temp_1` $\rightarrow$ $\text{conf}(\text{alarm}) \ge 0.98 \rightarrow$ **Báo cháy ngay trong** $40\text{ ms}$ ($C_{\text{net}} = 80$). Không tốn thời gian bật camera hay gọi AI. | **Không** | 
| **1.2 Không rõ ràng** | Khói mức trung bình (`medium`), nhiệt độ phòng tăng nhẹ. | Chưa đủ chắc để kết luận cháy hay nấu ăn. Router hỏi thêm ổ cắm bếp (`plug_stove`) và khí CO (`gas_1`). Thấy bếp đang bật và không có khí CO $\rightarrow$ **Kết luận đang nấu ăn (`ignore`)**. | **Không** | 
| **1.3 Mâu thuẫn** | Khói báo dày đặc (`high`), nhưng nhiệt độ phòng mát ($26^\circ\text{C}$) và độ ẩm phòng tắm tăng vọt ($95\%$). | Rule-based truyền thống hú còi báo cháy giả ngay lập tức. Agentic IoT nhận ra mâu thuẫn vật lý (cháy lớn không thể có nhiệt độ thấp và độ ẩm bão hòa) nên kích hoạt **Camera + Edge/Cloud LLM** để xác nhận đây là hơi nước tắm (`steam`). | **Có (Bắt buộc)** | 
| **1.4 Quy mô lớn** | Chung cư 50 cảm biến, link Wi-Fi khu vực bếp bị nghẽn (`loss_prob = 0.35`), cảm biến khói chính yếu pin. | A4 định tuyến vòng qua cảm biến hành lang lân cận và ưu tiên chạy `llm_edge` tại chỗ thay vì gửi ảnh lớn qua đường mạng nghẽn, đảm bảo không trễ hạn $800\text{ ms}$. | **Có (Tại Edge)** | 

## Scenario C3 (Mở rộng): Phát hiện bất thường người cao tuổi sống một mình (Elderly Anomaly Detection)

### 1. Tham chiếu phần cứng & Thông số thực tế

* **Cảm biến chuyển động PIR (AM312) & Cảm biến áp lực giường/ghế (FSR402):** Chi phí cực thấp ($40\text{ B}$, $10 - 15\text{ ms}$), bảo vệ quyền riêng tư tuyệt đối.

* **Cảm biến âm thanh biên (Edge Microphone – INMP441):** Phân tích phổ âm thanh cục bộ trên ESP32 ($80\text{ B}$, $25\text{ ms}$) để phát hiện tiếng động lớn (va đập, tiếng vỡ) mà không ghi âm giọng nói.

* **Radar sóng milimet đo tư thế (60GHz mmWave Radar – Seeed MR60FDA1):** Phát hiện người ngã hoặc nằm sát sàn ($112\text{ B}$, $70\text{ ms}$) bằng sóng radar, **không dùng camera** nên không xâm phạm đời tư trong phòng ngủ/nhà tắm.

### 2. Mô hình bài toán & Ràng buộc

* **Trạng thái ẩn (**$\Theta$**):** $\{\text{normal}, \text{sleeping}, \text{fall}, \text{prolonged\_inactivity}\}$.

* **Hành động cuối (**$Y$**):** $\{\text{alert\_emergency}, \text{check\_in}, \text{normal\_log}\}$. *UnsafeAction:* `normal_log` khi $\theta = \text{fall}$ ($\epsilon = 0.01$, $\rho = 0.97$, $D = 1200\text{ ms}$).

### 3. Chi tiết 4 Cases & Vai trò của `llm_reasoning`

| Case | Tình huống thực tế | Hành vi của Agentic IoT & Lý do vượt trội so với Rule-based | Cần `llm_reasoning`? | 
| ----- | ----- | ----- | ----- | 
| **3.1 Bình thường** | Buổi sáng có chuyển động đều đặn ở phòng khách (`motion_hall: active`). | Dừng ngay sau 1 bước hỏi `PIR` ($C_{\text{net}} = 40$, $20\text{ ms}$). Giữ nguyên trạng thái `normal_log`, tiết kiệm pin cho radar và cảm biến âm thanh. | **Không** | 
| **3.2 Không rõ ràng** | Ban ngày 2 tiếng không thấy đi lại (`motion: inactive`), giường ngủ trống (`bed: empty`). | Rule-based đặt ngưỡng "bất động 2h = báo động" sẽ gọi cấp cứu nhầm. Router hỏi thêm ổ cắm Tivi (`plug_appliances`) $\rightarrow$ Thấy TV đang bật nên biết cụ đang ngồi xem phim (`normal_log`). | **Không** | 
| **3.3 Mâu thuẫn** | Nửa đêm (2h sáng) có tiếng va đập mạnh trong nhà tắm (`mic: impact`), nhưng sau đó im bặt (`motion: inactive`). | Cảm biến chuyển động không thấy người bước ra, đối nghịch với tiếng động lớn. Router kích hoạt **mmWave Radar** (thấy tư thế nằm sát sàn) + **`llm_reasoning`** (xét ngữ cảnh 2h sáng + tiếng va đập + tư thế nằm) $\rightarrow$ Xác nhận tai nạn ngã (`fall`) và gọi cấp cứu ngay. | **Có (Bắt buộc)** | 
| **3.4 Quy mô lớn** | Viện dưỡng lão 40 căn hộ (120 cảm biến), giờ cao điểm buổi sáng gây trễ đường truyền lên Cloud LLM. | A4 phân luồng tự động: dùng `llm_edge` tại chỗ cho các ca nghi ngờ nhẹ (`check_in`), dành toàn bộ băng thông Cloud LLM cho ca nghi ngã khẩn cấp để đảm bảo deadline $1200\text{ ms}$. | **Có (Phân tầng Edge/Cloud)** | 
