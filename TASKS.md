# Danh sách việc

Cập nhật: 24/12/2026, Research Lead. Đây là nơi duy nhất giữ các vấn đề chưa xử lý để làm dần (#10071). [Trạng thái](STATES.md) chỉ ghi việc đang làm và giới hạn đang có hiệu lực.

**Hiện chưa việc nào được giao.** Có tên trong danh sách không có nghĩa là được phép làm. Chủ dự án chọn nhóm hoặc mã, rồi Lead mới giao.

## Cách dùng

- **Mỗi lần làm một nhóm nhỏ.** Xong và kiểm lại rồi mới chọn nhóm tiếp. Thứ tự nhóm là đề nghị của Lead, chủ dự án đổi lúc nào cũng được.
- **Bấm vào mã** để xem khi nào gặp, hệ quả và vị trí trong mã.
- **Vấn đề mới** được thêm mã mới. Mã cũ không dùng lại.
- **Mức:** Nặng, Vừa, Nhẹ, Thiếu (chưa làm, không phải lỗi). Dấu `*` là mức do Lead xếp.

| Tình trạng | Nghĩa |
|---|---|
| Chờ | Chưa được chọn |
| Đã chọn | Chủ dự án muốn xử lý, chưa bắt đầu |
| Đang làm | Đã giao, ghi tên người giữ |
| Chờ kiểm | Đã sửa, người khác đang kiểm lại |
| Xong | Đã kiểm, ghi mã commit |
| Bỏ qua | Chủ dự án quyết không làm, ghi lý do |

## Các nhóm

| Nhóm | Số việc | Xong |
|---|---:|---:|
| 1. Không để hệ báo ổn khi thực ra không ổn | 4 | 0 |
| 2. Giữ phiên không hỏng, không lẫn | 4 | 0 |
| 3. Quyền điều khiển và bài kiểm | 7 | 0 |
| 4. Chốt thiết kế trước Core | 9 | 0 |
| 5. Chuẩn bị chỗ nối cho Core | 11 | 0 |
| 6. Thước đo năng lực | 10 | 0 |
| 7. Dễ dùng, dễ đọc | 9 | 0 |
| 8. Kho mã và sao lưu | 5 | 0 |
| **Tổng** | **59** | **0** |

## Nhóm 1. Không để hệ báo ổn khi thực ra không ổn

Người xem và người chấm không còn bị hiểu nhầm. Ít việc, không phải chờ quyết định về Core.

| Mã | Việc | Mức | Cần có trước | Tình trạng |
|---|---|---|---|---|
| [M1](docs/audit-2026-12-24.md#m1) | Màn hình ghi "Được bảo vệ" kèm hình khiên khi chưa có Core | Nặng | Không | Chờ |
| [M2](docs/audit-2026-12-24.md#m2) | "Chưa có cảnh báo cho bạn" dùng chung cho ba tình huống | Nặng | Không | Chờ |
| [I3](docs/audit-2026-12-24.md#i3) | Có loại lỗi của Core không hiện ở Inspector | Vừa | Không | Chờ |
| [E1](docs/audit-2026-12-24.md#e1) | Máy chấm báo "đạt" khi không nạp được bộ đề nào | Nặng | Không | Chờ |

## Nhóm 2. Giữ phiên không hỏng, không lẫn

Phiên đã lệch thì dừng, một lỗi ghi không kéo theo phiên khác, hai máy chủ không dùng chung một kho.

| Mã | Việc | Mức | Cần có trước | Tình trạng |
|---|---|---|---|---|
| [S1](docs/audit-2026-12-24.md#s1) | Dữ liệu phiên đã lệch nhưng vẫn phân tích tiếp | Nặng | Không | Chờ |
| [S2](docs/audit-2026-12-24.md#s2) | Một lần ghi hỏng làm đồng hồ của mọi phiên đứng lại | Nặng | Không | Chờ |
| [S3](docs/audit-2026-12-24.md#s3) | Hai máy chủ mở cùng một kho phiên mà không bị chặn | Nặng* | Không | Chờ |
| [S7](docs/audit-2026-12-24.md#s7) | Có thể để lại phiên tạo dở | Vừa* | Không | Chờ |

## Nhóm 3. Quyền điều khiển và bài kiểm

Nếu sau này các chỗ này hỏng thì bài kiểm phải báo. Cần xong trước khi nối Core.

| Mã | Việc | Mức | Cần có trước | Tình trạng |
|---|---|---|---|---|
| [T1](docs/audit-2026-12-24.md#t1) | Bài kiểm không phát hiện khi Core bị giao sai người gửi, sai cuộc trò chuyện hoặc lộ việc thu hồi về sau | Nặng* | Không | Chờ |
| [T2](docs/audit-2026-12-24.md#t2) | Bài kiểm không phát hiện khi khóa điều khiển sai vẫn được cho qua | Nặng* | Không | Chờ |
| [T3](docs/audit-2026-12-24.md#t3) | Bài kiểm không phát hiện khi thẻ cảnh báo bị ẩn hoặc Inspector mất mục "Thiếu và khác lúc đầu" | Vừa* | Không | Chờ |
| [T4](docs/audit-2026-12-24.md#t4) | Bộ kiểm trình duyệt chưa ổn định | Nhẹ* | Không | Chờ |
| [S4](docs/audit-2026-12-24.md#s4) | Hai Sessions trong cùng trình duyệt giành quyền điều khiển của nhau | Vừa | Không | Chờ |
| [S5](docs/audit-2026-12-24.md#s5) | Tệp khóa có thể để mọi người dùng trên máy đọc được | Vừa | Không | Chờ |
| [S6](docs/audit-2026-12-24.md#s6) | Báo thu hồi thành công dù tin chưa thu hồi | Vừa | Không | Chờ |

## Nhóm 4. Chốt thiết kế trước Core

Phần lớn là thảo luận và quyết định, chưa phải viết mã Core.

| Mã | Việc | Mức | Cần có trước | Tình trạng |
|---|---|---|---|---|
| [C1](docs/audit-2026-12-24.md#c1) | Chưa chốt Core trả ra cái gì | Thiếu | Chủ dự án duyệt | Chờ |
| [C2](docs/audit-2026-12-24.md#c2) | Chưa có đường từ nhận định tới cảnh báo, chưa chốt quy tắc lên tiếng | Thiếu | C1, và chủ dự án chốt ba mức lên tiếng (#9947) | Chờ |
| [N2](docs/audit-2026-12-24.md#n2) | Chưa thống nhất cách chấm sau khi tin bị thu hồi | Thiếu | Chủ dự án duyệt cách chấm | Chờ |
| [N3](docs/audit-2026-12-24.md#n3) | Hai cuộc trong một phiên dùng chung lịch sử, khác với định hướng Core | Vừa* | Chủ dự án xác nhận chủ ý | Chờ |
| [C4](docs/audit-2026-12-24.md#c4) | Tám câu hỏi kỹ thuật chưa đủ để nghiệm thu | Thiếu | Không | Chờ |
| [C5](docs/audit-2026-12-24.md#c5) | Các điều kiện trước thí nghiệm Core đầu tiên chưa được khóa | Thiếu | C1, N2 | Chờ |
| [C6](docs/audit-2026-12-24.md#c6) | Chưa chọn mô hình và hạn mức cho Core đầu tiên | Thiếu | C2, rồi chủ dự án duyệt | Chờ |
| [C3](docs/audit-2026-12-24.md#c3) | Các ý trong định hướng vẫn là giả thuyết | Thiếu | Cho phép bắt đầu Core | Chờ |
| [C7](docs/audit-2026-12-24.md#c7) | Chưa có ngưỡng báo nhầm chấp nhận được | Thiếu | Chủ dự án, sau khi có điểm đầu tiên | Chờ |

## Nhóm 5. Chuẩn bị chỗ nối cho Core

Cùng một bản Core quan sát được ở Sessions và chấm được ở Evaluations.

| Mã | Việc | Mức | Cần có trước | Tình trạng |
|---|---|---|---|---|
| [N1](docs/audit-2026-12-24.md#n1) | Chưa chạy được cùng một bản Core ở cả hai nơi | Nặng* | C1 | Chờ |
| [I1](docs/audit-2026-12-24.md#i1) | Chưa có chỗ hiện nhận định có cấu trúc | Thiếu | C1 | Chờ |
| [I2](docs/audit-2026-12-24.md#i2) | Chưa hiện số giây, mô hình, nhà cung cấp, chi phí | Thiếu | Không | Chờ |
| [I4](docs/audit-2026-12-24.md#i4) | Không mở được Inspector ở chế độ thường | Thiếu | Có bản Core đầu tiên | Chờ |
| [I5](docs/audit-2026-12-24.md#i5) | Chưa so được hai bản Core cạnh nhau, chưa có chỗ ghi câu hỏi của thí nghiệm | Thiếu | Không | Chờ |
| [M3](docs/audit-2026-12-24.md#m3) | Thẻ cảnh báo có thể giữ lại câu đã thu hồi | Nặng* | Không | Chờ |
| [M4](docs/audit-2026-12-24.md#m4) | Thu hồi một tin làm mọi thẻ trong cùng cuộc trò chuyện thành lời chung chung | Nặng* | Không | Chờ |
| [S8](docs/audit-2026-12-24.md#s8) | Sửa mã Core mà quên đổi mã bản thì có thể dùng lại bộ nhớ cũ | Vừa* | Không | Chờ |
| [E2](docs/audit-2026-12-24.md#e2) | Chương trình được chấm có thể tự đọc tệp đáp án trên máy | Nặng* | Không | Chờ |
| [E5](docs/audit-2026-12-24.md#e5) | Bài chấm có thu hồi ở cuối bị dừng sớm | Nặng về sau | Không | Chờ |
| [E14](docs/audit-2026-12-24.md#e14) | Mốc đếm từ chưa chạy lại được từ dự án | Vừa* | Không | Chờ |

## Nhóm 6. Thước đo năng lực

Biết rõ điểm nào nói được gì, và lấp dần chỗ chưa đo được.

| Mã | Việc | Mức | Cần có trước | Tình trạng |
|---|---|---|---|---|
| [E8](docs/audit-2026-12-24.md#e8) | Chưa bộ nào đủ để kết luận Core tự nhận ra lừa đảo | Nặng* | E10, E11, E13 | Chờ |
| [E13](docs/audit-2026-12-24.md#e13) | Suy luận tự chủ chưa có phép đo nào | Thiếu | Không | Chờ |
| [E11](docs/audit-2026-12-24.md#e11) | Thiếu dữ liệu cho nhiều kiểu lừa | Thiếu | Không | Chờ |
| [E10](docs/audit-2026-12-24.md#e10) | Chưa đo được trên hội thoại tiếng Việt | Thiếu | Chủ dự án quyết việc thử 6 cặp hội thoại (#9947) | Chờ |
| [E9](docs/audit-2026-12-24.md#e9) | BothBosu và PALIMPSEST chưa đạt tiêu chuẩn "uy tín cao" | Vừa* | Chủ dự án quyết giữ hay bỏ | Chờ |
| [E12](docs/audit-2026-12-24.md#e12) | Quyền dùng SP-DocVQA chưa xác minh đầy đủ | Vừa* | Chủ dự án quyết nếu phải đăng ký | Chờ |
| [E3](docs/audit-2026-12-24.md#e3) | Lượt chấm bị ngắt giữa chừng thì kẹt | Vừa | Không | Chờ |
| [E4](docs/audit-2026-12-24.md#e4) | Tên chương trình có ký tự ngắt dòng đặc biệt làm bước chấm hỏng | Vừa | Không | Chờ |
| [E6](docs/audit-2026-12-24.md#e6) | Báo cáo chấm khó hiểu với người ngoài | Nhẹ* | Không | Chờ |
| [E7](docs/audit-2026-12-24.md#e7) | Không ghi tổng CPU và đỉnh GPU dù mã có thu | Nhẹ | Không | Chờ |

## Nhóm 7. Dễ dùng, dễ đọc

Sửa xen kẽ khi đã động vào cùng chỗ.

| Mã | Việc | Mức | Cần có trước | Tình trạng |
|---|---|---|---|---|
| [M5](docs/audit-2026-12-24.md#m5) | Tải lại trang làm mất chữ đang gõ | Vừa | Không | Chờ |
| [M6](docs/audit-2026-12-24.md#m6) | Tin mới đến mà không thấy trên màn hình nhỏ | Vừa | Không | Chờ |
| [M7](docs/audit-2026-12-24.md#m7) | Ô sửa tin cuối bị khuất một phần | Nhẹ | Không | Chờ |
| [M8](docs/audit-2026-12-24.md#m8) | Các chi tiết nhỏ về giao diện | Nhẹ | Không | Chờ |
| [I6](docs/audit-2026-12-24.md#i6) | Còn từ khó hiểu | Nhẹ | Không | Chờ |
| [I7](docs/audit-2026-12-24.md#i7) | Các lỗi hiển thị nhỏ đã biết từ trước | Nhẹ | Không | Chờ |
| [D2](docs/audit-2026-12-24.md#d2) | Tên trên màn hình chưa theo cách chia mới | Nhẹ* | Chủ dự án duyệt tên | Chờ |
| [D3](docs/audit-2026-12-24.md#d3) | Trang hướng dẫn Sessions khó đọc | Nhẹ* | Không | Chờ |
| [S9](docs/audit-2026-12-24.md#s9) | Một ít mã có thể thừa | Nhẹ | Không | Chờ |

## Nhóm 8. Kho mã và sao lưu

Phần lớn chờ chủ dự án quyết.

| Mã | Việc | Mức | Cần có trước | Tình trạng |
|---|---|---|---|---|
| [D5](docs/audit-2026-12-24.md#d5) | Bản sao lưu nằm cùng ổ đĩa với dự án | Nặng* | Chủ dự án chọn nơi chép | Chờ |
| [D4](docs/audit-2026-12-24.md#d4) | Kho mã đang công khai, chưa có giấy phép | Vừa* | Chủ dự án quyết công khai và giấy phép | Chờ |
| [D1](docs/audit-2026-12-24.md#d1) | Trang Tầm nhìn còn dùng nghĩa cũ của "Lab" | Vừa* | Chủ dự án duyệt câu sửa ở #10049 | Chờ |
| [D6](docs/audit-2026-12-24.md#d6) | Một số môi trường chạy có thể không dựng lại y hệt | Nhẹ* | Không | Chờ |
| [D7](docs/audit-2026-12-24.md#d7) | Sessions của chủ dự án đang tắt | Nhẹ* | Chủ dự án muốn mở lại hay không | Chờ |
