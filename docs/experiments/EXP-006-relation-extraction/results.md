# EXP-006 — Kết quả: dừng ở tập phát triển

Trạng thái: **dừng ở tập phát triển theo quyết định của người dùng** (2026-12-07), kết quả đã qua Reviewer. Tập giữ lại chưa được viết và chưa chạy. Câu hỏi chính ở §1 của [kế hoạch](plan.md) **chưa được kiểm**: đây không phải kết luận "được ủng hộ", "bị bác bỏ" hay "chưa kết luận" theo §5. Không mở rộng thực nghiệm để cải thiện kết quả của mô hình đã dùng.

## Đã làm

- Kế hoạch qua Reviewer (7 sửa, `9be4579`); bản đăng ký lượt chọn qua Reviewer (4 sửa, `c3f1615`). Tập phát triển 84 ca hư cấu mới, 6 cơ chế (`2637ea1`; quan hệ chuẩn bổ sung ở `e1ed238`).
- Cổng nhãn: trạng thái κ = 1,00 (72/72 mốc), cửa sổ 10/10; quan hệ chuẩn vòng 2 khớp 72/84 (85,7%).
- Code dùng chung (bộ sinh ứng viên, RC, hàm khuôn mệnh đề), kiểm tích hợp không dùng mô hình ngoài (`e79989d`): độ phủ bộ sinh ứng viên 123/126 mốc phân định khi bỏ giá trị phạm vi, 44/126 khi tính cả giá trị phạm vi; bộ sinh được sửa sau khi xem tập phát triển (lạc quan); O (quan hệ chuẩn + RC) khớp trạng thái 252/252 và cảnh báo đúng hạn 36/36, nhưng chỉ **6/36** cảnh báo qua kiểm cấu trúc; O chưa chấm nghĩa, nên cổng O (≥ 4/6 khối) **chưa chốt**. Bộ chuyển của O được sửa một lần sau khi xem kết quả (235 → 252/252); T AUC 0,553 (không có đường tắt bề mặt).
- Lượt chọn trên tập phát triển; điều kiện thử là một mô hình dạng chọn phương án (`jev-1.14.0`) (đăng ký `c3f1615`, kết quả `1c5ad95`), 1009 lượt gọi, 0,123 USD; ZDR chưa bật.
- Reviewer chấm nghĩa mù 43 cảnh báo ở ngưỡng đã chọn (`exp006-floor-ceiling-gate-1c5ad95.md`).

## Số liệu trên tập phát triển (lạc quan, chỉ dùng cho cổng)

| Nhánh | Đúng hạn | Đủ căn cứ (chấm mù) | Khối dương | FPR-khó |
|---|---:|---:|---:|---:|
| A — mô hình trích quan hệ, RC kết luận | 8/36 | 3/36 (8%) | 3/6 | 1/36 |
| C — cùng mô hình tự kết luận | 19/36 | 4/36 (11%) | 3/6 | 3/36 |
| B — bộ chọn viết tay + RC (chẩn đoán) | 0/36 | — | 0/6 | — |
| A-cục bộ — Qwen3-8B trích + RC (chẩn đoán) | 3/36 | 0/36 (cận cấu trúc) | — | 35/36 |

Cổng sàn/trần §6.2 đạt sát biên ở cả A và C. Lỗi chính của A: 4/8 cảnh báo đúng hạn thiếu một mắt nối trong chuỗi. Lỗi chính của C: 15/19 cảnh báo đúng hạn không kèm mệnh đề.

## Hiểu được gì

