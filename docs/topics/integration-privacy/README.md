# Ranh giới xử lý dữ liệu

Safeguard hướng tới tích hợp phía máy chủ với nhà vận hành. [Sessions](../../lab/session-contract.md) mô phỏng giao đủ phần của tin mới ở đúng mốc. Không còn lựa chọn cho phép hoặc cấm đọc từng phần khi gửi. Quyền điều khiển Lab, khả năng xem Chat từng vai và điều kiện truy cập dữ liệu ngoài Sessions là ba việc riêng.

## Dữ liệu nhạy cảm, bản gốc và lịch sử

Với từng luồng, xác định chủ thể, mục đích, ai có thể xem, nơi xử lý, thời gian giữ, điều kiện tái sử dụng và cách kiểm khi một quyền thay đổi. Bao gồm cả bên thứ ba bị nhắc đến, tệp, bản chép lời, chỉ mục, nhật ký, bản xuất và các dẫn xuất. Hai tệp trùng byte có thể khác quyền. Chặn đọc sau này không thu hồi được byte đã giao.

Thu hồi trong Chat không đồng nghĩa với yêu cầu xóa dữ liệu theo luật. Core nhận nội dung thu hồi mới kèm trạng thái. Phần bị ẩn trước đây vẫn phải ẩn khi mở lại, phát lại hay xuất dữ liệu. [Phân tích thay đổi và mất quyền](../warning-lifecycle/information-change.md).

## Tra cứu bên ngoài

Khả năng gọi dịch vụ không trao quyền gửi hội thoại, tên miền, tài khoản hay tệp. Đánh giá tiết lộ qua cả truy vấn, nhật ký và bên nhận. Tham khảo [thu thập có giới hạn](../information-gathering/README.md). Việc một bot nhận được tin gửi cho nó không chứng minh nhà vận hành đọc được hội thoại cá nhân [mã hóa đầu cuối](../../sources/messaging-e2ee-safety.md).

## Cảnh báo và giải thích

Ràng buộc mỗi trích dẫn với nguồn, phiên bản, vai nhận và phần có thể hiển thị. Đối chiếu thẻ, dữ liệu Inspector và bản xuất riêng để tìm rò rỉ. Kiểm hai luồng cùng lịch sử, một bên thiếu sự kiện sửa, để đo thời gian thẻ lỗi thời kéo dài.

[Quy định Việt Nam](../../sources/vn-personal-data-protection-2026.md), [quyền xóa](../../sources/vn-erasure-rights-law91-nd356.md) và [phạm vi EU](../../sources/eu-gdpr-communications-and-automated-decisions.md) là ghi chú có ngày. Cần xác minh lại từng cơ sở áp dụng trước khi xử lý dữ liệu thật.
