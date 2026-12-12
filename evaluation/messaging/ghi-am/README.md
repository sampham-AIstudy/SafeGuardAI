# Kiểm tra tin thoại trước khi gửi

[Hậu kiểm độc lập D18 và kết luận bàn giao tại `d72cc01`](d18-d72cc01.md).

Người dùng báo nói liên tục khoảng 17 giây nhưng nghe thử bị im lặng. Bản bàn giao trước sửa là `9613cd8`. Lần kiểm này dùng Chromium trên loopback với phiên hư cấu, thay đầu vào của `getUserMedia` bằng một luồng Web Audio. MediaRecorder, bộ giải mã, phần tử nghe thử và máy chủ đều chạy mã thật.

| Khâu | Quan sát |
|---|---|
| Thu | Trên bản sửa, luồng im lặng vẫn báo track đang hoạt động nhưng thanh mức bằng 0. Sóng sin 440 Hz có biên độ 0,2 làm thanh mức lên khoảng 43 trên thang 60. Mức hiển thị dựa trên năng lượng trung bình của mẫu âm trong luồng đưa vào trình ghi. |
| Mã hóa | Trước sửa, luồng im lặng tạo WebM/Opus dài 18,06 giây, 5.335 byte. Đỉnh sau giải mã khoảng 2,1 × 10⁻³⁴ trên thang 0–1. Giao diện cho gửi. Sau sửa, cùng loại đầu vào báo tệp chỉ có im lặng và không hiện nút gửi. |
| Nghe trước khi gửi | Sóng thử thu 17 giây tạo tệp 274.435 byte, giải mã được 16,98 giây, đỉnh 0,203. Đo tín hiệu ở đầu ra phần tử nghe thử được đỉnh 0,201 khi bộ phát đã chạy 0,504 giây. Đây là tín hiệu số trước thiết bị phát. |
| Lưu và tải | Trình nghe thử đọc URL của Blob trong tab. Chỉ khi bấm gửi, trình duyệt mới chuyển byte lên máy chủ. Trong một ca riêng, tệp có tiếng dài 3,12 giây có 51.519 byte. SHA-256 của Blob trước khi gửi và của tệp tải từ cửa sổ người nhận đều là `c315c1d24a7476358272b2782a839c95e1c57129be48c626249b13ef149e2a43`. |

Bản sửa đo mức đầu vào mỗi 100 ms. Khi dừng, trình duyệt quét mẫu trên mọi kênh của tệp đã giải mã. Đỉnh dưới 0,000001 được coi là im lặng thực tế; dưới 0,01 thì cảnh báo âm rất nhỏ nhưng vẫn cho nghe. Nếu không giải mã được bằng bộ phân tích, giao diện ghi rõ chưa kiểm tra được và vẫn cho thử trình phát. Nếu chính trình phát báo lỗi, giao diện báo lỗi nghe thử. Không lưu mẫu đo hay bổ sung dữ liệu vào V1.

## Tái lập

1. Chạy Lab theo [hướng dẫn](../../../docs/project/lab-guide.md), mở cửa sổ một người trong phiên hư cấu mới. Bấm trong trang để trình duyệt cho phép khởi động âm thanh.
2. Trong Console của cửa sổ đó chạy nội dung [thu-trong-tab.js](thu-trong-tab.js). Hai ca thu 17 giây mỗi ca, kiểm thanh mức, trạng thái sau dừng, giải phóng luồng, thời lượng và đỉnh của tệp có tiếng. Mã thử khôi phục nguồn thu khi kết thúc.
3. Để kiểm đường vật lý, tải lại cửa sổ chat, nói một câu hư cấu trong 17 giây, quan sát thanh mức, dừng rồi nghe bằng nút phát. Ghi lại ba kết quả: thanh có nhúc nhích khi nói, thông báo sau dừng, nghe được câu thử hay không. Có thể hủy ngay sau khi nghe, không cần gửi hoặc cung cấp bản thu.

Trình duyệt dùng trong phép thử tổng hợp liệt kê 0 đầu vào âm thanh. Thử nghiệm này xác nhận bản cũ chấp nhận tệp im lặng và việc nghe trước khi gửi diễn ra trước bước lưu kho.

### Xác nhận trên thiết bị vật lý ngày 12-12-2026

Người dùng trực tiếp xác định trình duyệt đã chọn micro ảo Steam làm đầu vào mặc định. Sau khi chọn đúng micro vật lý, chức năng ghi âm hoạt động bình thường. Như vậy nguyên nhân của lần mất tiếng được báo nằm ở khâu chọn đầu vào. Người dùng xác nhận kết quả sử dụng trên thiết bị của mình; số đo trong bảng phía trên thuộc phép thử tổng hợp trên Chromium.

Theo yêu cầu bàn giao, bản dùng cục bộ giữ các cải tiến tại `d72cc01`: thanh mức micro trong khi thu, chặn tệp đã giải mã chỉ có im lặng và cảnh báo tệp có tín hiệu rất nhỏ.

Chạy lại kịch bản trong tab: ca im lặng cho mức 0 và bị chặn; ca có tiếng cho mức 43,0, thời lượng 17,10 giây và đỉnh 0,203. Đã chạy 213 kiểm thử theo hướng dẫn Lab và đối chiếu 22 băm EXP-017. Chỉ thay giao diện ghi âm, hướng dẫn và hồ sơ kiểm thử.

Hậu kiểm bàn giao ngày 12-12-2026 trên mã `d72cc01`: chạy lại lệnh 17 mô-đun trong hướng dẫn Lab đạt 213/213; `python3 evaluation/messaging/dot3-tu-kiem/tai_lap_http.py` đạt 46/46 ca qua HTTP, gồm lưu, mở lại và phát lại; `sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256` khớp 22/22. So với bản đạt [D18 đợt 3](../d18-f008da6/README.md), mã chạy chỉ đổi ở giao diện chat (`chat.js` và `chat-core.js`).
