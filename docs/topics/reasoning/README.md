# Suy luận mở, có hiệu chỉnh, độc lập giữa các lần đánh giá, mà vẫn đủ nhanh, bằng cách nào?

Tóm tắt: hệ thống cần xét nhiều cách diễn giải, tìm cả bằng chứng lẫn phản chứng, không bị giới hạn ở các kịch bản lừa đảo đã biết, và không kế thừa kết luận cũ làm tiền đề. Có ba câu hỏi chính (**Suy luận**):
- Mô hình ngôn ngữ lớn có thể suy luận tìm lời giải thích hợp lý nhất (abductive reasoning), nhưng độ tin cậy nó đưa ra có khớp với thực tế không (calibration)?
- Đo khả năng phát hiện loại lừa đảo chưa từng thấy bằng cách nào?
- Đánh giá lại toàn bộ sau mỗi tin nhắn thì độc lập nhưng tốn kém. Đánh giá nối tiếp thì rẻ nhưng dễ tự củng cố.

Chưa có hiểu biết nào được kiểm chứng.
Bí danh: ACH, competing hypotheses, reasoning, abductive, suy luận mở, calibration, hiệu chỉnh, bằng chứng và phản chứng, argumentation, suy luan
Rà soát lần cuối: 2026-12-04

## Vì sao quan trọng với Safeguard

- Đây là năng lực đánh giá nguy cơ.
- Kết quả suy luận quyết định [vòng đời cảnh báo](../warning-lifecycle/README.md).
- Suy luận dựa trên [mạng thông tin](../information-network/README.md).

## Các hướng tiếp cận cần so sánh

- Mô hình ngôn ngữ lớn suy luận tìm lời giải thích hợp lý nhất.
- Suy luận xác suất.
- Suy luận dựa trên luận cứ (argumentation).
- Kết hợp các hướng trên.

## Hiểu biết hiện tại

- **Đề xuất, tin cậy trung bình** (từ [ranh giới dữ kiện và diễn giải](../fact-vs-interpretation/README.md#hệ-quả-cho-các-chủ-đề-khác)). Trả lời một phần Q-007:
  - Đánh giá độc lập được dùng lại biểu diễn đủ điều kiện, nhưng phải chấm lại nguy cơ từ đầu vào ở mốc mới.
  - Kết quả cũ chỉ được dùng *sau* lần đánh giá mới, để so trạng thái và quyết định gửi cập nhật hay thu hồi.
  - Thiếu quan sát là một điều kiện bất định cần tính tới, không phải bằng chứng.
- **Đề xuất.** Có thể dùng thao tác so sánh các giả thuyết cạnh tranh (ACH) để bổ trợ việc tìm bằng chứng và phản chứng. Nghiên cứu thực nghiệm về hiệu quả của ACH cho kết quả pha trộn. [ACH](../../sources/analysis-of-competing-hypotheses.md).
- Cơ chế chặn kết luận cũ quay lại qua đường gián tiếp và phép thử đối chứng nằm ở Q-015 và HYP-005 trong [ranh giới dữ kiện và diễn giải](../fact-vs-interpretation/README.md).

## Câu hỏi và giả thuyết

### Q-005 — Độ tin cậy mà mô hình đưa ra có khớp với tần suất đúng thực tế không?
Trạng thái: phác thảo

### Q-006 — Đo khả năng phát hiện lừa đảo chưa từng thấy bằng cách nào?
Trạng thái: phác thảo. Liên quan [đo lường](../evaluation/README.md).

### Q-007 — Phần nào được dùng lại giữa các lần đánh giá (biểu diễn), phần nào bắt buộc làm lại (kết luận)?
Trạng thái: mở, đã trả lời một phần. Phụ thuộc Q-001.
2026-12-04: phác thảo → mở, đã trả lời một phần (xem "Hiểu biết hiện tại").

## Điều còn thiếu

- Tổng quan về suy luận tìm lời giải thích hợp lý nhất bằng mô hình ngôn ngữ lớn, và về khả năng hiệu chỉnh của chúng.
- Tổng quan về hệ suy luận dựa trên luận cứ.

## Lịch sử hiểu biết

- 2026-12-04: khởi tạo.
- 2026-12-04: tổng hợp từ Q-001, Q-015, HYP-005: những gì được dùng lại và những gì phải làm lại giữa các lần đánh giá (Q-007 trả lời một phần), cùng ACH.
