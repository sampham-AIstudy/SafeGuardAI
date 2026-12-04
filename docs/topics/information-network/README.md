# Cấu trúc nào chứa được quan hệ tường minh, tiềm ẩn và quan hệ phát hiện muộn?

Tóm tắt: các mẩu thông tin trong hội thoại có quan hệ với nhau, cả tường minh lẫn tiềm ẩn. Không gian thông tin không chỉ mở rộng mà còn biến đổi: thông tin có thể được sửa, thay thế, xóa hoặc mất hiệu lực, và quan hệ cũng như ý nghĩa của chúng cũng có thể đổi (Evolving Information Space). Một chi tiết xuất hiện sớm có thể chỉ trở nên quan trọng khi gặp thông tin đến sau. Chưa chọn cấu trúc biểu diễn. Phát hiện quan hệ tiềm ẩn bằng cách so từng cặp sẽ có chi phí tăng theo bình phương số mẩu thông tin (**Suy luận**), nên cần cơ chế sinh ứng viên. Chưa có hiểu biết nào được kiểm chứng.
Bí danh: bitemporal, hai truc thoi gian, information network, evolving information space, không gian thông tin biến đổi, knowledge graph, temporal graph, hypergraph, đồ thị, quan hệ muộn, mang thong tin
Rà soát lần cuối: 2026-12-04

## Vì sao quan trọng với Safeguard

- Đây là nền của việc [suy luận](../reasoning/README.md).
- Cấu trúc phụ thuộc vào cách [biểu diễn](../representation/README.md).

## Các hướng tiếp cận cần so sánh

- Đồ thị thuộc tính có yếu tố thời gian (temporal property graph).
- Hypergraph, cho quan hệ nhiều chiều.
- Đồ thị tri thức (knowledge graph).
- Mô hình xác suất dạng factor graph.

Tiêu chí so sánh: biểu diễn được quan hệ nhiều chiều, thời gian và độ không chắc chắn.

## Hiểu biết hiện tại

- **Đề xuất, tin cậy trung bình** (từ [ranh giới dữ kiện và diễn giải](../fact-vs-interpretation/README.md#hệ-quả-cho-các-chủ-đề-khác)). Mỗi quan hệ suy ra cần ghi kèm căn cứ, thời gian, phạm vi định danh và loại liên kết.
  - Hai quan hệ có thể chung một gốc. Ví dụ: một quan hệ suy từ ảnh được chuyển tiếp, quan hệ kia suy từ kết quả OCR của chính ảnh đó. Khi đó không được đếm chúng thành hai căn cứ độc lập.
  - Khi một căn cứ mất hiệu lực, kiểm lại các quan hệ phụ thuộc vào nó, và xét xem còn đường hỗ trợ nào khác còn hiệu lực không.
- **Suy luận, tin cậy cao.** Thời điểm thông tin có hiệu lực và thời điểm Safeguard biết được nó là hai trục thời gian khác nhau (bitemporal). Cả hai đều cần cho một không gian thông tin biến đổi. [Thời gian hai trục](../../sources/temporal-database-jensen-1992.md).

## Câu hỏi và giả thuyết

### Q-003 — Cấu trúc nào chứa được quan hệ nhiều chiều, có thời gian và có độ không chắc chắn?
Trạng thái: phác thảo

### Q-004 — Sinh ứng viên quan hệ tiềm ẩn thế nào, và khi nào cần xem lại một chi tiết cũ?
Trạng thái: phác thảo

## Điều còn thiếu

- Tổng quan về đồ thị động (dynamic graph) và về dự đoán liên kết (link prediction) theo thời gian.

## Lịch sử hiểu biết

- 2026-12-04: khởi tạo. Cùng ngày, theo D5, bổ sung ý không gian thông tin biến đổi.
- 2026-12-04: thêm yêu cầu về căn cứ của quan hệ, gốc chung và thời gian hai trục, từ Q-001.
