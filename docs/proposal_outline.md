# Đề cương nghiên cứu (khung)

> Hiện mới có heading. Mỗi mục ghi một dòng về những gì cần viết và trỏ tới phần tương ứng trong [ROADMAP.md](ROADMAP.md). Phần nội dung sẽ được viết ở M5.

## 1. Đặt vấn đề
Viết về bối cảnh IoT agent tự trị trên edge, hạn chế của static chaining, rule-based và ML ở scenario đã chọn, rồi nêu mục tiêu nghiên cứu, RQ1–RQ3 và 2 metric (Orchestration Cost, TSR). Xem ROADMAP §0, §1, §2, §4.1.

## 2. Related work
Viết các nhóm: smart home automation dạng rule-based, ML cho nhận diện tình trạng nhà, LLM reasoning cho IoT, Age of Information, SFC, RCSP, AND-OR search / POMDP, adaptive submodularity, service composition, agent trên edge, IoAT. Nêu rõ gap. Xem ROADMAP §8.

## 3. Mô hình bài toán
Viết định nghĩa hình thức: task `T = (g, 𝒞, B, D)`, agent và mode, context `x_t` có AoI, routing decision `a_t = (i, c, p)`, chi phí `C_net`, mục tiêu và ràng buộc, kèm ví dụ của scenario chính. Xem ROADMAP §3, §4.

## 4. Phương pháp đề xuất
Viết A1 → A4 (pseudocode, độ phức tạp, tính chất) và vai trò của LLM reasoning. Xem ROADMAP §5.

## 5. Thiết kế thực nghiệm
Viết về kịch bản, tham số quét, baseline (static, reactive, learning-based), ablation cho RQ2, 2 metric chính và giả thuyết H1–H6, gồm cả các vùng mà phương pháp đề xuất không thắng. Xem ROADMAP §6.

## 6. Kết quả dự kiến và đóng góp
Viết về C1–C3 và cách từng đóng góp trả lời RQ1–RQ3. Xem ROADMAP §1.

## 7. Kế hoạch thực hiện
Viết các milestone M0–M6 (M6 là hardware) và tiêu chí "xong" của từng mốc. Xem ROADMAP §7.
