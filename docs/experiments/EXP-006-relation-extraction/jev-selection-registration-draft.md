# EXP-006 — Bản đăng ký nháp: lượt chọn có Jev trên tập phát triển

**Trạng thái: nháp của Engineer, chưa qua Reviewer, chưa chạy, chưa gửi gì lên Jev.** Theo kế hoạch §6 mục 5, Reviewer kiểm bản này trước lượt chọn. Số chi phí là ước tính, không phải số đã đo; mỗi ước tính nêu giả định và khoảng.

## 1. Điều kiện trước khi chạy

| Điều kiện | Trạng thái lúc viết |
|---|---|
| Người dùng cho dùng Jev cho EXP-006, chỉ ca hư cấu, trần cả thực nghiệm **1 USD** (`42d1e3b`) | Đã có. `JevClient` từ chối trần lớn hơn 1 USD (`4154954`). |
| Cổng nhãn quan hệ chuẩn ≥ 80% sau `e1ed238` | Đạt: 72/84 = 85,7% (Reviewer, `relations-gate-r2-e1ed238.md`). |
| Mã sửa theo phiếu `dev-labels-and-code-review-f8030cd.md` | Đã commit (`544adb2`, `1b30044`, `4154954`); số tích hợp ở `log.md` (`e79989d`). Reviewer chưa kiểm lại mã. |
| B | Giữ nguyên trạng, ở sàn (chọn đúng tin yêu cầu ở 18/252 mốc), nhánh chẩn đoán, không vào tiêu chí kết luận (`48ebf9e`). Ghi là giới hạn. |
| Bản đăng ký này qua Reviewer | Chưa. |
| ZDR | Chưa biết. Kế hoạch §9 chỉ buộc ZDR (hoặc người dùng chấp nhận chưa bật) trước khi gửi tập giữ lại. Lượt chọn gửi 84 ca hư cấu đến máy chủ Mỹ; Research Lead cần xác nhận người dùng chấp nhận điều đó khi chưa bật ZDR. |
| Khóa API | Trong kho khóa OpenBot (`JEV_API_KEY`); chỉ đọc khi `allow_jev=True`. |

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

Kế hoạch cho tối đa 4 cấu hình A và 4 cấu hình C; đây là cận dưới theo chỉ dẫn của người dùng không dựng thêm phép đo. Không quét prompt, danh sách phương án hay RC trên Jev. **Phần được “chọn” duy nhất là ngưỡng**, và quét ngưỡng dùng điểm đã có, không gọi thêm.

### 3.2 Hàm mục tiêu và điểm (đã cài ở `branches.py`)

- **A**: với mỗi vết mâu thuẫn chưa giải tỏa do RC tạo, lấy **nhỏ nhất** của các xác suất trung bình hai lượt gắn với các lựa chọn vết thật sự dùng; điểm là **lớn nhất** trên các vết; không vết thì 0. Mâu thuẫn giá trị dùng ID yêu cầu, giá trị, ID xác nhận, phạm vi; nối tham chiếu thêm ID tham chiếu, tiền đề và giá trị suy ra; luật phạm vi dùng hai ID và phân loại phạm vi; luật vai dùng ID yêu cầu, nêu vai, bản ghi vai, phân loại vai. Đồng điểm: giữ vết theo thứ tự duyệt của RC.
- **C**: trung bình hai lượt P(`review`) của Choice `status`. Các Choice căn cứ chỉ dựng mệnh đề.
- Thiếu một lượt thì điểm `None`, không điền. Trước khi quét, báo số giá trị điểm phân biệt của A và C và hệ quả cho phép quét.
- **Hàm mục tiêu chọn ngưỡng (kế hoạch §4)**, mỗi nhánh riêng, trên mọi giá trị điểm phân biệt cộng một ngưỡng trên cực đại: (1) FPR-khó ≤ 25%; (2) cực đại tỷ lệ chính; (3) FPR-khó thấp hơn; (4) ngưỡng cao hơn. Quy ước `điểm ≥ ngưỡng`, đồng điểm xử lý cùng lúc. **Đề xuất cần Reviewer chốt:** trong lượt chọn, “tỷ lệ chính” là *cận cấu trúc* (đúng đích, trong cửa sổ, mệnh đề có mặt, ID hợp lệ, đủ một bộ nguồn tối thiểu, phản chứng theo nhãn); chấm nghĩa mù các mệnh đề để sau, ở các ngưỡng đã vào danh sách rút gọn, để không thêm phép đo.

### 3.3 Lượt, thử lại, thiếu, điểm dừng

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
| Gỡ rối | Không có lượt gỡ rối riêng. **Sáu POST đầu** của lượt thật (ca đầu, A, ba mốc, hai lượt) là phép thử khói: kiểm schema và `usage.input_tokens` thật; kết quả được giữ và tính vào lượt chọn |
| Tập giữ lại | Không gửi |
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

348 ca × 3 mốc × 2 lượt × 2 nhánh = **4176 POST** (A 2088, C 2088). Quy từ lượt chọn nhân 348/84 = 4,14; riêng A nhân thêm 1,25 cho khả năng danh sách giá trị dài hơn ở ca mới (giả định, không đo được vì chưa có ca; C không có câu hỏi giá trị).

