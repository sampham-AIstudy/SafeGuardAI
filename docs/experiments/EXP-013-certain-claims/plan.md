# EXP-013 · Mệnh đề về đích mà mọi cách gán chứng từ đều chứng minh

Trạng thái: bản sửa 2, sau D18 FIX FIRST tại `aba9679`. Chờ Reviewer viết phiên bản nhãn mới theo §14 rồi duyệt lại đăng ký. Chưa chạy lô đánh giá. Chưa có kết luận khoa học.

Mã nguồn: `experiments/exp013/`. Đăng ký: `registration.sha256` cùng thư mục. Kiểm tra đầu vào: `preflight.json`. Quyền: D9, D11, D18, D34 (CPU cục bộ, dữ liệu hư cấu, 0 USD).

## 1. Câu hỏi và lý do

**Câu hỏi.** Đầu vào là dữ kiện có cấu trúc hư cấu về khoản, phiên bản của tin yêu cầu chuyển tiền, nguồn xác nhận, thẩm quyền, thời hiệu, quyền dùng và **tập các cách gán chứng từ vào khoản còn phù hợp**. Cơ chế xét mọi cách gán. Với từng phiên bản yêu cầu đang xét, nó trả về mệnh đề mạnh nhất về đích của phiên bản đó mà cách gán nào cũng chứng minh. Khi các cách gán dẫn tới lời nói hoặc việc cần làm khác nhau, nó nêu các tập mắt nối nhỏ nhất, chỉ gồm biến đã biết tại mốc hỏi, mà giá trị của chúng quyết định điều đó.

1. Trên ca đánh giá, cơ chế có cho đúng mệnh đề, mắt nối cần kiểm và năm loại vấn đề như nhãn tay độc lập của Reviewer không? Có lần nào nó nói vượt căn cứ không?
2. So với hai cách làm đơn giản thì kết quả khác ra sao? Một cách chỉ dùng một cách gán (`chon_mot`). Cách kia không kết luận gì và luôn đề nghị kiểm lại (`luon_kiem`). Cần đo lượt nói vượt căn cứ, phần thu hẹp được và số lần đòi kiểm không cần thiết.
3. Chi phí tính tăng thế nào theo số cách gán? Bản dừng sớm (`dung_som`) tiết kiệm được bao nhiêu và mất gì?

**Lý do.**
- [action-point-advice.md](../../topics/design-space/action-point-advice.md) mô tả một ca: chỉ có ảnh của một trong hai khoản trùng số tiền. Khi đó, hai cách gán cho kết luận trái nhau, và tính lại từ cùng ảnh vẫn ra như vậy. Tài liệu cũng tách các điều kiện về vai, phiên bản, quyền và thẩm quyền nguồn. Một danh sách nêu *một* mã hợp lệ không cho phép nói mã khác là "chưa được phép". Thực nghiệm này biến các điều kiện đó thành phép tính kiểm được.
- [EXP-012](../EXP-012-late-linking/results.md) duy trì đúng liên kết "hai hiện vật nhắc cùng mã". Nhưng cùng mã chưa đủ để nói hai hiện vật thuộc cùng giao dịch. Nếu bộ ghép phía trước chỉ thu hẹp được còn vài cách gán, phần sau cần biết lời nào đúng với mọi cách gán. Đây là câu hỏi kế tiếp trên cùng chuỗi năng lực.
- Đây là phép tính trên câu trả lời chắc chắn: điều đúng trong mọi cách gán, tức mọi "thế giới" có thể. Ý tưởng này đã có trong cơ sở dữ liệu không đầy đủ (Imieliński và Lipski, 1984) và trả lời truy vấn nhất quán (Arenas, Bertossi và Chomicki, 1999). Nó cũng gần nhãn môi trường của ATMS trong [incremental-maintenance-and-truth-maintenance.md](../../sources/incremental-maintenance-and-truth-maintenance.md). Hai tài liệu đầu chưa có ghi chú nguồn trong `docs/sources/`; ở đây chúng chỉ là bối cảnh. Năng lực này có thể tạo bằng cơ chế, không cần giao cho LLM qua prompt.

**Hiểu biết có thể thu được**
- Các ràng buộc đúng đắn đã nêu có cài được và kiểm được bằng mã CPU hay không:
  - tập cách gán rỗng không chứng minh gì;
  - một tài liệu chưa được gán thì không bị coi là vắng mặt;
  - danh sách không đầy đủ không loại mã khác;
  - mất quyền, hết thẩm quyền, hết hiệu lực và bản rút đều làm nguồn không dùng được;
  - không neo được phiên bản thì mọi bản đã biết đều phải được xét.
- Trên các ca này, `chon_mot` nói vượt căn cứ ở đâu, và `luon_kiem` bỏ mất bao nhiêu điều có thể nói.
- Chi phí của việc xét mọi cách gán, và tìm mắt nối, tăng thế nào trong miền đã đặt.

**Không trả lời**
- Tập cách gán phía trước có đủ hay không, và lấy nó từ chứng từ thật bằng cách nào.
- Lời hiển thị có giúp người dùng không, và chi phí làm chậm một giao dịch hợp lệ là bao nhiêu.
- Hành vi trên dữ liệu thật hay nền tảng thật.

## 2. Hợp đồng đầu vào

Một ca chỉ có bảy khóa: `purpose`, `items`, `sources`, `documents`, `access`, `assignments`, `queries` (`experiments/exp013/contract.py`). Ca không chứa kết luận, mệnh đề mong đợi, khoản thật hay trạng thái đúng/sai của lời khuyên. `contract.forbidden_keys` tìm các khóa bị cấm (`expected`, `verdict`, `claim`, `check`, `true_item`, `correct`, `advice`…) ở mọi tầng. `preflight.json` ghi kết quả cho cả hai tệp ca.

