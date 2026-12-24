# Trạng thái

Cập nhật: 24/12/2026, Research Lead. Trang này chỉ ghi việc đang làm và giới hạn đang có hiệu lực. Nó không cấp quyền bắt đầu hay chạy tiếp việc nào.

## Đang làm

Team đang xem Messages hiện có gì và hoạt động thế nào (#10094). Lượt này chỉ đọc và thử, không sửa mã. Các vấn đề và việc còn thiếu nằm ở [danh sách việc](TASKS.md), chia theo Sessions, Evaluations, Core và việc chung (#10075) để xử lý dần. Chưa lỗi nào được giao sửa. Chủ dự án chọn việc của Messages sau khi đọc kết quả.

| Việc | Tình trạng | Ai giữ | Đang chờ |
|---|---|---|---|
| Tìm hiểu Messages hiện tại | Đang làm | Engineer: cách hoạt động. Designer: dùng thử. Researcher: dựng được tình huống nào. Lead tổng hợp | Ba phần kết quả |
| Chọn việc của Messages | Chờ quyết | Chủ dự án | Kết quả tìm hiểu ở trên |

## Từng phần đang ở đâu

| Phần | Hiện trạng | Đọc thêm |
|---|---|---|
| Lab › Sessions | Messages dùng được. Inspector mới chạy với hai bộ thử, chưa từng hiện kết quả Core thật. Chưa có cảnh báo thật | [Sessions](docs/lab/README.md) |
| Lab › Evaluations | Đã nối 10 bộ công khai. Chưa bộ nào đủ để kết luận Core tự nhận ra lừa đảo. Chưa chấm Core hay mô hình nào, chưa coi là xong (#9945) | [Evaluations](docs/evaluation/README.md) |
| Core | Chưa có mã, chưa chọn mô hình | [Core](docs/core/README.md) |

Thứ tự làm là Sessions, Evaluations rồi Core (#9474). [Cách chia các phần](README.md#dự-án-được-chia-thế-nào) theo #10036.

## Giới hạn đang có hiệu lực

- Chỉ chủ dự án được cho bắt đầu Core hoặc chạy tiếp nghiên cứu đã dừng. Giới hạn về dịch vụ và mô hình nằm ở [Core](docs/core/README.md#giới-hạn-dịch-vụ-và-mô-hình).
- Gán nhãn từng tin đã dừng, chỉ làm lại khi chủ dự án yêu cầu (#9879).
- GitHub đang ở `6df2e95`, kho công khai và chưa có tệp giấy phép. Các commit sau đó chỉ có trên máy này. Team chỉ push khi chủ dự án yêu cầu. Việc xem lại công khai, giấy phép và điều khoản (#9676) chưa làm.
- Chưa quyết việc nới giới hạn cho bộ dữ liệu có lời người thật (#9752). Đến khi quyết, Lead đặt mức chỉ xem mẫu đã công bố và cấu trúc.
- Sessions của chủ dự án dùng cổng 8780, chạy từ `.local/lab-thu-ma/c60483a`, lưu phiên ở `.local/lab-thu-nguoi-dung`. Lúc kiểm 24/12 nó đang tắt. Không xóa hai chỗ này. [Cách mở lại](docs/lab/README.md#mở-lại-lab-đang-dùng).
