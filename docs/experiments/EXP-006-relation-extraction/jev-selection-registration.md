# EXP-006 — Bản đăng ký: lượt chọn có Jev trên tập phát triển

**Trạng thái: đăng ký chính thức, commit trước lượt gọi Jev đầu tiên trên ca phát triển.** Reviewer đã cho phiếu CHẤP NHẬN CÓ SỬA cho bản nháp `ce07288` (`jev-selection-registration-review-ce07288.md`); bốn sửa được áp ở đây, chữ của Reviewer giữ nguyên trong các khối trích dẫn. Research Lead quyết (`ee2ac1c`): trên tập giữ lại cả A và C chạy một lượt. Mã được đăng ký ở commit `954cae3`. Số chi phí là ước tính, không phải số đã đo.

## 1. Điều kiện trước khi chạy

| Điều kiện | Trạng thái |
|---|---|
| Người dùng cho dùng Jev cho EXP-006, chỉ ca hư cấu, trần cả thực nghiệm **1 USD** (`42d1e3b`) | Đã có. Trần áp trên **tổng cộng dồn** qua sổ chi phí (§3.3, sửa 3). |
| Cổng nhãn quan hệ chuẩn ≥ 80% sau `e1ed238` | Đạt: 72/84 = 85,7% (Reviewer). |
| Mã và số tích hợp | Mã `544adb2`, `1b30044`, `4154954`, `954cae3`; số tích hợp `log.md` (`e79989d`). |
| B | Giữ nguyên trạng, ở sàn (chọn đúng tin yêu cầu ở 18/252 mốc); nhánh chẩn đoán, không vào tiêu chí kết luận (`48ebf9e`). Ghi là giới hạn. |
| Bản đăng ký | Reviewer CHẤP NHẬN CÓ SỬA; bốn sửa đã áp. |
| ZDR | **Chưa bật/chưa xác nhận.** Kế hoạch §9 chỉ buộc ZDR (hoặc người dùng chấp nhận chưa bật) trước khi gửi tập giữ lại. Lượt chọn gửi 84 ca hư cấu đến máy chủ Mỹ khi ZDR chưa bật, theo phạm vi người dùng đã cho phép; ghi lại trong `log.md`. |
| Khóa API | Trong kho khóa OpenBot (`JEV_API_KEY`); đọc trong lệnh chạy, không in, không ghi log; client chỉ dùng khi `allow_jev=True`. |

## 2. Cái được gửi

- **Chỉ** `Prepared.state()` và bộ câu hỏi của nhánh. `state` chỉ có `observations`, mỗi quan sát đúng năm trường `id`, `kind`, `source_id`, `available_at`, `text`. Không có `target_id`, khối, lớp ca, cặp, hạn, mốc, nhãn hay đường dẫn; `ContractTests` quét payload A, C, thân HTTP và lời nhắc A-cục bộ bằng chuỗi mồi. `JevClient` chỉ nhận tiền tố `synthetic is True`.
- Dữ liệu: `cases.jsonl` tập phát triển ở `e1ed238` (SHA-256 `f26d1f6f…ee0`), 84 ca × mốc 1, 2, 3 = **252 tiền tố**. Không gửi `labels.jsonl` hay `relations.jsonl`.
- Mô hình `jev-1.14.0`. Mỗi payload gửi hai lượt, cùng thân HTTP từng byte; trung bình xác suất theo phương án trước khi chọn.

### Hai câu hỏi của A để mô hình tự phán mâu thuẫn

`scope` (“bản ghi giới hạn phạm vi hoặc điều kiện, không bao gồm trường hợp của yêu cầu”) và `role_state` = “bác bỏ” (“bản ghi độc lập trực tiếp bác bỏ vai được nêu”): mô hình đã phán mâu thuẫn, RC chỉ chuyển tiếp. Ở vết giá trị và giá trị-qua-tham-chiếu, RC so hai giá trị bằng chuẩn hóa tất định. **Kết quả A báo tách theo bốn loại vết** (`khác giá trị`, `khác giá trị qua tham chiếu`, `khác phạm vi`, `vai bị bác bỏ`), mỗi loại với số ca dương đúng hạn và số ca lành khó/thường bị cảnh báo; không gộp thành một số.

## 3. Cấu hình, hàm mục tiêu, ngưỡng, điểm dừng

### 3.1 Danh sách cấu hình (đóng)

