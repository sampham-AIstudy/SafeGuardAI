# EXP-012 · Liên kết đến muộn và duy trì căn cứ theo chỉ mục mã

Trạng thái: đã chuẩn bị, chờ Reviewer duyệt kế hoạch và đăng ký theo D18. Chưa chạy lô đánh giá. Chưa có kết luận khoa học.

Mã nguồn: `experiments/exp012/`. Đăng ký: `registration.sha256` cùng thư mục. Kiểm tra đầu vào: `preflight.json`.

## 1. Câu hỏi và lý do

**Câu hỏi.** Đầu vào là luồng các lần nhắc mã tham chiếu đã định kiểu. Luồng có bản ghi đến muộn, bản sửa, bản xóa, mất quyền, bản sao và phát lại. Bộ liên kết tăng dần dùng chỉ mục theo khóa mã, rút căn cứ và suy lại trong phạm vi bị ảnh hưởng. Câu hỏi gồm ba phần:

1. Sau mỗi sự kiện và tại mỗi mốc biết, bộ này có cho đúng tập liên kết và đường chứng minh như phép tính lại toàn bộ trên tiền tố đã biết không?
2. Kết quả có khớp nhãn tay độc lập của Reviewer không?
3. Bộ này xét bao nhiêu ứng viên, tốn bao nhiêu thời gian và bộ nhớ so với phép tính lại toàn bộ?

**Lý do.** Đề tài được chọn từ bản chất của vấn đề nối thông tin đến muộn, không chọn vì đây là lỗi gặp gần nhất.

- [late-linking.md](../../topics/information-network/late-linking.md) tách vấn đề thành năm phần: biểu diễn, sinh ứng viên, nhận ra quan hệ, duy trì và hành động. Phần duy trì và phần gom định danh đã có thuật toán:
  - Delete/Rederive (DRed): xóa tạm các kết quả có thể bị ảnh hưởng rồi suy lại phần còn căn cứ.
  - Truth maintenance theo tập giả định (ATMS): mỗi kết luận giữ các tập căn cứ đủ để suy ra nó.
  - Liên kết bản ghi tăng dần.
  - Xem [incremental-maintenance-and-truth-maintenance.md](../../sources/incremental-maintenance-and-truth-maintenance.md) và [gruenheid-incremental-record-linkage-2014.md](../../sources/gruenheid-incremental-record-linkage-2014.md).
- Vì vậy năng lực "nối tin đến muộn và gỡ liên kết khi căn cứ mất" có thể tạo bằng cơ chế. Không cần giao năng lực này cho LLM qua prompt.
- EXP-007…011 đo năng lực của một model khi nhận prompt. EXP-012 xây và kiểm một cơ chế của Safeguard.
- [incremental-review.md](../../topics/information-network/incremental-review.md) đã nêu quy tắc dẫn xuất, ví dụ 10:02/10:07/10:09 và bốn phép đo, nhưng ghi rằng chưa có nền mô phỏng, kho đồ thị hay bộ đo. Thực nghiệm này xây phần đó.
- Mô hình hai trục thời gian (thời gian hiệu lực và mốc biết) theo [temporal-database-jensen-1992.md](../../sources/temporal-database-jensen-1992.md) và [temporal-evaluation.md](../../topics/evaluation/temporal-evaluation.md).

**Hiểu biết có thể thu được**

- Các nghĩa vụ đúng đắn đã nêu có thể đạt và kiểm được bằng mã chạy trên CPU hay không, gồm: không nhìn trước, sửa cả khóa cũ lẫn mới, bản sao không tính là căn cứ độc lập, vòng bản sao không tự đỡ nhau, và mất quyền thì gỡ liên kết.
- Phép đối chứng phát hiện được những kiểu hỏng nào (mục 7).
- Khối lượng ứng viên và chi phí tăng ra sao theo cỡ luồng trong miền đã đo.

**Không trả lời**

- Bước trích mã từ văn bản thô có đúng không.
- Liên kết có làm lời cảnh báo tốt hơn không.
- Hành vi trên dữ liệu thật.
- Quy tắc dẫn xuất có đủ cho mọi loại quan hệ không. Ở đây chỉ có quan hệ "cùng nhắc một mã".

## 2. Hợp đồng đầu vào

