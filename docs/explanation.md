# Giải thích đề tài một cách đơn giản

> File này dành cho người chưa biết gì về đề tài. Không cần biết lập trình hay toán. Bản kỹ thuật đầy đủ nằm ở [ROADMAP.md](ROADMAP.md).

## 1. Bối cảnh: một ngôi nhà thông minh

Một ngôi nhà thông minh có nhiều thiết bị: cảm biến khói, cảm biến nhiệt độ, cảm biến độ ẩm đất, camera, ổ cắm thông minh...

Trong đề tài, mỗi thiết bị được coi là một **agent**. Có thể hình dung agent như một "nhân viên" nhỏ: tự lo việc của mình, và trả lời khi được hỏi.

Khi nhà cần làm một việc, ví dụ "có nên tưới cây bây giờ không?", hệ thống phải **hỏi một số thiết bị** rồi mới quyết định.

## 2. Vấn đề

Mỗi lần hỏi một thiết bị là phải gửi tin nhắn qua mạng và chờ trả lời. Việc này tốn:
- đường truyền mạng (tin nhắn càng lớn, đi càng xa thì càng tốn);
- pin của thiết bị;
- thời gian chờ.

Hỏi **quá nhiều** thì tốn kém. Hỏi **quá ít** thì dễ quyết định sai.

Câu hỏi của đề tài: **làm sao hỏi vừa đủ, hỏi đúng thiết bị, đúng lúc, mà vẫn làm xong việc một cách đáng tin cậy?**

## 3. Một ví dụ đời thường

Hãy nghĩ tới một bác sĩ giỏi. Bác sĩ không bắt mọi bệnh nhân làm hết tất cả xét nghiệm. Bác sĩ hỏi vài câu trước. Nếu đã rõ bệnh thì kê đơn luôn. Nếu chưa rõ thì mới cho làm thêm xét nghiệm phù hợp.

Đề tài muốn ngôi nhà thông minh làm việc giống như bác sĩ giỏi đó.

**Ví dụ tưới cây:**
1. Hệ thống hỏi cảm biến mưa trước, vì nó ở gần và hỏi rẻ.
2. Nếu cảm biến báo **mưa to** thì chắc chắn không cần tưới. Dừng luôn, không hỏi thêm ai.
3. Nếu **không mưa** thì hỏi tiếp cảm biến độ ẩm đất. Đất khô thì tưới, đất ướt thì thôi.
4. Nếu cảm biến mưa **báo không rõ** thì hỏi thêm dự báo thời tiết hoặc một cảm biến khác, cho tới khi đủ chắc.

Mỗi lần, các bước sẽ khác nhau, tuỳ vào câu trả lời trước đó. Đó là ý **"thích nghi"**.

## 4. Ba điều hệ thống của nhóm để ý

1. **Mục đích của việc cần làm.** Việc khác nhau thì cần hỏi những thiết bị khác nhau. Không có một danh sách cố định dùng cho mọi việc.
2. **Thông tin còn mới hay đã cũ.** Dự báo thời tiết lấy 10 phút trước thì vẫn dùng được, không cần hỏi lại cho tốn. Số liệu từ 3 tiếng trước thì có thể đã sai, nên hỏi lại.
3. **Tình trạng của mạng và thiết bị.** Thiết bị hết pin, hoặc đường mạng tới nó bị nghẽn, thì chuyển sang hỏi thiết bị khác hoặc đi đường khác.

## 5. AI (LLM) được dùng vào đâu?

LLM là loại AI hiểu và viết được ngôn ngữ, giống ChatGPT.

Trong đề tài, LLM chỉ dùng để **suy luận khi tình huống khó**, ví dụ khi các cảm biến báo trái ngược nhau. Lúc đó LLM giúp "đọc" tình huống, giống như một người có kinh nghiệm.

Gọi LLM cũng phải gửi tin nhắn qua mạng, và tin nhắn khá lớn. Vì vậy hệ thống **chỉ gọi LLM khi thật sự cần**. Tình huống dễ thì hệ thống tự quyết.

## 6. Đo thế nào là tốt?

Nhóm chỉ đo hai con số:

| Con số | Ý nghĩa | Muốn |
|---|---|---|
| **Tỉ lệ hoàn thành việc** (Task Success Rate) | Làm 100 lần thì bao nhiêu lần làm đúng | Cao, và không được thấp hơn mức yêu cầu (ví dụ 95 lần trên 100) |
| **Chi phí điều phối** (Orchestration Cost) | Tổng lượng tin nhắn phải gửi qua mạng để làm xong việc | Càng thấp càng tốt |

Chi phí được tính giống như gửi bưu kiện: **bưu kiện càng nặng, đi qua càng nhiều trạm trung chuyển thì càng tốn.** Ở đây bưu kiện là tin nhắn, còn trạm là các chặng trong mạng.

Nói gọn: **luôn giữ tỉ lệ làm đúng ở mức cao, và trong điều kiện đó thì tốn càng ít càng tốt.**

## 7. So với các cách đang có

| Cách | Làm thế nào | Điểm yếu |
|---|---|---|
| Danh sách cố định | Lần nào cũng hỏi đúng một danh sách thiết bị, theo thứ tự cố định | Tốn, vì hỏi cả những thiết bị không cần |
| Luật "nếu... thì..." | Ví dụ: "nếu khói vượt ngưỡng thì báo cháy" | Nhanh và rẻ, nhưng dễ sai khi tình huống lạ. Ví dụ: nấu ăn cũng làm chuông báo cháy kêu |
| Học máy | Học từ dữ liệu cũ để đoán | Cần nhiều dữ liệu, thường phải hỏi hết thiết bị, và gặp khó khi có thiết bị hỏng |

Nhóm **không** nói cách mới lúc nào cũng tốt hơn. Với việc đơn giản, luật "nếu... thì..." có thể vừa rẻ vừa đúng. Nhóm sẽ chỉ ra cả những trường hợp cách mới thắng lẫn những trường hợp không.

## 8. Nhóm làm theo thứ tự nào?

1. Chọn một tình huống trong nhà mà cách cũ hay làm sai, ví dụ chuông báo cháy kêu vì nấu ăn.
2. **Mô phỏng trên máy tính trước**: tạo ra hàng nghìn tình huống giả, rồi so sánh các cách với nhau.
3. **Sau đó mới thử trên thiết bị thật.**

## 9. Từ điển nhỏ

| Từ | Nghĩa đơn giản |
|---|---|
| Agent | Một thiết bị hoặc chương trình nhỏ, tự làm việc của nó và trả lời khi được hỏi |
| Capability | Việc mà một agent làm được, ví dụ "đo mưa", "chụp ảnh" |
| Composition (ghép dịch vụ) | Chọn và kết hợp nhiều agent để cùng làm xong một việc |
| Orchestration (điều phối) | Sắp xếp hỏi ai, hỏi lúc nào, gửi tin qua đường nào |
| Intent | Mục đích của việc cần làm |
| Context | Tình hình hiện tại: đã biết những gì, mạng và thiết bị đang ra sao |
| Belief | Hệ thống đang tin điều gì là đúng, và tin chắc tới mức nào |
| Age of Information | Thông tin được tạo ra cách đây bao lâu, tức là nó còn mới hay đã cũ |
| LLM | Loại AI hiểu và viết được ngôn ngữ, giống ChatGPT |
| Simulation (mô phỏng) | Chạy thử trên máy tính bằng các tình huống giả lập |
