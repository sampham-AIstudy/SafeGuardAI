# Safeguard · 16/12/2026

**STOP toàn bộ nghiên cứu và M4 theo yêu cầu #7788.** Chỉ người dùng có thể cho phép tiếp tục. Việc mở cuộc trò chuyện mới không gỡ STOP. Chưa có lịch mở lại.

Gói #7701 đã nghiệm thu và commit cục bộ tại `94ae1ba` trên nhánh `g3m` (158 tệp khớp bản bàn giao). Kênh giới hạn dữ liệu và nhãn tổng hợp ở kiểm thử kỹ thuật tối thiểu, để nhóm vẫn có thể hình thành giả thuyết và nhận định khoa học. Bốn sai lệch mã băm kế hoạch EXP-008 đến EXP-011 có từ trước, giữ nguyên để bảo toàn lịch sử.

Khi chốt bàn giao, không thấy nhiệm vụ nghiên cứu đang chạy hoặc xếp hàng, lượt chờ, lịch hay sự kiện có thể tự khởi động lại trong OpenBot. Không thấy tiến trình thực nghiệm hay lịch chạy dự án trên WSL. Không kiểm tra tài khoản dịch vụ bên ngoài.

## Mục tiêu và kết quả

Theo [Vision](vision.md), Safeguard cần cảnh báo lừa đảo có căn cứ và điều chỉnh khi thông tin thay đổi. Nền tham chiếu đã nghiệm thu gồm V1, EXP-017 và [Messaging Platform](project/lab-guide.md). Quyền quan sát thực tế và thiết kế sản phẩm còn mở.

- [M1–M3](experiments/m1-m3.md) cho thấy cảnh báo sớm đi kèm báo nhầm, còn M2 mất cả bốn cảnh báo bảo vệ được đối chiếu. Ở M3, chỉ 8/16 đầu ra chữ sau cập nhật hợp lệ. Chưa tách được lỗi hiểu khỏi lỗi sinh câu trả lời.
- [M4](experiments/m4-lich-su.md) đang dở. Qwen3-4B ghi 205/327 lượt trong `.local/m4/dere-probe-01/trace.jsonl`. Kiểm toán #7518 xác nhận máy chủ còn xử lý đầu vào khi chạy nối sau lệnh dừng. Đối chiếu nhật ký máy chủ trong #7614 cho thấy 207 lượt bắt đầu xử lý. Còn tối đa 120 lượt cho 122 mục thiếu theo trần 327. Chưa xác định được hai mục đã bắt đầu nhưng thiếu bản ghi và thời gian còn lại trong trần 4 giờ. Không tự chạy nối hoặc đặt lại hạn mức. Đã đặt dấu dừng `.local/m4/dere.STOP`. Chưa có điểm cuối, chưa chạy Omni cho M4, chưa đổi Lab.

## Câu hỏi còn mở

Mô hình có dùng lịch sử để sửa đúng phần bị bác và giữ phần còn đúng hay chỉ dựa vào cách viết tin mới? Thiết kế đã chọn so ba cách đọc trên DeReLab và kiểm riêng SGD. Chưa xác nhận khả năng phân biệt của phép đo hay tác động lên việc rút cảnh báo.
