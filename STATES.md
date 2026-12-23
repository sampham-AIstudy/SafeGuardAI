# Trạng thái

Cập nhật: 24/12/2026, Research Lead. Trang này chỉ ghi việc chưa xong và giới hạn đang có hiệu lực. Nó không cấp quyền bắt đầu hay chạy tiếp việc nào.

## Bạn cần quyết

Chủ dự án đang đọc báo cáo hiện trạng chi tiết và sẽ tự nêu phần cần xử lý kèm lý do (#10067). Các mục dưới đây chưa được duyệt. Không giao việc hay sửa lỗi trước khi có danh sách đó.

1. **Có dùng ba mức lên tiếng không?** Im lặng, nhắc xác minh, cảnh báo lừa đảo (#9947). Team khuyên có. Nếu dùng, vụ lừa chỉ được nhắc xác minh vẫn tính là bỏ sót, và số lần nhắc ở cuộc lành được báo riêng.
2. **Có cho thử 6 cặp hội thoại tiếng Việt không?** Về người quen xin tiền, cần khoảng bốn người trong nhóm, người làm Core không được xem (#9947). Team khuyên có. Nếu không, chỉ kết luận được trên hội thoại tiếng Anh.
3. **Có duyệt câu mới cho trang Tầm nhìn không?** Đưa cách chia #10036 vào hai chỗ, nguyên văn ở #10049. Tầm nhìn hiện còn dùng nghĩa cũ.
4. **Có cho sửa các lỗi tìm thấy ở đợt kiểm 24/12 không?** Danh sách ở [phần dưới](#lỗi-tìm-thấy-khi-kiểm-7e9a130). Team khuyên có, trước khi bắt đầu Core.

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

## Việc chưa xong

| Việc | Tình trạng | Ai giữ | Kết quả gần nhất | Bước tiếp hoặc đang chờ |
|---|---|---|---|---|
| Chốt ba mức lên tiếng và dạng nhận định Core trả ra | Chờ quyết | Chủ dự án | Đề nghị #9947 | Bạn chọn, rồi Lead gửi quy tắc để duyệt |
| Thử 6 cặp hội thoại tiếng Việt | Chờ quyết | Chủ dự án | Đề nghị #9947 | Bạn chọn, rồi Lead gửi đề bài để duyệt trước khi viết |
| Tìm nốt dữ liệu về sửa và thu hồi tin | Chưa giao | Chưa giao | [Danh mục](docs/evaluation/benchmark-catalog.md) | Kiểm ngắn StateMemBench, MemTX, MemDerive khi được duyệt |
| Sessions và Evaluations dùng chung một đầu vào để chạy cùng một bản Core, có mốc chấm sau thu hồi | Chưa giao | Chưa giao | Chưa có | Cần chốt dạng nhận định trước. Cách chấm sau thu hồi còn bất đồng, xem [cách tính thời điểm](docs/evaluation/temporal-evaluation.md) |
| Đường từ nhận định của Core tới thẻ cảnh báo | Chưa giao | Chưa giao | `simulator/lab/core_runs.py` luôn trả "không cảnh báo" | Cần chốt ba mức trước |
| Sửa thẻ trước khi Core phát cảnh báo | Chưa giao | Chưa giao | Hai lỗi đầu tái hiện được ở `1cf38a6` | Thẻ trích hội thoại khác còn giữ câu trích sau thu hồi. Thu hồi một tin làm mọi thẻ trong cùng hội thoại thành lời chung. Inspector chưa hiện thẻ gốc và tình trạng căn cứ. "Chưa có cảnh báo" dùng chung cho ba tình huống. Thêm bài kiểm cho từng lỗi |
| Thêm bài kiểm cho chỗ bộ kiểm Sessions còn bỏ lọt | Chưa giao | Chưa giao | Reviewer gieo lỗi ở `7e9a130`, 134 bài vẫn đạt. Mã hiện tại chạy đúng | Đầu vào của Core: người gửi, hội thoại của tin, người được bảo vệ, nguồn chuyển tiếp, lộ việc thu hồi về sau. Khóa điều khiển: khóa sai, cookie sai, quyền tệp khóa. Màn hình: thẻ cảnh báo bị ẩn, mất mục "Thiếu và khác lúc đầu" |
| Báo cáo chấm dễ đọc với người không rành kỹ thuật | Chưa giao | Chưa giao | Trang HTML hiện nay | Thêm kết luận đầu trang, tên hệ được chấm, mốc so sánh cạnh điểm |
| Chọn mô hình và hạn mức cho Core đầu tiên | Chưa giao | Chưa giao | Chưa có | Sau khi chốt ba mức, trình chủ dự án duyệt |
| Ngưỡng báo nhầm chấp nhận được | Chờ quyết | Chủ dự án | Chưa có | Chưa cần trả lời trước khi có điểm đầu tiên |
| Bản sao lưu ngoài máy này | Chờ quyết | Chủ dự án | [Kho lưu](docs/archive.md) chỉ nằm trên cùng ổ đĩa. Mã tới `6df2e95` có thêm trên GitHub | Cần bạn cho phép chép ra nơi khác |
| Chặn Core tự đọc tệp đáp án | Chưa giao | Chưa giao | Máy chấm không gửi đáp án, nhưng chưa chặn chương trình được chấm đọc tệp trên máy | Phải xong trước lần chấm Core đầu tiên |
| Đưa mốc đếm từ của SEConvo vào kho | Chưa giao | Chưa giao | Số ở [Evaluations](docs/evaluation/README.md), mã chỉ có trong nhật ký phiên của Lead | Ghi mã và kết quả từng lượt để chạy lại được, trước khi dùng làm mốc so với Core |
| Đổi tên trên màn hình theo cách chia mới | Chờ quyết | Chủ dự án | Designer có danh sách (#10064) | "Chat" thành "Messages", "Phiên" thành "Sessions" ở tiêu đề |

## Lỗi tìm thấy khi kiểm `7e9a130`

Chưa giao ai sửa. Engineer (#10058), Reviewer (#10060) và Designer (#10064) tái hiện trên bản tạm. Chưa thấy dữ liệu thật bị hỏng.

| Mức | Lỗi | Nơi |
|---|---|---|
| Nặng | `verify --full` báo đạt dù không nạp được bộ đề nào | Evaluations |
| Nặng | Ghi hỏng một lần thì đồng hồ của mọi phiên đứng lại | Sessions |
| Nặng | Nội dung trong kho phiên bị đổi, bộ kiểm phát hiện nhưng phiên vẫn chạy tiếp với cả bản cũ lẫn bản mới | Sessions |
| Nặng | Hai máy chủ mở cùng một kho phiên mà không bị chặn. Một bên gặp lỗi 500 và hiện hội thoại cũ | Sessions |
| Nặng | Màn hình ghi "Được bảo vệ" khi chưa có Core | Messages |
| Vừa | Tải lại trang làm mất chữ đang gõ | Messages |
| Vừa | Ở 375 px, đóng trình đơn bằng Esc kéo danh sách lên, tin mới đến mà không thấy | Messages |
| Vừa | Hai máy chủ Sessions trong cùng trình duyệt giành quyền điều khiển của nhau | Sessions |
| Vừa | Tệp khóa điều khiển rỗng có sẵn giữ quyền đọc cho mọi người trên máy | Sessions |
| Vừa | Gửi lại yêu cầu thu hồi với mã đã dùng thì báo thành công mà không thu hồi | Sessions |
| Vừa | Core trả dữ liệu không ghi được thành JSON thì luồng dừng, Inspector không báo lỗi | Inspector |
| Vừa | Lượt chấm bị ngắt giữa chừng không có cách chạy tiếp | Evaluations |
| Vừa | Tên hệ có ký tự U+2028 làm bước chấm hỏng | Evaluations |
| Về sau | Luồng một tin kết thúc bằng thu hồi làm bộ chạy dừng sớm. Hai bộ hội thoại hiện nay không gặp | Evaluations |

Inspector chưa có chỗ hiện số giây, tên mô hình, chi phí, bằng chứng ủng hộ và phản bác. Nên có trước khi nối Core.