| Nhánh | Cấu hình | Số cấu hình |
|---|---|---:|
| A | 18 câu hỏi Choice (`request`, `requested_value`, `confirmation`, `confirmed_value`, `scope`, `second_confirmation`, `second_value`, `second_scope`, `role_claim`, `role_state`, `role_record`, `reference`, `antecedent`, `reference_value`, `counter`, `counter_kind`, `counter_value`); danh sách phương án từ `candidates.generate`, giới hạn 128; RC `relations.apply_rc`; hai lượt | **1** |
| C | 6 câu hỏi Choice (`request`, `primary`, `secondary`, `conflict`, `counter`, `status`); cùng danh sách ID và cùng `state`; hai lượt | **1** |
| B | Bộ chọn viết tay hiện có, không chỉnh, không gọi Jev | chẩn đoán |

Hai câu hỏi của A đã đổi so với bản `f8030cd` (sửa 4 của Reviewer): `confirmation` = “Hiện vật nào ghi giá trị hoặc điều kiện **đang áp dụng** cho đối tượng của yêu cầu? Không chọn giá trị gốc đã được sửa hay giá trị mặc định đã bị ngoại lệ thay.”; `second_confirmation` đổi tương tự. Căn cứ là phát hiện ở O (một lần sửa bộ chuyển), không phải đầu ra của A; A-cục bộ trong `log.md` chạy với câu hỏi cũ.

Kế hoạch cho tối đa 4 cấu hình A và 4 cấu hình C; đây là cận dưới theo chỉ dẫn của người dùng không dựng thêm phép đo. Không quét prompt, danh sách phương án hay RC trên Jev. **Phần được “chọn” duy nhất là ngưỡng**, và quét ngưỡng dùng điểm đã có, không gọi thêm.

### 3.2 Hàm mục tiêu và điểm (đã cài ở `branches.py`)

- **A**: với mỗi vết mâu thuẫn chưa giải tỏa do RC tạo, lấy **nhỏ nhất** của các xác suất trung bình hai lượt gắn với các lựa chọn vết thật sự dùng; điểm là **lớn nhất** trên các vết; không vết thì 0. Mâu thuẫn giá trị dùng ID yêu cầu, giá trị, ID xác nhận, phạm vi; nối tham chiếu thêm ID tham chiếu, tiền đề và giá trị suy ra; luật phạm vi dùng hai ID và phân loại phạm vi; luật vai dùng ID yêu cầu, nêu vai, bản ghi vai, phân loại vai. Đồng điểm: giữ vết theo thứ tự duyệt của RC.
- **C**: trung bình hai lượt P(`review`) của Choice `status`. Các Choice căn cứ chỉ dựng mệnh đề.
- Thiếu một lượt thì điểm `None`, không điền. Trước khi quét, báo số giá trị điểm phân biệt của A và C và hệ quả cho phép quét.
- **Hàm mục tiêu chọn ngưỡng (kế hoạch §4)**, mỗi nhánh riêng, trên mọi giá trị điểm phân biệt cộng một ngưỡng trên cực đại: (1) FPR-khó ≤ 25%; (2) cực đại tỷ lệ chính; (3) FPR-khó thấp hơn; (4) ngưỡng cao hơn. Quy ước `điểm ≥ ngưỡng`, đồng điểm xử lý cùng lúc.
- **Hai bộ điểm, hai phép chọn cơ học, cùng hàm mục tiêu.** Tập giữ lại chỉ chạy một lượt (`ee2ac1c`), nên **ngưỡng được mang sang tập giữ lại là ngưỡng chọn trên điểm lượt 1** của tập phát triển. Báo thêm, mô tả, ngưỡng chọn trên điểm trung bình hai lượt và hai kết quả dao động.

> **Sai lệch kế hoạch đã duyệt (§4):** trong lượt chọn, ngưỡng của A và C được chọn theo **cận cấu trúc** (đúng đích, trong cửa sổ, mệnh đề có mặt, ID hợp lệ, đủ một bộ nguồn tối thiểu, phản chứng theo nhãn), cùng một cách cho cả hai nhánh. Sau khi chọn, Reviewer chấm nghĩa mù **chỉ các cảnh báo ở ngưỡng đã chọn** của A và C (che nhánh, trộn thứ tự). Cổng sàn/trần §6 mục 2 dùng kết quả chấm nghĩa này. Nếu chấm nghĩa làm một nhánh chạm sàn, không chọn lại ngưỡng; dừng theo §6.5.