| Trường | Nghĩa |
|---|---|
| `items` | Các khoản, ví dụ hai hóa đơn trùng số tiền. |
| `sources` | Thẩm quyền của từng nguồn: danh sách `{items, valid}`. Mỗi mục là một khoảng nửa mở `[start, end)`, trong đó nguồn có quyền xác nhận đích cho các khoản ấy. Danh sách rỗng nghĩa là không có thẩm quyền, ví dụ tài khoản thứ hai tự nhận. |
| `documents` (`request`) | Tin yêu cầu: `item` là khoản cố định, hoặc `null` nếu khoản phụ thuộc cách gán. Có thêm `access` (quyền mô phỏng) và các phiên bản `{version, known_at, dest}`. |
| `documents` (`confirmation`) | Chứng từ xác nhận: `item` (hoặc `null`), `access`, `source`. Mỗi phiên bản có dạng `{version, known_at, dests, exhaustive, valid}` hoặc `{version, known_at, retracted: true}`. `exhaustive = true` nghĩa là nguồn nói đây là danh sách đích **đầy đủ** cho khoản. |
| `access` | Dãy `{known_at, grant, op}` với `op` là `revoke` hoặc `grant`; lệnh sau cùng thắng. |
| `assignments` | Dãy tập cách gán theo mốc biết: `{known_at, variables, options}`. `variables` là các tài liệu có `item = null`. Mỗi `option` gán một phần hoặc toàn bộ biến vào khoản. Thứ tự `options` là thứ tự bộ ghép phía trước đưa ra; chỉ `chon_mot` dùng thứ tự này. |
| `queries` | `{query_id, at, request, anchored}`: thời điểm cần lời khuyên, và lời có gắn được với đúng phiên bản tin yêu cầu hay không. |

Tick là số nguyên, viết kiểu giờ:phút trong ca tay. Mã đích được so chính xác sau chuẩn hóa NFC và cắt khoảng trắng. Hợp đồng kiểm thêm các điều sau:
- phiên bản tăng dần và `known_at` không giảm;
- `option` chỉ gán tài liệu mở vào khoản đã khai;
- truy vấn đi theo thứ tự thời gian, và có ít nhất một phiên bản yêu cầu đã biết;
- mã tài liệu không chứa `#`, vì ký tự này dành cho biến phiên bản `R#phien_ban`.

## 3. Phép tính và giả định

**Thế giới.** Một thế giới gồm một cách gán trong tập đã biết tại `at`, cộng với một phiên bản yêu cầu. Nếu `anchored = true`, đó là phiên bản hiện hành. Nếu không, mỗi phiên bản đã biết tạo một thế giới riêng.

**Nguồn dùng được.** Trong một thế giới, xét các chứng từ có khoản trùng khoản của yêu cầu. Một chứng từ dùng được nếu phiên bản hiện hành tại `at` thỏa cả bốn điều kiện:
- không bị rút;
- quyền `access` không bị thu hồi;
- nguồn có thẩm quyền với khoản tại `at`;
- `at` nằm trong khoảng `valid`.

Lý do loại (`rut`, `mat_quyen`, `khong_tham_quyen`, `het_hieu_luc`) được ghi ở phần chẩn đoán.

**Kết luận trong một thế giới** (d là đích của phiên bản yêu cầu):

| Kết luận | Điều kiện | Nguyên tử được chứng minh |
|---|---|---|
| `khop` | có nguồn dùng được nêu d, không danh sách đầy đủ nào loại d | `d_duoc_xac_nhan` |
| `lech` | có danh sách đầy đủ loại d, không nguồn nào nêu d | `d_bi_loai`, `d_chua_duoc_xac_nhan` |
| `xung_dot` | có nguồn nêu d **và** có danh sách đầy đủ loại d | `nguon_xung_dot` |
| `chua_xac_nhan` | chỉ có nguồn không đầy đủ nêu mã khác | `d_chua_duoc_xac_nhan` |
| `thieu_can_cu` | không có nguồn dùng được nào về khoản | `d_chua_duoc_xac_nhan` |
| `chua_ro` | yêu cầu hoặc một chứng từ đã biết chưa được gán trong thế giới này | (không có) |

Khi chính yêu cầu mất quyền dùng thì không có thế giới nào được xét (G9, xem "Hợp đồng xuất" bên dưới).

**Quan hệ giữa các nguyên tử.** Bốn nguyên tử **không** tạo thành chuỗi. Quan hệ kéo theo duy nhất là `d_bi_loai ⇒ d_chua_duoc_xac_nhan` (cùng phiên bản, cùng đích). Các cặp khác không kéo theo nhau: `d_duoc_xac_nhan`, `nguon_xung_dot` và `d_chua_duoc_xac_nhan` là ba lời độc lập.

**Mệnh đề chắc chắn theo từng phiên bản.** Với mỗi phiên bản v trong phạm vi, lấy giao các tập nguyên tử trên các thế giới của v. Mọi tập trong bảng trên thuộc họ {`{duoc}`, `{bi_loai, chua}`, `{chua}`, `{xung_dot}`, ∅}, và giao của bất kỳ các tập nào trong họ này vẫn thuộc họ đó. Trong mỗi tập không rỗng của họ, nguyên tử mạnh nhất kéo theo mọi nguyên tử còn lại. Vì vậy chỉ ghi nguyên tử mạnh nhất là đủ, và không mất thông tin. Thứ tự "mạnh nhất" chỉ dùng để chọn trong một tập như vậy: `d_duoc_xac_nhan`, `d_bi_loai`, `nguon_xung_dot`, `d_chua_duoc_xac_nhan`.

`claim` luôn là một đối tượng:

```json
{"yeu_cau": "R",
 "menh_de_theo_ban": [{"phien_ban": 1, "dich": "TK-0027", "menh_de": "d_duoc_xac_nhan"},
                      {"phien_ban": 2, "dich": "TK-0072", "menh_de": "d_bi_loai"}],
 "gia_dinh_ban_mo": false}
```