Một ca là danh sách sự kiện theo thứ tự đến (`experiments/exp012/contract.py`). Mỗi tệp ca chỉ có `purpose` và `events`, không có cạnh, cặp ứng viên, nhãn rủi ro hay kết quả mong đợi. `run.py preflight` kiểm điều này bằng cách tìm các khóa bị cấm.

| Trường | Nghĩa |
|---|---|
| `event_id` | Mã sự kiện. Một bản phát lại phải giống hệt bản đầu, chỉ `known_at` có thể khác. |
| `known_at` | Mốc Safeguard biết sự kiện (thời gian giao dịch). Mốc này không giảm theo thứ tự đến. |
| `op` | Một trong bốn loại: `mention` (một phiên bản của một lần nhắc), `delete` (phiên bản bia mộ của lần nhắc), `revoke` (một quyền mô phỏng hết dùng được), `grant` (quyền đó dùng lại được). |
| `mention_id`, `version` | Định danh lần nhắc và số phiên bản nguyên dương. Mỗi cặp (lần nhắc, phiên bản) chỉ có một nội dung. Phiên bản lớn nhất đã biết là phiên bản hiện hành. |
| `artifact` | Hiện vật chứa lần nhắc, ví dụ hóa đơn hay lệnh chuyển khoản. |
| `scope`, `namespace`, `value` | Phạm vi, không gian mã và giá trị mã. Giá trị được chuẩn hóa Unicode NFC và cắt khoảng trắng hai đầu. Không gộp hoa thường, không so gần đúng. |
| `valid` | Khoảng hiệu lực do nguồn nêu, dạng nửa mở `[start, end)`. `end = null` nghĩa là khoảng còn mở. |
| `origin` | Gốc quan sát của một lần nhắc gốc. |
| `derived_from` | Lần nhắc nguồn nếu đây là bản sao (OCR, ảnh chụp, bản chuyển tiếp); `null` nếu là bản gốc. |
| `access` | Quyền mô phỏng cần có để dùng lần nhắc. |

Tick là số nguyên. Trong ca viết tay, tick được ghi kiểu giờ:phút (1007 là 10:07), nhưng hệ chỉ dùng thứ tự của chúng.

## 3. Quy tắc dẫn xuất và giả định

Hai lần nhắc hiện hành và dùng được, a và b, hỗ trợ liên kết {hiện vật(a), hiện vật(b)} trên khóa (scope, namespace, value) khi thỏa cả bốn điều:

- hai hiện vật khác nhau;
- hai khóa bằng nhau;
- hai khoảng hiệu lực giao nhau;
- hai gốc khác nhau.

Mỗi chứng minh lưu hai đường đi về gốc, cặp gốc và khoảng giao. Khoảng hiệu lực của liên kết là hợp các khoảng giao.

Giả định (Reviewer cần duyệt từng điều):

- **G1.** Một lần nhắc dùng được khi đủ ba điều kiện:
  - phiên bản hiện hành không phải bia mộ;
  - quyền của nó chưa bị thu hồi;
  - nếu là bản sao: nguồn của nó dùng được và vẫn nêu đúng khóa đó.

  Như vậy mọi mắt trên đường chứng minh phải còn quyền. Khi mất quyền với bản gốc thì bản sao cũng không còn kiểm được.
