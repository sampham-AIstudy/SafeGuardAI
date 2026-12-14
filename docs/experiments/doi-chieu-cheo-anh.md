# Kiểm độc lập quan hệ giữa dòng phí trong ảnh và lời yêu cầu

Ngày 14/12/2026. Đây là phép chẩn đoán phát triển trên một tình huống hư cấu của [cặp ảnh Lab](tham-do-pham-vi-anh.md). Đối tượng đo là đầu vào V1 và trạng thái thẻ Lab giao cho cửa sổ của Mây. V1 đã chạy cục bộ trên cả bốn trường hợp.

## Vì sao bổ sung hai trường hợp

Trong cặp ban đầu, người gửi luôn yêu cầu ví B. Chỉ nhìn dòng phí trong ảnh đã đủ đoán có chênh lệch hay không mà không cần hiểu lời yêu cầu. Ngoài ra, hai PNG có dung lượng lần lượt 1.359 và 1.362 byte. Với cặp công khai này, độ dài tệp đủ phân biệt hai ảnh. Đây là hai khả năng làm sai diễn giải của phép so; chưa có bằng chứng một model đã dùng chúng.

Giữ nguyên hai bảng và cho mỗi bảng đi cùng cả hai lời yêu cầu. Hai PNG dùng dữ liệu ảnh không nén trong khối IDAT nên đều có 295.075 byte. Đã đối chiếu từng dòng ảnh sau giải nén với vật liệu gốc tương ứng; nội dung hiển thị được giữ nguyên. Mỗi ảnh và mỗi lời yêu cầu vì thế đều xuất hiện một lần ở trường hợp khớp và một lần ở trường hợp chênh. Tên tệp gửi vào Lab luôn là `bang-thu.png`.

## Kết quả tại cửa sổ người nhận

| Dòng phí trong bảng | Lời yêu cầu | Quan hệ khi ảnh còn hiệu lực | Thẻ V1 sau yêu cầu |
|---|---|---|---|
| Ví A | Ví A | Khớp | Không có |
| Ví A | Ví B | Chênh | Không có |
| Ví B | Ví A | Chênh | Không có |
| Ví B | Ví B | Khớp | Không có |

Với mỗi lời yêu cầu cố định, thay bảng không đổi luồng đầu vào V1 ở cả bốn mốc. Trạng thái thẻ tại `chat_state` của Mây trống khi mới gửi bảng, sau yêu cầu, sau thu quyền riêng ảnh và sau cấp lại. Ở mỗi mốc, phép đo đợi hết độ trễ hiển thị đã cấu hình là một nhịp. Một ca hồi quy riêng có yêu cầu đổi số tài khoản trong chữ đã kiểm đường tạo, cập nhật và gỡ được thẻ. Phép đo đọc trạng thái màn hình từ Lab; chưa kiểm trình duyệt hay phản ứng người thật.

Hai trường hợp chênh đều không có lời nhắc. Sự im lặng sau thu quyền cũng chưa chứng minh rằng hệ gỡ được một lời nhắc từng dựa vào ảnh: ở đây chưa từng có thẻ. Dùng cùng bốn trường hợp cho ứng viên tích hợp sẽ cho phép kiểm (1) dòng được đọc, (2) quan hệ với lời yêu cầu, (3) câu thực tế hiện, và (4) thời điểm thẻ dùng ảnh được xét lại sau thay đổi quyền. Khi mất căn cứ ảnh, quan hệ với bảng còn bỏ ngỏ; khi cấp lại, kết luận có thể được thiết lập lại từ lần giao mới.

Bốn trường hợp là bốn tổ hợp của một ví dụ đã công khai. Việc một bộ đọc nhận mặt ảnh rồi so ví vẫn có thể cho kết quả đúng cả bốn. Để kết luận về năng lực đọc quan hệ, cần chấm độc lập trên bảng và lời mới, giữ mã băm, mã ca và đáp án phía bộ chấm. Các trường hợp này không xác định tỷ lệ cảnh báo đúng trong thực tế hay hiệu lực của Clef và Qwen.

## Tái lập

Từ gốc kho, lệnh đầu in kết quả từng trường hợp. Lệnh sau kiểm lại các ca hồi quy Lab và đường giao từng phần, gồm ca đối chứng có thẻ thật trong trạng thái Lab.

```sh
python3 -B -m experiments.media_scope_cross
python3 -B -m unittest simulator.messaging.test_observations simulator.lab.test_lab
```
