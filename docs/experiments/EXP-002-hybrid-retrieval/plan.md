# EXP-002 — Kết hợp dữ kiện có kiểu với vector có tìm căn cứ tốt hơn mà không gộp nhầm nhiều hơn?

Trạng thái: **done** (2026-12-05). HYP-002 bị bác bỏ trong phạm vi; Reviewer đã chấp nhận. Xem [results.md](results.md). Bản kế hoạch là bản sửa 2 sau FIX FIRST của Reviewer. Reviewer phải kiểm kế hoạch này và nó phải được commit *trước* lần chạy trên tập chấm. Mọi thay đổi sau khi chốt được ghi vào `log.md` kèm lý do.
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

**Bản sửa 2026-12-05 sau khi Reviewer trả FIX FIRST.** Mục này thay tiêu chí cũ. Tham số kỹ thuật đã chốt trên tập phát triển nằm trong [log.md](log.md); kế hoạch dẫn tới đó, không chép lại.

**Đơn vị và mẫu.** Đơn vị chấm là một ca, một truy vấn. Tập chấm có 120 ca trong 30 họ, mỗi ô 2×2 có 30 ca, trong đó 6 ca không có đáp án. Recall chỉ tính trên 96 ca có căn cứ hợp lệ; đề xuất sai tính riêng trên 24 ca không có đáp án. Mọi khoảng tin cậy là paired bootstrap **lấy mẫu lại theo họ ca** (10.000 lần, seed 2002, khoảng phân vị 95%), vì các biến thể cùng họ không độc lập.

**Các nhánh so sánh.** Ba nhánh chính (có kiểu, vector, kết hợp) và **đối chứng định tuyến** cố định: có khóa bên nhận thì dùng nhánh có kiểu, thiếu khóa thì dùng nhánh vector. Định tuyến là phương án đơn giản mà kết hợp phải vượt mới có giá trị.

**Ô mục tiêu** là ba ô thiếu khóa hoặc trùng từ thấp (có–thấp, thiếu–cao, thiếu–thấp), 72 ca có đáp án.

**Tiêu chí tại K = 5:**
- **C1 (lợi ích):** trên ô mục tiêu, recall@5 của kết hợp trừ recall@5 của **nhánh tốt nhất trong ba đối chứng** (có kiểu, vector, định tuyến; chọn lại trong từng lượt bootstrap) ≥ 10 điểm phần trăm, **và** cận dưới khoảng tin cậy > 0.
- **C2 (không kém ở ô dễ):** trên ô có–cao, cận dưới khoảng tin cậy của (recall kết hợp − recall có kiểu) > −10 điểm phần trăm.
- **C3 (gộp nhầm, không kém):** cận trên khoảng tin cậy của (tỷ lệ gộp nhầm kết hợp − tỷ lệ gộp nhầm có kiểu) < +5 điểm phần trăm, đo **cả hai mức**: trước xác minh (nhiễu khó đứng trên gold hoặc lọt vào top 5 khi gold vắng) và sau xác minh. Đo trước xác minh để bộ xác minh chặt không làm tiêu chí đạt một cách tầm thường. Bộ xác minh tách trường trực tiếp từ văn bản, không dùng mã trích khóa của nhánh có kiểu ([log.md](log.md)).

**Kết luận, định nghĩa rõ:**
- **Được ủng hộ** trong phạm vi này: C1, C2 và C3 cùng đạt.
- **Bị bác bỏ** trong phạm vi này: cận **trên** khoảng tin cậy của chênh lệch ở C1 < +10 điểm phần trăm (lợi ích 10 điểm bị loại trừ), **hoặc** cận dưới ở C3 > +5 điểm phần trăm (gộp nhầm vượt ngưỡng một cách chắc chắn).
- **Chưa kết luận:** mọi trường hợp còn lại. Khoảng tin cậy chứa 0 **không** có nghĩa là bác bỏ.

**Cỡ mẫu và kỳ vọng nói trước.** Reviewer ước lượng với khoảng 72–90 ca mục tiêu: nếu chênh lệch thật là 10 điểm thì xác suất đạt C1 chỉ khoảng 50%; nếu là 15 điểm thì khoảng 85%. Trên tập phát triển, các nhánh chênh nhau 1–2 ca trên 32. Vì vậy **"chưa kết luận" là kết quả có khả năng cao** và được chấp nhận trước. Không mở rộng tập chấm sau khi đã thấy kết quả; nếu chưa kết luận, báo cỡ mẫu cần thêm và đề xuất EXP riêng.

**Phân tích độ nhạy, đăng ký trước:**
- K = 1, 3, 10, chỉ để mô tả, không dùng để kết luận.
- **BGE-M3** thay E5 Small ở nhánh vector và kết hợp, chạy **chỉ khi** kết quả chính là bác bỏ hoặc chưa kết luận. Cùng bộ ca, tham số và tiêu chí; chỉ thay mô hình. Kết luận chính vẫn là kết quả E5; BGE-M3 chỉ cho biết kết luận có phụ thuộc mô hình không.

**Phạm vi của kết luận.** Mọi khẳng định về nhánh vector và kết hợp chỉ đúng cho mô hình đã dùng. VN-MTEB, căn cứ chọn E5, độc lập với tác giả E5 nhưng chủ yếu dịch từ MTEB, và E5 Small không phải mô hình mạnh nhất trên VN-MTEB (BGE-M3 39,84 so với 34,12). Tách từ cho BM25 theo âm tiết, giữ dấu, Unicode NFC, không tách từ nhiều âm tiết ([log.md](log.md)); điều này ảnh hưởng trực tiếp tới nhánh có kiểu ở ca thiếu khóa và được ghi là giới hạn.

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