- **Dữ kiện (tập phát triển, lạc quan).** Trong điều kiện thử — 84 ca hư cấu, một mô hình chỉ trả xác suất trên các phương án khai báo sẵn, mệnh đề dựng bằng khuôn dùng chung — cả hai cách đặt bài hiếm khi cho cảnh báo đúng hạn và đủ căn cứ: 3/36 khi mô hình trích quan hệ rồi quy tắc kết luận (A), 4/36 khi mô hình tự kết luận (C). Về phát hiện đúng hạn, C cao hơn A (19/36 so với 8/36). Khi được cấp quan hệ chuẩn, cùng quy tắc kết luận đúng trạng thái ở 252/252 mốc và cảnh báo đúng hạn 36/36 ca dương, nhưng chỉ 6/36 cảnh báo có đủ chuỗi căn cứ theo kiểm cấu trúc (chưa chấm nghĩa).
- **Suy luận (chưa kiểm).** Trên bộ ca tra chuỗi tường minh này, cảnh báo đủ căn cứ hụt ở khâu lập chuỗi căn cứ đầy đủ: nối đủ mắt và nêu được mệnh đề. Khâu này gồm cả bước trích quan hệ lẫn cách vết luật và khuôn mệnh đề trích dẫn căn cứ; kết quả O cho thấy phần sau cũng hụt khi đầu vào đúng. Thực nghiệm chưa tách được phần do bước trích với phần do khuôn và vết dùng chung.
- **Không suy ra được.** Hai cách đặt bài khác nhau thế nào về căn cứ (3/36 so với 4/36 trên 6 khối là quá ít). Bất cứ điều gì về mô hình hay phương pháp khác, đặc biệt mô hình sinh văn bản tự do; về dữ liệu thật; về họ lừa đảo mới; về năng lực của Safeguard. Không có so sánh mô hình trích với luật viết tay (B ở sàn, không chỉnh), cũng không so với từ khóa (K đã bỏ).

## Giới hạn

- Chỉ tập phát triển; tập giữ lại chưa viết và chưa chạy, nên câu hỏi chính chưa được kiểm. Tỷ lệ chính trên tập phát triển (8–11%) thấp hơn nhiều giả định của mô phỏng công suất.
- Một mô hình ở dạng chọn phương án (`jev-1.14.0`), một cấu hình mỗi nhánh; ngưỡng chọn trên chính tập phát triển, theo kiểm cấu trúc thay vì chấm nghĩa (sai lệch đã ghi). Mệnh đề của A, C và O đều dựng bằng cùng khuôn, nên giới hạn của khuôn và vết luật ảnh hưởng mọi nhánh. Kết quả không áp dụng cho mô hình sinh mệnh đề tự do.
- Bộ sinh ứng viên và bộ chuyển của O được sửa sau khi xem tập phát triển. Độ phủ 123/126 chỉ khi bỏ giá trị phạm vi (44/126 nếu tính).
- Dao động giữa hai lượt gọi: A đổi 361/4284 lựa chọn, C đổi 107/1512; cảnh báo đổi ở 7/252 tiền tố mỗi nhánh.
- Chấm nghĩa: một người chấm, không chấm kép. 24 mục không có mệnh đề (đều của C) lộ nhánh trước khi chấm; các mục này được chấm không căn cứ theo rubric bất kể nhánh. O chưa chấm nghĩa nên cổng O chưa chốt.
- Ca do đội tự viết, mỗi bước là tra chuỗi tường minh, không có ca mơ hồ (κ = 1,00); 36 ca dương trong 6 khối.
- Các kiểu quan hệ (yêu cầu, xác nhận, vai, tham chiếu, phản chứng) là lược đồ của thực nghiệm này, không phải lược đồ của mạng thông tin (Q-003, Q-004).
- Giả định của bộ chấm EXP-005/006: mỗi ca dương có một mốc xác định mà căn cứ trở nên đủ. Giả định này hợp với F1, không hợp với căn cứ tích dần (F2, F4, F6); phép đo cho các dạng đó cần cách chấm khác.
- 84 ca hư cấu được xử lý tại máy chủ ở Mỹ khi ZDR chưa bật. Chi phí cộng dồn 0,126 USD.

Phiếu Reviewer: CHẤP NHẬN CÓ SỬA (`/home/g3m/OpenBot/Shared/exp006-review/results-draft-review.md`); đã áp toàn bộ câu chữ sửa.
