# Đánh giá Safeguard

**Cảnh báo kịp** phải đến với người dùng trước khi họ giao thứ kẻ lừa nhắm tới. Chấm riêng tiền, thông tin nhạy cảm, mã xác thực, tài khoản và quyền điều khiển máy. [Độ phủ theo kiểu lừa và đích nhắm](coverage-by-scam-type.md) phân biệt yêu cầu với việc đã giao. Khi phát lại chỉ thấy thứ tự, dùng lượt đầu cho thấy đã giao từng loại. Ngoài đời cần biết cả lúc cảnh báo đến và lúc giao thực tế.

[ICFD-31k](../../../evaluation/audits/icfd-31k-audit-2026-11-07/REPORT.vi.md) gán nhãn đoạn theo từ khóa và thời lượng, không xác định được hạn này. [BothBosu](../../../evaluation/audits/bothbosu-audit-2026-11-07/aggregate.json) lộ lớp qua loại ca. SGC-250 tổng hợp chỉ có chữ và đã lộ một phần. [Giới hạn từng bản và quyền sử dụng](../../../evaluation/datasets.md).

**Khảo sát nguồn mở 23/12/2026.** [Chọn bộ theo từng nhu cầu](existing-evidence-by-data-need.md), [danh mục và quyền](benchmark-catalog.md), [kiểm lối tắt](benchmark-checks.md), [nhật ký tìm](benchmark-search.md). Sau kiểm chéo, ưu tiên SEConvo cho ý đồ và báo nhầm, BothBosu multi-agent để chấm thêm mốc giao trong lời thoại, PALIMPSEST cho câu hỏi sau khi rút nguồn. Mỗi bộ chỉ kiểm một phần. Chưa xác minh được bộ có cả lúc người dùng nhận cảnh báo và lúc giao thực tế theo từng loại.

## Chọn câu hỏi trước khi chọn dữ liệu

| Cần biết | Đọc ở đâu | Lỗi cần phát hiện |
|---|---|---|
| Hệ đã hiểu và tìm lại được gì khi được hỏi? | [Bài đo thành phần](../../../evaluation/suite/benchmarks/README.md) | Trả lời đúng nhờ thứ tự, độ dài hay tên tệp. |
| Có tự nhận ra và xét lại đúng lúc? | [Phát lại từng mốc](temporal-evaluation.md) | Thấy trước tương lai, chỉ đúng sau khi đã giao, giữ nhầm lời cũ sau đính chính. |
| Dữ liệu có cho phép kết luận đó? | [Phạm vi bằng chứng](existing-evidence-by-data-need.md) và [khảo sát tiếng Việt](vietnamese-scam-data-sources.md) | Lẫn tin rác với lừa đảo, chỉ có ca dương, lộ mẫu hoặc thiếu kết cục. |
| Đã chứng minh tác dụng ngoài đời? | [Giới hạn mô phỏng](../simulated-platform/README.md) | Coi thẻ đã vẽ là người dùng đã đọc hoặc đã tránh giao thứ bị nhắm tới. |

## Câu hỏi và giả thuyết

Để phân biệt lỗi đọc, tìm, suy luận và hiển thị, so trên cùng lịch sử với nguồn đúng được cấp sẵn, đọc toàn bộ, tìm theo từ khóa và cách đang xét. Ghi cả trường hợp không tìm được và trả lời sai dù đã thấy đúng nguồn. Kiểm từng phiên bản, người nhận và phần căn cứ ở thời điểm quyết định.

Phép thử trên ca đã xem chỉ giúp tìm nguyên nhân. Ở bài đổi ca tưới cây, chép lời đầu theo khuôn cũng có thể đạt trọn điểm (`da80ad2:docs/topics/evaluation/doi-ca-tuoi-cay.md`). Trong ca đổi số, cần phân biệt số cũ được nhắc làm lý do với đích người gửi đang yêu cầu. Để gộp hai yêu cầu vào cùng một việc, cần đối chiếu mục đích ở cả hai nguồn (`da80ad2:docs/topics/evaluation/doc-lai-hai-yeu-cau.md`). Đòi đúng cả cặp khi bối cảnh đổi và thử phương án bỏ lịch sử. [Bài học từ các phép thử](../../project/bai-hoc.md).