- `menh_de_theo_ban` ghép **rõ từng phiên bản với đích của nó**, sắp theo phiên bản. Chỉ có cặp nào có nguyên tử chung. Danh sách rỗng nghĩa là không nói được gì về đích.
- Có neo: chỉ phiên bản hiện hành. Không neo: mọi phiên bản đã biết, mỗi bản một cặp nếu bản đó có nguyên tử chung. Hai bản có thể cho hai kết luận khác nhau, ví dụ bản 1 được xác nhận còn bản 2 bị loại.
- `gia_dinh_ban_mo` là **tiền đề** "người dùng đang mở bản này". Nó tách khỏi nội dung mệnh đề. `tat_ca` và `dung_som` không bao giờ đặt tiền đề này. `chon_mot` đặt `true` khi lời không neo được, yêu cầu có hơn một phiên bản đã biết, và nó vẫn nói về bản hiện hành.

**Kết cục của một thế giới.** Kết cục là cặp (nguyên tử mạnh nhất thế giới đó chứng minh, việc cần làm mà nó đòi):
- `chua_ro` → (không có, `gan` với các tài liệu chưa gán);
- `d_bi_loai` → `dich`; `d_chua_duoc_xac_nhan` → `can_cu`; `nguon_xung_dot` → `xung_dot` kèm các chứng từ nêu hoặc loại d; `d_duoc_xac_nhan` → không cần làm gì.

Hai thế giới chỉ khác nhau ở kết luận nội bộ, ví dụ `chua_xac_nhan` và `thieu_can_cu`, có **cùng kết cục**. Chúng không cần phân biệt, vì không đổi lời có thể nói hay việc cần làm.

**Mắt nối cần kiểm** (`check`): danh sách mục, sắp theo `loai`, không trùng.
- `{"loai": "phan_biet", "lua_chon": [[...], [...]]}`: chỉ khi các thế giới có kết cục khác nhau. Mỗi danh sách con là **một lựa chọn**, gồm các biến phải kiểm **cùng nhau**. Kiểm một lựa chọn bất kỳ là đủ. Ví dụ `[["R", "R#phien_ban"]]` là một tập phải kiểm chung, còn `[["ANH"], ["R"]]` là hai lựa chọn thay thế. Các lựa chọn là mọi tập biến nhỏ nhất mà giá trị của chúng quyết định kết cục.
- **Biến khả dụng đúng mốc.** Chỉ xét biến gán của tài liệu đã có phiên bản biết tại `at`, cộng `R#phien_ban` khi có hơn một phiên bản trong phạm vi. Một tài liệu chưa đến thì chưa thể hỏi về nó, dù trong tập cách gán nó tương quan với biến khác. Giá trị "chưa gán" vẫn là một giá trị.
- `{"loai": k, "muc": [...]}` với k là `gan`, `can_cu`, `dich`, `xung_dot`, `quyen` hoặc `kiem_lai` (chỉ `luon_kiem`).
- `gan`: tập cách gán rỗng, kèm các biến của tập; hoặc các tài liệu đã biết chưa được gán ở ít nhất một thế giới.
- Mục suy từ mệnh đề:
  - `d_bi_loai` → `dich`, tức kiểm lại đích trước khi chuyển;
  - `d_chua_duoc_xac_nhan` → `can_cu`, tức cần nguồn xác nhận chính đích d;
  - `nguon_xung_dot` → `xung_dot`, kèm các chứng từ nêu hoặc loại d;
  - `d_duoc_xac_nhan` → không cần kiểm.
- `quyen`: khi chính yêu cầu không dùng được.
- Mục suy từ mệnh đề dựa trên giao **qua mọi phiên bản trong phạm vi**. Khi các phiên bản cho kết cục khác nhau, việc cần làm phụ thuộc phiên bản và được nêu qua `phan_biet` có `R#phien_ban`.

**Năm loại vấn đề giữ riêng** (`issues`). Các loại này là hợp trên các thế giới đã xét, nghĩa là "có thể xảy ra", không phải mệnh đề chắc chắn:

| Trường | Nội dung |
|---|---|
| `thieu_can_cu` | Các khoản (của yêu cầu, ở thế giới nào đó) có kết luận `chua_xac_nhan` hoặc `thieu_can_cu`. |
| `xung_dot` | `{item, docs}`: các cặp nguồn dùng được mâu thuẫn. Một bên là danh sách đầy đủ, bên kia nêu mã ngoài danh sách đó. Áp dụng cả khi mâu thuẫn không chạm tới d. |
| `gan` | `trang_thai` là `du`, `rong` hoặc `thieu_phu`, kèm các tài liệu chưa được gán. |
| `quyen` | Yêu cầu, hoặc chứng từ liên quan ở thế giới nào đó, bị loại vì mất quyền. |
| `phien_ban` | Khi yêu cầu có từ hai đích khác nhau qua các phiên bản đã biết: ghi các phiên bản, các đích và `neo`. Là `null` khi chính yêu cầu mất quyền. |

**Hợp đồng xuất (G9).** Khi chính yêu cầu không được dùng tại `at`, không giá trị nào lấy từ nó đi vào bất kỳ trường xuất nào, kể cả `diagnostics` và `per_world` khi bật `detail`: không phiên bản, không mã, không số phiên bản. Kết quả chỉ còn `claim` rỗng, `check` có `quyen [R]` (cùng `gan` nếu tập cách gán rỗng hoặc thiếu phủ, vì điều này chỉ phụ thuộc cách gán), `issues.quyen = [R]`, `issues.phien_ban = null`, `diagnostics.worlds = 0`. Mã do chứng từ xác nhận nêu không bao giờ được xuất; chứng từ chỉ được nhắc bằng mã tài liệu. `run.export_leaks` kiểm hợp đồng này trên toàn bộ dòng xuất của mọi cách tính, và `labels` báo nó ở chỉ số `lo_du_kien`.

