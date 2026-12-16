# Mốc cảnh báo đầu tiên của V1 trên SGC-250

Theo D43, chạy V1 đã có trước yêu cầu trên toàn bộ 250 hội thoại của bản khóa synthetic-v1. Đây là mốc mô tả, để đối chiếu với hệ tích hợp trên cùng phạm vi chữ. Bộ đọc, quy tắc và ngưỡng của V1 giữ nguyên. Mỗi hội thoại bắt đầu từ trạng thái trống. Chỉ chuyển vai, nội dung chữ theo thứ tự, tên liên hệ và trạng thái lưu danh bạ từ phần đầu vào. Loại các phần đính kèm, kể cả mô tả chữ, để đo riêng thân tin. Không tra liên kết. Lấy lệnh tạo thẻ đầu tiên cho user làm đầu ra của chính sách cảnh báo. Phép đo chưa kiểm việc thẻ đến màn hình. Mốc thời gian là chỉ số tin trong bản gốc.

Bộ chấm gốc xác minh băm dữ liệu, giao thức và dự đoán. Kết quả hoàn chỉnh 250/250. Trong 125 ca lừa đảo, có 15 lệnh tạo thẻ tại mốc tham chiếu, 9 lệnh sau mốc, 1 lệnh sớm và 100 ca bị bỏ sót. Có 12/125 ca lành nhận lệnh tạo thẻ. Hệ giải được cả hai vế ở 5/28 cặp gần giống nhau. Độ trễ trung bình 0,71 tin chỉ tính trên 24 ca cảnh báo từ mốc trở đi. Xem [kết quả gộp](aggregate.json).

Chưa quy lỗi cho truy xuất, đọc quan hệ hay ngưỡng. Mức bỏ sót áp dụng cho cấu hình chữ và định nghĩa cảnh báo ở trên. SGC-250 là nguồn nội bộ cân bằng, nhãn thời điểm do hướng dẫn xác lập, đã có lộ một phần thông tin sau khóa. Xem [kiểm nguồn](../../docs/topics/evaluation/existing-evidence-by-data-need.md). Kết quả không dùng để chỉnh hệ theo ca hoặc suy ra hiệu quả triển khai.

Run the command from the repository root with a new private output directory. Per-case predictions stay under .local and only aggregate statistics are shared.

```sh
python3 -m experiments.sgc_v1.run .local/sgc-v1-replay
```
