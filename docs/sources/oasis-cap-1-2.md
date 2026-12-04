# Ghi chú nguồn: sự kiện cảnh báo trong CAP 1.2

Tóm tắt: Common Alerting Protocol phân biệt cảnh báo đầu tiên, cập nhật và hủy. Thông điệp cập nhật hoặc hủy tham chiếu thông điệp trước đó.

Nguồn đã mở 2026-12-04. [OASIS, Common Alerting Protocol v1.2, 2010, §3.2.1–3.2.2](https://docs.oasis-open.org/emergency/cap/v1.2/CAP-v1.2-os.html).

- **Dữ kiện.** Trường `msgType` phân biệt `Alert`, `Update` và `Cancel`. `Update` thay thế các thông điệp cũ được chỉ trong `references`. `Cancel` hủy các thông điệp được tham chiếu. Tiêu chuẩn cũng có định danh thông điệp, thời điểm gửi và thời điểm hết hiệu lực của thông tin.
- **Dữ kiện.** Đặc tả quy định định dạng trao đổi thông điệp cảnh báo. Phần này không quy định chỉ số để chấm cảnh báo oan hoặc độ đúng của quyết định hủy.
