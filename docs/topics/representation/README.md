# Thông tin có bản chất gì, phân loại thế nào, và biểu diễn ra sao để tính toán và so sánh được với nhau?

Tóm tắt: tầm nhìn muốn có một biểu diễn toán học thống nhất, hoặc phối hợp được, cho mọi loại thông tin (Unified Mathematical Information Representation). Khó khăn chính (**Suy luận**): không gian vector chung cho nhiều loại dữ liệu (multimodal embedding) so sánh ngữ nghĩa tốt, nhưng dễ làm mất chi tiết chính xác như số tài khoản, số tiền, tên miền hay thời điểm. Trong khi đó, những chi tiết này thường lại là bằng chứng quyết định. Chưa có hiểu biết nào được kiểm chứng.
Bí danh: vai trò thông tin, vai tro thong tin, unified representation, multimodal embedding, biểu diễn thống nhất, phân loại thông tin, information taxonomy, vector, bieu dien thong tin, phan loai
Rà soát lần cuối: 2026-12-04

## Vì sao quan trọng với Safeguard

- Mọi phép so sánh, tìm kiếm và suy luận về sau đều dựa trên biểu diễn.
- Cách biểu diễn phụ thuộc vào [ranh giới dữ kiện và diễn giải](../fact-vs-interpretation/README.md).
- Cách biểu diễn quyết định cấu trúc của [mạng thông tin](../information-network/README.md).

## Các hướng tiếp cận cần so sánh

- Một không gian vector chung cho mọi loại thông tin.
- Biểu diễn riêng cho từng loại, kèm cơ chế ánh xạ chéo giữa các loại.
- Kết hợp hai lớp: lớp dữ kiện có kiểu để giữ chi tiết chính xác, và lớp vector để so sánh ngữ nghĩa (xem HYP-002).

## Hiểu biết hiện tại

- **Đề xuất, tin cậy trung bình** (từ [ranh giới dữ kiện và diễn giải](../fact-vs-interpretation/README.md#hệ-quả-cho-các-chủ-đề-khác)). Một biểu diễn dùng lại cần phân biệt bốn vai trò:
  - Hiện vật quan sát được.
  - Mệnh đề do nguồn hoặc bộ trích xuất đưa ra, kèm phiên bản, vị trí và độ không chắc chắn.
  - Liên kết suy diễn dùng chung có căn cứ.
  - Kết luận rủi ro của từng lần đánh giá. Phần này không thuộc biểu diễn dùng lại.
  Các vai trò này vẫn tách riêng kể cả khi dùng chung mô hình hoặc kho lưu. Cách phân tầng này độc lập với câu hỏi phân loại thông tin (Q-002).

## Câu hỏi và giả thuyết

### HYP-002 — Cần kết hợp lớp dữ kiện có kiểu với lớp vector; chỉ dùng vector sẽ mất chi tiết quyết định
Trạng thái: phác thảo

### Q-002 — Thông tin liên quan tới hội thoại nên được phân loại theo những chiều nào, và đặc tính nào đáng khai thác cho việc phát hiện lừa đảo?
Trạng thái: phác thảo. Ghi chú: văn bản, hình ảnh, âm thanh, tài liệu, tin nhắn, đường dẫn và metadata không cùng một cấp độ phân loại ([vision.md](../../vision.md), mục 5).

## Điều còn thiếu

- Tổng quan về biểu diễn đa phương thức.
- Tổng quan về cách biểu diễn định danh và giá trị chính xác.

## Lịch sử hiểu biết

- 2026-12-04: khởi tạo. Cùng ngày, theo D5, đổi câu hỏi lớn để gồm cả bản chất và cách phân loại thông tin.
- 2026-12-04: tổng hợp bốn vai trò của thông tin từ Q-001.
