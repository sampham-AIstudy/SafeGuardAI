# Trạng thái

Cập nhật: 26/12/2026, Research Lead. Trang này chỉ ghi việc đang làm và giới hạn đang có hiệu lực. Nó không cấp quyền bắt đầu hay chạy tiếp việc nào.

## Đang làm

Messages đã xong đến `M18` ở `57cda2f` cho giai đoạn chưa có Core (#10402). Còn mở: `M4` chờ thiết kế thẻ của Core. `M12` và `M15` bỏ qua theo quyết định của chủ dự án (#10185). Các việc khác nằm ở [danh sách việc](TASKS.md) và chưa được giao.

**Khép hẳn phần nền của Sessions** (#10509): chủ dự án duyệt làm cả bốn việc `N3`, `S15`, `S16`, `T6`, rồi chuyển Lab sang bản mới và gửi đường dẫn để thử.

- Engineer sửa từ `285151b`. Reviewer kiểm bản Engineer bàn giao. Lead sao lưu kho rồi mới chuyển Lab ở cổng 8782.
- `N3`: Core xét riêng từng cuộc trò chuyện (#10474).
- `S15`: chỉ giữ kết quả của bản Core hiện tại và bản ngay trước.
- Không dùng Core hay mô hình nào.

Sessions ở cổng 8782 và 8781 đang tắt (kiểm ngày 26/12).

**Bộ tình huống tự dựng bằng Messages:** chủ dự án cho phép về nguyên tắc, nhưng chưa tạo, cần thảo luận thêm (#10450). Chưa ai được soạn dàn ý hay viết tình huống.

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
- Sessions chính của chủ dự án dùng cổng 8782 (#10405), chạy từ `.local/lab-thu-m18/4d522e1` (#10444), lưu phiên ở `.local/lab-thu-m18`. Lab đang chạy theo OpenBot, OpenBot khởi động lại thì phải bật lại. [Cách mở lại](docs/lab/README.md#mở-lại-lab-đang-dùng). Bản trước `57cda2f` và bản sao kho `sao-luu-2026-12-25` nằm cùng thư mục, không xóa khi chưa hỏi.
- Bản cũ ở cổng 8780 (`.local/lab-thu-ma/c60483a`, phiên ở `.local/lab-thu-nguoi-dung`) đã tắt và được thay. Không xóa hai chỗ này.
- Bản mới cho chủ dự án thử (#10313) dùng cổng 8781, chạy từ `.local/lab-thu-moi/9e6945d`, lưu phiên ở `.local/lab-thu-moi`. Bản cùng mã ở cổng 8782 có bộ thử để xem Inspector đã tắt theo yêu cầu (#10328), lưu phiên ở `.local/lab-thu-moi/inspector`. Cả hai tách hẳn khỏi bản cổng 8780. Không xóa khi chưa hỏi.
- Bản cổng 8782 dùng chung khóa điều khiển với bản cổng 8781 để mở được cả hai trong một trình duyệt.