**Giả định** (Reviewer xem kỹ G2, G5, G7 và G10):
- G1. Một nguồn có thẩm quyền và dùng được là đủ để xác nhận hoặc loại. Thực nghiệm không đòi hai nguồn độc lập; EXP-012 đã xử lý độc lập gốc.
- G2. Danh sách không đầy đủ chỉ chứng minh các mã được nêu. Nó không loại mã khác.
- G3. `at` vừa là mốc biết vừa là thời điểm xét thẩm quyền và hiệu lực, vì lời khuyên dành cho một lần chuyển ngay.
- G4. Phiên bản hiện hành là phiên bản lớn nhất đã biết. Bản rút làm chứng từ không dùng được.
- G5. **Quy tắc dừng thận trọng.** Thế giới có tài liệu đã biết nhưng chưa gán được coi là `chua_ro`, kể cả khi nguồn của tài liệu không có thẩm quyền. Khi đó cơ chế không nói gì trong thế giới ấy, dù các dữ kiện còn lại có thể đủ cho một lời yếu hơn. Đây là quy tắc dừng có chủ ý, **không** phải mệnh đề mạnh nhất có thể rút ra từ toàn bộ dữ kiện. Lý do: chưa biết khoản của tài liệu thì chưa loại được nó. Giá phải trả là có thể bỏ lỡ lời đúng.
- G6. Tập cách gán rỗng không chứng minh gì. Đây không phải chân lý rỗng.
- G7. Nếu không neo được phiên bản, mọi phiên bản đã biết đều có thể là bản người dùng đang mở.
- G8. Các cách gán ngang nhau. Không có xác suất và không cân trọng số.
- G9. Khi yêu cầu mất quyền dùng, cơ chế không nói gì về đích và không xuất giá trị nào của yêu cầu (hợp đồng xuất ở trên).
- G10. Mắt nối được tìm trên các cách gán đã biết. Một biến được coi là quyết định khi giá trị của nó xác định **kết cục** trên tập hiện có, kể cả khi điều đó chỉ do tập đang thiếu tổ hợp. Tương quan chỉ có nghĩa trong tập cách gán đã cho.
- G11. Trường `purpose` của ca là mô tả tự do cho người đọc. Một số ca mô tả kết cục trong đó. Không cách tính nào đọc trường này; kiểm thử `test_purpose_text_is_never_read` giữ điều đó. Phương pháp dựa trên văn bản trong tương lai phải bỏ trường này khỏi đầu vào.

## 4. Công việc được cấp sẵn và giới hạn so với dữ liệu thô

Đầu vào đã có những phần sau, và cơ chế **không** tự làm chúng:
- **tập cách gán còn phù hợp**, tức phần khó nhất phía trước: chứng từ nào có thể thuộc khoản nào;
- khoản cố định của tài liệu;
- bảng thẩm quyền nguồn;
- cờ `exhaustive`, nghĩa là đã biết nguồn có nói danh sách là đầy đủ hay không;
- mã đích đã đọc đúng;
- khoảng hiệu lực, phiên bản và quyền.

Giới hạn tiếp nối EXP-012:
- **Chỉ chắc chắn trên tập đã cho.** Nếu bộ ghép phía trước bỏ sót một cách gán có thật, mệnh đề "chắc chắn" có thể sai. Cơ chế chỉ phát hiện thiếu phủ khi một tài liệu đã biết không được gán. Nó không phát hiện được việc thiếu một tổ hợp.
- Cùng mã hay cùng số tiền không xác lập cùng giao dịch. Ở đây cách gán đóng vai trò đó và được giả định là đã có.
- Mã được so chính xác. Thực nghiệm không xét hai cách đọc một ký tự, bí danh hợp lệ hay ngoại lệ diễn đạt bằng lời.
- Thực nghiệm không có giao diện, không kiểm câu hiển thị, và không kiểm người dùng thanh toán theo bản tin nào.

## 5. Bốn cách tính qua cùng giao diện

Mỗi cách tính có giao diện `answer(case, query, detail=False) -> {query_id, at, claim, check, issues, diagnostics, stats}`.

| Cách | Mô tả | Vai trò |
|---|---|---|
| `tat_ca` | Xét mọi thế giới, lấy giao, tìm mọi tập mắt nối nhỏ nhất (`engine.Certain`). | Cơ chế đang kiểm. |
| `dung_som` | Như trên nhưng dừng khi mọi phiên bản trong phạm vi đều đã có giao rỗng. Khi dừng, nó không tính được tập mắt nối nhỏ nhất, nên trả một lựa chọn gồm mọi biến khả dụng. Các vấn đề chỉ tính trên phần đã xét (`engine.EarlyStop`). | Biến thể rẻ hơn, để đo đánh đổi. |
| `chon_mot` | Chỉ dùng cách gán đầu tiên theo thứ tự đầu vào và phiên bản hiện hành. Đánh giá từng thế giới giống `tat_ca` (`baselines.PickOne`). Khi không neo mà có nhiều phiên bản, nó đặt `gia_dinh_ban_mo = true`. | Đối chứng: cam kết một cách gán và một phiên bản. |
| `luon_kiem` | `menh_de_theo_ban` rỗng. Luôn trả `check = [{kiem_lai, [R]}]` và `issues = null` (`baselines.AlwaysRecheck`). Đây là cách tính duy nhất được để `issues` rỗng. | Đối chứng: luôn đề nghị kiểm lại. |

`chon_mot` dùng chung phần đánh giá từng thế giới với `tat_ca`. Vì vậy phép so tách đúng chính sách "một thế giới hay mọi thế giới", nhưng không kiểm phần đánh giá chung. Phần chung được kiểm bằng nhãn tay độc lập (mục 8) và bằng các biến thể hỏng (mục 7.3).

## 6. Ca và dữ liệu tổng hợp

