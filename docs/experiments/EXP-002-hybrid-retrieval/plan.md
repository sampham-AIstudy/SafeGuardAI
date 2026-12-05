# EXP-002 — Kết hợp dữ kiện có kiểu với vector có tìm căn cứ tốt hơn mà không gộp nhầm nhiều hơn?

Trạng thái: **planned**. Reviewer phải kiểm kế hoạch này và nó phải được commit *trước* lần chạy trên tập chấm. Mọi thay đổi sau khi chốt được ghi vào `log.md` kèm lý do.
Quyết định cho phép: D9, D11. Căn cứ kỹ thuật: [exp002-technical-options.md](../../topics/representation/exp002-technical-options.md). Giả thuyết: [HYP-002](../../topics/representation/README.md).
Bí danh: EXP-002, HYP-002, truy xuất lai, hybrid retrieval, dữ kiện có kiểu, vector, gộp nhầm, truy xuat lai, du kien co kieu, gop nham

## 1. Câu hỏi, và điều thực nghiệm kiểm và không kiểm

**Câu hỏi chính.** Với cùng ngân sách `K` đoạn căn cứ duy nhất đưa sang bộ xác minh, nhánh **kết hợp** có:
- (a) tìm lại căn cứ hợp lệ nhiều hơn cả hai nhánh đơn ở các ca diễn đạt khác nhau hoặc thiếu khóa; **và**
- (b) không gộp nhầm nhiều hơn nhánh **có kiểu** ở các cặp gần giống nhưng khác giá trị?

**Kiểm:** chất lượng truy xuất căn cứ của ba cách biểu diễn trên văn bản tiếng Việt hư cấu, có phiên bản và hiệu lực theo thời gian.

**Không kiểm:**
- Năng lực phát hiện lừa đảo của Safeguard.
- Ảnh, âm thanh, lỗi OCR hay ASR.
- Dữ liệu thật; vòng kín.
- Việc chọn công nghệ cho Safeguard. Mô hình chỉ được chọn cho phép thử này.

Kết quả chỉ ủng hộ hoặc bác bỏ HYP-002 **trong phạm vi** ca hư cấu dạng văn bản.

## 2. Ba nhánh và phần dùng chung