- **G2.** Gốc của bản sao là gốc của nguồn. Bản sao không bao giờ là căn cứ độc lập. Chuỗi bản sao tạo thành vòng thì không có gốc.
- **G3.** Hai lần nhắc cùng gốc không hỗ trợ liên kết với nhau, kể cả khi chúng nằm ở hai hiện vật khác nhau. Ví dụ: một thư chuyển tiếp, hay một bản scan được ghi thành hiện vật riêng.
- **G4.** Thứ tự phiên bản do số phiên bản quyết định, không do thứ tự đến. Phiên bản cũ đến muộn không thay thế phiên bản mới hơn. Bia mộ đến trước bản gốc thì bản gốc không hiện lại.
- **G5.** Khoảng hiệu lực của bản sao là khoảng chính bản sao nêu.
- **G6.** Khi một lần nhắc còn hỗ trợ khác thì liên kết vẫn giữ, kể cả khi các lần nhắc của cùng hiện vật nêu những giá trị mâu thuẫn nhau. Thực nghiệm không phán xử giá trị nào đúng và không ghi xung đột.
- **G7.** Nguyên nhân chỉ là chẩn đoán, không được so với đối chứng. Có hai lớp, ghi riêng:
  - **Nguyên nhân kích hoạt** của sự kiện (`cause`): `sua` (lần nhắc có phiên bản mới), `rut` (bia mộ), `mat_quyen` (mất quyền), `cap_lai_quyen`, `moi`. `sua` không có nghĩa là nguồn đã bị bác bỏ.
  - **Cơ chế** tính theo tập lần nhắc:
    - `direct`: lần nhắc mà chính sự kiện chạm tới. Gồm lần nhắc đổi phiên bản, hoặc mọi lần nhắc mang quyền vừa đổi, kể cả khi đó là bản sao hay khi nhiều bản gốc dùng chung một quyền.
    - `via_copies`: lần nhắc chỉ bị chạm do đi xuống chuỗi bản sao từ tập `direct`.

    Mỗi chứng minh bị rút cũng được tách thành `proofs_retracted_direct` (có một đầu thuộc `direct`) và `proofs_retracted_via_copy` (cả hai đầu chỉ bị chạm qua bản sao).
  - Các số này được ghi theo bước, không gắn với từng liên kết. Diễn giải G7 dừng ở mức thống kê theo bước.

## 4. Công việc được cấp sẵn và giới hạn so với dữ liệu thô

**Đã làm sẵn trước bộ máy** (trên dữ liệu thật đây là các bài toán riêng, chưa kiểm ở đây):

- trích mã từ văn bản;
- gán phạm vi và namespace;
- chuẩn hóa định dạng mã ngoài NFC và khoảng trắng;
- xác định hiện vật;
- gán gốc quan sát và quan hệ bản sao;
- ghi khoảng hiệu lực;
- đánh số phiên bản;
- ánh xạ quyền.

**Giới hạn so với dữ liệu thô**

- Trên dữ liệu thô, các trường đầu vào đều có thể sai hoặc thiếu: mã nhận nhầm do OCR, sai phạm vi, bản sao không được đánh dấu là bản sao, khoảng hiệu lực không được nêu.
- Ca "nhiễu" chỉ thử những biến thể mà hợp đồng đã quy định (NFC, khoảng trắng, mã gần giống, khác hoa thường, giá trị giữ chỗ phổ biến). Không thử lỗi trích.
- Ca đánh giá do Engineer viết, cùng người viết bộ máy. Nhãn tay độc lập (mục 8) giảm rủi ro này nhưng không thay được dữ liệu từ nguồn khác.
- Luồng tổng hợp (mục 6) có phân bố do tham số đặt ra, không đại diện cho lưu lượng thật.

## 5. Hai cách tính qua cùng giao diện

Cả hai cách tính có cùng giao diện: `apply(event)`, `state()` và `as_of(known_at)`.

- **Tăng dần** (`engine.py`):
  - Chỉ mục khóa → lần nhắc. Chỉ mục quyền → lần nhắc. Chỉ mục nguồn → bản sao. Chỉ mục chứng minh theo đầu mút.
  - Mỗi sự kiện xác định tập bị ảnh hưởng: lần nhắc đổi phiên bản, hoặc các lần nhắc thuộc quyền vừa đổi, cộng mọi bản sao phía dưới chúng.
  - Các chứng minh chạm tập này bị rút qua chỉ mục chứng minh. Liên kết ở khóa cũ sau khi sửa được tìm theo cách này.
  - Sau đó mỗi lần nhắc còn dùng được tra khóa hiện hành trong chỉ mục.
  - Chứng minh giữa hai lần nhắc không bị ảnh hưởng thì giữ nguyên.
  - Nhật ký thay đổi theo mốc biết cho `as_of`. Hàm này dựng lại từ nhật ký, không dùng sự kiện sau mốc.
- **Đối chứng tính lại toàn bộ** (`baseline.py`):
  - Viết riêng, không import `engine.py`.
  - Không giữ trạng thái nào ngoài tiền tố.
  - Sau mỗi sự kiện, phát lại cả tiền tố: loại trùng theo `event_id`, giữ phiên bản lớn nhất, phát lại quyền theo thứ tự. Sau đó giải lại mọi gốc theo vòng lặp và ghép các lần nhắc dùng được cùng khóa.
  - `as_of(t)` tính lại trên các sự kiện có `known_at ≤ t`.

