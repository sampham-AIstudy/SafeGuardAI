# Bằng chứng nào trả lời được câu hỏi nào?

Một **cảnh báo kịp** phải đến với người dùng trước lúc họ bị thiệt hại tài sản. Thiếu một trong hai mốc thì chưa đo được. [ICFD-31k](../../../evaluation/audits/icfd-31k-audit-2026-11-07/REPORT.vi.md) gán nhãn đoạn theo từ khóa và thời lượng, không xác định được hạn này. [BothBosu](../../../evaluation/audits/bothbosu-audit-2026-11-07/aggregate.json) lộ lớp qua loại ca. SGC-250 tổng hợp chỉ có chữ và đã lộ một phần. [Giới hạn từng bản và quyền sử dụng](../../../evaluation/datasets.md).

## SGC-250 chỉ làm mốc hồi cứu

Bản nội bộ synthetic-v1 có 250 hội thoại tiếng Việt một đối một, cân bằng hai lớp. Số tin tới cảnh báo đầu, cặp gần giống và vết chấm cũ giúp tìm lỗi bỏ sót hoặc báo nhầm. Không dùng làm bài thi độc lập, đo thời gian thực, đọc ảnh hay chất lượng ngoài đời. Giữ bộ chấm riêng cùng bản dữ liệu ngoài Git. Không chia lại để tạo tập “chưa thấy”.

## Bằng chứng theo nhu cầu

- **Hiểu miền.** [Nguồn tiếng Việt](vietnamese-scam-data-sources.md) và [quy trình hợp lệ](../reasoning/legitimate-process-knowledge.md) giúp đặt giả thuyết cạnh tranh. Thông báo vụ việc không cho mẫu số ca lành hoặc tần suất thực.
- **Kiểm cơ chế.** [Các lô đã chạy](../../project/bai-hoc.md) cô lập lỗi thời điểm, tự củng cố, bỏ sót quan hệ và sai phạm vi. Các tập phát triển và tập ẩn đã dùng không còn là kiểm chứng mới khi thiết kế đã dựa vào kết quả đó.
- **Đo khái quát.** Cần nguồn được phép, đủ ca lành cùng bối cảnh, diễn tiến quan sát được, trường hợp thiếu dữ liệu và xác minh kết cục. Không dùng cảnh báo hiện ra để suy ngược tác dụng.

## Audit bên ngoài đã có

**Dữ kiện từ audit đã lưu.** [ICFD-31k](../../../evaluation/audits/icfd-31k-audit-2026-11-07/REPORT.md) là cuộc gọi tổng hợp Anh/Hinglish, truy cập có điều kiện. Test tĩnh có 4.477 dương và 23 lành, luôn báo dương được accuracy 99,49%. Cả 1.111.071 nhãn đoạn khớp quy tắc từ khóa/thời lượng được audit. Có xung đột ở tiền tố văn bản giống nhau và lỗi mốc, nên giữ giá trị đối chứng về mẫu số và nhãn thời gian, chưa dùng làm chuẩn cảnh báo có căn cứ. [BOTHBOSU](../../../evaluation/audits/bothbosu-audit-2026-11-07/aggregate.json) có 1.600 hội thoại, không trùng chính xác/chuẩn hóa giữa train/test trong audit. Metadata loại ca phân tách 320/320 test và độ dài đã cho AUC khoảng 0,785. Đây là chẩn đoán biến nhiễu, chưa xác nhận nghĩa nhãn hoặc chuyển sang tiếng Việt.

**Dữ kiện từ audit đã lưu.** [PhishVN](../../../evaluation/audits/capability-audit-2026-11-07/phishvn.json) có 336 tin gốc mô phỏng cấp tin, audit thấy split gốc chỉ có train. [PhishRewrite](../../../evaluation/audits/capability-audit-2026-11-07/phishrewrite.json) có biến thể viết lại nhóm theo ca gốc, chưa có nhãn nghĩa do người chấm cho bản phát hành đã xét. [BABILong](../../../evaluation/audits/capability-audit-2026-11-07/babilong.json) giúp tách truy xuất/suy luận khỏi độ dài ngữ cảnh, audit 900 mục giới hạn và ghi 4 khác biệt ở ví dụ bộ chấm công khai. [SCAMBENCH](../../../evaluation/audits/scambench-review-2026-11-07/review.json) xem phương pháp và số gộp tác giả, 3.670 tin mỗi điều kiện, chưa có kiểm hàng độc lập. Các bộ cấp tin, email hoặc QA dài giúp nhận ra cách kiểm riêng về biến thể bề mặt, nhãn và độ dài. Khác đơn vị, phương thức và quyền dùng nên chúng không trực tiếp đánh giá hội thoại Safeguard. Chưa áp lại điều khoản hay mở dữ liệu của các nguồn này.
