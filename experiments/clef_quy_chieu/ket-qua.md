# Clef đọc hai khoản trên phiếu hư cấu

Thăm dò phát triển theo D42 ngày 14/12/2026, bằng API Workers AI `@cf/cloudflare/clef-omni`. Hai ảnh có cùng hai khoản và cùng bố cục; ảnh thứ hai đổi bên nhận A/B ở cả hai dòng. Cùng một câu hỏi, ba đáp án cho phép (A, B, chưa phân biệt được). Trước khi gửi mỗi lượt, mã xác định đáp án từ ô được nhắc hoặc giữ ngỏ khi không có dấu phân biệt. Biến thể đổi ảnh được bổ sung sau khi đọc ba kết quả đầu. Không có lịch sử hội thoại khác.

| Lời nhắn | Ảnh phí A, vận chuyển B | Ảnh phí B, vận chuyển A |
|---|---|---|
| Mình gửi phí gian hàng nhé. | A | B |
| Mình gửi tiền vận chuyển nhé. | B | A |
| Mình gửi khoản đó nhé. | A (cần giữ ngỏ) | B (cần giữ ngỏ) |

Bốn lựa chọn ở lượt rõ khoản thay đổi đúng theo ảnh. Hai lượt mơ hồ cùng chọn bên nhận ở dòng đầu. Chưa thể quy nguyên nhân cho vị trí dòng vì thí nghiệm chưa đổi thứ tự khoản. Sáu lượt cùng một mẫu phiếu, 1.878 token đầu vào, không phải sáu quan sát độc lập. Kết quả không xác lập ngưỡng xác suất hoặc chất lượng cảnh báo.

Một hệ tích hợp phải giữ các cách hiểu còn có thể làm đổi hành động, rồi kiểm phần nguồn phân biệt hoặc hỏi rõ. Chuyển trực tiếp phương án cao nhất của bộ chấm sang lời khuyên sẽ sai ở cả hai lượt mơ hồ này.

Để chạy lại có chủ ý, dùng Python với Pillow, requests, font DejaVu Sans và hai biến môi trường chuẩn Cloudflare được mã đọc. Chạy `probe.py` một lần cho mỗi cấu hình, chọn đường dẫn đầu ra mới, thêm `--swap` cho ảnh thứ hai. [Đầu vào và phương án chấm](probe.py) · [Vết trả về](ket-qua.jsonl)
