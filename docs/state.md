# Safeguard · 17/12/2026

Theo [Vision](vision.md), mục tiêu là để Safeguard tự nhận biết, liên kết và khai thác thông tin đa phương thức được phép dùng, suy luận về dấu hiệu lừa đảo rồi xét lại nhận định khi nguồn thay đổi. Nền tảng quyết định chính sách và can thiệp.

**Phạm vi hiện tại.** Người dùng mở lại nghiên cứu và phát triển V2 ở #7883. **M4 vẫn dừng.** Giữ nguyên các giới hạn về dữ liệu, quyền riêng tư, dịch vụ, môi trường và chi phí. Chỉ dùng dữ liệu hư cấu tối thiểu để kiểm kỹ thuật trong Lab. #7936 chỉ điều chỉnh định hướng và cấu hình điều phối. Không triển khai tiếp V2 hay chạy thực nghiệm trong nhiệm vụ này. Sau bàn giao, chờ chỉ dẫn của người dùng. Chưa chọn hướng phát triển tiếp theo.

## V2 trong [Safeguard Lab](project/lab-guide.md)

**Integrated Engineering Baseline** là mốc tích hợp kỹ thuật hiện tại. Lab đã chạy luồng chữ và ảnh với mô hình thật, tách nguồn theo hội thoại và quyền đọc. Inspector hiển thị nguồn, liên kết, truy vấn và nhận định. V1 xử lý thẻ độc lập.

Trong phiên hư cấu #7921, sau ảnh hóa đơn, yêu cầu chuyển gấp sang tài khoản khác làm nhận định chuyển sang đáng ngại. Khi sửa thành hủy yêu cầu, hệ trở về chưa thấy dấu hiệu đáng ngại. Truy vấn bổ sung không tìm thêm nguồn mới. Đã quan sát hệ loại kết quả cũ khi rút quyền. Lệnh đã gửi có thể chạy hết ở máy chủ mô hình. Việc loại kết quả không bảo đảm xóa dữ liệu gốc khỏi kho phiên.

## Lựa chọn tạm thời và phần chưa xác minh

- [Bộ đọc và suy luận](../simulator/lab/v2_model.py) dùng chung Qwen3-VL-4B Instruct Q4_K_M cục bộ từ M1. Ảnh được chuyển thành mô tả và chữ, có thể sai chữ hoặc ghép nhầm dòng. System 2 chỉ nhận văn bản, chưa xem trực tiếp ảnh gốc.
- [Đồ thị](../simulator/lab/v2_graph.py) được dựng lại từ nguồn hiện có quyền. Heuristic liên kết theo cùng tin, trả lời đúng phiên bản và dấu hiệu chung. Các mức tối đa 4 cạnh mỗi nguồn, 2 bước và 8 nguồn mỗi lượt được đặt thủ công.
- [Luồng đánh giá](../simulator/lab/v2_agent.py) trong giao diện Lab phụ thuộc vào Inspector gửi yêu cầu. Cũng có thể gọi trực tiếp [API của Inspector](../simulator/lab/server.py) bằng `GET …/v2`. Mô hình có thể yêu cầu tìm thêm một lần và chỉ đánh giá lại khi có nguồn mới.

Các lựa chọn này mô tả bản đang có. Kiến trúc tham chiếu vẫn là giả thuyết. Chưa xác minh độ chính xác, khả năng tự tìm phản chứng trong hội thoại dài, mức khái quát, hiệu quả tính toán hay đóng góp riêng của từng cơ chế. Đội lựa chọn hướng tiếp theo theo giá trị khoa học và mục tiêu tổng thể.

## Bằng chứng đã có

- Từ gốc kho, `LAB_V2_LIVE=1 python3 -m unittest discover -s simulator/lab -t .` đạt 113 kiểm thử, có cảnh báo kết nối SQLite chưa đóng. Sau khi bổ sung hiển thị nguồn cuối và ca sửa tin cũ, `LAB_V2_LIVE=1 python3 -m unittest simulator.lab.test_v2_agent simulator.lab.test_v2_graph` đạt 12 kiểm thử có phần trùng với lượt trước. Đã kiểm cú pháp JS bằng `node --check` và chạy `git diff --check`. Đây là kiểm kỹ thuật, chưa đo độ chính xác.
- [M1–M3](experiments/m1-m3.md) cho thấy cảnh báo sớm đi kèm báo nhầm, còn M2 mất cả bốn cảnh báo bảo vệ được đối chiếu. Ở M3, chỉ 8/16 đầu ra chữ sau cập nhật hợp lệ. Chưa tách được lỗi hiểu khỏi lỗi sinh câu trả lời.
- [M4](experiments/m4-lich-su.md) đang dở. Qwen3-4B ghi 205/327 lượt trong `.local/m4/dere-probe-01/trace.jsonl`. Kiểm toán #7518 xác nhận máy chủ còn xử lý đầu vào khi chạy nối sau lệnh dừng. Đối chiếu nhật ký máy chủ trong #7614 cho thấy 207 lượt bắt đầu xử lý. Còn tối đa 120 lượt cho 122 mục thiếu theo trần 327. Chưa xác định được hai mục đã bắt đầu nhưng thiếu bản ghi và thời gian còn lại trong trần 4 giờ. Không tự chạy nối hoặc đặt lại hạn mức. Đã đặt dấu dừng `.local/m4/dere.STOP`. Chưa có điểm cuối, chưa chạy Omni cho M4.
