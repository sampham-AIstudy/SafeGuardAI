# Cấu trúc nào chứa được quan hệ tường minh, tiềm ẩn và quan hệ phát hiện muộn?

Tóm tắt: các mẩu thông tin trong hội thoại có quan hệ với nhau, cả tường minh lẫn tiềm ẩn. Không gian thông tin không chỉ mở rộng mà còn biến đổi: thông tin có thể được sửa, thay thế, xóa hoặc mất hiệu lực, và quan hệ cũng như ý nghĩa của chúng cũng có thể đổi (Evolving Information Space). Một chi tiết xuất hiện sớm có thể chỉ trở nên quan trọng khi gặp thông tin đến sau. Chưa chọn cấu trúc biểu diễn. Phát hiện quan hệ tiềm ẩn bằng cách so từng cặp sẽ có chi phí tăng theo bình phương số mẩu thông tin (**Suy luận**), nên cần cơ chế sinh ứng viên. Chưa có hiểu biết nào được kiểm chứng.
Bí danh: information network, evolving information space, không gian thông tin biến đổi, knowledge graph, temporal graph, hypergraph, đồ thị, quan hệ muộn, mang thong tin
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

## Câu hỏi và giả thuyết

### Q-003 — Cấu trúc nào chứa được quan hệ nhiều chiều, có thời gian và có độ không chắc chắn?
Trạng thái: phác thảo

### Q-004 — Sinh ứng viên quan hệ tiềm ẩn thế nào, và khi nào cần xem lại một chi tiết cũ?
Trạng thái: phác thảo

## Điều còn thiếu

- Tổng quan về đồ thị động (dynamic graph) và về dự đoán liên kết (link prediction) theo thời gian.

## Lịch sử hiểu biết

- 2026-12-04: khởi tạo. Cùng ngày, theo D5, bổ sung ý không gian thông tin biến đổi.
