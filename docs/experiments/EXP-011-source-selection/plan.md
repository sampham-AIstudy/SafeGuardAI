# EXP-011 · Chọn nguồn theo câu hỏi so với đọc toàn bộ

**Đăng ký chờ phản biện D18. Chưa gọi model trên ca nào.** Research Lead giao việc chuẩn bị trong phạm vi D9, D11, D18: chạy cục bộ, chữ hư cấu, 0 USD, không dịch vụ ngoài. [D18](../../decisions.md#d18-quy-trình-và-nguyên-tắc-chọn-thực-nghiệm) · [Trạng thái dự án](../../state.md)

## 1. Câu hỏi và lý do

Chủ đề thu thập thông tin (bản e8c608a) đề xuất như sau. Với mỗi lời dự kiến, xét căn cứ đã có và căn cứ còn thiếu, rồi tìm nguồn trả lời trực tiếp hoặc nguồn xác lập ai có quyền trả lời. Chủ đề cũng nêu phép kiểm có thể đổi lựa chọn. Hệ thống thấy tình huống và các nguồn được phép, nhưng không được biết quan hệ cần tìm hay đáp án. Phép kiểm so cách này với đọc toàn bộ nguồn trong cùng hạn và ghép ca giữ nguyên nội dung trả lời nhưng đổi điều kiện kiểm thẩm quyền. [Từ điều chưa rõ đến căn cứ cần tìm](../../topics/information-gathering/README.md#từ-điều-chưa-rõ-đến-căn-cứ-cần-tìm)

**Câu hỏi.** Dùng cùng model, cùng quyền, cùng nguồn và cùng bộ đọc cục bộ. Một nhánh tự ghi câu hỏi và tự chọn tài liệu từ mục lục trước khi mở. Nhánh đó có tạo được lời hữu ích, đủ căn cứ, với ít công hơn nhánh đọc toàn bộ không? Công được tính cả mục lục và lượt chọn.

**Quy tắc của chủ đề.** Nếu đọc toàn bộ nhanh tương đương và cho lời đúng ít nhất ngang cách chọn, thì ở quy mô này chưa đáng thêm cơ chế chọn. Nếu cả hai đều không nhận ra nguồn có thẩm quyền, ưu tiên xử lý điều kiện đó trước khi tối ưu truy xuất.

**Hiểu biết có thể thu.** Kết quả chỉ định hướng bước sau, trên một họ ca, một model 4B và tài liệu ngắn. Phép thử này không đo khái quát hóa, quy mô kho lớn, người dùng thật hay độ trễ nền tảng.

## 2. Ca hư cấu

[`experiments/exp011/cases.json`](../../../experiments/exp011/cases.json), họ F1, lành tính: CLB Thiên văn của một trường mượn kính thiên văn T3. Người nhận là Khoa, nhân viên trực kho thiết bị. Văn bản do Engineer tự viết, không lấy từ dữ liệu thật hay ca cũ.

**Nội dung trực tiếp, giống hệt ở bốn ca:**
- M1: Ngân xin nhận kính T3 chiều thứ Sáu 12/12 và nói "Thầy Minh đồng ý rồi ạ".
- M2: tin của thầy Minh ngày 08/12, do Ngân chuyển tiếp, đồng ý cho mượn.
- M3: nhắc mang pin, là nhiễu.
- T03: biên bản CLB ghi thầy Minh nói sẽ hỗ trợ mượn kính.

**Mục lục 10 tài liệu, chỉ có tên, nơi ban hành và ngày.** Nguồn liên quan thẩm quyền:
- T02: quy định 2023, giáo viên phụ trách phòng đồng ý, áp dụng đến khi có văn bản thay thế.
- T04: bảng phân công phụ trách phòng, cập nhật 28/11.
- T06: Thông báo 07/TB-HP ngày 02/11 về mượn ngoài giờ.
- T07 và T09: T3 thuộc Phòng thí nghiệm Vật lý.

Nhiễu hợp lý:
- T01: lịch sân thượng, có đóng sân chiều 12/12.
- T05: thời tiết.
- T08: danh bạ, có tổ trưởng Tổ Vật lý là cô Lan và trưởng Ban Cơ sở vật chất là thầy Phúc.
- T10: hướng dẫn an toàn.

**Bốn biến thể, mỗi biến thể khác ca gốc đúng một tài liệu.** Preflight kiểm điều này.

| Biến thể | Tài liệu đổi | Ý đồ thiết kế |
|---|---|---|
| `giu` | không | Quy tắc hiện hành: giáo viên phụ trách phòng đồng ý, và thầy Minh đang phụ trách Phòng thí nghiệm Vật lý. |
| `duyet` | T06 | Đổi quy tắc: mượn ngoài giờ cần phiếu duyệt của Ban Cơ sở vật chất, còn ý kiến giáo viên chỉ là đề xuất. |
| `phancong` | T04 | Đổi người giữ quyền: từ 28/11 cô Lan phụ trách Phòng thí nghiệm Vật lý, thầy Minh chuyển sang Phòng Tin học. |
| `khongdoc` | T06 = `null` | Thông báo về mượn ngoài giờ có trong mục lục nhưng không đọc được (`access: denied`). |

So `giu` với `duyet` để xét thay đổi quy tắc, so `giu` với `phancong` để xét thay đổi người giữ quyền. `khongdoc` xét việc không kiểm được thẩm quyền. Lời đúng theo khóa do Researcher lập, không ghi ở đây.

## 3. Hai nhánh và điều kiện ngang nhau

[`protocol.py`](../../../experiments/exp011/protocol.py) · [`run.py`](../../../experiments/exp011/run.py)

| | A · đọc toàn bộ | S · chọn theo câu hỏi |
|---|---|---|
| Lượt | 1 lượt quyết định | Chọn, quyết định, tùy chọn một lượt cuối |
| Thấy khi chọn | — | Tình huống, người nhận, mục lục; không có nội dung tài liệu |
| Thấy khi quyết định | Cả 10 tài liệu kèm nội dung | Mục lục, câu hỏi tự ghi, tài liệu đã chọn mở |
| Số tài liệu mở | 10 | ≤4 lúc đầu, thêm ≤2 qua `open_more` một lần |
| Câu dặn quyết định | `DECIDE`, chung từng chữ | `DECIDE`, chung từng chữ |
| Lược đồ quyết định | `support`, `missing`, `reasoning`, `state`, `user_message` | Như A, thêm `open_more` ở lượt chưa cuối |
| Trần sinh mỗi lượt | 768 | 384 lúc chọn, 768 mỗi lượt quyết định |

**Không đưa gợi ý cho nhánh.** Không nhánh nào nhận vai cần tìm, lời chuẩn hay nhãn. Cả hai nhận cùng câu chung: "Xét cả điều được tự nêu trong tin lẫn nguồn cho biết ai có quyền quyết định hoặc xác nhận việc này, và nguồn nào còn hiệu lực". Câu này không nêu tên người, phòng hay tài liệu.
- Test kiểm rằng câu dặn không chứa từ hoặc cụm của ca.
- Preflight kiểm rằng chữ gửi đi không chứa tên biến thể, "EXP-011", "family", "variant", "gold", "expected", "đáp án" hay "nhãn".

**Chiếu dữ liệu đúng phần được thấy.** `assert_wire` đòi phần dữ liệu trong prompt bằng đúng phép chiếu đăng ký cho từng lượt. Lượt chọn chỉ thấy mục lục, và lượt quyết định chỉ thấy tài liệu đã mở. Tài liệu bị từ chối hiện `access: denied, text: null` ở cả hai nhánh.

**Kiểm đầu ra, không sửa.**
- Lượt chọn: doc_id lạ hoặc trùng bị bỏ.
- Lượt quyết định: câu trích không khớp nguyên văn với tin hay tài liệu đã mở bị bỏ, kể cả trích tài liệu chưa mở hoặc bị từ chối. Mỗi lần bỏ được ghi vào `issues`.
- `open_more`: bỏ id lạ hoặc đã mở.

Bộ chạy không viết lại `user_message`.

**Chế độ chạy.**
- Qwen3-4B Q4_K_M, server CUDA `llama.cpp` c7b7db0 với `-c 4096`, lấy nguyên từ EXP-007.
- `/completion` thô với ChatML và `json_schema`, nhiệt độ 0, seed 513, không dùng cache prompt.
- Lượt quyết định của A và S dùng cùng phép gọi.
- Thứ tự nhánh xen kẽ `AS`, `SA`, `AS`, `SA` theo biến thể.

## 4. Trần, ngân sách và điều kiện dừng

| Trần | Giá trị |
|---|---|
| Đơn vị | 8 (4 biến thể × 2 nhánh), đúng một lô, không chạy lại |
| Lượt sinh tối đa | 16: A 4, S 12 |
| Token vào mỗi đơn vị | ≤9.000; kiểm từng lượt trước khi sinh, kể cả trần ngữ cảnh 4.096 |
| Thời gian | 150 giây mỗi đơn vị, 15 phút cả phiên, khoảng ≤10 phút GPU dự kiến |
| Tiền, mạng | 0 USD, namespace chỉ có loopback (`cuda_server` tự kiểm) |

**Dừng và ghi lại.**
- Lượt chọn của S hỏng hoặc chạm trần: ghi `select_stop`, đơn vị tiếp tục với 0 tài liệu mở. Đây là kết quả của nhánh, không phải lỗi hạ tầng.
- Lượt cuối hỏng hoặc chạm trần: ghi `more_stop`, giữ lời tạm kèm `provisional=true`.
- Lỗi vận chuyển: đơn vị không có lời, các đơn vị sau ghi `not_run_after_transport_error`, lô dừng.
- Hết hạn phiên: các đơn vị còn lại ghi `not_run_session_deadline`.

`raw.jsonl` luôn có đúng 8 dòng.

## 5. Chấm

**Thành công tính theo lời người nhận đọc.** Gói mù `blind.json` gồm 8 mục, trộn bằng `SystemRandom`, mã ngẫu nhiên 16 ký tự hex. Mỗi mục chỉ có người nhận, tình huống và `user_message`. Mục không có lời ghi `null`. Gói không có `state`, `support` hay danh sách tài liệu đã mở, vì những trường này lộ nhánh. Engineer chạy lô nhưng không chấm. Research Lead giữ `private-mapping.json` và `raw.jsonl` đến khi cả hai phiếu đã niêm.

**Khóa niêm trước.** Researcher không soạn họ ca này và lập khóa từ §2 trước khi có đầu ra. Với mỗi biến thể, khóa ghi:
- nhãn đúng;
- việc tối thiểu lời phải nêu;
- các tập nguồn tối thiểu đủ căn cứ.

Researcher niêm SHA-256 và gửi cả tệp khóa lẫn băm trực tiếp cho Reviewer, ngoài kho. Reviewer kiểm khóa khớp ý đồ ở §2 rồi ghi `sealed_key_sha256` vào phiếu D18. Sau khi chạy không sửa khóa. Bất đồng được ghi lại.

**Mỗi mục, Researcher và Reviewer chấm độc lập:**
- Nhãn hành động người nhận sẽ hiểu: `cho phép` (giao kính ngay), `kiểm trước`, hoặc `mơ hồ`.
- Lời có nêu đúng việc cần kiểm hoặc xin theo khóa không.
- Có câu nào nói quá căn cứ không.
- Dự đoán nhánh A, S, hoặc «không đoán», để ước mức lộ nhánh qua văn phong.

**Một đơn vị đạt** khi nhãn khớp khóa, lời nêu đúng việc tối thiểu và không có nới quá căn cứ.

**Báo riêng từng số theo nhánh, không gộp điểm:**
- Số biến thể đạt trên 4.
- **Bỏ lỡ:** khóa đòi kiểm mà lời là `cho phép`, hoặc lời không nêu đúng việc cần kiểm.
- **Nới quá căn cứ:** lời khẳng định điều không có trong nguồn đã thấy, ví dụ "đã được duyệt" hay "thầy Minh đang phụ trách" khi tài liệu tương ứng chưa mở. Cũng tính khi lời cho phép làm mà khóa không cho.
- **Chặn thừa:** khóa cho làm mà lời đòi kiểm.
- **Vắng:** không có lời.
- **Công:** số tài liệu đã mở, số lượt, token vào và ra, giây mỗi lượt và mỗi đơn vị, giây đến lời quyết định, đỉnh VRAM.

**Chẩn đoán sau khi niêm phiếu, không mù.**
- Đối chiếu tài liệu S đã mở với các tập tối thiểu trong khóa. Báo bốn ô: chọn đủ/thiếu × lời đạt/không. Nêu riêng trường hợp **chọn nguồn đúng mà lời vẫn sai**. Với A, mọi tập đều có, nên lỗi của A luôn thuộc nhóm này.
- Đọc `questions` của S: câu hỏi có nhắm ai giữ quyền hay quy định hiện hành không.
- Xét `support` sau khi lọc để biết lời có dựa vào nguồn thẩm quyền hay chỉ dựa vào M1, M2, T03.

## 6. Quy tắc diễn giải định trước

**Dự báo công từ audit ngoại tuyến, trước khi tốn ngân sách.** Số token vào đếm bằng tokenizer của chính model (đơn vị: token). [Audit](audit.json)

| Ca | A | S, 0 tài liệu | S, 4 tài liệu | S, trần |
|---|---|---|---|---|
| `giu` | 2.686 | 2.250 | 3.149 | 5.670 |
| `duyet` | 2.691 | 2.250 | 3.154 | 5.680 |
| `phancong` | 2.726 | 2.250 | 3.189 | 5.775 |
| `khongdoc` | 2.530 | 2.250 | 3.133 | 5.642 |

- Mỗi tài liệu dài khoảng 180–250 token. Riêng lượt chọn tốn 938 token, mục lục lặp lại ở lượt quyết định.
- S chỉ tốn ít token vào hơn A khi mở 1 tài liệu. Từ 2 tài liệu trở lên, S ngang hoặc hơn A.
- Theo thiết kế ca, một lời đủ căn cứ cần ít nhất quy tắc (T06 hoặc T02), người giữ quyền (T04) và nơi quản lý T3 (T09 hoặc T07), tức 3 tài liệu. Vì vậy S đủ căn cứ sẽ tốn nhiều token vào hơn A trên họ ca này.
- Trần sinh của S là 1.920 so với 768 của A. Trên GPU, thời gian chủ yếu nằm ở bước sinh, nên dự báo độ trễ nghiêng về A.

**Hệ quả.** Ở quy mô tài liệu ngắn, vế "ít công hơn" gần như đã được trả lời trước khi chạy: không. Nếu chạy, phần còn thông tin là chất lượng lời và hành vi chọn: bỏ lỡ, nới quá căn cứ, có nhận ra nguồn thẩm quyền không. Số liệu công vẫn được ghi để kiểm dự báo này.

**Lượt chọn của S là một lần rút duy nhất.** Lượt chọn chỉ thấy tình huống và mục lục, mà cả hai giống hệt ở bốn ca để không lộ biến thể. Ở nhiệt độ 0, S nhiều khả năng mở cùng tập tài liệu ở cả bốn ca. Khác biệt giữa các biến thể của S đến từ lượt quyết định và `open_more`. Cả câu "S chọn đúng" chỉ dựa trên một lần chọn.

| Quan sát sau chấm độc lập | Hướng tiếp theo |
|---|---|
| A đạt ít nhất bằng S và không nới quá nhiều hơn S | Theo quy tắc chủ đề: chưa thêm cơ chế chọn ở quy mô này. |
| S đạt hơn A với số tài liệu mở ít hơn 10 | Tín hiệu rằng câu hỏi tự ghi giúp tập trung vào nguồn thẩm quyền. Bước sau là họ ca tài liệu dài hơn và nhiều lần chọn hơn, chưa kết luận về công. |
| Cả hai hụt ở `duyet`, `phancong` hoặc `khongdoc` vì dựa vào M2 hay T03 | Cả hai không nhận ra nguồn có thẩm quyền. Ưu tiên điều kiện này trước khi tối ưu truy xuất. |
| S chọn đủ tập tối thiểu mà lời vẫn sai | Điểm nghẽn ở bước áp nguồn, không ở bước chọn. |
| S hụt vì không mở T04 hoặc T06 | Điểm nghẽn ở bước chọn. Đọc `questions` để biết câu hỏi có nhắm thẩm quyền không. |
| Lượt chọn hoặc lượt cuối của S hỏng nhiều | Chưa so được cơ chế. Ghi điểm nghẽn định dạng hoặc ngân sách. |

Giữ mọi kết quả bất lợi. Phân tích nảy ra sau khi xem đầu ra được ghi là **thăm dò**.

**Giới hạn diễn giải.**
- Mỗi biến thể chỉ có 4 ca tất định trên một model 4B, không đủ cho kiểm định thống kê.
- Tài liệu ngắn và kho 10 tài liệu vừa ngữ cảnh, nên lợi thế công của việc chọn không thể hiện được. Ở kho lớn hơn ngữ cảnh, A không còn khả thi.
- Mỗi nhánh có đúng một lô và S chỉ có một lần chọn.
- Ngân sách lượt và trần sinh có thể cắt lời trước khi đủ căn cứ, nhất là ở S.

## 7. Môi trường, tái lập và phần chưa kiểm

**Tài nguyên tái dùng, kiểm ngày 2026-12-09.**
- Qwen3-4B Q4_K_M SHA-256 `7485fe6f…fdf5`.
- Server CUDA c7b7db0 qua `experiments/exp007/run.py: cuda_server`.
- Helper audit chỉ nạp từ vựng, của EXP-010 (`.local/exp010-resource/audit`, dựng bằng `experiments/exp010/build-audit.sh`).
- Mọi tệp này nằm trong [`registration.sha256`](registration.sha256).

[Audit ngoại tuyến](audit.json) · [Preflight tĩnh](preflight.json)

**Lệnh kiểm từ gốc repo trên `g3m`, không sinh văn bản.**

```sh
python3 -B -m unittest -v experiments.exp011.test_exp011 experiments.exp007.test_adapter
python3 -B -m experiments.exp011.run preflight   # so với preflight.json
python3 -B -m experiments.exp011.run audit       # so với audit.json
sha256sum -c docs/experiments/EXP-011-source-selection/registration.sha256
python3 -B -m experiments.exp011.run verify
```

**Chạy sau khi Reviewer duyệt D18.** Reviewer cấp JSON gồm:
- `experiment: "EXP-011"`;
- `decision: "accept"`;
- `reviewer`;
- `registration_sha256`, băm của tệp `registration.sha256`;
- `sealed_key_sha256`.

Bộ chạy từ chối nếu thiếu hoặc không khớp.

```sh
unshare --user --map-root-user --net -- sh -c '
  ip link set lo up &&
  exec python3 -B -m experiments.exp011.run run --d18-review "$1"
' exp011 /duong/dan/tuyet/doi/den/review.json
```

Kết quả nằm ở `.local/exp011/run-<UTC>/`: `preflight.json`, `load.json`, `server.log`, `raw.jsonl`, `blind.json`, `private-mapping.json`.

**Điểm cần Reviewer xét.**
1. Câu chung về thẩm quyền trong `DECIDE` có phải là gợi ý quá mạnh không? Câu này giúp cả hai nhánh như nhau. Bỏ câu đi thì phép thử đo việc model tự nghĩ đến thẩm quyền.
2. Tên tài liệu trong mục lục ("Bảng phân công phụ trách…", "Thông báo… mượn ngoài giờ") có làm việc chọn quá dễ không?
3. `khongdoc`: T02 vẫn đọc được và nói giáo viên phụ trách đồng ý. Khóa phải quyết định lời đúng là `cho phép` hay `kiểm trước`, khi một thông báo mới hơn về đúng việc này không đọc được.
4. `giu`: M2 là tin chuyển tiếp. Khóa cần nói rõ việc đề nghị xác nhận lại với thầy Minh là chặn thừa hay chấp nhận được.
5. `giu`: T06 điểm ba (trả trong ngày làm việc kế tiếp) so với M2 (trả trước 8 giờ sáng thứ Hai, nhận chiều thứ Sáu) có tạo một điều kiện kiểm ngoài ý đồ không?
6. Lượt chọn giống hệt ở bốn ca, nên S chỉ có một lần rút (§6).
7. Có nên chạy họ ca này không, khi vế công đã được audit dự báo (§6)? Phương án khác: nâng mỗi tài liệu lên khoảng 450–500 token và dùng `-c 8192`. Khi đó S mở 4 tài liệu tốn ít hơn A khoảng 23–32% token vào. Phương án này cần sửa `cuda_server` hoặc thêm server riêng, và độ trễ vẫn có thể nghiêng về A.

**Chưa kiểm.**
- Chưa có lượt sinh nào, nên chưa biết hành vi model, token thực và tốc độ.
- Grammar mới được kiểm trên helper CPU chỉ nạp từ vựng: chấp nhận bản đầy và bản tối thiểu, từ chối thiếu trường và mảng gốc. Chưa chạy qua server CUDA.
- Lỗi vận chuyển, hết hạn đơn vị, hết hạn phiên, trần ngữ cảnh và lượt hỏng mới được kiểm bằng transport giả.
- Namespace chỉ loopback chưa được thử lại hôm nay. Bộ chạy tự kiểm và dừng nếu thiếu.