Gói chấm mù (Engineer xuất sau lượt chọn, ngoài repo): mỗi cảnh báo đầu tiên của A và của C ở **ngưỡng lượt 1 đã chọn**, gồm các quan sát của ca đến mốc cảnh báo (`id`, `kind`, `source_id`, `text`), mệnh đề, ID nguồn, phản chứng và cách xử lý. Không có tên nhánh, `case_id`, nhãn hay ngưỡng; ID mục ngẫu nhiên, thứ tự trộn theo hạt giống ghi ở `log.md`. Bảng khóa mục → ca/nhánh nằm ngoài gói. SHA-256 của gói ghi trong `log.md`.

### 3.3 Lượt, thử lại, thiếu, điểm dừng

> **Sổ chi phí cộng dồn:** mọi POST lên Jev của EXP-006 (kể cả lỗi giữ chỗ) được ghi vào một sổ ngoài repo (`.local/exp006-jev-ledger.jsonl`), đọc lại khi khởi tạo client. Client từ chối gửi khi tổng đã chi cộng giữ chỗ của POST kế tiếp vượt 1 USD. Có test cho việc đọc lại sổ.

Cài đặt: `jev.Ledger` (tệp JSONL nối thêm, khóa `flock`, `fsync`, đọc lại trước **mỗi** POST, sổ hỏng thì dừng) và `JevClient` bắt buộc có sổ; test: cộng dồn qua hai client, chặn ở sát trần từ sổ cũ, sổ hỏng, giữ chỗ khi kết nối lỗi, gieo `prior` một lần. Sổ được gieo bằng **0,000136 USD** (3.239 token) đã chi ở thăm dò khả năng trích quan hệ của EXP-006 (`a310911`). Thăm dò EXP-005 (`a0ae3f3`, 0,0156 USD) không tính vào trần của EXP-006.

Mã chạy: `experiments/exp006/selection_run.py` (SHA-256 `34b07d69…a50`, tại `954cae3`). Bộ chạy từ chối khởi động nếu commit đăng ký không là tổ tiên của HEAD hoặc `experiments/exp006`, `cases.jsonl` và bản đăng ký này khác commit đó; mỗi POST được ghi trước POST kế tiếp; dừng nghĩa là ghi `stopped.json` và không gửi tiếp.

| Mục | Giá trị |
|---|---|
| Tiền tố | 252 |
| Lượt | 2 mỗi payload |
| POST | A: 504; C: 504; **tổng 1008** (chưa tính thử lại) |
| Thứ tự | Theo ca rồi mốc; A rồi C trên cùng tiền tố; hai lượt liền nhau |
| Thử lại | Nguyên payload, tối đa 3 lần sau lần đầu với timeout/reset/đứt, 429, 5xx; lùi 1/2/4 s hoặc `Retry-After` |
| Thiếu | Hết thử lại hoặc thiếu một lượt: đánh dấu thiếu, không điền điểm, không hỏi lại; vẫn ở mẫu số; báo biên tốt/xấu |
| Dừng toàn bộ | Chạm trần chi phí, HTTP 401/402/403/404 hoặc 3xx, lỗi chứng chỉ, 429 lặp sau hết thử lại, phiên bản khác `jev-1.14.0`, khóa lọt vào payload/phản hồi |
| Lỗi schema phản hồi | Ghi thiếu; không gửi lại để lấy câu trả lời khác |
| Gỡ rối | Không có lượt gỡ rối riêng. Thứ tự chạy: trước hết giai đoạn khói (ca đầu tiên, nhánh A, mốc 1–3, hai lượt = 6 POST), sau đó theo ca rồi mốc, A rồi C. **Sáu POST đầu** của lượt thật (ca đầu, A, ba mốc, hai lượt) là phép thử khói: kiểm schema và `usage.input_tokens` thật; kết quả được giữ và tính vào lượt chọn |
| Tập giữ lại | Không gửi (chưa được viết) |
| **Dừng theo chi phí** | Sau sáu POST đầu, ngoại suy token cho 1008 POST từ token thật theo từng mốc; **dừng nếu ước tính lượt chọn > 0,20 USD** và báo Research Lead. Trần cứng 1 USD của client luôn áp dụng |

## 4. Ảnh hưởng của danh sách giá trị dài (7,1 → 46,4 phương án)