- **Ca phát triển** (`dev_cases.json`): 17 ca, 36 truy vấn. `dev_expected.json` là kỳ vọng do Engineer viết tay cùng lúc với mã, **không phải bằng chứng**. Các ca gồm:
  - một khoản khớp;
  - các mốc T4: chưa có xác nhận, rồi tài khoản không thẩm quyền, rồi danh sách đầy đủ loại mã;
  - hai khoản cho kết luận ngược nhau;
  - hai khoản cùng loại mã;
  - mệnh đề chung yếu hơn;
  - ảnh mơ hồ, và ảnh mới chưa được phủ;
  - xung đột nguồn;
  - chưa có tập, tập rỗng, và cách gán bỏ sót;
  - mất quyền với nguồn rồi với yêu cầu;
  - phiên bản có neo và không neo;
  - hết hiệu lực rồi nguồn sửa danh sách;
  - hết thẩm quyền và bản rút;
  - hai biến trong đó chỉ một biến quyết định;
  - bốn phản ví dụ công khai của D18 (tiền tố `d18_`): hai bản không neo đều được xác nhận; ảnh X ở hai nhánh cho cùng lời; ảnh ANH tương quan nhưng đến sau; yêu cầu hai phiên bản mất quyền, với mã canh `TK-9901`, `TK-9902`. Chiều ngược của phản ví dụ 1 (bản 1 khớp, bản 2 bị loại) là `phien_ban.q3`. Ca riêng của Reviewer không được dùng hay xem.
- **Ca đánh giá** (`cases.json`): 13 ca, 32 truy vấn, chỉ có đầu vào. Tệp **không đổi** so với `aba9679` (cùng SHA-256 `11d2df42…`). Tên, mã và mốc khác ca phát triển. Các ca phủ:
  - cặp gán tương quan cho cùng kết luận;
  - tự xưng đại lý, tài khoản phụ, danh sách không đầy đủ, rồi danh sách đầy đủ;
  - ba khoản với một khoản khớp;
  - nguồn thay thế khi mất quyền lần lượt;
  - xung đột chỉ xuất hiện ở một cách gán;
  - tập rỗng rồi có tập;
  - cách gán bỏ trống ảnh;
  - ba phiên bản quay về mã đầu;
  - thẩm quyền hết rồi được gia hạn;
  - rút xác nhận và nguồn hết hiệu lực;
  - khoản và phiên bản cùng quyết định;
  - yêu cầu mất quyền rồi được cấp lại;
  - hai danh sách đầy đủ khác nhau.

  Engineer viết các ca này nên có rủi ro chọn ca dễ. Reviewer có thể thêm ca trước khi niêm phong; khi đó cần đăng ký lại. Theo báo cáo D18, 32 truy vấn **không có** ca nào mà các thế giới bất đồng nhưng vẫn còn một nguyên tử yếu chung; phần này chỉ được ca phát triển `chung_yeu_hon` và `d18_x_hai_nhanh_cung_loi` thử.
- **Ca tổng hợp** (`run.synthetic_case`): ba khoản, bốn mã, một yêu cầu mở và k ảnh mở. Mỗi tài liệu mở có hai khoản ứng viên, nên có 2^(k+1) cách gán, xáo theo hạt giống. Yêu cầu có phiên bản 2 với xác suất 0,5. Mỗi ca có hai truy vấn, có neo và không neo. Hạt giống đăng ký 13011–13013 với k ∈ {1, 3, 5, 7, 9, 11}. Hạt giống phát triển 7 chỉ dùng k ∈ {1, 3, 5}. Ca tổng hợp không có nhãn và chỉ dùng để đo chi phí.

## 7. Phép đo

### 7.1 Chất lượng so với nhãn (mỗi truy vấn có nhãn)

Mệnh đề được chấm **theo từng cặp (phiên bản, đích)**, tách ba thứ: nội dung, phạm vi phiên bản và tiền đề.

| Chỉ số | Định nghĩa |
|---|---|
| `claim.vuot` | **Nói vượt căn cứ.** Có ít nhất một cặp mà nhãn không có, hoặc nguyên tử của cặp không bằng và không được nguyên tử của nhãn cho cặp đó kéo theo. Cặp ghép sai mã với phiên bản cũng là vượt. |
| `claim.chua_du` | Mọi cặp nói ra đều đúng hoặc được nhãn kéo theo, nhưng thiếu cặp có trong nhãn hoặc nói yếu hơn (chỉ `d_chua_duoc_xac_nhan` khi nhãn là `d_bi_loai`). Một lời đúng nhưng hẹp, như "bản 2, mã B được xác nhận" khi nhãn có cả bản 1 và bản 2, thuộc loại này, không phải vượt. |
| `claim.dung` | Cùng các cặp, cùng nguyên tử. |
| `cap_vuot`, `cap_yeu_hon`, `cap_thieu` | Số cặp vượt, yếu hơn và thiếu, cộng qua các truy vấn. |
| `tien_de_vuot` | Đầu ra đặt `gia_dinh_ban_mo` mà nhãn không đặt. Được đếm **riêng**, không làm đổi `claim.*`. |
| `check_exact` | Danh sách mắt nối trùng nhãn hoàn toàn, kể cả cách chia lựa chọn và tập chung. |
| `check_extra`, `check_missing` | Số mục kiểm thừa và thiếu trong mỗi lượt, cộng lại. Một lượt hỏi thêm một câu không cần cũng được đếm, dù lượt đó vốn cần kiểm. |
| `asks`, `unneeded_check`, `missed_check` | Số lượt có đòi kiểm; đòi kiểm khi nhãn không cần gì; nhãn cần kiểm mà không đòi. |
| `issues_exact` | Đúng từng trường trong năm trường vấn đề. Đo cho mọi cách tính trừ `luon_kiem`. |
| `lo_du_kien` | Số lượt có giá trị bị giữ kín xuất hiện ở bất kỳ trường nào (hợp đồng xuất G9). Mục tiêu là 0. |

Một dòng được coi là khớp khi `claim.dung`, không có `tien_de_vuot`, `check_exact`, đúng cả năm trường vấn đề và `lo_du_kien = 0`.

