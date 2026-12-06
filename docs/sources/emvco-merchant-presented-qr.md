# QR thanh toán EMV (chế độ người bán hiển thị) và giải mã QR

Tóm tắt: mã QR thanh toán là một chuỗi dữ liệu có kiểu và có mã kiểm lỗi, không có cơ chế chứng thực người phát hành trong phần đã đọc. Đọc ngày 2026-12-06.

**Phạm vi đã đọc.** Đặc tả EMVCo QRCPS Merchant-Presented Mode v1.1 (tháng 11/2020, 50 trang) qua [bản sao của bên thứ ba](https://mvallim.github.io/emv-qrcode/docs/EMVCo-Merchant-Presented-QR-Specification-v1.1.pdf), không phải trang emvco.com. Văn bản được trích thô từ PDF; tìm theo từ khóa chứ chưa đọc từng mục. Tài liệu [sbv.gov.vn](https://sbv.gov.vn/documents/d/sbv_portal/587715) mở được nhưng phông chữ làm văn bản không đọc được; chỉ nhận ra tiêu đề mang số hiệu TCCS 04:2024/NHNN và nhắc QR Code, chưa đọc nội dung. Vì vậy chưa có căn cứ về cấu trúc mã VietQR của NAPAS.

- **Dữ kiện.** Dữ liệu là chuỗi đối tượng dạng ID, độ dài, giá trị; ID hai chữ số 00–99, độ dài hai chữ số, giá trị 1–99 ký tự. Phương thức khởi tạo 11 là QR tĩnh dùng cho nhiều giao dịch, 12 là QR động mới cho mỗi giao dịch. Thông tin tài khoản người bán dùng ID 02–51; ID 63 là CRC, tính theo ISO/IEC 13239 với đa thức 0x1021 và giá trị đầu 0xFFFF trên toàn bộ đối tượng (§4.7.3).
- **Dữ kiện.** Bên mua lại tiền (acquirer) “kiểm tra tính hợp lệ của thông tin tài khoản người bán” khi xử lý giao dịch (phần tổng quan). Tìm theo từ khóa “signature”, “authentic”, “tamper” trong văn bản đã trích không có kết quả.
- **Suy luận.** CRC chỉ bảo vệ khỏi lỗi sao chép, không phải khỏi giả mạo: ai cũng tính được CRC cho nội dung tùy ý. Quyết định ai nhận tiền do bên xử lý thanh toán, không do mã.
- **Chỉ thấy trích đoạn tìm kiếm.** Benchmark giải mã của Dynamsoft (hãng bán SDK) trên 536 ảnh, 1.232 mã: WeChat OpenCV 48,89% và ZXing 31,87% tổng thể, thấp hơn nhiều ở ảnh mờ. Nghiên cứu độc lập trên Sensors 2022 (ZXing, ZBar, OpenCV gần giới hạn lấy mẫu) có xếp hạng không thống nhất với benchmark của hãng. Chưa mở nguyên văn hai nguồn; không có số cho ảnh chụp màn hình.
