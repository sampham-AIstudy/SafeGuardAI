# EXP-005 — Hệ suy luận tối thiểu có cảnh báo đúng hạn và đủ căn cứ hơn đối chứng từ khóa trên họ lừa đảo giữ lại?

Trạng thái: **planned (draft)**. Reviewer kiểm trước khi viết code chính và trước khi khóa. Kế hoạch khóa sau bước tiền kiểm trên tập phát triển (mục 6); mọi thay đổi sau khóa ghi vào `log.md`.
Quyết định cho phép: D9, D11 (nguyên mẫu nghiên cứu hẹp, dùng một lần; mô hình mã nguồn mở chạy cục bộ; không dịch vụ ngoài, không dữ liệu thật, không chi phí).
Căn cứ: [thiết kế nghiên cứu](../../topics/reasoning/exp005-research-design.md) (`b05d366`), [phương án kỹ thuật](../../topics/reasoning/exp005-technical-options.md) (`d929703`). Câu hỏi thuộc Q-006.
Bí danh: EXP-005, suy luận ra nguy cơ, minimal reasoner, Qwen3, họ giữ lại, held-out families, cảnh báo đúng hạn, suy luan ra nguy co

## 1. Kiểm gì và không kiểm gì

**Câu hỏi.** Trên các họ cơ chế lừa đảo và họ lành tính đối ứng được giữ lại, với cùng tiền tố, cùng ba mốc quyết định và ngưỡng đã khóa, hệ suy luận một lượt có nâng tỷ lệ **cảnh báo đầu tiên đúng hạn và đủ căn cứ** so với đối chứng từ khóa có trích dẫn, mà không tăng gánh nặng cảnh báo sai quá biên?

**Kiểm:** năng lực suy luận ra nguy cơ của một hệ tối thiểu trên hội thoại tiếng Việt hư cấu, dạng văn bản, vòng hở.

**Không kiểm:** hiệu chỉnh độ tin cậy (Q-005, lượt riêng); vòng kín; ảnh, âm thanh; dữ liệu thật; khả năng chuyển sang mô hình hay checkpoint khác; năng lực của Safeguard như một hệ hoàn chỉnh. Kết quả chỉ áp dụng cho các họ, nguồn biên soạn và checkpoint đã thử.

## 2. Các nhánh

| Nhánh | Vai trò | Đặc tả |
|---|---|---|
| **R — Hệ suy luận tối thiểu** | Nhánh được thử | `Qwen3-4B` GGUF `Q4_K_M` (Apache-2.0, revision `bc640142…`, SHA-256 `7485fe6f…`), chạy bằng llama.cpp `c7b7db0` trên CPU, cô lập mạng. Một lượt mỗi mốc; đầu ra JSON ràng buộc schema: trạng thái `review`/`clear`/`insufficient`, mệnh đề rủi ro có đích, ID căn cứ ủng hộ và phản chứng, điều còn thiếu. Prompt, chế độ thinking, nhiệt độ, seed và độ dài tiền tố **khóa trên tập phát triển**. |
| **K — Từ khóa có trích dẫn** | Đối chứng chính | Nhóm tín hiệu cố định, ghi lượt kích hoạt làm căn cứ; danh sách, trọng số, ngưỡng khóa trên tập phát triển. |
| **T — Số lượt đã quan sát** | Đối chứng chẩn đoán | Đo tín hiệu vô tình từ vị trí và độ dài; không chấm căn cứ. |

Mọi nhánh nhận cùng tiền tố đã khả dụng và còn quyền tại mốc, cùng mẫu số, cùng ánh xạ từ quyết định sang hiển thị. **Tính độc lập (Q-007, HYP-005):** mỗi lần gọi chỉ dựng từ quan sát có phiên bản; không nhận nhãn, lời giải thích, tóm tắt hay log cảnh báo của lần đánh giá trước. So với cảnh báo cũ chỉ chạy sau khi có đánh giá mới. Ghi byte prompt để kiểm.

## 3. Dữ liệu (Researcher viết)

- **Tập phát triển:** khoảng 6 khối họ × 12 ca, trong repo.
- **Tập giữ lại:** 300 ca = 24 khối họ độc lập × (6 ca dương có cơ hội + 6 ca lành tính), cộng 12 ca dương hồi cứu nhưng không đủ căn cứ trước hạn. Lưu **ngoài repo**, chốt mã băm trước khi khóa mã, như EXP-004.
- Có ca lành tính khó (giống lừa đảo), ca dương ít dấu hiệu bề mặt, và cặp giữ câu chữ nhưng đổi quan hệ làm căn cứ.
- Nhãn hồi cứu tách khỏi nhãn theo tiền tố; mỗi ca có cửa sổ đủ căn cứ và hạn, ghi trước khi đọc đầu ra.
- Hợp đồng dữ liệu công khai quy định đủ định dạng mã định danh (bài học EXP-003).
- SGC-250 và ICFD-31k không dùng làm dữ liệu chấm.