Hai cách chỉ dùng chung hàm khoảng `intersect` và `union` trong `contract.py`. Hai hàm này có kiểm thử riêng.

## 6. Ca và luồng

Ca phát triển (`dev_cases.json`, 10 ca, 49 sự kiện) đã dùng khi viết mã và kiểm thử. Ca đánh giá (`cases.json`, 11 ca, 73 sự kiện) có tên khác và giá trị khác. Ngoài việc kiểm hợp đồng, chưa bộ máy nào chạy trên ca đánh giá.

| Loại yêu cầu | Ca phát triển | Ca đánh giá |
|---|---|---|
| Ví dụ 10:02/10:07/10:09 và OCR cùng gốc | `vi-du-tai-lieu` | `tron-hop` |
| Đường hỗ trợ thay thế, mất quyền, cấp lại | `ho-tro-thay-the` | `nhieu-duong-ho-tro` |
| Cùng mã khác phạm vi hoặc namespace | `khac-pham-vi` | `pham-vi-namespace` |
| Không giao thời gian | `khong-giao-thoi-gian` | `khoang-thoi-gian`, `tre-roi-sua-khoang` |
| Sửa đến muộn, khóa cũ và khóa mới | `sua-ca-khoa-cu-moi` | `sua-sang-khoa-dong`, `chuoi-ban-sao` |
| Bản sao cùng gốc, bản sao đến trước nguồn | `ban-sao-cung-goc` | `chuoi-ban-sao`, `tron-hop` |
| Mất quyền ở nguồn của bản sao | (chưa có; chỉ có mất quyền ở nguồn độc lập trong `ho-tro-thay-the`) | `mat-quyen-nguon-goc` |
| Phát lại, cùng phiên bản dưới mã mới, phiên bản cũ đến muộn | `lap-lai` | `phat-lai-phien-ban` |
| Vòng bản sao | `vong` | `vong-ba` |
| Nhiễu: NFC, khoảng trắng, mã gần giống, hoa thường, giá trị phổ biến | `nhieu` | `nhieu-gia-tri-pho-bien` |
| Bia mộ | `xoa` | `phat-lai-phien-ban`, `nhieu-duong-ho-tro`, `tron-hop` |

**Luồng tổng hợp đăng ký** (`run.py synthetic_stream`)

- Hạt giống 12011, 12012, 12013. Cỡ 250, 500, 1000, 2000 sự kiện.
- Dấu vân tay của từng luồng nằm trong `preflight.json`.
- Thành phần luồng xấp xỉ:
  - 59% lần nhắc mới;
  - 15% bản sửa (70% đổi giá trị, 30% đổi khoảng; 20% trong số đó có phiên bản cũ đến muộn 1–5 bước sau);
  - 8% bản sao (15% trỏ tới lần nhắc chưa xuất hiện);
  - 7% bia mộ;
  - 5% đổi quyền;
  - 6% phát lại (30% trong số đó dưới mã sự kiện mới).
- Giá trị "0000" chiếm khoảng 4% số giá trị được sinh (lần nhắc mới và bản sửa), tạo khóa phổ biến.
- Hạt giống 7 chỉ dùng khi phát triển.
- Luồng tất định với cùng phiên bản `random` của Python. Phiên bản Python khác có thể sinh luồng khác; dấu vân tay sẽ phát hiện điều đó.

## 7. Phép đo

Đo theo từng sự kiện và tổng hợp theo loại sự kiện (`run.py summarize`):

1. **Đúng cạnh và căn cứ theo từng bước.** So `state()` của hai cách tính sau mỗi sự kiện, gồm khóa, hiện vật, khoảng hiệu lực và toàn bộ chứng minh. Ghi riêng ba loại lệch:
   - `missing`: liên kết đúng bị thiếu hoặc bị gỡ nhầm;
   - `extra`: liên kết cũ vẫn hiển thị;
   - `support_differs`: căn cứ khác nhau.
