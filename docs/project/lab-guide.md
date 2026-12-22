# Hướng dẫn Safeguard Lab

Mô tả giao diện tại commit `c60483a`. Lab là nền tảng nhắn tin nghiên cứu chạy trên máy cá nhân, chỉ dùng nội dung hư cấu. Hiện chưa có Core nào khả dụng.

## Chạy và dừng

Cần Pixi trên Linux x86-64 hoặc WSL. Từ gốc kho, chọn một trong hai lệnh dưới đây. Lần đầu, Pixi tự dựng môi trường riêng `lab` theo `pixi.lock`. Giữ `-e lab` để tránh đồng bộ môi trường mặc định có sẵn.

```bash
# Chế độ thường
pixi run --locked -e lab lab

# Kiểm kỹ thuật với kho phiên riêng
pixi run --locked -e lab lab --db .local/lab-kt/lab.sqlite3 --kiem-thu
```

- Cổng mặc định là 8765. Đổi bằng `--port`. Nếu cổng bận, máy chủ tự chọn cổng khác.
- Kho phiên thường mặc định là `.local/lab/lab.sqlite3`. Đổi bằng `--db`.
- Mở đường dẫn điều khiển in trong cửa sổ máy chủ một lần trên mỗi trình duyệt. Không chia sẻ đường dẫn này.
- Dừng: Ctrl+C. Phiên được lưu trong tệp `--db`, chạy lại với cùng tệp để tiếp tục.
- `--kiem-thu` thêm hai bộ thử có nhãn để kiểm kỹ thuật. Chúng không phải Core và kết quả không nói gì về chất lượng nhận định.

## Dùng ở chế độ thường

1. Tạo phiên hai hoặc ba người ở Danh sách phiên.
2. Chọn tên ở thanh trên để đóng vai người đó, rồi nhắn tin.
3. Chat hỗ trợ ảnh, tệp, tin thoại, trả lời, chuyển tiếp, sửa, thu hồi và xem trước đường dẫn. Trang xem trước là trang của Lab, không mở trang thật.

Giới hạn: 2.000 ký tự và 10 tệp mỗi tin; 10 MiB mỗi tệp, 25 MiB mỗi tin, 200 MiB mỗi phiên. Phiên dạng cũ nhất chỉ nhận 1 tệp mỗi tin.

"Đã gửi" là máy chủ đã lưu. "Đã nhận" là ứng dụng người nhận đã lấy tin. "Đã xem" là bong bóng đã vào vùng nhìn, không chắc người đó đã đọc.

## Phần chỉ hiện khi phiên có Core hoặc bộ thử

- **Dải mốc và Dòng mốc:** các lần nền tảng giao dữ liệu cho Core.
- **Inspector:** ở từng mốc, phần đầu vào đã giao, nhận định trả về, quyết định của nền tảng và phần không còn xem được.
- **Thẻ cảnh báo trong Chat:** do nền tảng quyết định hiện. Nếu căn cứ bị thu hồi, thẻ ở nguyên chỗ và nói rõ căn cứ đã gỡ.

## Phiên cũ và quyền

- Phiên của hệ cũ hoặc bộ thử đã gỡ vẫn mở được, có một dòng nói rõ lý do, và vẫn nhắn tin được.
- Mất quyền điều khiển: vẫn nhắn tin được trong khung đang mở. Mở lại đường dẫn điều khiển để điều khiển tiếp.
- Đường dẫn cũ `/inspect/<phiên>` tự chuyển sang `/lab/<phiên>?i=1`.

## Kiểm sau khi sửa

Chạy `pixi run --locked -e lab test` để kiểm Lab, nhắn tin và các hàm giao diện, rồi mở cả hai chế độ ở rộng 1440 và 375 px.

Chi tiết kỹ thuật: [hợp đồng phiên và Core](lab-phien-core.md), [giao thức nhắn tin](lab-messaging-protocol.md).
