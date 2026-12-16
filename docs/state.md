# Safeguard · 16/12/2026

**Toàn dự án đang tạm dừng** theo yêu cầu #7701 trong kênh mini-safeguard. Người dùng đã xem gói #7614 và chỉ yêu cầu hoàn thiện phần vận hành. Chưa có lịch mở lại.

## Mục tiêu và kết quả

Theo [Vision](vision.md), Safeguard cần cảnh báo lừa đảo có căn cứ và điều chỉnh khi thông tin thay đổi. Nền tham chiếu đã nghiệm thu gồm V1, EXP-017 và [Messaging Platform](project/lab-guide.md). Quyền quan sát thực tế và thiết kế sản phẩm còn mở.

- [M1–M3](experiments/m1-m3.md) cho thấy cảnh báo sớm đi kèm báo nhầm, còn M2 mất cả bốn cảnh báo bảo vệ được đối chiếu. Ở M3, chỉ 8/16 đầu ra chữ sau cập nhật hợp lệ. Chưa tách được lỗi hiểu khỏi lỗi sinh câu trả lời.
- [M4](experiments/m4-lich-su.md) đang dở. Qwen3-4B ghi 205/327 lượt trong `.local/m4/dere-probe-01/trace.jsonl`. Kiểm toán #7518 xác nhận máy chủ còn xử lý đầu vào khi chạy nối sau lệnh dừng. Đối chiếu nhật ký máy chủ trong #7614 cho thấy 207 lượt bắt đầu xử lý. Còn tối đa 120 lượt cho 122 mục thiếu theo trần 327. Chưa xác định đủ thời gian đã dùng. Đã đặt dấu dừng `.local/m4/dere.STOP`. Chưa có điểm cuối, chưa chạy Omni cho M4, chưa đổi Lab.

## Câu hỏi còn mở

Mô hình có dùng lịch sử để sửa đúng phần bị bác và giữ phần còn đúng hay chỉ dựa vào cách viết tin mới? Thiết kế đã chọn so ba cách đọc trên DeReLab và kiểm riêng SGD. Chưa xác nhận khả năng phân biệt của phép đo hay tác động lên việc rút cảnh báo.