2. **Không nhìn trước.** So `as_of(t)` của hai cách tính ở mọi mốc biết `t` **có trong luồng**, sau khi đã nạp hết luồng. Không quét mọi tick.
   - Nếu cả hai `as_of` cùng sai một kiểu thì phép so đôi không thấy lỗi. Bộ 16 mốc có khóa độc lập của Reviewer kiểm riêng phần này (mục 8a).
3. **Khối lượng công**, theo các đơn vị khác nhau và không gộp thành một số:

   | Trường | Bên | Đơn vị |
   |---|---|---|
   | `candidate_visits` | tăng dần | Lượt gặp một mục khác chính nó trong chỉ mục khóa, **có hướng**. Một cặp có cả hai đầu bị chạm được gặp hai lần. Đối tác không dùng được vẫn tính một lượt. |
   | `pair_checks` | tăng dần | **Cặp không hướng** gồm hai lần nhắc dùng được cùng khóa, mỗi cặp xét quy tắc một lần. |
   | `pair_checks` | đối chứng | Cùng đơn vị: cặp không hướng gồm hai lần nhắc dùng được cùng khóa, xét trên toàn bộ tiền tố ở mỗi lần tính lại. |
   | `rechecked` | tăng dần | Lần nhắc bị chạm, giải được gốc và được tra lại chỉ mục. |
   | `resolved` | đối chứng | Mọi lần nhắc hiện hành được giải gốc lại ở mỗi lần tính lại. |
   | `proofs_retracted` (`_direct`, `_via_copy`) | tăng dần | Chứng minh gỡ qua chỉ mục chứng minh. Ở bia mộ, `candidate_visits` bằng 0 và công nằm ở số này. |
   | `direct`, `via_copies` | tăng dần | Số lần nhắc bị chạm, theo G7. Tổng hợp còn ghi số bước có `via_copies > 0`. |

   - So sánh công giữa hai bên dùng `pair_checks`, cùng đơn vị.
   - `candidate_visits` cho biết công duyệt chỉ mục của bản tăng dần.
   - Không diễn giải tỉ số nào là số cặp hiện vật phân biệt hay toàn bộ công CPU.
   - Ví dụ: hai bản gốc dùng chung một quyền được cấp lại. Bước đó có `candidate_visits = 2`, và `pair_checks = 1` ở cả hai bên.
4. **Thời gian.** Đo `perf_counter_ns` quanh mỗi `apply`, không tính phép so. Báo tổng (`inc_ms`, `full_ms`), trung vị và p95 theo từng loại sự kiện và cho cả luồng. Thời gian phụ thuộc máy, nên chỉ so hai cách tính trong cùng một lượt.
5. **Bộ nhớ.** Đỉnh `tracemalloc`, đo ở lượt chạy riêng không bấm giờ. Bản tăng dần giữ chỉ mục và nhật ký, nên có thể tốn hơn đối chứng; số đo này được báo nguyên trạng.
6. **Đối chứng âm.** Năm biến thể hỏng cố ý của bản tăng dần (`mutants.py`):
   - không lan xuống bản sao;
   - không rút căn cứ;
   - coi bản sao là độc lập;
   - bỏ qua đổi quyền;
   - chỉ tra khóa mới.

   Với mỗi biến thể, ghi số bước nó lệch so với đối chứng. Phép này chạy trên 11 ca đánh giá và trên luồng tổng hợp **cỡ 500** của ba hạt giống đăng ký, không chạy trên các cỡ khác.
7. **Vị trí sai lệch.** Mọi sai lệch giữa hai cách tính được giữ trong một danh sách thưa (`mismatches`), cả ở ca đánh giá lẫn luồng tổng hợp, và ghi ra `mismatches.json` của lượt chạy. Mỗi dòng gồm:
   - nơi xảy ra: `case`, hoặc `seed` và `size`;
   - loại kiểm: `step` hay `as_of`;
   - vị trí: `step`, `event_id` và `known_at` với kiểm bước; `known_at` với kiểm `as_of`;
   - loại lệch (`diff`);
   - các liên kết khác nhau như mỗi bên thể hiện (`parts`).

## 8. Nhãn tay độc lập (Reviewer)