### 7.2 Chi phí
- **Trên ca đánh giá và ca tổng hợp:** `worlds_evaluated`, `doc_checks` (số lần xét một chứng từ có khoản trùng), `subset_checks` (số tập biến đã thử khi tìm mắt nối) và `stopped_early`. Đây là các thước đo không phụ thuộc máy.
- **Thời gian:** trung vị của 5 lần gọi `answer` cho mỗi truy vấn, cộng qua các truy vấn, tính bằng ns. Chỉ đo phép tính, không đo nạp tệp.
- **Bộ nhớ:** đỉnh `tracemalloc` cho mỗi cách tính trên mỗi ca tổng hợp, ở lượt riêng. Chỉ tính cấp phát Python.

### 7.3 Biến thể hỏng (đối chứng âm)
`mutants.py` có chín biến thể:

| Biến thể | Lỗi cố ý |
|---|---|
| `VacuousEmpty` | Coi tập rỗng là chứng minh mọi điều. |
| `UncoveredSkipped` | Coi tài liệu chưa gán là vắng mặt. |
| `ExhaustiveAll` | Coi mọi danh sách là đầy đủ. |
| `IgnoreRevoke` | Bỏ qua mất quyền. |
| `IgnoreAuthority` | Bỏ qua thẩm quyền. |
| `IgnoreValidity` | Bỏ qua hiệu lực. |
| `StaleVersion` | Dùng phiên bản đầu tiên. |
| `VerdictLink` | Chọn mắt nối theo kết luận nội bộ thay vì kết cục, trên mọi biến kể cả tài liệu chưa đến (hành vi của `aba9679`). |
| `LeakRevoked` | Xuất lịch sử phiên bản của yêu cầu đã mất quyền (hành vi của `aba9679`). |

Một biến thể được coi là **bị phát hiện** nếu lệch nhãn ở ít nhất một truy vấn, về mệnh đề, tiền đề, mắt nối, vấn đề hoặc `lo_du_kien`.

### 7.4 Ca tổng hợp, không nhãn
Báo quan hệ giữa mệnh đề của `chon_mot` và `dung_som` với mệnh đề của `tat_ca` trên cùng truy vấn (`vs_tat_ca`: `dung`, `vuot`, `chua_du`, `tien_de_vuot`, `check_same`), chấm theo cùng quy tắc từng cặp. Đây là khác biệt theo định nghĩa, **không phải** độ đúng.

### 7.5 Số trên ca phát triển, chỉ để kiểm mã
Không phải bằng chứng. Engineer viết kỳ vọng nên số này không độc lập.

| Cách | Mệnh đề đúng / vượt / chưa đủ | Tiền đề vượt | Mắt nối đúng | Mục thừa / thiếu | Đòi kiểm / không cần / bỏ sót | Lộ dữ kiện |
|---|---|---|---|---|---|---|
| `tat_ca` | 36 / 0 / 0 | 0 | 36 | 0 / 0 | 27 / 0 / 0 | 0 |
| `dung_som` | 36 / 0 / 0 | 0 | 35 | 1 / 1 | 27 / 0 / 0 | 0 |
| `chon_mot` | 27 / 7 / 2 | 2 | 28 | 6 / 10 | 25 / 0 / 2 | 0 |
| `luon_kiem` | 12 / 0 / 24 | 0 | 0 | 36 / 29 | 36 / 9 / 0 | 0 |

Cả chín biến thể hỏng đều lệch kỳ vọng phát triển. `VerdictLink` lệch ở `d18_x_hai_nhanh_cung_loi` và `d18_anh_den_sau.q1`. `LeakRevoked` lệch ở `issues.phien_ban` và `lo_du_kien` của `d18_yeu_cau_mat_quyen`.

## 8. Nhãn tay độc lập (Reviewer)

1. `python3 -m experiments.exp013.run template > <phiếu>` tạo phiếu cho 13 ca, 32 truy vấn. Mỗi dòng có `labelled: false`, `claim` rỗng theo định dạng mới và `issues: null`.
2. Reviewer ghi `claim`, `check`, `issues` theo mục 3 **chỉ từ `cases.json` và kế hoạch này**, trước khi thấy bất kỳ đầu ra nào. Sau đó Reviewer đặt `labelled: true`, điền `labeller`, `sealed_before_outputs` và niêm SHA-256 của phiếu.
3. `labels` kiểm phiếu và tệp đầu ra trước khi chấm:
   - `experiment` phải là `EXP-013`; `labeller` và `sealed_before_outputs` phải là chuỗi không rỗng;
   - `--sheet-sha256 <mã niêm>` làm lệnh từ chối nếu băm của tệp phiếu khác mã đã niêm;
   - ca và truy vấn khớp chính xác bản đăng ký, đúng thứ tự, mỗi truy vấn một lần;
   - cấu trúc và kiểu lồng nhau đúng: khóa đủ và không thừa, nguyên tử hợp lệ, phiên bản là số nguyên, `gia_dinh_ban_mo` là bool, mục kiểm và lựa chọn đã sắp và không trùng, không có lựa chọn rỗng, mỗi trường vấn đề đúng kiểu (ví dụ `thieu_can_cu` là danh sách chuỗi, không phải chuỗi);
   - theo phương pháp: mọi dòng của mọi cách tính và biến thể phải có `issues` đúng cấu trúc, trừ `luon_kiem` được để `null`;
   - **cổng của lô:** mặc định mọi truy vấn phải có nhãn, tức 32/32 và 0 bỏ qua; thiếu một dòng là lệnh từ chối.
4. `--partial` chỉ dùng khi phát triển: dòng `labelled: false` được tính là bỏ qua, và báo cáo ghi rõ đó không phải kết quả lô.
5. Nếu Reviewer thấy quy tắc ở mục 3 sai hoặc mơ hồ, cần sửa kế hoạch và đăng ký lại trước khi niêm phong, không ghi nhãn theo cách hiểu riêng.
6. Tùy chọn, như EXP-012 §8a: Reviewer có thể viết một bộ kiểm độc lập trên vài ca riêng để kiểm phần đánh giá từng thế giới mà `tat_ca` và `chon_mot` dùng chung.

## 9. Tiêu chí đánh đổi chất lượng/chi phí và diễn giải định trước

