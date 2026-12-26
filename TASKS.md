# Danh sách việc

Cập nhật: 26/12/2026, Research Lead. Đây là nơi duy nhất giữ các vấn đề chưa xử lý để làm dần (#10071). [Trạng thái](STATES.md) chỉ ghi việc đang làm và giới hạn đang có hiệu lực.

**Đợt sửa lỗi Messages (#10113) đã xong.** Chủ dự án đã thử bản đầu của `M9` và `M10`, chưa thấy chỗ nào chưa ổn (#10331). `M16`, `M17` và `M18` (#10331) cũng đã xong, chủ dự án thử và thấy ổn (#10402). Năm việc nặng của phần nền Sessions là `S1`, `S2`, `S3`, `T1`, `T2` (#10405) đã xong ở `4d522e1`, Reviewer chấp nhận (#10441). **Phần nền đã khép ở `e43d7c8` cho giai đoạn chưa có Core** (#10450), Reviewer chấp nhận (#10470). Trước khi nối Core còn `N3` (chủ dự án chọn tách riêng, #10474) và `S15`, `S16` và `T6` là việc nhẹ. Các việc khác chưa được giao. Có tên trong danh sách không có nghĩa là được phép làm. Chủ dự án chọn việc, rồi Lead mới giao.

## Cách dùng

- **Chia theo thành phần của dự án** (#10075). Trong mỗi phần, việc nặng xếp trước, việc còn thiếu xếp cuối.
- **Thứ tự các phần** theo #9474: Sessions, Evaluations rồi Core. Mỗi lần chỉ chọn một số việc, xong và kiểm lại rồi mới chọn tiếp.
- **Bấm vào mã** để xem khi nào gặp, hệ quả và vị trí trong mã.
- **Trước khi sửa một lỗi** phải tái hiện được và xác định rõ nguyên nhân (#10113). Không tái hiện được thì ghi lại, không sửa đoán.
- **Hoàn cảnh dùng Sessions:** chủ dự án thao tác trên máy tính, một thẻ trình duyệt, để demo cho hội đồng (#10185). Lỗi không gặp trong hoàn cảnh này thì không ưu tiên.
- **Khi một phần đổi tình trạng**, sửa luôn màu trong sơ đồ ở [README](README.md), [Sessions](docs/lab/README.md), [Evaluations](docs/evaluation/README.md) và [Core](docs/core/README.md).
- **Vấn đề mới** được thêm mã mới. Mã cũ không dùng lại.
- **Mức:** Nặng, Vừa, Nhẹ, Thiếu (chưa làm, không phải lỗi). Dấu `*` là mức do Lead xếp.

| Tình trạng | Nghĩa |
|---|---|
| Chờ | Chưa được chọn |
| Đã chọn | Chủ dự án muốn xử lý, chưa bắt đầu |
| Đang làm | Đã giao, ghi tên người giữ |
| Chờ kiểm | Đã sửa, người khác đang kiểm lại |
| Xong | Đã kiểm, ghi mã commit |
| Để sau | Chủ dự án đã xem, chưa làm lúc này |
| Bỏ qua | Chủ dự án quyết không làm, ghi lý do |

## Tổng quan

| Phần | Số việc | Nặng | Xong |
|---|---:|---:|---:|
| Lab › Sessions | 52 | 9 | 35 |
| Lab › Evaluations | 15 | 4 | 0 |
| Core | 8 | 1 | 0 |
| Việc chung của dự án | 4 | 1 | 1 |
| **Tổng** | **79** | **15** | **36** |

## Lab › Sessions

Môi trường mô phỏng. **Messages** tạo tình huống, **Inspector** cho thấy Core đã nhận gì, trả gì và dựa vào đâu. **Phần nền** là máy chủ, nơi lưu phiên, khóa điều khiển, bài kiểm và trang hướng dẫn mà cả hai cùng dựa vào.

| Phần | Mã | Việc | Mức | Cần có trước | Tình trạng |
|---|---|---|---|---|---|
| Messages | [M1](docs/audit-2026-12-24.md#m1) | Màn hình ghi "Được bảo vệ" kèm hình khiên khi chưa có Core | Nặng | Không | Xong (`bed8f94`, `879df6c`) |
| Messages | [M2](docs/audit-2026-12-24.md#m2) | "Chưa có cảnh báo cho bạn" dùng chung cho ba tình huống | Nặng | Không | Xong (`bed8f94`, `879df6c`) |
| Messages | [M3](docs/audit-2026-12-24.md#m3) | Thẻ cảnh báo có thể giữ lại câu đã thu hồi | Nặng* | Không | Xong (`201a137`, `ba66da7`) |
| Messages | [M4](docs/audit-2026-12-24.md#m4) | Thu hồi một tin có thể làm thẻ cảnh báo khác mất lý do cụ thể | Nặng* | Không | Chờ `C1` và `C2`. Đã sửa phần làm được lúc này (`201a137`, `ba66da7`) |
| Messages | [M5](docs/audit-2026-12-24.md#m5) | Tải lại trang làm mất chữ đang gõ | Vừa | Không | Xong (`a92c683`, `0a4c83b`) |
| Messages | [M6](docs/audit-2026-12-24.md#m6) | Tin mới đến mà không thấy trên màn hình nhỏ | Vừa | Không | Xong (`de06674`) |
| Messages | [M7](docs/audit-2026-12-24.md#m7) | Ô sửa tin cuối bị khuất một phần | Nhẹ | Không | Xong (`de06674`), còn trường hợp ở `M12` |
| Messages | [M8](docs/audit-2026-12-24.md#m8) | Các chi tiết nhỏ về giao diện | Nhẹ | Không | Xong (`de06674` đến `dba3879`) |
| Messages | [M10](docs/audit-2026-12-24.md#m10) | Danh bạ, tên và giờ gửi của tình huống chưa được giao cho Core | Vừa* | Không | Xong (`78e94bf`, `2130a64`) |
| Messages | [M11](docs/audit-2026-12-24.md#m11) | Dễ lạc vai khi một người đóng nhiều vai | Nhẹ* | Không | Xong (`ab571e0`, `825586d`) |
| Messages | [M12](docs/audit-2026-12-24.md#m12) | Màn hình rất thấp đang có thẻ cảnh báo thì ô sửa vẫn bị che mép trên | Nhẹ | Không | Bỏ qua: chủ dự án thao tác trên máy tính (#10185) |
| Messages | [M13](docs/audit-2026-12-24.md#m13) | Gửi lại tin thoại sau khi mất mạng và thu hồi thì mất bản ghi | Vừa | Không | Xong (`1e77fb7`) |
| Messages | [M14](docs/audit-2026-12-24.md#m14) | Mất kết nối mà thanh trên cùng vẫn ghi đã xử lý kịp | Nhẹ | Không | Xong (`817b249`) |
| Messages | [M15](docs/audit-2026-12-24.md#m15) | Hai thẻ trình duyệt cùng sửa một tin thì bản lưu sau đè bản trước, không báo | Nhẹ | Không | Bỏ qua: chủ dự án chỉ thao tác trên một thẻ (#10185) |
| Messages | [M16](docs/audit-2026-12-24.md#m16) | Mất kết nối ở vài chỗ vẫn báo bằng tiếng Anh | Nhẹ | Không | Xong (`cd38787`, #10351, #10377) |
| Messages | [M17](docs/audit-2026-12-24.md#m17) | Dạng giờ cho biết phiên gõ tay hay phiên mở từ tệp | Nhẹ* | Xong trước khi đo Core | Xong (`cd38787`, #10351), còn dấu hiệu khác ghi ở mục chi tiết |
| Messages | [D2](docs/audit-2026-12-24.md#d2) | Tên trên màn hình chưa theo cách chia mới | Nhẹ* | Chủ dự án duyệt tên | Chờ |
| Messages | [M9](docs/audit-2026-12-24.md#m9) | Chưa soạn sẵn, phát lại, nhân bản hay đặt giờ cho một tình huống | Thiếu | Không | Xong bản đầu (`78e94bf`, `2130a64`, `10e5e4b`, `d66083a`), phần còn lại ở `M18` |
| Messages | [M18](docs/audit-2026-12-24.md#m18) | Tệp hội thoại chưa có ảnh, ghi âm, ba người và tự chạy | Thiếu | `M16`, `M17` | Xong (`81b21af`, `57cda2f`, #10377, #10393), chủ dự án thử và thấy ổn (#10402) |
| Messages | [M19](docs/audit-2026-12-24.md#m19) | Các giới hạn hiếm gặp khi lưu và diễn tệp | Nhẹ | Không | Chờ |
| Inspector | [I3](docs/audit-2026-12-24.md#i3) | Core dừng vì lỗi thì thẻ của mốc lỗi vẫn ghi "Đang xử lý", không nêu lý do | Vừa | Không | Chờ |
| Inspector | [I6](docs/audit-2026-12-24.md#i6) | Còn từ khó hiểu | Nhẹ | Không | Chờ |
| Inspector | [I7](docs/audit-2026-12-24.md#i7) | Các lỗi hiển thị nhỏ đã biết từ trước | Nhẹ | Không | Chờ |
| Inspector | [I1](docs/audit-2026-12-24.md#i1) | Chưa có chỗ hiện nhận định có cấu trúc | Thiếu | C1 | Chờ |
| Inspector | [I2](docs/audit-2026-12-24.md#i2) | Chưa hiện số giây, mô hình, nhà cung cấp, chi phí | Thiếu | Không, riêng mô hình và chi phí chờ `C1` | Chờ |
| Inspector | [I4](docs/audit-2026-12-24.md#i4) | Không mở được Inspector ở chế độ thường | Thiếu | Có bản Core đầu tiên | Chờ |
| Inspector | [I5](docs/audit-2026-12-24.md#i5) | Chưa so được hai bản Core cạnh nhau, chưa có chỗ ghi câu hỏi của thí nghiệm | Thiếu | Không, riêng so nhận định chờ `C1` | Chờ |
| Messages và Inspector | [T3](docs/audit-2026-12-24.md#t3) | Bài kiểm không phát hiện khi thẻ cảnh báo bị ẩn hoặc Inspector mất mục "Thiếu và khác lúc đầu" | Vừa* | Không | Chờ |
| Phần nền | [S1](docs/audit-2026-12-24.md#s1) | Dữ liệu phiên đã lệch nhưng vẫn phân tích tiếp | Nặng | Không | Xong (`b051f2b`, `bd0c465`, `7763a1c`, #10441) |
| Phần nền | [S2](docs/audit-2026-12-24.md#s2) | Một lần ghi hỏng làm đồng hồ của mọi phiên đứng lại | Nặng | Không | Xong (`7775c2a`, `b4d38ce`, `e30130c`, `d841760`, #10441) |
| Phần nền | [S3](docs/audit-2026-12-24.md#s3) | Hai máy chủ mở cùng một kho phiên mà không bị chặn | Nặng* | Không | Xong (`b0ed507`, #10441) |
| Phần nền | [T1](docs/audit-2026-12-24.md#t1) | Bài kiểm không phát hiện khi Core bị giao sai người gửi, sai cuộc trò chuyện hoặc lộ việc thu hồi về sau | Nặng* | Không | Xong (`0f36318`, `91ab459`, #10441) |
| Phần nền | [T2](docs/audit-2026-12-24.md#t2) | Bài kiểm không phát hiện khi khóa điều khiển sai vẫn được cho qua | Nặng* | Không | Xong (`1021134`, `91ab459`, #10441) |
| Phần nền | [S4](docs/audit-2026-12-24.md#s4) | Hai Sessions trong cùng trình duyệt giành quyền điều khiển của nhau | Vừa | Không | Xong (`f64c0e9`, #10470) |
| Phần nền | [S5](docs/audit-2026-12-24.md#s5) | Tệp khóa có thể để mọi người dùng trên máy đọc được | Vừa | Không | Xong (`3e13fac`, #10470) |
| Phần nền | [S6](docs/audit-2026-12-24.md#s6) | Báo thu hồi thành công dù tin chưa thu hồi | Vừa | Không | Xong (`579ce7f`, `87f1a89`, #10470) |
| Phần nền | [S7](docs/audit-2026-12-24.md#s7) | Có thể để lại phiên tạo dở | Vừa* | Không | Xong: không tái hiện được, đã thêm bài kiểm (`36dd0f5`, #10470) |
| Phần nền | [S8](docs/audit-2026-12-24.md#s8) | Sửa mã Core mà quên đổi mã bản thì có thể dùng lại bộ nhớ cũ | Vừa* | Không | Xong (`cfe0d14`, #10470) |
| Phần nền | [N3](docs/audit-2026-12-24.md#n3) | Core nhận chung hai cuộc trò chuyện trong một phiên, cần tách riêng từng cuộc | Vừa* | Xong trước khi nối Core vào phiên ba người | Đang làm (#10509), tách riêng (#10474) |
| Phần nền | [S10](docs/audit-2026-12-24.md#s10) | Core dừng mà không báo rõ khi hai phiên dùng chung một tệp đính kèm | Vừa* | Xong trước khi nối Core | Xong (`951a569`, #10470) |
| Phần nền | [S11](docs/audit-2026-12-24.md#s11) | Nơi lưu phình nhanh khi có Core | Vừa* | Xong trước khi nối Core | Xong (`e054cce`, #10470) |
| Phần nền | [S12](docs/audit-2026-12-24.md#s12) | Mất điện đột ngột có thể mất vài tin cuối đã báo "Đã gửi" | Vừa* | Chủ dự án chọn cách ghi | Xong (`15ade02`, #10470) |
| Phần nền | [T5](docs/audit-2026-12-24.md#t5) | Bài kiểm chưa canh việc Core không nhận tệp đã bị đổi | Vừa* | Xong trước khi nối Core | Xong (`d0fc8fe`, #10470) |
| Phần nền | [S9](docs/audit-2026-12-24.md#s9) | Một ít mã có thể thừa | Nhẹ | Không | Xong (`a0b1b5c`, #10470) |
| Phần nền | [S13](docs/audit-2026-12-24.md#s13) | Các lỗi nhỏ còn lại của phần lưu phiên | Nhẹ* | Không | Xong (`281c23a`, `e27fbdb`, `8e3a618`, `29e15d6`, `a073826`, #10470) |
| Phần nền | [S14](docs/audit-2026-12-24.md#s14) | Tệp kho để tài khoản khác trên máy đọc được | Vừa* | Không | Xong (`e43d7c8`, #10470) |
| Phần nền | [T4](docs/audit-2026-12-24.md#t4) | Bộ kiểm trình duyệt chưa ổn định | Nhẹ* | Không | Xong ở cỡ máy tính, bộ kiểm nằm ngoài Git (#10470) |
| Phần nền | [S15](docs/audit-2026-12-24.md#s15) | Kết quả Core cũ còn nằm lại trong kho | Vừa* | Làm trước khi nối Core | Đang làm (#10509) |
| Phần nền | [S16](docs/audit-2026-12-24.md#s16) | Vài thông báo lỗi chưa rõ và thời gian chờ khi nhiều cửa sổ cùng gửi | Nhẹ* | Không | Đang làm (#10509) |
| Phần nền | [T6](docs/audit-2026-12-24.md#t6) | Sáu chỗ bài kiểm của phần nền còn hở | Nhẹ* | Không | Đang làm (#10509) |
| Phần nền | [D3](docs/audit-2026-12-24.md#d3) | Trang hướng dẫn Sessions khó đọc | Nhẹ* | Không | Xong (`01c66ed`, #10466) |
| Phần nền | [D7](docs/audit-2026-12-24.md#d7) | Sessions của chủ dự án đang tắt | Nhẹ* | Chủ dự án muốn mở lại hay không | Xong: dùng bản mới ở cổng 8782 (#10405) |

## Lab › Evaluations

Đo năng lực của Core trên benchmark: máy chấm, bộ đề, cách chấm và báo cáo.

| Mã | Việc | Mức | Cần có trước | Tình trạng |
|---|---|---|---|---|
| [E1](docs/audit-2026-12-24.md#e1) | Máy chấm báo "đạt" khi không nạp được bộ đề nào | Nặng | Không | Chờ |
| [E2](docs/audit-2026-12-24.md#e2) | Chương trình được chấm có thể tự đọc tệp đáp án trên máy | Nặng* | Không | Chờ |
| [E5](docs/audit-2026-12-24.md#e5) | Bài chấm có thu hồi ở cuối bị dừng sớm | Nặng về sau | Không | Chờ |
| [E8](docs/audit-2026-12-24.md#e8) | Chưa bộ nào đủ để kết luận Core tự nhận ra lừa đảo | Nặng* | E10, E11, E13 | Chờ |
| [E3](docs/audit-2026-12-24.md#e3) | Lượt chấm bị ngắt giữa chừng thì kẹt | Vừa | Không | Chờ |
| [E4](docs/audit-2026-12-24.md#e4) | Tên chương trình có ký tự ngắt dòng đặc biệt làm bước chấm hỏng | Vừa | Không | Chờ |
| [E9](docs/audit-2026-12-24.md#e9) | BothBosu và PALIMPSEST chưa đạt tiêu chuẩn "uy tín cao" | Vừa* | Chủ dự án quyết giữ hay bỏ | Chờ |
| [E12](docs/audit-2026-12-24.md#e12) | Quyền dùng SP-DocVQA chưa xác minh đầy đủ | Vừa* | Chủ dự án quyết nếu phải đăng ký | Chờ |
| [E14](docs/audit-2026-12-24.md#e14) | Mốc đếm từ chưa chạy lại được từ dự án | Vừa* | Không | Chờ |
| [E6](docs/audit-2026-12-24.md#e6) | Báo cáo chấm khó hiểu với người ngoài | Nhẹ* | Không | Chờ |
| [E7](docs/audit-2026-12-24.md#e7) | Không ghi tổng CPU cả lượt, chưa đo đỉnh GPU | Nhẹ | Không | Chờ |
| [E10](docs/audit-2026-12-24.md#e10) | Chưa đo được trên hội thoại tiếng Việt | Thiếu | Chủ dự án quyết việc thử 6 cặp hội thoại (#9947) | Chờ |
| [E11](docs/audit-2026-12-24.md#e11) | Thiếu dữ liệu cho nhiều kiểu lừa | Thiếu | Không | Chờ |
| [E13](docs/audit-2026-12-24.md#e13) | Suy luận tự chủ chưa có phép đo nào | Thiếu | Không | Chờ |
| [N2](docs/audit-2026-12-24.md#n2) | Chưa thống nhất cách chấm sau khi tin bị thu hồi | Thiếu | Chủ dự án duyệt cách chấm | Chờ |

## Core

Phần trí tuệ được thí nghiệm trong Lab. `N1` nằm ở đây vì nó là điều kiện để cùng một bản Core chạy được ở cả Sessions và Evaluations. Chưa được phép bắt đầu Core.

| Mã | Việc | Mức | Cần có trước | Tình trạng |
|---|---|---|---|---|
| [N1](docs/audit-2026-12-24.md#n1) | Chưa chạy được cùng một bản Core ở cả hai nơi | Nặng* | C1 | Chờ |
| [C1](docs/audit-2026-12-24.md#c1) | Chưa chốt Core trả ra cái gì | Thiếu | Chủ dự án duyệt | Chờ |
| [C2](docs/audit-2026-12-24.md#c2) | Chưa có đường từ nhận định tới cảnh báo, chưa chốt quy tắc lên tiếng | Thiếu | C1, và chủ dự án chốt ba mức lên tiếng (#9947) | Chờ |
| [C3](docs/audit-2026-12-24.md#c3) | Các ý trong định hướng vẫn là giả thuyết | Thiếu | Cho phép bắt đầu Core | Chờ |
| [C4](docs/audit-2026-12-24.md#c4) | Tám câu hỏi kỹ thuật chưa đủ để nghiệm thu | Thiếu | Không | Chờ |
| [C5](docs/audit-2026-12-24.md#c5) | Các điều kiện trước thí nghiệm Core đầu tiên chưa được khóa | Thiếu | C1, N2 | Chờ |
| [C6](docs/audit-2026-12-24.md#c6) | Chưa chọn mô hình và hạn mức cho Core đầu tiên | Thiếu | C2, rồi chủ dự án duyệt | Chờ |
| [C7](docs/audit-2026-12-24.md#c7) | Chưa có ngưỡng báo nhầm chấp nhận được | Thiếu | Chủ dự án, sau khi có điểm đầu tiên | Chờ |

## Việc chung của dự án

Không thuộc riêng phần nào: trang Tầm nhìn, kho mã, sao lưu và môi trường chạy.

| Mã | Việc | Mức | Cần có trước | Tình trạng |
|---|---|---|---|---|
| [D5](docs/audit-2026-12-24.md#d5) | Bản sao lưu nằm cùng ổ đĩa với dự án | Nặng* | Không | Bỏ qua: chủ dự án thấy không cần sao lưu thêm (#10083) |
| [D1](docs/audit-2026-12-24.md#d1) | Trang Tầm nhìn còn dùng nghĩa cũ của "Lab" | Vừa* | Không | Xong (`ce15598`) |
| [D4](docs/audit-2026-12-24.md#d4) | Kho mã đang công khai, chưa có giấy phép | Vừa* | Chủ dự án quyết công khai và giấy phép | Để sau (#10083) |
| [D6](docs/audit-2026-12-24.md#d6) | Chưa thử cài Sessions và Evaluations lại từ đầu, như trên một máy mới | Nhẹ* | Không | Để sau (#10083) |
