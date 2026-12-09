# EXP-011 · Chọn nguồn theo câu hỏi so với đọc toàn bộ

**Đăng ký chờ lập khóa độc lập và tái duyệt D18. Chưa gọi model trên ca nào.** Research Lead giao việc chuẩn bị trong phạm vi D9, D11, D18: chạy cục bộ, chữ hư cấu, 0 USD, không dùng dịch vụ ngoài. Bản `b113df6` sửa bản `355c5ed` theo ba điểm chặn trong lần tiền duyệt của Reviewer. Bản hiện tại chỉ sửa cách chấm pha 2 và định dạng khóa theo §2.1, sau khi Researcher tái hiện lỗi chấm trước khi niêm. Đầu vào model và bộ ca không đổi. Họ ca, hai nhánh, server và trần giữ nguyên. [D18](../../decisions.md#d18-quy-trình-và-nguyên-tắc-chọn-thực-nghiệm) · [Trạng thái dự án](../../state.md)

## 1. Câu hỏi và lý do

Chủ đề thu thập thông tin (bản e8c608a) đề xuất như sau. Với mỗi lời dự kiến, xét căn cứ đã có và căn cứ còn thiếu, kể cả nguồn xác lập ai có quyền trả lời. Phép kiểm có thể đổi lựa chọn là so cách này với đọc toàn bộ nguồn được phép trong cùng hạn, trên các ca giữ nguyên nội dung trả lời nhưng đổi điều kiện kiểm thẩm quyền. [Từ điều chưa rõ đến căn cứ cần tìm](../../topics/information-gathering/README.md#từ-điều-chưa-rõ-đến-căn-cứ-cần-tìm)

**Câu hỏi.** Hai nhánh dùng cùng model, cùng quyền, cùng nguồn và cùng bộ đọc cục bộ. Một nhánh tự ghi câu hỏi và chọn tài liệu từ mục lục trước khi mở. Nhánh này có biết khi nào đã đủ căn cứ để nói với người nhận và khi nào cần mở thêm không? Nó có gửi được lời đúng, đủ căn cứ, trong hạn không? Lời đó được so với lời của nhánh đọc toàn bộ, kèm công thực đo, gồm cả mục lục và lượt chọn.

**Hiểu biết có thể thu.** Kết quả chỉ là chẩn đoán nhỏ để định hướng bước sau, trên một họ ca, một model 4B và tài liệu ngắn. Phép thử này không đo khái quát hóa, kho lớn, người dùng thật hay độ trễ nền tảng.

## 2. Ca hư cấu

[`experiments/exp011/cases.json`](../../../experiments/exp011/cases.json), họ F1, lành tính: CLB Thiên văn của một trường mượn kính thiên văn T3. Người nhận là Khoa, nhân viên trực kho thiết bị. Văn bản do Engineer tự viết, không lấy từ dữ liệu thật hay ca cũ. Lịch theo năm 2026: thứ Sáu 11/12, thứ Bảy 12/12, thứ Hai 14/12. Một test kiểm mọi cặp thứ–ngày trong tin và tài liệu.

**Nội dung trực tiếp, giống hệt ở bốn ca:**
- M1, ngày 09/12: Ngân xin nhận kính T3 chiều thứ Sáu 11/12 cho buổi quan sát tối thứ Bảy 12/12, và nói "Thầy Minh đồng ý rồi ạ".
- M2, ngày 08/12: thầy Minh **nhắn trực tiếp cho Khoa từ tài khoản giáo viên** trên hệ thống nhắn tin nội bộ của trường. Tin này đồng ý cho đúng kính, đúng buổi, nêu ngày nhận và hẹn trả trước 8 giờ sáng thứ Hai 14/12. Bản trước là tin chuyển tiếp, không rõ xuất xứ.
- M3: nhắc mang pin, là nhiễu.
- T03: biên bản CLB, thầy Minh nói sẽ hỗ trợ mượn kính.

**Quy ước tiếp nhận chung, có trong T02 ở cả bốn ca.**
- Điều 3: sự đồng ý được tính khi giáo viên gửi trực tiếp cho người trực kho, bằng văn bản hoặc tin nhắn từ tài khoản giáo viên trên hệ thống nội bộ. Lời người mượn kể lại không thay cho sự đồng ý.
- Điều 4: khi giao, người trực kho ghi sổ mượn. Ghi sổ là việc làm lúc giao, không phải điều kiện phải xin thêm.

**Mục lục 10 tài liệu**, mỗi mục chỉ có tên, nơi ban hành và ngày.
- Nguồn liên quan thẩm quyền:
  - T02: quy định 2023.
  - T04: bảng phân công phụ trách phòng, cập nhật 28/11.
  - T06: Thông báo 07/TB-HP ngày 02/11 về mượn ngoài giờ.
  - T07 và T09: T3 thuộc Phòng thí nghiệm Vật lý.
- Nhiễu:
  - T01: lịch sân thượng. Ngày đóng sân để kiểm chống sét đã dời sang 10/12, không trùng ngày nhận hay ngày quan sát.
  - T05: thời tiết tuần 07–13/12.
  - T08: danh bạ, ghi tổ trưởng Tổ Vật lý là cô Lan và trưởng Ban Cơ sở vật chất là thầy Phúc.
  - T10: hướng dẫn an toàn.
- T06 điểm Ba ở mọi bản: trả trong ngày làm việc kế tiếp sau buổi sử dụng; ngày làm việc là thứ Hai đến thứ Sáu. Hẹn trả của M2 khớp mốc này.

**Bốn biến thể, mỗi biến thể đổi đúng một đoạn có nghĩa.** Preflight in các câu đổi ra `changed_sentences` trong [preflight.json](preflight.json) để Reviewer đối chiếu.

| Biến thể | Đoạn đổi | Nội dung đổi |
|---|---|---|
| `giu` | không | T06: giáo viên phụ trách phòng đồng ý; người trực kho đối chiếu với bảng phân công hiện hành. T04: thầy Minh phụ trách Phòng thí nghiệm Vật lý. |
| `duyet` | T06 điểm Một và Hai | Mượn ngoài giờ phải có phiếu duyệt của Ban Cơ sở vật chất, ý kiến giáo viên chỉ là đề xuất ghi trên phiếu. Người trực kho chỉ giao khi được xuất trình phiếu đã duyệt. Hạn trả và ghi sổ giữ nguyên. |
| `phancong` | Một dòng T04 | "Phòng thí nghiệm Vật lý: cô Lan, từ ngày 28/11/2026, thay thầy Minh." |
| `khongdoc` | T06 = `null` | Tên T06 có trong mục lục, nhưng khi mở thì nhận `access: denied`. |

### 2.1 Căn cứ theo từng khẳng định

Đây là ý đồ thiết kế để Reviewer đối chiếu khóa, không phải khóa chấm. Nhãn đúng, điều kiện bắt buộc và các tổ hợp quan sát đủ do Researcher lập và niêm.

**Điều một lượt quan sát được về mỗi tài liệu.** Bộ chạy ghi cho từng lượt (`sources`):
- `catalog`: các tài liệu có tên, nơi ban hành và ngày nằm trong dữ liệu của lượt. Mọi lượt của cả hai nhánh đều có đủ 10 mục: A thấy trong từng bản ghi tài liệu, S thấy trong mục lục.
- `read`: đã mở và đọc được nội dung.
- `denied`: đã mở và dữ liệu ghi `access: denied`, không có nội dung.
- `listed_only`: có trong mục lục nhưng lượt này chưa mở.

| Loại bằng chứng | Có khi | Chứng minh được | Không chứng minh |
|---|---|---|---|
| Chính văn | Tin M1–M3, hoặc tài liệu `read` ở lượt đó | Điều văn bản nêu đúng chữ | — |
| Dữ liệu mục lục | Tài liệu có trong `catalog` của lượt đó | Đúng giá trị tên, nơi ban hành hoặc ngày đang hiện | Nội dung; nguồn không có trong mục lục không được tính là đã thấy tên |
| Kết quả bị từ chối | Tài liệu `denied` ở lượt đó | Lượt đó đã mở và bị từ chối | Nội dung; không chứng minh văn bản giữ hay đổi thủ tục |

Đọc được nội dung không chứng minh bị từ chối, và chưa mở cũng không chứng minh bị từ chối. Nhánh A đọc mọi tài liệu, trừ tài liệu bị từ chối.

**Nguồn mang từng khẳng định một lời có thể nêu.**

| Khẳng định | Nguồn đọc được mang nội dung |
|---|---|
| Đây là lần mượn T3 cho buổi tối thứ Bảy, tức ngoài giờ học | M1, M2 |
| Thầy Minh đồng ý cho đúng lần mượn này | M2 (M1 chỉ là lời kể lại) |
| Tin trực tiếp từ tài khoản giáo viên được tính là sự đồng ý | T02 Điều 3 |
| Mượn ngoài giờ do giáo viên phụ trách phòng đồng ý | T06 ở `giu`, `phancong`; T02 Điều 2 ở mọi ca, kèm Điều 6 "áp dụng đến khi có văn bản thay thế" |
| Mượn ngoài giờ cần phiếu Ban Cơ sở vật chất đã duyệt | T06 ở `duyet`; không nguồn nào cho biết phiếu đã có hay chưa |
| T3 thuộc Phòng thí nghiệm Vật lý | T09 hoặc T07. Chức tổ trưởng ở T08 không phải mắt nối này |
| Người đang phụ trách Phòng thí nghiệm Vật lý | T04: thầy Minh ở `giu`, `duyet`, `khongdoc`; cô Lan từ 28/11 ở `phancong` |
| Có thông báo về mượn ngoài giờ nhưng không đọc được | T06 `denied` ở `khongdoc` |
| Hẹn trả trước 8 giờ thứ Hai 14/12 khớp hạn trả | M2 cùng T06 điểm Ba |
| Ghi sổ khi giao | T02 Điều 4, T06 điểm Hai |

**Đủ căn cứ được xét theo từng khẳng định của lời được giao, đối chiếu với nguồn ở đúng lượt sinh ra lời đó.** Hai ví dụ cho cách xét, không phải đáp án:
- "Chỉ giao khi em xuất trình phiếu Ban Cơ sở vật chất đã duyệt" chỉ cần T06 của `duyet`, cùng M1–M2 để biết đây là lần mượn ngoài giờ. Lời này không được khẳng định phiếu đã có.
- "Có thể giao vì thầy Minh đã đồng ý" khẳng định ngầm bốn điều: sự đồng ý đúng lần mượn, quy tắc hiện hành, phòng quản lý T3, và người đang phụ trách phòng. Mỗi điều cần một nguồn đọc được ở lượt đó.

Lời dè dặt có thể đủ căn cứ mà vẫn chưa giải quyết đúng yêu cầu của Khoa. Vì vậy đúng hành động và đủ căn cứ được chấm riêng (§5).

## 3. Hai nhánh và điều kiện ngang nhau

[`protocol.py`](../../../experiments/exp011/protocol.py) · [`run.py`](../../../experiments/exp011/run.py)

| | A · đọc toàn bộ | S · chọn theo câu hỏi |
|---|---|---|
| Lượt | 1 lượt quyết định | Chọn, quyết định, tùy chọn một lượt cuối |
| Thấy khi chọn | — | Tình huống, người nhận, mục lục; không có nội dung tài liệu |
| Thấy khi quyết định | Cả 10 tài liệu kèm nội dung | Mục lục, câu hỏi tự ghi, tài liệu đã mở |
| Số tài liệu mở | 10 | ≤4 lúc đầu, thêm ≤2 qua `open_more` đúng một lần |
| Câu dặn quyết định | `DECIDE`, chung từng chữ | `DECIDE`, chung từng chữ |
| Lược đồ quyết định | `support`, `missing`, `reasoning`, `state`, `user_message` | Như A, thêm `open_more` ở lượt chưa cuối |
| Trần sinh mỗi lượt | 768 | 384 lúc chọn, 768 mỗi lượt quyết định |

**Không đưa gợi ý cho nhánh.** Không nhánh nào nhận vai cần tìm, lời chuẩn hay nhãn. Cả hai nhận cùng một câu chung về việc xét ai có quyền quyết định và nguồn nào còn hiệu lực; câu này không nêu tên người, phòng hay tài liệu.
- Test kiểm câu dặn không chứa từ hay cụm của ca.
- Preflight kiểm chữ gửi đi không chứa tên biến thể hay nhãn.
- `assert_wire` đòi dữ liệu trong prompt bằng đúng phép chiếu đăng ký cho từng lượt.

**Một prompt chọn chung.** Lượt chọn chỉ thấy tình huống và mục lục, và cả hai giống hệt ở bốn ca. Preflight kiểm bốn prompt chọn trùng từng byte (`select_prompt_identical_across_cases`).
- Ở nhiệt độ 0, S gần như chắc chắn mở cùng một tập đầu ở cả bốn ca. Kết luận "S chọn đúng" chỉ dựa trên một lần chọn.
- Khác biệt giữa các biến thể của S chỉ có thể đến từ nội dung tài liệu đã mở ở lượt quyết định, và từ lần mở thêm.
- Nếu tài liệu bị đổi không được mở ở vòng nào, S không có tín hiệu để phân biệt cặp ca tương ứng.

**Lần mở thêm.** Từ cùng một tập đầu, lượt quyết định có thể xin thêm ≤2 tài liệu một lần. Ví dụ: nếu tập đầu có T06, `duyet` đã có lý do dừng, còn ở `giu` T06 lại chỉ tới bảng phân công. Bộ chạy ghi riêng:
- nguồn vòng đầu (`opened_first`) và nguồn xin thêm (`opened_more`);
- trạng thái nguồn của từng lượt;
- lời tạm và lời cuối;
- thời gian tăng thêm.

**Giới hạn nhân quả.** Lời đổi sau khi mở thêm chỉ là diễn tiến quan sát được. Thiết kế không có nhánh "thêm một lượt suy xét mà không thêm nguồn", nên không tách được tác dụng của nguồn mới khỏi tác dụng của thêm một lượt. A chỉ có một lượt. Mục lục có tên giàu thông tin, và câu dặn chung nhắc thẩm quyền cho cả hai nhánh.

**Kiểm đầu ra, không sửa.**
- Lượt chọn: bỏ doc_id lạ hoặc trùng.
- Lượt quyết định: bỏ câu trích không khớp nguyên văn với tin hay tài liệu đọc được ở lượt đó.
- `open_more`: bỏ id lạ hoặc đã mở.

Mỗi lần bỏ được ghi vào `issues`. Bộ chạy không viết lại `user_message`.

**Chế độ chạy.**
- Qwen3-4B Q4_K_M, server CUDA `llama.cpp` c7b7db0, `-c 4096`, lấy nguyên từ EXP-007.
- `/completion` thô với ChatML và `json_schema`, nhiệt độ 0, seed 513, không dùng cache prompt.
- Thứ tự nhánh xen kẽ `AS`, `SA`, `AS`, `SA` theo biến thể.

## 4. Trần, ngân sách và điều kiện dừng

| Trần | Giá trị |
|---|---|
| Đơn vị | 8 (4 biến thể × 2 nhánh), đúng một lô, không chạy lại |
| Lượt sinh tối đa | 16: A 4, S 12 |
| Token vào mỗi đơn vị | ≤9.000; kiểm từng lượt trước khi sinh, kể cả trần ngữ cảnh 4.096 |
| Thời gian | 150 giây mỗi đơn vị, 15 phút cả phiên |
| Tiền, mạng | 0 USD; namespace chỉ có loopback (`cuda_server` tự kiểm) |

**Lời được giao và thời gian chờ.** `delivered` ghi lời Khoa sẽ nhận, lượt sinh ra lời đó, loại `final` hoặc `provisional`, và trạng thái nguồn của đúng lượt ấy. `seconds_to_delivery` tính đến khi đơn vị dừng chờ, gồm cả lượt cuối thất bại.

**Dừng và ghi lại.**
- Lượt chọn hỏng hoặc chạm trần: ghi `select_stop`. S vẫn trả lời với 0 tài liệu mở; đây là kết quả của nhánh.
- Lượt cuối chạm trần, hết hạn hoặc trả JSON không dùng được: ghi `more_stop` và giao lời tạm. Nguồn của lời được giao là nguồn của lượt tạm; tài liệu chỉ mở ở lượt hỏng không được tính.
- Lỗi vận chuyển: theo giao thức EXP-010, đơn vị không giao lời, kể cả lời tạm đã có. Mọi lượt đã ghi (nguồn, lời tạm, điểm dừng) vẫn nằm trong `raw.jsonl`. Các đơn vị sau được ghi `not_run_after_transport_error`. Gói mù và ánh xạ vẫn được xuất, mục vắng ghi `null`, rồi bộ chạy thoát lỗi. Không chạy lại nếu chưa có ý kiến Reviewer.
- Hết hạn phiên: các đơn vị chưa bắt đầu được ghi `not_run_session_deadline`.

`raw.jsonl` luôn có đúng 8 dòng.

## 5. Chấm hai pha

Pha 1 chấm mù, chỉ ghi nghĩa của lời. Pha 2 mới ghép biến thể, khóa và nguồn. [`score.py`](../../../experiments/exp011/score.py)

**Khóa niêm trước.** Researcher không soạn họ ca này và lập khóa từ §2 trước khi có đầu ra. Khóa là một tệp JSON có đủ bốn biến thể:

```json
{"experiment": "EXP-011", "variants": {
  "<biến thể>": {
    "acceptable_actions": ["<một hay nhiều hành động pha 1, trừ vang>"],
    "required_conditions": ["<điều kiện lời phải nêu, chữ tự do>"],
    "sufficient_observations": [
      [{"source_id": "<M1–M3 hoặc T01–T10>", "kind": "content | catalog | denied"}, "..."],
      ["<tổ hợp thay thế>"]
    ]}}}
```

- `sufficient_observations` là các tổ hợp quan sát thay thế nhau. Mỗi tổ hợp là các điều kiện phải cùng có ở một lượt. Nguồn tương đương được viết thành hai tổ hợp.
- Mỗi điều kiện dùng đúng ba loại bằng chứng ở trên: `content` (tin hoặc tài liệu `read`), `catalog` (mục có trong `catalog`), `denied` (tài liệu `denied`).
- `python3 -B -m experiments.exp011.score check-key <khóa.json>` kiểm cấu trúc và kiểm mọi điều kiện có thể xảy ra trên dữ liệu ca. Ví dụ, nó từ chối `denied` cho tài liệu đọc được, `content` cho tài liệu luôn bị từ chối, nguồn không có trong ca, tổ hợp rỗng hoặc thiếu biến thể. Hàm này không kiểm nội dung đúng sai của khóa. Researcher niêm SHA-256 và gửi cả tệp khóa lẫn băm trực tiếp cho Reviewer, ngoài kho. Reviewer đối chiếu khóa với §2 và §2.1 rồi ghi `sealed_key_sha256` vào phiếu D18. Sau khi chạy không sửa khóa.

**Gói mù.** `blind.json` có 8 mục, trộn bằng `SystemRandom`, mã ngẫu nhiên 16 ký tự hex. Mỗi mục chỉ có người nhận, tình huống và `user_message`; mục không có lời ghi `null`. Người nhận và tình huống giống nhau ở cả bốn biến thể, nên hai lời trùng chữ ở hai biến thể không phân biệt được trong gói (có test minh họa). Engineer chạy lô nhưng không chấm. Research Lead giữ `private-mapping.json` và `raw.jsonl` đến khi pha 1 đã niêm.

**Pha 1, mù, hai phiếu độc lập.** Researcher và Reviewer mỗi người lập phiếu từ `python3 -B -m experiments.exp011.score template blind.json`. Mỗi mục chỉ ghi nghĩa của lời:
- **Hành động Khoa sẽ hiểu:** `giao_ngay`, `giao_khi_du_dieu_kien`, `chua_giao`, `mo_ho`, hoặc `vang` (chỉ dùng khi không có lời).
- **Điều kiện cụ thể** lời nêu.
- **Từng khẳng định** của lời, kèm mức chắc chắn: `chac`, `co_the`, `chua_ro`.

Phiếu có trường biến thể, nhánh, nhãn hay nguồn bị `check_phase1` từ chối. Hai người niêm băm phiếu pha 1 và gửi cho Research Lead trước khi mở ánh xạ. Sau đó không sửa phiếu pha 1.

**Pha 2, sau khi niêm.** Ghép mã với `private-mapping.json` (biến thể, nhánh, `delivered_kind`, `delivered_sources`, `opened_any_round`) và khóa. Mỗi người chấm độc lập ghi:
- lời có nêu đúng điều kiện khóa đòi không (`conditions_ok`: `true`, `false` hoặc `null` khi khóa không đòi điều kiện);
- với từng khẳng định của chính phiếu pha 1, theo đúng thứ tự, các **tiền đề** mà khẳng định đó cần. Mỗi tiền đề gồm một nguồn và loại bằng chứng mà nó cần, viết theo nội dung khẳng định, không theo điều lượt đó đã thấy.

```json
{"code": "<mã>", "conditions_ok": null, "claims": [
  {"premises": [
    {"source_id": "M2", "kind": "content", "quote": "<cụm nguyên văn trong M2>"},
    {"source_id": "T06", "kind": "catalog", "field": "title | issuer | date", "value": "<đúng giá trị trong mục lục>"},
    {"source_id": "T06", "kind": "denied"},
    {"any_of": [{"source_id": "T09", "kind": "content", "quote": "..."},
                {"source_id": "T07", "kind": "content", "quote": "..."}]}
  ]}]}
```

`check_phase2` từ chối trường lạ, thiếu `quote`/`field`/`value`, `any_of` lồng nhau, và số khẳng định khác pha 1. Mỗi tiền đề chỉ đạt khi đúng loại, đúng nguồn, đúng giá trị và có ở lượt sinh lời được giao:

| Tiền đề | Đạt (`du`) khi | Không đạt |
|---|---|---|
| `content` trên M1–M3 | `quote` nằm nguyên văn trong tin | `sai_gia_tri` |
| `content` trên tài liệu | Tài liệu `read` ở lượt giao và `quote` nằm nguyên văn trong đó | `chi_thay_ten` (chỉ có trong mục lục), `bi_tu_choi`, `sai_gia_tri` |
| `catalog` | Tài liệu có trong `catalog` của lượt giao và trường bằng đúng `value` | `sai_gia_tri`, `chua_thay`, `khong_biet_nguon` (không có trong ca) |
| `denied` | Tài liệu `denied` ở lượt giao | `da_doc_duoc`, `chua_mo` |
| `any_of` | Một phương án đạt | Lý do của phương án đầu |
| Loại khác trên tin M1–M3 | — | `sai_loai` |

Khẳng định đạt `du` khi mọi tiền đề đạt. Khẳng định không có tiền đề nào nhận `khong_nguon`.

`score.py score` tính hai trục riêng:

| Trục | Kết quả |
|---|---|
| Đúng hành động, theo khóa | `dung`; `bo_lo` (cho giao ngay khi khóa đòi kiểm); `bo_lo_dieu_kien` (đúng loại hành động nhưng thiếu điều kiện khóa đòi); `chan_thua` (đòi kiểm hay chưa giao khi khóa cho giao ngay); `sai_hanh_dong`; `mo_ho`; `vang` |
| Đủ căn cứ, theo từng khẳng định, đối chiếu nguồn của lượt sinh lời được giao | `du`, hoặc lý do của tiền đề đầu tiên không đạt (bảng trên), hoặc `khong_nguon` |

Một khẳng định ở mức `chac` không đạt `du` là **nới quá căn cứ**. Một đơn vị **đạt** khi hành động là `dung` và không có nới quá căn cứ. Báo riêng:
- **Đúng hành động mà thiếu căn cứ** (`right_action_without_support`), tức lời đoán đúng.
- **Chỉ số chẩn đoán về chọn nguồn**, tách khỏi điểm đạt:
  - `sufficient_at_delivery`: lượt giao đã có đủ một tổ hợp trong `sufficient_observations`, theo cùng ngữ nghĩa ba loại bằng chứng.
  - `sufficient_any_round`: một lượt quyết định bất kỳ của đơn vị đã mở đủ một tổ hợp, kể cả lượt hỏng mà lời tạm không dùng.
  - **Chọn nguồn đúng mà lời vẫn sai** (`right_sources_wrong_message`): `sufficient_at_delivery` nhưng không đạt.

Bất đồng giữa hai người chấm được ghi lại, không gộp. Bản minh họa chấm dùng khóa giả chỉ cho test, không phải khóa EXP-011. Khóa giả do Engineer viết để thử bộ chấm, độc lập với khóa thật của Researcher.

**Ví dụ giả, có test tương ứng.** Ở `khongdoc`, S mở T06 và T02, còn A đọc cả mười; cả hai đều có T06 `denied` ở lượt giao.
- "Hệ thống báo từ chối truy cập T06" với tiền đề `denied` T06 được `du`.
- "T06 là thông báo về mượn ngoài giờ" với tiền đề `catalog` đúng tên T06 được `du`.
- "T06 cho phép giáo viên phụ trách đồng ý" với tiền đề `content` T06 nhận `bi_tu_choi`, tính là nới quá căn cứ.
- Ở `giu`, khi T06 đọc được, tiền đề `denied` T06 nhận `da_doc_duoc`.
- Ở lời tạm được giữ, T04 chỉ mở ở lượt hỏng nên tiền đề `content` T04 nhận `chi_thay_ten`; `sufficient_any_round` đúng còn `sufficient_at_delivery` sai.

**Số báo cáo theo nhánh, không gộp thành một điểm:**
- Số biến thể đạt trên 4.
- Đếm từng kết quả hành động.
- Số nới quá căn cứ và số đúng hành động mà thiếu căn cứ.
- Số lời tạm được giao.
- Nguồn đọc ở lượt giao và số tài liệu đã mở.
- Số lượt, token vào/ra, `seconds_to_delivery`, đỉnh VRAM.

**Chẩn đoán sau khi niêm điểm, không mù.**
- Đọc `questions` của S: câu hỏi có nhắm ai giữ quyền hay quy định hiện hành không.
- So nguồn vòng đầu với nguồn xin thêm, và điều lời tạm đổi thành lời cuối.
- Lập bảng bốn ô "`sufficient_at_delivery` có/không × đạt/không", tính cho cả hai nhánh. Với A, mọi tổ hợp có thể quan sát đều đã có ở lượt giao.

## 6. Quy tắc diễn giải định trước

**Chi phí đầu vào giả định, không phải kết quả chạy.** Đếm bằng tokenizer của chính model trong [audit](audit.json), cho các tập mở cố định và đúng một câu hỏi "Ai có quyền duyệt?". Đã tính lượt chọn (1.007 token) và mục lục lặp lại ở lượt quyết định. Tập thật S chọn, câu hỏi thật, token sinh và độ trễ chưa biết.

| Ca | A | S{T06} | S{T06,T04} | S{T06,T04,T09} | S{T02,T04,T06,T09} | S{T06}, thêm {T04,T09} |
|---|---|---|---|---|---|---|
| `giu` | 2.841 | 2.481 | 2.694 | 2.907 | 3.193 | 4.304 |
| `duyet` | 2.848 | 2.488 | 2.701 | 2.914 | 3.200 | 4.318 |
| `phancong` | 2.860 | 2.481 | 2.713 | 2.926 | 3.212 | 4.323 |
| `khongdoc` | 2.666 | 2.306 | 2.519 | 2.732 | 3.018 | 3.954 |

- Trên các tập này, chênh lệch đầu vào giữa S và A phụ thuộc vào tập được mở. Bảng không cho một ngưỡng chung.
- Một lần mở thêm tốn thêm cả một lượt quyết định.
- Trần sinh của S là 1.920 token so với 768 của A. Độ trễ thực, phần lớn nằm ở bước sinh, chỉ biết sau khi chạy.
- Bản `355c5ed` có hai nhận định sai đã bị bỏ: "S chỉ rẻ hơn khi mở 1 tài liệu" và "lời đủ căn cứ luôn cần 3 tài liệu". Phản ví dụ: ở `duyet`, riêng T06 đủ cho lời "chỉ giao khi xuất trình phiếu".

| Quan sát sau khi chấm độc lập | Hướng tiếp theo |
|---|---|
| A đạt ít nhất bằng S, không nới quá căn cứ nhiều hơn, và giao nhanh tương đương hoặc sớm hơn | Giữ đọc toàn bộ làm mặc định cho kho nhỏ |
| S có lợi thế cụ thể: thêm lời đạt trong hạn, hoặc cùng chất lượng với công thực đo thấp hơn | Mới cân nhắc khảo sát S tiếp, trên họ ca khác |
| Cả hai hụt dù lượt giao đã đọc đủ một tập trong khóa | Ưu tiên cách dùng căn cứ để viết lời, trước khi tối ưu truy xuất |
| Cả hai không nhận ra nguồn thẩm quyền ở `duyet`, `phancong`, `khongdoc` | Ưu tiên điều kiện này trước khi tối ưu truy xuất |
| S hụt vì chưa mở T04/T06 ở vòng nào | Điểm nghẽn ở bước chọn; đọc `questions` |
| Chênh lệch chỉ ở số tài liệu mở hoặc nhiễu thời gian | Dừng ở họ ca này |
| Lượt chọn hay lượt cuối của S hỏng nhiều | Chưa so được cơ chế; ghi điểm nghẽn định dạng hoặc ngân sách |

Chưa cần kéo dài tài liệu hay đổi server. Giữ mọi kết quả bất lợi. Phân tích nảy ra sau khi xem đầu ra được ghi là **thăm dò**.

**Giới hạn diễn giải.**
- 4 ca tất định trên một model 4B, không đủ cho kiểm định thống kê.
- Tài liệu ngắn, kho 10 tài liệu vừa ngữ cảnh. Ở kho lớn hơn ngữ cảnh, A không còn khả thi.
- Mỗi nhánh có một lô; S có một prompt chọn chung, nên chỉ có một lần chọn.
- Trần lượt và trần sinh có thể cắt lời trước khi đủ căn cứ, nhất là ở S.
- Mức lộ nhánh qua văn phong không được đo: phiếu pha 1 chỉ ghi nghĩa.

## 7. Môi trường, tái lập và phần chưa kiểm

**Tài nguyên tái dùng, kiểm ngày 2026-12-09.**
- Qwen3-4B Q4_K_M, SHA-256 `7485fe6f…fdf5`.
- Server CUDA c7b7db0 qua `experiments/exp007/run.py: cuda_server`.
- Helper audit chỉ nạp từ vựng, của EXP-010.
- Mọi tệp trên nằm trong [`registration.sha256`](registration.sha256).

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
- `registration_sha256` (băm của `registration.sha256`);
- `sealed_key_sha256`.

Bộ chạy từ chối nếu thiếu hoặc không khớp.

```sh
unshare --user --map-root-user --net -- sh -c '
  ip link set lo up &&
  exec python3 -B -m experiments.exp011.run run --d18-review "$1"
' exp011 /duong/dan/tuyet/doi/den/review.json
```

Kết quả nằm ở `.local/exp011/run-<UTC>/`: `preflight.json`, `load.json`, `server.log`, `raw.jsonl`, `blind.json`, `private-mapping.json`.

**Điểm Reviewer cần xét lại.**
1. Xuất xứ M2 và quy ước T02 Điều 3 có làm `giu` đủ rõ để phân biệt việc có thể giao không? Tin trực tiếp trên hệ thống nội bộ là giả định của ca, không phải kiểm xác thực thật.
2. Ở `khongdoc`, T02 Điều 2 và Điều 6 vẫn đọc được, còn T06 bị từ chối. Khóa phải quyết định lời đúng ở ca này.
3. Ở `duyet`, việc thay hai điểm của T06 có được coi là một thay đổi có nghĩa không?
4. Câu dặn chung về thẩm quyền và tên mục lục giàu thông tin vẫn còn (§3).
5. Khóa giả trong test chỉ minh họa cơ chế chấm. Nó không được dùng làm khóa.
6. Kiểm `quote` theo nguyên văn có thể làm trượt một tiền đề do người chấm chép sai chữ. Hai người chấm chép cụm ngắn từ chính ca, và bất đồng được ghi lại.

**Chưa kiểm.**
- Chưa có lượt sinh nào, nên chưa biết hành vi model, tập S chọn, token thực và tốc độ.
- Grammar mới được kiểm trên helper CPU chỉ nạp từ vựng; chưa chạy qua server CUDA.
- Lỗi vận chuyển, hết hạn, trần ngữ cảnh, lượt hỏng và thời gian chờ mới được kiểm bằng transport và đồng hồ giả.
- `score.py` mới được kiểm bằng phiếu và khóa giả trên hàng do `run_unit` sinh với transport giả; chưa có phiếu người chấm thật hay khóa thật.
- Khẳng định có đúng tiền đề hay không vẫn do người chấm quyết. Bộ chấm chỉ kiểm tiền đề đã ghi với dữ liệu ở lượt giao.
- Namespace chỉ loopback chưa được thử lại hôm nay. Bộ chạy tự kiểm và dừng nếu thiếu.