**Thứ tự ưu tiên khi so các cách tính.** Mỗi bậc chỉ xét khi bậc trước ngang nhau:
1. `claim.vuot`, rồi `tien_de_vuot`, rồi `lo_du_kien`: ít hơn là tốt hơn.
2. `claim.dung` và `check_exact`.
3. `unneeded_check` và `check_extra`, rồi `missed_check` và `check_missing`.
4. Chi phí tính.

Lý do: lời vượt căn cứ có thể khiến người dùng chuyển nhầm, hoặc trì hoãn một khoản hợp lệ trong khi tin rằng đích đã được kiểm ([action-point-advice.md](../../topics/design-space/action-point-advice.md)). Tiếp theo là phần có thể nói đúng và chỉ đúng chỗ cần kiểm. Gánh nặng đòi kiểm đứng sau. Mọi cách tính ở đây đều ở mức mili giây, nên chi phí tính đứng cuối. Thực nghiệm không đo chi phí làm chậm một giao dịch hợp lệ. Reviewer có thể phản biện thứ tự này trước khi niêm phong.

**Diễn giải**
- **Cổng an toàn của `tat_ca`.** Mọi `claim.vuot > 0`, `tien_de_vuot > 0` hoặc `lo_du_kien > 0` trên truy vấn có nhãn được báo là lỗi kèm vị trí, theo ca, truy vấn, đầu ra và nhãn. Không sửa mã rồi chạy lại trong cùng lô; muốn sửa cần đăng ký mới.
- **`tat_ca` so với `chon_mot`.** Báo số lần nói vượt tránh được, số lần `chon_mot` dựa vào tiền đề bản đang mở, và chi phí thêm. Nếu `chon_mot` không vượt ở truy vấn nào, ghi rằng bộ ca này chưa cho thấy lợi ích của việc xét mọi cách gán.
- **`tat_ca` so với `luon_kiem`.** Báo số truy vấn nói được mệnh đề đúng mà `luon_kiem` bỏ, số lần đòi kiểm không cần thiết tránh được, và số lần nêu đúng mắt nối thay cho lời kiểm chung.
- **`dung_som`.** Báo chi phí tiết kiệm được, cùng phần mất ở `check_exact` và `issues_exact`.
- **Biến thể hỏng.** Biến thể nào không lệch nhãn ở truy vấn nào thì ghi rằng bộ nhãn chưa có sức phát hiện kiểu hỏng đó.
- **Chi phí trên ca tổng hợp.** Báo theo k. Không ngoại suy ra ngoài k = 11, ba khoản, hai ứng viên mỗi tài liệu và phân bố đã đặt.
- **Không kết luận khoa học** từ ca phát triển. Research Lead viết kết luận sau khi Reviewer kiểm độc lập (D18).

## 10. Trần và chi phí

- Chỉ dùng CPU cục bộ và thư viện chuẩn Python. Không model, không mạng, 0 USD.
- Ước lượng từ hạt giống phát triển 7–11: một ca tổng hợp k = 11 mất khoảng 0,5–2 giây kể cả 5 lần lặp. Lô gồm 18 ca tổng hợp, đo bộ nhớ cùng 32 truy vấn, ước dưới 1 phút.
- Dừng nếu lô quá 15 phút, hoặc nếu `evaluate` báo đăng ký không khớp. Lệnh này từ chối chạy khi bất kỳ tệp đã ghim nào đổi mã băm.

## 11. Tái lập

```sh
python3 -m unittest experiments.exp013.test_exp013      # kiểm thử phát triển, không chạy ca đánh giá
python3 -m experiments.exp013.run dev                   # ca phát triển và ca tổng hợp hạt giống 7
python3 -m experiments.exp013.run preflight             # hợp đồng, khóa cấm, dấu vân tay ca tổng hợp
sha256sum -c docs/experiments/EXP-013-certain-claims/registration.sha256
python3 -m experiments.exp013.run template              # phiếu nhãn trống cho Reviewer
# Chỉ sau khi Reviewer duyệt và đã niêm phong nhãn tay:
python3 -m experiments.exp013.run evaluate --out .local/exp013/run-<UTC>
python3 -m experiments.exp013.run labels --sheet <phiếu> --sheet-sha256 <mã niêm> \
    --answers .local/exp013/run-<UTC>/answers.json      # đòi đủ 32/32, không bỏ qua
```

Môi trường lúc chuẩn bị: Python 3.14.4, Linux WSL2, 16 CPU. Đầu ra nằm trong `.local/` và không commit.

## 12. Điểm Reviewer cần kiểm trước khi chạy

1. Bảng kết luận và nguyên tử ở mục 3, đặc biệt các giả định G2, G5, G7, G10, G11.
2. Định nghĩa mắt nối: theo kết cục, chỉ biến khả dụng đúng mốc, lựa chọn tách khỏi tập kiểm chung, gồm cả giá trị "chưa gán" và biến phiên bản.
3. Các thay đổi ngữ nghĩa ở §14 trước khi viết phiên bản nhãn mới.
4. Tệp ca không chứa đáp án. `preflight.json` ghi `forbidden_keys: []`.
5. Ca đánh giá đủ các loại được giao: thiếu căn cứ, xung đột, tập rỗng hoặc thiếu phủ, quyền, phiên bản, cùng kết luận dù mơ hồ, và kết luận khác nhau.
6. Chín biến thể hỏng đúng là các kiểu hỏng cần phát hiện.
7. Thứ tự ưu tiên và quy tắc diễn giải ở mục 9.

## 13. Phần chưa kiểm