| Kịch bản | Lượt chọn | Tập giữ lại | **Tổng** | Tổng nếu A một lượt ở tập giữ lại |
|---|---:|---:|---:|---:|
| **Trung tâm** | 0,099 | 0,483 | **0,58** | 0,39 |
| Bảo thủ ×1,54 | 0,129 | 0,644 | 0,77 | 0,50 |
| Căng ×2,0 | 0,167 | 0,835 | 1,00 | 0,65 |

Cộng thêm tối đa khoảng 0,06 USD giữ chỗ cho thử lại ở tập giữ lại (kế toán bảo thủ của client). **Kịch bản trung tâm 0,58 USD, bảo thủ 0,77 USD, căng 1,00 USD (+ giữ chỗ): ở kịch bản căng cận trên chạm hoặc vượt trần 1 USD.** Kịch bản căng là giả thiết xấu về ngoại suy, không phải ước tính chính; nhưng vì cận trên có thể vượt, cần cơ chế giảm bên dưới.

### 5.3 Cách giảm, đã đăng ký trước

1. **Quyết định theo số đo thật, sau lượt chọn và trước tập giữ lại.** Sáu POST đầu đo token Jev thật; lượt chọn đo cả 252 tiền tố. Ước tính tập giữ lại = token Jev thật của lượt chọn × 4,14 (A × 5,18) × giá. Nếu *chi lượt chọn + ước tính tập giữ lại + 0,06 giữ chỗ* > **0,85 USD**, áp dụng bước 2.
2. **Tập giữ lại: A một lượt thay vì hai** (C giữ hai). Tiết kiệm khoảng 0,20 USD (trung tâm) đến 0,35 USD (căng); tổng còn khoảng 0,39–0,65 USD. Đổi lại điểm A ở tập giữ lại không được trung bình hai lượt và không có số đo dao động ở tập giữ lại. Việc này đổi kế hoạch §9 (hai lượt mỗi payload), nên **cần Research Lead và Reviewer chấp thuận trước khi chạy**, tốt nhất ngay trong lúc duyệt bản này.
3. Nếu bước 2 vẫn không đủ, không chạy tập giữ lại; báo Research Lead. Không giảm bằng cách bỏ ca.
4. Các cách giảm khác đã cân nhắc và không đề xuất: bỏ ba câu hỏi `second_*` hoặc hạ giới hạn danh sách từ 128 xuống 64 (đổi A và độ phủ); bớt lượt lặp ở tập phát triển (tiết kiệm khoảng 0,05 USD, mất số đo dao động Jev duy nhất của lượt chọn).

## 6. Cái sẽ được báo (không diễn giải trong nhật ký)

1. Độ phủ bộ sinh theo trường, cơ chế, dạng giá trị; độ đúng của A và B có điều kiện khi phương án chuẩn có mặt.
2. Đúng hạn, cận cấu trúc, FPR-khó/thường, AUC, cặp đổi quan hệ; toàn tập, theo khối, **theo dạng giá trị** và **theo loại vết của A**.
3. Mọi giá trị điểm phân biệt làm ngưỡng ứng viên của A và C; chọn theo §3.2.
4. Tỉ lệ đổi lựa chọn và độ lệch điểm giữa hai lượt.
5. Số POST, token HTTP 200, giữ chỗ cho lỗi không rõ phí, chi phí, thời gian, lỗi và lần thử lại; ZDR nếu biết; token thật so với ước tính ở §5.
6. B, O, T như lượt tích hợp; B ghi là chẩn đoán ở sàn.

Không có A-ứng-viên-chuẩn trong lượt này (cần thêm 504 POST, khoảng 0,06–0,10 USD); chỉ chạy nếu A hụt và cần tách nguyên nhân bộ sinh khỏi nguyên nhân mô hình.

## 7. Chưa biết

- Token Jev của payload này: chỉ ước theo token Qwen và hồi quy đo trên payload ngắn (≤ 790 token Qwen), ngoại suy tới 6.843; cách tính phí cho kết nối đứt.
- Jev có ổn định giữa hai lượt, và chọn đúng trong danh sách 70–100 phương án trên payload 3–7 nghìn token không.
- ZDR của tài khoản.
- Độ phủ trên tập giữ lại: bộ sinh sửa sau khi xem tập phát triển, số ở tập phát triển là lạc quan.
- Kết quả của lượt chọn nằm ngoài những gì A-cục bộ báo: A-cục bộ là Qwen3-8B, không dùng để suy ra Jev.

## 8. Việc xin Reviewer kiểm

1. Một cấu hình A, một C có đủ cho “một lượt chọn”?
2. Dùng *cận cấu trúc* làm tỷ lệ chính khi chọn ngưỡng, chấm nghĩa mù sau (§3.2).
3. Quy tắc dừng 0,20 USD, sáu POST đầu, và cơ chế giảm ở §5.3.
4. Báo A tách theo bốn loại vết.
5. Điểm A, C khớp §3.2.