1. `mkdir -p .local/exp012 && python3 -m experiments.exp012.run template > .local/exp012/labels-template.json` tạo phiếu trống. Phiếu có mọi bước của mọi ca đánh giá, `links: null`.
2. Reviewer ghi tay liên kết đúng theo quy tắc mục 3, chỉ dựa trên `cases.json` và kế hoạch này, trước khi thấy bất kỳ đầu ra nào của bộ máy.
   - Mỗi liên kết gồm `artifacts`, `scope`, `namespace`, `value`, `valid` (danh sách khoảng) và `roots` (danh sách cặp gốc theo thứ tự hiện vật).
   - Bước cuối của mỗi ca là bắt buộc. Các bước khác ghi `null` nếu bỏ qua.
3. Reviewer ghi SHA-256 của phiếu vào kênh trước khi chạy lô. Lô chỉ chạy sau khi có mã băm này.
4. Sau lô: `python3 -m experiments.exp012.run labels --sheet <phiếu> --checkpoints <lượt>/checkpoints.json`. Trước khi tổng hợp, lệnh kiểm cả hai tệp:
   - Đúng tập ca đã đăng ký, không thiếu, không thừa.
   - Mỗi ca có đúng dãy `(step, event_id)` của ca đã đăng ký, mỗi bước một lần, đúng thứ tự.
   - Mỗi checkpoint có đủ hai bên. Mỗi hàng nhãn chỉ có `step`, `event_id`, `links`.

   Bất kỳ lệch nào làm lệnh dừng với lỗi, không ra báo cáo. Nhãn `null` là bước người ghi nhãn bỏ qua theo bước 2: lệnh tính vào `skipped_steps`, không bao giờ tính là khớp. Báo cáo có tổng `steps`, `labelled_steps`, `skipped_steps` và số bước khớp của từng bên.
   - Phiếu đã niêm của Reviewer (SHA-256 `92ef98b30f89fc08f13601276aa7cfce30e0319732278b3e154acf5bcf7914c5`) ghi nhãn cả 73/73 bước. Vì vậy cần `labelled_steps = 73` và `skipped_steps = 0`.

Cách đọc chênh lệch với nhãn:

| Tình huống | Nghĩa |
|---|---|
| Cả hai cách tính cùng lệch nhãn theo một kiểu | Có bất đồng về quy tắc hoặc đọc ca. Ghi lại, không sửa nhãn hay mã sau khi đã thấy kết quả. |
| Chỉ một cách tính lệch nhãn | Lỗi cài đặt ở cách tính đó. |

### 8a. Phép kiểm bổ sung bằng khóa độc lập của Reviewer

- Reviewer đã niêm riêng 12+4 mốc, phép chuyển sang hợp đồng và bộ so, ngoài kho: `/home/g3m/OpenBot/Shared/exp012-reviewer-a3354c0/`, bảng băm `SHA256SUMS`.
- Phép này kiểm từng cặp gốc gắn với chính khoảng giao của nó, đường phiên bản, 16 trạng thái ngay sau sự kiện, 16 lần truy lại bằng `as_of` và 9 truy vấn điểm hiệu lực.
- Kết quả báo riêng, không gộp với điểm của 11 ca. Lệnh chạy và điều kiện ghi trong phiếu D18 của Reviewer.
- Bản sửa này không đổi giao diện `apply`, `state`, `as_of` hay dạng liên kết mà bộ so dùng.

## 9. Quy tắc diễn giải định trước

- **Cổng đúng.**
  - Bất kỳ bước hoặc mốc biết nào mà hai cách tính lệch nhau, trong ca đánh giá hay luồng đăng ký, đều được báo là lỗi kèm vị trí tái hiện lấy từ `mismatches.json` (mục 7.7).
  - Không sửa mã rồi chạy lại trong cùng lô. Muốn sửa cần một đăng ký mới qua Reviewer.
  - Khớp ở mọi bước chỉ cho biết hai cài đặt độc lập của cùng quy tắc cho cùng kết quả trên các luồng này. Điều đó không chứng minh quy tắc đúng; mức khớp với nhãn tay mới cho biết điều đó.