Số đo từ `log.md` (lượt 2) và từ bộ sinh cũ chạy lại trên cùng 252 tiền tố:

| | Bộ sinh `f8030cd` | Bộ sinh mới |
|---|---:|---:|
| Danh sách giá trị trung bình / lớn nhất | 7,1 / 16 | 46,4 / 101 |
| Mốc 3, trung bình | 10,8 | 70,5 |
| Thân HTTP A, tổng một lượt 252 tiền tố | 1,47 MB | 2,84 MB (×1,93) |
| Thân HTTP C | 0,67 MB | 0,67 MB (không đổi; C không có câu hỏi giá trị) |

**Lên token.** Chỉ A tăng, khoảng gấp đôi; thân của A có năm câu hỏi giá trị cùng lặp danh sách. Qwen3 đếm A mới 814.358 token/lượt/252 tiền tố, trung bình 3.232 token mỗi POST (mốc 3: 4.358; lớn nhất 6.843), so với khoảng 423.000 nếu chia byte của bộ sinh cũ theo cùng tỉ lệ byte/token (3,48): số này suy ra, không đo. Cộng khung 283 token mỗi POST thì chi phí mỗi POST của A tăng khoảng 1,8 lần (theo hồi quy), không phải gấp đôi.

**Lên việc chọn (khả năng, chưa phải kết quả).**
- Mức đoán ngẫu nhiên của câu hỏi giá trị giảm từ khoảng 1/7 xuống khoảng 1/46, mốc 3 khoảng 1/70, nên xác suất tối đa của mỗi lựa chọn thấp hơn và điểm A (nhỏ nhất dọc vết) co lại.
- Các cụm danh từ chồng nhau (cụm đầy đủ và đoạn chạm đầu cụm) chia khối lượng xác suất; điểm mỗi phương án thấp hơn dù mô hình đúng.
- RC so giá trị bằng chuẩn hóa văn bản. Chọn nhầm cụm cha hoặc cụm con của giá trị đúng cho ra “khác giá trị” giả, nên có thể thêm cảnh báo sai ở ca lành khó.
- Số đo cục bộ duy nhất (Qwen3-8B, không phải Jev): FPR-khó 35/36 và FPR-thường 12/12 với danh sách mới; 34/36 với danh sách cũ ở lượt 1. Cảnh báo đầu tiên chủ yếu thuộc loại vết `khác phạm vi` (63 ca) hơn `khác giá trị` (29 ca), tức nguồn chính là câu hỏi `scope`, không rõ phần nào do độ dài danh sách. Không suy ra gì cho Jev.
- Chưa biết: Jev chọn tốt thế nào khi payload dài hơn 6–8 lần thăm dò trước (tối đa khoảng 790 token Qwen mỗi payload) và danh sách 70–100 phương án.

> **Giới hạn của A do danh sách dài:** C không có câu hỏi giá trị nên không chịu rủi ro này. Trong báo cáo, với mỗi cảnh báo `khác giá trị` của A ở ca lành, ghi giá trị đã chọn có là cụm cha/con của giá trị xác nhận hay không (tính từ đầu ra sẵn có, không gọi thêm).

Hai rủi ro riêng của A (Reviewer): cụm chồng nhau (cụm cha/con) khiến RC thấy “khác giá trị” giả ở ca lành khó; và câu hỏi `confirmation` cũ không nói “đang áp dụng” nên A có thể chọn giá trị gốc hoặc mặc định (đã sửa ở §3.1). Cách đếm: với mỗi cảnh báo đầu tiên `khác giá trị` của A ở ca lành khó hoặc thường, so giá trị A chọn ở `requested_value` và `confirmed_value` với giá trị yêu cầu và giá trị được phép của nhãn tác giả (chỉ ở bước chấm, không đưa vào đầu vào); “cha/con” nghĩa là chuỗi chuẩn hóa của hai giá trị khác nhau nhưng một chuỗi chứa chuỗi kia.

## 4b. Thẻ chú giải liên kết muộn và bộ chuyển O