Theo [căn cứ kỹ thuật](../../topics/representation/exp002-technical-options.md#biểu-diễn-tối-thiểu-và-ngân-sách-truy-xuất):
- **Có kiểu:** khớp chính xác tổ hợp kiểu, vai trò, phạm vi và giá trị chuẩn hóa. Khi thiếu khóa hoặc thiếu ứng viên, bổ sung bằng BM25 trên cùng văn bản.
- **Vector:** cosine trên vector của `intfloat/multilingual-e5-small` (ONNX FP32, revision ghi trong căn cứ kỹ thuật), có tiền tố `query:` và `passage:`.
- **Kết hợp:** hợp nhất đúng hai bảng xếp hạng trên bằng RRF, hằng số 60, trọng số bằng nhau. Khử trùng theo đoạn và phiên bản trước khi áp `K`.
- **Dùng chung cho cả ba:** cùng tập đoạn, cùng quyền và phạm vi, cùng trạng thái hiệu lực đã biết, cùng `K`, và cùng một **bộ xác minh** theo quy tắc. Bộ xác minh không biết ứng viên đến từ nhánh nào và được phép trả "chưa đủ căn cứ".
- Trích khóa có kiểu bằng quy tắc cố định, chỉ từ thông tin quan sát được. Không dùng giá trị chuẩn hóa sẵn từ nhãn.

`K = 5` là chính; `K = 1, 3, 10` để kiểm độ nhạy.

## 3. Bộ ca và nhãn (Researcher viết)

- Khoảng **160 ca hư cấu** bằng tiếng Việt, gồm **40 ca phát triển** và **120 ca chấm**. Tách theo **họ ca và mẫu tài liệu**: các biến thể của cùng một họ nằm cùng một phía.
- **Cân bằng 2×2** ở tập chấm: có hay thiếu khóa đúng vai trò tại thời điểm hỏi × mức trùng từ cao hay thấp giữa truy vấn và căn cứ. Mỗi ô có số ca gần bằng nhau. Mục đích là không để bộ ca tự nghiêng về nhánh có kiểu (ô có khóa) hay nhánh vector (ô trùng từ thấp).
- Mỗi ca có nhiễu khó: hai tài liệu gần giống nhau nhưng khác bên nhận tiền; cùng số tiền nhưng khác bên nhận; tên gần giống nhưng khác phạm vi; và có ca **không có căn cứ hợp lệ**.
- Rải đều: bản sửa, căn cứ hết hạn, thông báo đến muộn, ca bình thường.
- Nhãn chốt trước: mã đoạn và phiên bản đúng, vai trò, mốc hiệu lực, và các ca không có đáp án.
- Không đưa nội dung giống hội thoại thật vào; mọi định danh là giả.

## 4. Tách vai để tránh kết quả định sẵn

| Rủi ro | Biện pháp |
|---|---|
| Người viết nhánh truy xuất chỉnh theo tập chấm | Engineer chỉ được xem và tinh chỉnh trên **tập phát triển**. Tập chấm được Researcher commit ở thư mục riêng; Engineer ghi trong `log.md` là chưa mở nó trước khi chốt code. |
| Một nhánh được tinh chỉnh nhiều hơn nhánh khác | Mọi tham số (K, hằng số RRF, BM25, đoạn hóa, quy tắc trích khóa) chốt trên tập phát triển và ghi trong `log.md` trước khi chạy tập chấm. Nhánh vector không được tinh chỉnh mô hình. |
| Bộ ca nghiêng về một nhánh | Cân bằng 2×2 ở mục 3; báo kết quả theo từng ô, không chỉ số gộp. |
| Chọn chỉ số sau khi thấy kết quả | Chỉ số và ngưỡng ở mục 5 chốt ngay bây giờ. |

## 5. Chỉ số và tiêu chí (chốt trước)

**Chỉ số trên tập chấm, tính cho từng nhánh, từng ô 2×2 và gộp:**
- **Recall@K của căn cứ hợp lệ, trước xác minh:** căn cứ đúng phiên bản và còn hiệu lực có nằm trong `K` ứng viên không.
- **Tỷ lệ gộp nhầm, sau xác minh:** bộ xác minh nhận một căn cứ sai bên nhận, sai phạm vi hoặc sai vai trò.
- **Tỷ lệ đề xuất sai ở ca không có đáp án.**
- **Phiên bản cũ lọt vào:** đoạn đã biết là hết hiệu lực vẫn nằm trong `K`.
- **Chi phí:** thời gian và bộ nhớ mỗi lượt.
- Phân loại lỗi: không quan sát được, trích hoặc chuẩn hóa sai, truy xuất hụt, xác minh sai.

**HYP-002 được coi là được ủng hộ trong phạm vi này nếu cả hai điều sau cùng đúng ở `K = 5`:**
1. Recall@5 của nhánh kết hợp trên các ô **thiếu khóa hoặc trùng từ thấp** cao hơn nhánh đơn tốt nhất ít nhất **10 điểm phần trăm**, và khoảng tin cậy 95% của chênh lệch theo cặp (paired bootstrap, 10.000 lần lấy mẫu, seed cố định) không chứa 0.
2. Tỷ lệ gộp nhầm của nhánh kết hợp **không vượt** nhánh có kiểu quá **2 điểm phần trăm**, trên toàn tập chấm.

**HYP-002 bị bác bỏ trong phạm vi này** nếu nhánh kết hợp không cải thiện recall có ý nghĩa như điều 1, hoặc gộp nhầm vượt ngưỡng ở điều 2. **Chưa kết luận** nếu khoảng tin cậy quá rộng để quyết định; khi đó báo cỡ mẫu cần thêm.

Mọi kết quả đều được báo, kể cả khi nhánh đơn thắng.

## 6. Phạm vi code

- Nguyên mẫu nghiên cứu hẹp, dùng một lần, trong `experiments/exp002/` (D11). Không phải implementation chính, không đặt trong `src/`.
- Mô hình và môi trường nằm ngoài Git, trong `.local/`. Ghi nguồn, revision, SHA-256 và giấy phép.
- Không dịch vụ ngoài lúc chạy (chạy cô lập mạng như tiền kiểm), không dữ liệu thật, không chi phí.
- Test cho bộ chấm, bộ xác minh và việc che tập chấm.

## 7. Phân công

| Ai | Việc |
|---|---|
| Researcher | Bộ ca, nhãn, tách tập phát triển và tập chấm |
| Engineer | Ba nhánh, bộ xác minh, bộ chấm, test; tinh chỉnh chỉ trên tập phát triển |
| Reviewer | Kiểm kế hoạch trước khi chạy tập chấm; kiểm `results.md` sau khi chạy |
| Research Lead | Điều phối, ghi kết luận vào chủ đề biểu diễn |

## 8. Đầu ra

- `log.md`: tham số đã chốt trên tập phát triển, xác nhận chưa mở tập chấm, các sai lệch so với kế hoạch.
- `results.md`: kết quả theo từng nhánh, từng ô 2×2 và gộp; khoảng tin cậy; phân loại lỗi; chi phí; giới hạn; và tác động lên HYP-002, chỉ trong phạm vi đã nêu.
