# Trạng thái

Cập nhật: 23/12/2026, Research Lead. Trang này chỉ ghi việc chưa xong và giới hạn đang có hiệu lực. Nó không cấp quyền bắt đầu hay chạy tiếp việc nào.

## Bạn cần quyết

1. **Có dùng ba mức lên tiếng không?** Im lặng, nhắc xác minh, cảnh báo lừa đảo (#9947). Team khuyên có. Nếu dùng, vụ lừa chỉ được nhắc xác minh vẫn tính là bỏ sót, và số lần nhắc ở cuộc lành được báo riêng.
2. **Có cho thử 6 cặp hội thoại tiếng Việt không?** Về người quen xin tiền, cần khoảng bốn người trong nhóm, người làm Core không được xem (#9947). Team khuyên có. Nếu không, chỉ kết luận được trên hội thoại tiếng Anh.

## Từng phần đang ở đâu

| Phần | Hiện trạng | Đọc thêm |
|---|---|---|
| Lab › Sessions | Messages và Inspector dùng được. Chưa có cảnh báo thật | [Sessions](docs/lab/README.md) |
| Lab › Evaluations | Đã nối 10 bộ công khai. Chưa chấm Core hay mô hình nào, chưa coi là xong (#9945) | [Evaluations](docs/evaluation/README.md) |
| Core | Chưa có mã, chưa chọn mô hình | [Core](docs/core/README.md) |

Thứ tự làm là Sessions, Evaluations rồi Core (#9474). [Cách chia các phần](README.md#dự-án-được-chia-thế-nào) theo #10036.

## Giới hạn đang có hiệu lực

- Chỉ chủ dự án được cho bắt đầu Core hoặc chạy tiếp nghiên cứu đã dừng. Giới hạn về dịch vụ và mô hình nằm ở [Core](docs/core/README.md#giới-hạn-dịch-vụ-và-mô-hình).
- Gán nhãn từng tin đã dừng, chỉ làm lại khi chủ dự án yêu cầu (#9879).
- Chưa push. Trước lần push tới phải xem lại việc công khai kho, giấy phép và điều khoản (#9676).
- Chưa quyết việc nới giới hạn cho bộ dữ liệu có lời người thật (#9752). Đến khi quyết, Lead đặt mức chỉ xem mẫu đã công bố và cấu trúc.
- Lab ở cổng 8780 chạy từ `.local/lab-thu-ma/c60483a`, lưu phiên ở `.local/lab-thu-nguoi-dung`. Không xóa hai chỗ này khi Lab còn được dùng.

## Việc chưa xong

| Việc | Tình trạng | Ai giữ | Kết quả gần nhất | Bước tiếp hoặc đang chờ |
|---|---|---|---|---|
| Chốt ba mức lên tiếng và dạng nhận định Core trả ra | Chờ quyết | Chủ dự án | Đề nghị #9947 | Bạn chọn, rồi Lead gửi quy tắc để duyệt |
| Thử 6 cặp hội thoại tiếng Việt | Chờ quyết | Chủ dự án | Đề nghị #9947 | Bạn chọn, rồi Lead gửi đề bài để duyệt trước khi viết |
| Tìm nốt dữ liệu về sửa và thu hồi tin | Chưa giao | Chưa giao | [Danh mục](docs/evaluation/benchmark-catalog.md) | Kiểm ngắn StateMemBench, MemTX, MemDerive khi được duyệt |
| Sessions và Evaluations dùng chung một đầu vào để chạy cùng một bản Core, có mốc chấm sau thu hồi | Chưa giao | Chưa giao | Chưa có | Cần chốt dạng nhận định trước. Cách chấm sau thu hồi còn bất đồng, xem [cách tính thời điểm](docs/evaluation/temporal-evaluation.md) |
| Đường từ nhận định của Core tới thẻ cảnh báo | Chưa giao | Chưa giao | `simulator/lab/core_runs.py` luôn trả "không cảnh báo" | Cần chốt ba mức trước |
| Sửa thẻ trước khi Core phát cảnh báo | Chưa giao | Chưa giao | Hai lỗi đầu tái hiện được ở `1cf38a6` | Thẻ trích hội thoại khác còn giữ câu trích sau thu hồi. Thu hồi một tin làm mọi thẻ thành lời chung. Inspector chưa hiện thẻ gốc và tình trạng căn cứ. "Chưa có cảnh báo" dùng chung cho ba tình huống. Thêm bài kiểm cho từng lỗi |
| Thêm bài kiểm cho hai chỗ bộ kiểm Sessions còn bỏ lọt | Chưa giao | Chưa giao | Có từ trước các đợt dọn | Mất dấu "thu hồi sau mốc" trong đầu vào của Core. Nhánh trả lời khi khóa điều khiển sai |
| Báo cáo chấm dễ đọc với người không rành kỹ thuật | Chưa giao | Chưa giao | Trang HTML hiện nay | Thêm kết luận đầu trang, tên hệ được chấm, mốc so sánh cạnh điểm |
| Chọn mô hình và hạn mức cho Core đầu tiên | Chưa giao | Chưa giao | Chưa có | Sau khi chốt ba mức, trình chủ dự án duyệt |
| Ngưỡng báo nhầm chấp nhận được | Chờ quyết | Chủ dự án | Chưa có | Chưa cần trả lời trước khi có điểm đầu tiên |
| Bản sao lưu ngoài máy này | Chờ quyết | Chủ dự án | [Kho lưu](docs/archive.md) chỉ nằm trên cùng ổ đĩa | Cần bạn cho phép chép ra nơi khác |