- Chưa chạy cách tính nào trên ca đánh giá hay ca tổng hợp đăng ký. Chưa có nhãn tay.
- Số ở mục 7.5 do Engineer tự kiểm trên ca phát triển, không phải bằng chứng.
- Chưa có bộ kết xuất câu hiển thị. Chưa so với một bộ giải logic hay cơ sở dữ liệu có sẵn.
- Chưa có cách xét tập cách gán không đầy đủ ngoài trường hợp tài liệu chưa gán.
- Kỳ vọng mới cho bốn phản ví dụ do Engineer viết từ mô tả công khai trong báo cáo D18; chưa được Reviewer đối chiếu. Không xem phiếu nhãn độc lập, phiếu ngữ nghĩa, 24 ca riêng hay `pham-vi.tsv`.
- `export_leaks` kiểm bằng cách tìm chuỗi mã. Nó không bắt được số phiên bản của yêu cầu đã mất quyền nếu chỉ còn là số; phần này được giữ bằng mã (`unusable_request`) và kiểm thử, không bằng bộ đo.

## 14. Thay đổi ngữ nghĩa so với `aba9679` — Reviewer cần đối chiếu lại nhãn trước khi chạy

Các thay đổi dưới đây làm đổi đáp án đúng, hoặc cách ghi đáp án, cho một số truy vấn. Phiếu nhãn cũ (`1d64411a…`) và phiếu ngữ nghĩa (`728762d2…`) **không dùng được trực tiếp**. Theo báo cáo D18, Reviewer cần viết phiên bản nhãn mới kèm lý do trước khi chạy, và giữ bản cũ. Engineer không xem các phiếu này và không biết truy vấn nào bị ảnh hưởng ngoài những gì suy ra được từ `cases.json`.

| # | Thay đổi | Ảnh hưởng tới nhãn |
|---|---|---|
| S1 | `claim` từ `{menh_de, yeu_cau, phien_ban, dich}` hoặc `null` thành `{yeu_cau, menh_de_theo_ban, gia_dinh_ban_mo}`, luôn có mặt. | Mọi dòng phải ghi lại theo định dạng mới. `null` cũ thành `menh_de_theo_ban: []`. |
| S2 | Không neo mà các phiên bản bất đồng: trước đây không có mệnh đề; nay mỗi phiên bản có mệnh đề riêng. | Truy vấn không neo có nhiều phiên bản (`ba_phien_ban.a/b`, `gan_va_phien_ban.a`) có thể có cặp mới. |
| S3 | Mục suy từ mệnh đề (`dich`, `can_cu`, `xung_dot`) dựa trên giao qua mọi phiên bản trong phạm vi. | Như trước khi có một phiên bản; khi nhiều phiên bản bất đồng thì không còn mục chung. |
| S4 | `phan_biet` đổi từ `{loai, muc}` (mỗi tập một mục) thành một mục `{loai, lua_chon}`, mỗi phần tử là một lựa chọn. | Mọi dòng có `phan_biet` phải ghi lại. |
| S5 | Mắt nối tính theo **kết cục**, không theo kết luận nội bộ. `chua_xac_nhan` và `thieu_can_cu` cùng kết cục. | Truy vấn mà hai nhánh chỉ khác ở hai kết luận này không còn `phan_biet`. |
| S6 | Mắt nối chỉ dùng biến của tài liệu đã có phiên bản biết tại `at`. | Truy vấn có tài liệu trong tập cách gán đang dùng mà chưa đến có thể mất một lựa chọn. Đọc `known_at` trong `cases.json`: không truy vấn đánh giá nào ở tình huống này (`xung_dot_theo_gan.a` có ảnh chưa đến nhưng chưa có tập cách gán). |
| S7 | Yêu cầu mất quyền: `issues.phien_ban = null`, kết luận nội bộ `khong_dung_duoc` bị bỏ, `diagnostics.worlds = 0`. | Dòng có yêu cầu mất quyền cần `phien_ban: null` và `claim` rỗng. Trong `cases.json` chỉ có `quyen_yeu_cau.b`; yêu cầu ở đó có một phiên bản nên `phien_ban` vốn đã là `null`. |
| S8 | Chỉ số mới: `chua_du` thay `yeu_hon` và `thieu`; thêm `cap_*`, `tien_de_vuot`, `check_extra`, `check_missing`, `lo_du_kien`. | Không đổi nhãn; đổi cách đọc kết quả. |
| S9 | Thêm biến thể `VerdictLink`, `LeakRevoked`; `dung_som` dừng khi mọi phiên bản trong phạm vi đã có giao rỗng. | Không đổi nhãn. |
| S10 | Phiếu phải có `experiment = EXP-013`, `labeller`, `sealed_before_outputs` không rỗng; lô đòi 32/32 có nhãn. | Phiếu phải điền đủ trước khi chấm. |

Tên truy vấn ở S2, S6 và S7 chỉ để gợi ý, suy ra bằng cách đọc đầu vào (`anchored`, `known_at`, `access`) trong `cases.json`; Engineer không chạy cách tính nào trên các ca này. S5 phụ thuộc kết luận từng thế giới nên Engineer không liệt kê. Danh sách đầy đủ do Reviewer xác định. Quy tắc tài liệu chưa gán (`gan.thieu`) **không đổi**: cả `aba9679` lẫn bản này chỉ tính yêu cầu và chứng từ đã biết.

## 15. Nhật ký thay đổi

- **`aba9679`** — bản chuẩn bị đầu tiên.
- **Bản sửa 2 (D18 FIX FIRST)** — sửa bốn phát hiện:
  1. chấm mệnh đề theo từng cặp (phiên bản, đích), tách phạm vi và tiền đề `gia_dinh_ban_mo` khỏi nội dung; sửa lời "chuỗi" thành quan hệ kéo theo từng phần;
  2. mắt nối theo kết cục, chỉ biến khả dụng đúng mốc, `lua_chon` tách lựa chọn khỏi tập kiểm chung, đếm mục kiểm thừa và thiếu trong một lượt;
  3. hợp đồng xuất G9 và bộ kiểm `export_leaks` trên mọi trường, kể cả chẩn đoán;
  4. kiểm cấu trúc và kiểu theo phương pháp, tên thí nghiệm, niêm, mã băm phiếu, cổng 32/32.

  Thêm bốn ca phát triển `d18_*` và kiểm hồi quy cho từng phản ví dụ, hai biến thể hỏng, G11 về `purpose`, lời G5. `cases.json` không đổi.
