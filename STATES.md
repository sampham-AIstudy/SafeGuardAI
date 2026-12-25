# Trạng thái

Cập nhật: 25/12/2026, Research Lead. Trang này chỉ ghi việc đang làm và giới hạn đang có hiệu lực. Nó không cấp quyền bắt đầu hay chạy tiếp việc nào.

## Đang làm

Đợt sửa lỗi Messages (#10113) đã xong ở `817b249`. Còn mở: `M4` chờ thiết kế thẻ của Core. `M12` và `M15` bỏ qua theo quyết định của chủ dự án (#10185). Các việc khác nằm ở [danh sách việc](TASKS.md) và chưa được giao.

| Việc | Tình trạng | Ai giữ | Đang chờ |
|---|---|---|---|
| `M18`: [ảnh, ghi âm, ba người và tự chạy](docs/audit-2026-12-24.md#m18) | Xong ở `57cda2f`, Reviewer chấp nhận và đồng ý mời thử (#10393). Designer chưa xem lại đợt sửa cuối | Lead | Chủ dự án thử bản ở cổng 8782 |
| `M9` `M10`: [lưu rồi diễn lại](docs/audit-2026-12-24.md#m9) | Bản đầu xong ở `d66083a`. Chủ dự án đã thử, chưa thấy chỗ nào chưa ổn (#10331) | Lead | Chủ dự án trả lời có dùng bản mới thay bản cũ không |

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
- Sessions của chủ dự án dùng cổng 8780, chạy từ `.local/lab-thu-ma/c60483a`, lưu phiên ở `.local/lab-thu-nguoi-dung`. Lúc kiểm 24/12 nó đang tắt. Bốn phiên thử cũ và các bản sao của chúng đã xóa theo yêu cầu (#10206), lần mở sau bắt đầu với danh sách trống. Không xóa hai chỗ này. [Cách mở lại](docs/lab/README.md#mở-lại-lab-đang-dùng).
- Bản mới cho chủ dự án thử (#10313) dùng cổng 8781, chạy từ `.local/lab-thu-moi/9e6945d`, lưu phiên ở `.local/lab-thu-moi`. Bản cùng mã ở cổng 8782 có bộ thử để xem Inspector đã tắt theo yêu cầu (#10328), lưu phiên ở `.local/lab-thu-moi/inspector`. Cả hai tách hẳn khỏi bản cổng 8780. Không xóa khi chưa hỏi.
- Bản có `M16` đến `M18` cho chủ dự án thử dùng cổng 8782, chạy từ `.local/lab-thu-m18/57cda2f`, lưu phiên ở `.local/lab-thu-m18`. Nó dùng chung khóa điều khiển với bản cổng 8781 để mở được cả hai trong một trình duyệt. Không xóa khi chưa hỏi.