- **Sức phát hiện của đối chứng.** Biến thể hỏng nào không lệch ở ít nhất một ca đánh giá hoặc luồng đăng ký thì ghi rằng đối chứng chưa có sức phát hiện kiểu hỏng đó trên dữ liệu này.
- **Chi phí.**
  - Báo theo từng cỡ: tỉ số `pair_checks` giữa hai bên, `candidate_visits` riêng của bản tăng dần, thời gian và bộ nhớ. Mỗi số nêu kèm đơn vị theo mục 7.3.
  - Không ngoại suy ra ngoài cỡ 2000 sự kiện, ngoài phân bố đã đặt hay sang dữ liệu thật.
  - Khi thời gian và số ứng viên cho chiều ngược nhau, số ứng viên là thước đo không phụ thuộc máy; thời gian vẫn được báo.
- **Không kết luận khoa học** từ ca phát triển. Mọi kết luận do Research Lead viết sau khi Reviewer kiểm độc lập (D18).

## 10. Trần và chi phí

- Chỉ dùng CPU cục bộ, thư viện chuẩn Python. Không model, không mạng, 0 USD.
- Ước lượng từ hạt giống phát triển: luồng 2000 sự kiện mất khoảng 12 giây kể cả hai lượt đo bộ nhớ. Toàn lô ước khoảng 1–2 phút.
- Dừng nếu lô chạy quá 15 phút, hoặc nếu `evaluate` báo đăng ký không khớp. Lệnh này từ chối chạy khi bất kỳ tệp đã ghim nào đổi mã băm.

## 11. Tái lập

```sh
python3 -m unittest experiments.exp012.test_exp012      # kiểm thử phát triển, không chạy ca đánh giá
python3 -m experiments.exp012.run dev                   # ca phát triển và luồng hạt giống 7
python3 -m experiments.exp012.run preflight             # kiểm hợp đồng ca đánh giá, dấu vân tay luồng
sha256sum -c docs/experiments/EXP-012-late-linking/registration.sha256
# Chỉ sau khi Reviewer duyệt và đã niêm phong nhãn tay:
python3 -m experiments.exp012.run evaluate --out .local/exp012/run-<UTC>
python3 -m experiments.exp012.run labels --sheet <phiếu> --checkpoints .local/exp012/run-<UTC>/checkpoints.json
# Lượt chạy ghi results.json, checkpoints.json và mismatches.json
```

Môi trường lúc chuẩn bị: Python 3.14.4, Linux WSL2, 16 CPU. Đầu ra của lô nằm trong `.local/` và không commit.

## 12. Điểm Reviewer cần kiểm trước khi chạy

1. Hợp đồng đầu vào (mục 2) và giả định G1–G7. Đặc biệt xem G1 (bản sao cần quyền với cả chuỗi nguồn) và G3 (cùng gốc thì không nối).
2. Tệp ca không chứa cạnh, cặp hay nhãn. `preflight.json` ghi `given_answers: []`.
3. Đối chứng độc lập với bản tăng dần (mục 5). Đơn vị đếm công của hai bên được ghi rõ ở mục 7.3.
4. Ca đánh giá đủ các loại được giao. Ca có thể được bổ sung trước khi niêm phong; khi đó cần đăng ký lại.
5. Năm biến thể hỏng đúng là các kiểu hỏng cần phát hiện.
6. Quy tắc diễn giải ở mục 9.

## 13. Phần chưa kiểm

Bản sửa sau D18 tại `a3354c0` chỉ đổi phần đo và báo cáo, không đổi dữ liệu, quy tắc liên kết, nhãn hay trần. Cụ thể:
- tách `direct` và `via_copies` theo tập;
- tách lượt gặp ứng viên khỏi cặp không hướng;
- thêm danh sách sai lệch có vị trí;
- thêm tổng lần nhắc xét lại và thời gian theo loại sự kiện;
- siết kiểm phiếu nhãn và checkpoint;
- thêm kiểm thử hồi quy cho từng phản ví dụ của Reviewer.


- Chưa chạy bộ máy trên ca đánh giá hay luồng đăng ký.
- Nhãn tay đã niêm (73/73 bước). Chưa so với đầu ra nào.
- Kết quả trên ca phát triển là kiểm thử phát triển, không phải bằng chứng:
  - hai cách tính khớp ở mọi bước của 10 ca và của luồng hạt giống 7;
  - mỗi biến thể hỏng lệch ở ít nhất một ca phát triển.
- Chưa đo trên cỡ lớn hơn 2000 sự kiện và chưa so với một hệ đồ thị hay cơ sở dữ liệu có sẵn.