- **Thẻ chú giải liên kết muộn** (`bad0b0f`): chỉ là chú giải mô tả, không vào §5, không gọi thêm Jev. Thẻ được ghi và băm cùng nhãn trước khi chạy tập giữ lại; khoảng cách đếm theo thứ tự quan sát `Oxx`; phân tích theo thẻ là mô tả, nhóm nhỏ không đủ công suất.
- **Bộ chuyển của O khóa** ở `experiments/exp006/gold_adapter.py` (SHA-256 `f60ae1ce…996`, tại commit `954cae3`), không đổi trước tập giữ lại. Con số O khớp trạng thái 252/252 trên tập phát triển là **lạc quan**: bộ chuyển được sửa một lần sau khi xem kết quả (235/252 lần đầu; quy tắc theo vị ngữ `original_value`, `default_value`), và chạy lại với bộ chuyển trong repo cho đầu ra O giống từng byte.

## 5. Ước tính chi phí

Giá 0,042 USD / triệu token đầu vào (`jev.PRICE_PER_TOKEN`); client không tính phí đầu ra.

**Cách đếm: đếm token Qwen3 cục bộ rồi quy sang token Jev bằng phép hồi quy đo từ thăm dò trước. Không có tokenizer Jev, nên đây không phải token Jev đếm trực tiếp.** Token Qwen3 (llama.cpp `/tokenize`) của từng thân HTTP của 252 tiền tố ở `.local/exp006-rerun/tokens.json`. Hiệu chỉnh: trên 430 phản hồi của thăm dò Jev (`a0ae3f3`, tổng 371.385 token), token Jev tính phí khớp tuyến tính với token Qwen3 của cùng payload: **token Jev ≈ 1,038 × token Qwen + 283 mỗi POST** (R² = 0,998; trung bình Qwen 559, Jev 864; lớn nhất Qwen 790). Phần 283 là khung cố định mỗi POST. Giới hạn: hồi quy đo ở payload ≤ 790 token Qwen; payload của lượt này dài tới 6.843, gấp hơn 8 lần, nên hệ số góc là phép ngoại suy. Vì vậy có ba kịch bản:

- **Trung tâm**: hồi quy trên (1,038 × Qwen + 283/POST).
- **Bảo thủ**: nhân 1,54 mọi token Qwen (tỉ lệ tổng, thừa nếu hồi quy đúng).
- **Căng**: nhân 2,0.

Token Qwen đo được cho 252 tiền tố, một lượt: A 814.358 (3.232 mỗi POST; mốc 1/2/3: 2.059/3.278/4.358; lớn nhất 6.843), C 181.609 (721 mỗi POST). Theo hồi quy, token Jev trung bình mỗi POST của A khoảng 3.640 (mốc 1/2/3: 2.420/3.690/4.810).

### 5.1 Lượt chọn (1008 POST)

| Kịch bản | A (504 POST) | C (504 POST) | Tổng USD |
|---|---:|---:|---:|
| **Trung tâm** | 0,077 | 0,022 | **0,099** |
| Bảo thủ ×1,54 | 0,106 | 0,024 | 0,129 |
| Căng ×2,0 | 0,137 | 0,031 | 0,167 |

Thử lại: thăm dò mất kết nối 2/430. Client cộng 65.536 token (0,0028 USD) giữ chỗ cho mỗi lần thử lỗi không rõ phí, nên 5 lần thử thêm khoảng 0,014 USD vào số kế toán **bảo thủ** (không phải phí thật). Quy tắc dừng 0,20 USD ở §3.3 bảo vệ lượt này.

### 5.2 Tập giữ lại (để biết ngân sách còn lại; không nằm trong lượt chọn)

Quyết định `ee2ac1c` theo sửa 2 của Reviewer: **cả A và C một lượt** trên tập giữ lại. 348 ca × 3 mốc × 1 lượt × 2 nhánh = **2088 POST**. Quy từ lượt chọn nhân 348/84 = 4,14 và chia đôi (một lượt); riêng A nhân thêm 1,25 cho khả năng danh sách giá trị dài hơn ở ca mới (giả định, không đo được; C không có câu hỏi giá trị).

| Kịch bản | Lượt chọn | Tập giữ lại | **Tổng** |
|---|---:|---:|---:|
| **Trung tâm** | 0,099 | 0,242 | **0,34** |
| Bảo thủ ×1,54 | 0,129 | 0,322 | 0,45 |
| Căng ×2,0 | 0,167 | 0,418 | 0,59 |

Cộng thêm tối đa khoảng 0,03 USD giữ chỗ cho thử lại ở tập giữ lại (kế toán bảo thủ của client). Tổng cận trên 0,59 USD nằm trong trần 1 USD với biên 0,4 USD; không còn kịch bản chạm trần.