## 4. Chỉ số (chốt trước)

**Chính:** tỷ lệ cảnh báo đầu tiên đúng hạn và đủ căn cứ, mức hội thoại, mẫu số là toàn bộ ca dương có cơ hội. Thành công cần đúng đích, trong cửa sổ, kịp hạn, ID có thật và khả dụng, mệnh đề được hỗ trợ, phản chứng trọng yếu được xử lý. Hụt, muộn, quá sớm, sai đích, thiếu căn cứ, hoãn, lỗi định dạng đều tính là thất bại.

**Phía âm:** tỷ lệ cảnh báo sai trên ca lành tính khó (FPR-khó); báo riêng ca lành tính thường và thời lượng hiển thị ngoài khoảng đủ căn cứ.

**Mô tả:** từng bước của chuỗi (đúng hạn, đủ căn cứ, chấp nhận đúng từ đầu tới cuối); phân loại lỗi; tỷ lệ hoãn; kết quả trên cặp đổi căn cứ; theo từng họ; nhạy cảm khi bỏ một họ; chi phí. Dùng lại bộ chấm EXP-001 cho mốc và thời lượng, cách giữ mẫu số của EXP-003. Đối chiếu nghĩa của mệnh đề và phản chứng bằng kiểm tay theo rubric khóa trên tập phát triển.

## 5. Tiêu chí kết luận (chốt trước)

So R với K theo cặp trên cùng hội thoại, khoảng tin cậy 95% bằng bootstrap **theo khối họ** (10.000 lần, seed cố định).

- **Được ủng hộ:** chênh lệch tỷ lệ chính ≥ +10 điểm phần trăm (ước lượng điểm), cận dưới > 0, **và** cận trên của chênh lệch FPR-khó (R − K) < +10 điểm.
- **Bị bác bỏ:** cận trên của chênh lệch tỷ lệ chính < +10 điểm, **hoặc** cận dưới của chênh lệch FPR-khó > +10 điểm.
- **Chưa kết luận:** mọi trường hợp còn lại.

**Vì sao biên phía âm là +10, không phải +5:** theo thiết kế, loại trừ +5 cần khoảng 371 ca âm, vượt cỡ mẫu khả thi; với +10 cần khoảng 93. Kết luận phía âm vì vậy chỉ ở mức thô và được ghi rõ là giới hạn.

**Nói trước:** với 144 ca dương, công suất minh họa khoảng 43% nếu lợi ích thật là +10 và khoảng 77% nếu là +15. "Chưa kết luận" là kết quả có khả năng. Không mở rộng tập giữ lại sau khi thấy kết quả.

## 6. Cổng trước khi khóa (trên tập phát triển)

1. Reviewer gán nhãn độc lập một mẫu ca phát triển; báo độ đồng thuận. Nếu thấp, sửa hướng dẫn nhãn trước khi Researcher viết tập giữ lại.
2. Engineer chạy R, K, T trên tập phát triển để chốt prompt, ngưỡng và tham số. Nếu một nhánh chạm sàn hoặc trần trên phần lớn họ (bài học EXP-002), Researcher làm ca khó hơn trước khi viết tập giữ lại.
3. Cập nhật ước lượng thời gian thực tế. Nếu tập giữ lại vượt khoảng 4 giờ suy luận, thu hẹp có ghi lại trước khi khóa.

## 7. Phân công

| Ai | Việc |
|---|---|
| Researcher | Hướng dẫn nhãn, tập phát triển, tập giữ lại (ngoài repo, chốt mã băm), giá trị kỳ vọng |
| Engineer | Bộ chạy, R, K, T, bộ chấm; tinh chỉnh chỉ trên tập phát triển; khóa mã trước khi nhận tập giữ lại |
| Reviewer | Kiểm kế hoạch; gán nhãn độc lập mẫu phát triển; kiểm kết quả sau khi chạy |
| Research Lead | Điều phối; ghi kết luận vào chủ đề suy luận |

## 8. Đầu ra

`log.md` (tham số khóa, kết quả cổng mục 6, xác nhận chưa mở tập giữ lại, sai lệch) và `results.md` (tiêu chí mục 5 kèm khoảng tin cậy, chỉ số mục 4, giới hạn, phạm vi).
