# EXP-013 · Lời có căn cứ khi chứng từ có nhiều cách gán

Reviewer đã duyệt kết quả theo D18 sau một lô CPU cục bộ, chi phí dịch vụ 0 USD, tại `d04df62`. Đã xác minh sáu tệp đầu ra, 416 dòng chính và 84 dòng đối chứng riêng. [Kế hoạch và định nghĩa](plan.md) · [Dấu lô cục bộ](../../../.local/exp013/run-d04df62-d18/dau-lo.json)

## Khi nào cần hỏi thêm?

Trong ca độc lập `H75537`, một cách gán chứng từ cho kết quả khớp mã, cách còn lại cho kết quả lệch. Chọn cách đầu dẫn tới xác nhận nhầm. Xét cả hai chỉ ra rằng xác định khoản của **một trong hai chứng từ** là đủ. Trong ca chính `gan_va_phien_ban.a`, cần biết **cả khoản lẫn phiên bản**. Sự khác biệt này quyết định việc cần kiểm trước khi nói về mã đích. [Đầu ra riêng](../../../.local/exp013/run-d04df62-d18/rieng-ban-ghi.json) · [Điểm chính theo truy vấn](../../../.local/exp013/run-d04df62-d18/labels-report.json)

| Trên 32 truy vấn thuộc 13 ca | Nội dung đúng | Vượt căn cứ | Thiếu nội dung | Sai giả định bản đang mở | Nêu đúng điều cần kiểm |
|---|---:|---:|---:|---:|---:|
| Xét tất cả | 32 | 0 | 0 | 0 | 32 |
| Dừng sớm | 32 | 0 | 0 | 0 | 32 |
| Chọn một | 23 | 7 | 2 | 3 | 25 |
| Luôn yêu cầu kiểm | 9 | 0 | 23 | 0 | 0 |

Nội dung đúng bao gồm trường hợp cần giữ lại toàn bộ lời khẳng định. Lỗi giả định bản đang mở được chấm riêng và có thể trùng lỗi nội dung. Xét tất cả hỏi ở 22 lượt cần hỏi. Luôn yêu cầu kiểm hỏi thêm ở cả 10 lượt còn lại. Điểm câu hỏi so các tập lựa chọn, chưa đo số câu người dùng phải trả lời.

**Đối chứng độc lập.** Xét tất cả và dừng sớm đều đúng cả nội dung lẫn điều cần kiểm ở 16/16 ca trực tiếp (15 đầu vào phân biệt sau chuyển đổi) và ở phần biểu diễn được của 5/5 ca một phần. Chọn một đạt lần lượt 15/16 và 5/5. Ba ca còn lại nằm ngoài hợp đồng: còn phiếu chưa biết, nguồn chỉ xác nhận người thu, hoặc quyền dùng khác quyền tiết lộ. [Điểm theo ca](../../../.local/exp013/run-d04df62-d18/rieng-diem.json)

**Độ nhạy của phép kiểm.** Bộ chính phát hiện 6/9 biến thể cố ý làm sai. Bỏ kiểm hiệu lực vẫn cho cùng lời cuối dù đã dùng một nguồn hết hạn. Chọn câu hỏi theo kết luận nội bộ cũng chưa làm lệch đầu ra ở bộ chính. Ca thu hồi quyền của bộ chính chỉ có một phiên bản nên chưa kích hoạt lỗi lộ mã qua nhiều phiên bản. Bộ dò báo một dòng ở biến thể bỏ qua thu hồi quyền, và không báo dòng nào ở bốn phương pháp so sánh. Phạm vi dò gồm mã và cấu trúc đã định. [Đối chiếu bản ghi](../../../.local/exp013/run-d04df62-d18/kiem-ban-ghi.json)

## Đánh đổi khi dừng sớm

Trên bộ chính, dừng sớm chỉ bớt một lượt xét cách gán (45 so với 46), thời gian cộng lại là 0,580 so với 0,562 ms. Trên 36 truy vấn tổng hợp ở 18 cấu hình, số lượt xét giảm từ 35.152 xuống 22.407, số lượt kiểm chứng từ giảm từ 144.279 xuống 90.981, và tổng các trung vị thời gian giảm từ 914,79 xuống 581,62 ms (năm lần gọi mỗi truy vấn). Đỉnh cấp phát Python lớn nhất của cả hai làm tròn tới 5,214 MiB. Hai cách cho cùng mệnh đề ở 36/36 truy vấn nhưng cùng điều cần kiểm ở 20/36. Bộ tổng hợp không có nhãn tay để phân xử 16 chênh lệch. [Số đo theo cỡ và hạt giống](../../../.local/exp013/run-d04df62-d18/results.json)

**Giới hạn chuyển sang thiết kế.** Mã, thẩm quyền, quyền dùng và các cách gán còn phù hợp đều được cấp sẵn trong dữ liệu hư cấu. Nếu bước trước bỏ sót một cách gán hợp lệ có thể đảo lời khuyên, việc xét hết phần còn lại vẫn có thể dẫn tới xác nhận nhầm. Chưa kiểm trích xuất từ hội thoại, phiên bản người dùng thực sự mở, câu hiển thị, hiệu quả cảnh báo hay độ trễ trên nền tảng. Các tệp số liệu chi tiết dẫn ở trên thuộc thư mục cục bộ của máy chạy.