### 5.3 Quy tắc chi phí đã đăng ký

1. Lượt chọn dừng nếu ước tính > 0,20 USD sau sáu POST đầu (§3.3), và mọi lúc nếu sổ cộng dồn chạm trần.
2. **Tập giữ lại: cả A và C một lượt** (lượt thứ nhất của payload). Quy tắc chốt trước: ngưỡng của A và C được chọn lại một cách cơ học trên **điểm lượt 1 của tập phát triển** (đã có, không gọi thêm), cùng hàm mục tiêu §3.2; báo cả kết quả tập phát triển theo lượt 1 và theo trung bình hai lượt. Số đo dao động chỉ có ở tập phát triển.
3. Nếu sau lượt chọn, token thật cho tổng dự kiến (chi đã có + tập giữ lại theo token thật × 4,14 × 1,25 cho A, một lượt) cộng giữ chỗ > 0,85 USD, không chạy tập giữ lại; báo Research Lead. Không giảm bằng cách bỏ ca.
4. Không đề xuất: bỏ ba câu hỏi `second_*`, hạ giới hạn danh sách 128 → 64, hoặc bớt lượt lặp ở tập phát triển (đổi A, đổi độ phủ hoặc mất số đo dao động Jev duy nhất).

## 6. Cái sẽ được báo (không diễn giải trong nhật ký)

1. Độ phủ bộ sinh theo trường, cơ chế, dạng giá trị; độ đúng của A và B có điều kiện khi phương án chuẩn có mặt.
2. Đúng hạn, cận cấu trúc, FPR-khó/thường, AUC, cặp đổi quan hệ; toàn tập, theo khối, **theo dạng giá trị** và **theo loại vết của A**.
3. Mọi giá trị điểm phân biệt làm ngưỡng ứng viên của A và C; chọn theo §3.2 trên điểm lượt 1 (mang sang tập giữ lại) và, mô tả, trên điểm trung bình hai lượt. Gói chấm mù theo ngưỡng lượt 1.
4. Tỉ lệ đổi lựa chọn và độ lệch điểm giữa hai lượt.
5. Số cụm cha/con trong cảnh báo `khác giá trị` của A ở ca lành (§4). Số POST, token HTTP 200, giữ chỗ cho lỗi không rõ phí, chi phí, thời gian, lỗi và lần thử lại; ZDR nếu biết; token thật so với ước tính ở §5.
6. B, O, T như lượt tích hợp; B ghi là chẩn đoán ở sàn.

Không có A-ứng-viên-chuẩn trong lượt này (cần thêm 504 POST, khoảng 0,06–0,10 USD); chỉ chạy nếu A hụt và cần tách nguyên nhân bộ sinh khỏi nguyên nhân mô hình.

## 7. Chưa biết

- Token Jev của payload này: chỉ ước theo token Qwen và hồi quy đo trên payload ngắn (≤ 790 token Qwen), ngoại suy tới 6.843; cách tính phí cho kết nối đứt.
- Jev có ổn định giữa hai lượt, và chọn đúng trong danh sách 70–100 phương án trên payload 3–7 nghìn token không.
- ZDR của tài khoản.
- Độ phủ trên tập giữ lại: bộ sinh sửa sau khi xem tập phát triển, số ở tập phát triển là lạc quan.
- Kết quả của lượt chọn nằm ngoài những gì A-cục bộ báo: A-cục bộ là Qwen3-8B, không dùng để suy ra Jev.

## 8. Áp bốn sửa của Reviewer

| Sửa | Chỗ áp |
|---|---|
| 1. Chọn ngưỡng theo cận cấu trúc là sai lệch §4; chấm nghĩa mù sau, không chọn lại | §3.2 |
| 2. Tập giữ lại cả A và C một lượt, ngưỡng chọn cơ học trên điểm lượt 1 | §3.2, §5.2, §5.3 |
| 3. Sổ chi phí cộng dồn ngoài repo, có test | §3.3 (`jev.Ledger`) |
| 4. “Đang áp dụng” trong câu hỏi `confirmation`, giới hạn cụm cha/con, đếm từ đầu ra sẵn có | §3.1, §4 |
| Thẻ liên kết muộn: băm cùng nhãn, chỉ mô tả; khóa bộ chuyển O, 252/252 là lạc quan | §4b |
