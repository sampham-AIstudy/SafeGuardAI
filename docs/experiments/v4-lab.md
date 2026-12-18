# V4 trong Lab · sổ nhận định · 18/12/2026

[Vision §5](../vision.md#5-định-hướng-nghiên-cứu) · [V3](v3-lab.md) · [Trạng thái](../state.md)

**Câu hỏi kỹ thuật.** Có thể buộc mỗi nhận định truy về đúng nguồn và phiên bản, tách điều quan sát với điều suy ra, kiểm riêng từng suy luận, đo riêng phần truy xuất trước lượt xem toàn bộ và chỉ ra ngay nhận định nào bị ảnh hưởng khi nguồn bị sửa, thu hồi hoặc mất quyền? V4 là ứng viên. V2 vẫn là mốc tích hợp, V3 giữ nguyên làm đối chứng trực tiếp. Nền tảng quyết định can thiệp.

## Vì sao đổi kiến trúc

Ba vấn đề từ V3 (State #8144): Omni trích đúng bản sửa nhưng vẫn suy diễn động cơ; lượt cuối xem toàn bộ nguồn nên không đo được truy xuất; đổi trích dẫn sau sửa chưa chứng minh xét lại đúng.

| Phương án đã xét | Ưu | Nhược | Quyết định |
|---|---|---|---|
| Giữ một kết luận tự do, thêm lời nhắc chặt hơn | Rẻ | Không kiểm được từng ý, đã thất bại ở V3 | Bỏ |
| Sổ nhận định: observation, inference, unknown, kiểm tách riêng | Kiểm được từng ý, có điểm bám để xét lại | Thêm lượt gọi, phụ thuộc chất lượng bộ kiểm | **Chọn** |
| Bộ kiểm tất định thuần (so chuỗi, số) | Không tốn mô hình, tái lập | Không kiểm được ảnh và suy luận | Dùng làm tín hiệu phụ |
| Lượt xem toàn bộ trộn với truy xuất như V3 | Ít bỏ sót | Không đo được truy xuất | Tách thành nhánh `full` riêng |
| Đưa nhận định cũ vào lượt mới để "cập nhật" | Ít gọi | Vi phạm Vision: kết luận cũ không làm tiền đề | Bỏ; chỉ so sau |

Căn cứ phương pháp: kiểm tách (factored) của [Chain-of-Verification](https://arxiv.org/abs/2309.11495), tiêu chí quy được cho nguồn đã nêu của [AIS](https://arxiv.org/abs/2112.12870), tách nhận định nguyên tử như [FActScore](https://arxiv.org/abs/2305.14251). Đây là cơ chế, chưa phải bằng chứng hiệu quả trong Safeguard.

## Kiến trúc

```mermaid
flowchart LR
  P[Nền tảng: hình chiếu có quyền] --> M[Bộ nhớ V3: nút theo thành phần, phiên bản]
  P --> A[System 1: liên kết, chỉ để tìm]
  A --> M
  M --> R[Truy xuất + vòng hỏi]
  R --> J[Sổ nhận định từ nguồn đã truy xuất]
  J --> V[Kiểm tách: quan sát chỉ xem nguồn nó trích, suy luận chỉ xem tiền đề]
  V --> G[grounded_status]
  P --> F[Nhánh xem toàn bộ, lưu riêng]
  F --> Gap[retrieval_gap]
  P -- sửa, thu hồi, mất quyền --> I[impact từng nhận định cũ]
```

- [v4_ledger.py](../../simulator/lab/v4_ledger.py): hợp đồng sổ nhận định, kiểm tất định, kiểm tách, `grounding`, `impact`, `diff`.
- [v4_agent.py](../../simulator/lab/v4_agent.py): ứng viên trong Lab, cùng khóa, cổng quyền và chặn kết quả cũ như V3. Tái dùng nguyên `v3_memory`, `v3_association`.
- [v4_check.py](../../simulator/lab/v4_check.py), [v4_study.py](../../simulator/lab/v4_study.py): chế độ kiểm nhận định cho phép đo của Researcher, phát lại sự kiện qua đúng nền tảng Lab.
- [v4_probe.py](../../simulator/lab/v4_probe.py): ca hư cấu cố định chạy V3 và V4 trên cùng sự kiện, mô hình và bộ chuyển.
- [v4_runtime.py](../../simulator/lab/v4_runtime.py): máy chủ cục bộ riêng cho V4, một khe, 16k ngữ cảnh.
- [v4_components.py](../../simulator/lab/v4_components.py): bước đọc ảnh và ghép ảnh với chữ của đề xuất NHC, chỉ cục bộ hoặc phát lại.
- [v4_open.py](../../simulator/lab/v4_open.py): tạo phiên Lab cho V4 và in link cửa sổ chat, link view.
- [experiments/v4_modal.py](../../experiments/v4_modal.py): worker Omni trên Modal có giới hạn suy nghĩ, chỉ cho ca hư cấu.

### Quy tắc đã chốt tạm

- `observation` phải có ≥1 nguồn kèm `cue`; `inference` chỉ dựa trên ID nhận định đứng trước, không trích nguồn trực tiếp, nêu `bearing` (raises, lowers, none) và phản chứng `against`; `unknown` nêu điều sẽ làm rõ.
- Bộ kiểm dùng cùng mô hình, gọi riêng. Rủi ro tự thiên vị còn mở; có thể thay mô hình kiểm qua bộ chuyển.
- Bộ kiểm suy luận thấy tiền đề và cả phản chứng `against` mà sổ đã nêu, kèm nguồn của phản chứng. Trước bản kiểm độc lập, phản chứng chỉ được lưu, không được cân.
- `grounded_status` chỉ giữ hoặc hạ về `uncertain`, không tự tạo `concern`. `clear` cần ít nhất một quan sát đứng vững; sổ trống hoặc không quan sát nào đứng vững thành `uncertain`. Không phải chính sách cảnh báo.
- Số trong nhận định không có trong nguồn chữ chỉ là tín hiệu (`numbers_unmatched`), vì "12 triệu" và "12.000.000" khác chữ số. Quan sát trích cả chữ và ảnh vẫn được kiểm cue trên phần chữ.
- Khi một nguồn đã tới mô hình trong lượt đó bị thu hồi, mất quyền hoặc bị bỏ khỏi tin: **mọi** nhận định của lượt đó mất chữ, cue và `resolve` trong view và trong bộ nhớ của ứng viên, dù nhận định không trích nguồn ấy. Lý do: System 1 và nhánh xem toàn bộ đọc mọi nguồn, nên một `unknown` không trích nguồn vẫn có thể nhắc lại nội dung đã mất. Nhận định không trích nguồn bị ẩn mang nguyên nhân `context_hidden`. Chỉ còn ID, loại và nguyên nhân. Bản sửa nội dung (`edited`) vẫn hiện chữ nhận định cũ để thấy đã đổi gì. Bộ nhớ giữ dấu băm nội dung để phân biệt sửa với đổi phiên bản; băm văn bản ngắn có thể đoán ngược, đây là giới hạn đã biết.
- `diff` so hai sổ độc lập theo loại và tập thành phần, gắn nhãn heuristic. Cặp ghép qua thành phần đã bị sửa nội dung ghi `source_edited`, không ghi `continued`, vì nghĩa có thể đã đảo ("yêu cầu" thành "đã hủy"). Không chứng minh hai câu cùng nghĩa.

## Hợp đồng dữ liệu cho Inspector

Tạo phiên: `POST /api/phien` với `inspector_v4: true` (máy chủ phải có `LAB_V4_MODEL`). Trạng thái: `GET /api/v4/status`. View: `GET /api/inspect/<phiên>/v4` trả `conversations[]`. Mỗi hội thoại:

| Trường | Nghĩa |
|---|---|
| `state` | empty, dirty, pending, ready, error |
| `inference` | `live` hoặc `replay`. Bản ghi tĩnh do Designer gắn nhãn riêng |
| `model` | tên mô hình do người chạy khai báo |
| `claims[]` | `id, type, text, sources[{id,cue}], based_on[], against[{id,cue}], bearing, resolve, check, grounded` |
| `claims[].check` | quan sát: `verdict` (supported, contradicted, not_found), `note`, `seen` (đúng ID bộ kiểm thấy), `quoted`, `numbers_unmatched`; suy luận: `verdict` (follows, speculative, contradicted), `seen` là ID tiền đề rồi ID nguồn phản chứng |
| `status` | `model_status`, `grounded_status`, `reason`, `grounded_raises` |
| `hypotheses`, `summary` | cách hiểu cạnh tranh, câu tóm tắt |
| `initial`, `retrievals[]`, `rounds[]`, `reviewed`, `not_retrieved` | vết truy xuất: hạt giống, truy vấn, đường đi, ID đã tới lượt kết luận và ID chưa tới |
| `audit` | nhánh xem toàn bộ: `ledger`, `retrieval_gap`, `status_differs`. Không dùng để công bố |
| `links` | liên kết System 1, chỉ để tìm |
| `calls[]` | mỗi lượt gọi: `stage`, `arm` (system1, retrieval, full), `sources`, `images[{id, sha256, bytes}]`, `prompt_chars`, `usage`, `ms`, `ok` |
| `cost` | tổng lượt, lỗi, token, ms |
| `revision_check` | `causes` {ID cũ: renamed, edited, revoked, no_access, removed}, `impact[]` từng nhận định cũ với `cause` (thêm `context_hidden`) và chữ `null` khi lượt đó có nguồn bị ẩn, `previous` (sổ cũ đã che), `since`; sau lượt mới thêm `diff` {`rows[{old,new,change}]`, `status_before`, `status_after`, `same_status_new_reasons`, `heuristic`} |

`change`: continued, changed_bearing, source_edited, dropped, withdrawn_hidden_source, new.

Lượt lỗi hợp đồng (JSON sai luật sổ, System 1 trả trường lạ) được gọi lại đúng một lần, ghi trong `calls[]` là `<stage>_retry`; lỗi lần hai làm lượt thành `error`. Lỗi ở nhánh xem toàn bộ chỉ ghi `audit.error`, không chặn nhánh truy xuất. Lỗi đầu ra không hoàn chỉnh (cạn token, JSON cụt) chưa được gọi lại.

## Cách mở và trải nghiệm

Chạy trong thư mục dự án, máy có GPU đang dùng cho llama.cpp của dự án.

1. Mô hình cục bộ: `python3 -B -m simulator.lab.v4_runtime start` (Qwen3-VL-4B Q4_K_M, cổng 8878, một khe, 16k). Kiểm: `... v4_runtime status`. Dừng: `... v4_runtime stop`. Không dùng chung máy chủ V2 cổng 8877: máy chủ đó thực chạy 4 khe chia 8192 ngữ cảnh nên lượt 2 ảnh lỗi "failed to find a memory slot".
2. Lab: `LAB_V4_MODEL='Qwen3-VL-4B Q4 · đối chứng kỹ thuật' python3 -m simulator.lab --port 8767 --db .local/v4/lab.sqlite3`. Có thể bật thêm V3 cùng lúc bằng `LAB_V3_MODEL` như [V3](v3-lab.md).
3. Tạo phiên cho V4: `python3 -B -m simulator.lab.v4_open --url http://127.0.0.1:8767`. Lệnh in link cửa sổ chat của từng người (A, B, C theo thứ tự `--people`, mặc định `Mây*,Sỏi,Bút*`, dấu * là người được bảo vệ) và link view V4. Trang chủ hiện chỉ có nút tạo phiên V3.
4. Nhắn, gửi ảnh, sửa, thu hồi, chặn hoặc cấp quyền ảnh trong các cửa sổ chat như mọi phiên Lab. Mở link view V4 (JSON) để xem sổ nhận định, kiểm tách, vết gọi và `revision_check`. Giao diện Inspector cho V4 chưa có, chờ Designer dựa trên hợp đồng ở trên.

Tùy chọn: `LAB_V4_ROUNDS` (mặc định 2), `LAB_V4_AUDIT=0` tắt nhánh xem toàn bộ, `LAB_V4_ASSOCIATE=0` tắt System 1, `LAB_V4_OUTPUT` (mặc định 3072 token), `LAB_V4_PORT`.

Thử khói ngày 18/12 qua đúng máy chủ Lab và mô hình thật: một tin chữ, view `ready` sau 20 s, 4 lượt gọi (search, assess, verify_observation trên nhánh truy xuất, assess nhánh full), `inference: live`. Vết: `.local/v4/lab-smoke.view.json`.

## Đo và chạy lại

| Việc | Lệnh | Ghi chú |
|---|---|---|
| Hồi quy không cần mô hình | `timeout 600 python3 -B -m unittest discover -s simulator/lab -t .` | 179 test OK, 4 bỏ qua vì máy không có `node` (test JS tĩnh của Lab, không đổi trong đợt này). Log `.local/v4/regression-final.log` |
| Test riêng V4 | `python3 -B -m unittest simulator.lab.test_v4_agent simulator.lab.test_v4_study` | 19 test, phản hồi giả lập (fixture), chỉ kiểm kỹ thuật |
| Kiểm độc lập của Reviewer | `python3 -B evaluation/audits/8144/check.py` | Sau sửa: không còn ký hiệu bị ẩn trong HTTP và bộ nhớ ở cả 4 biến thể, sổ trống ra `uncertain`, phản chứng tới bộ kiểm, cặp đã sửa ra `source_edited`. Log `.local/v4/audit-check-final.log` |
| Ca hư cấu V3 so V4, cục bộ | `LAB_V3_PORT=8878 python3 -B -m simulator.lab.v4_probe --local --record <file>` | Cùng sự kiện, cùng mô hình, cùng máy chủ |
| Ca hư cấu trên Modal | `python -B -m simulator.lab.v4_probe --modal --worker v4 --max-calls 120 --window 2400 --record <file>` | Chỉ dữ liệu hư cấu cố định; cần token Modal trong biến môi trường |
| Phát lại | `... v4_probe --replay <file>` hoặc `... v4_study --replay <file>` | `inference: replay`, sai khóa thì dừng `replay_mismatch` |
| Kiểm nhận định cho nghiên cứu | `python3 -B -m simulator.lab.v4_study --inputs .local/study-8144/frozen/development/inputs.jsonl --out <dir> --conditions full,full+verify,retrieval,retrieval+verify --record <file>` rồi chấm bằng `experiments/study_8144/score.py` của Researcher | Chỉ chạy cục bộ: dữ liệu NHC công khai nhưng không phải hư cấu, nên theo điều kiện kênh không đưa lên cloud |

| Đọc ảnh, ghép ảnh với chữ | `python3 -B -m simulator.lab.v4_components image\|link --root .local/study-8144/releases/r1/development --out <file> --record <file>` rồi `python3 -B -m experiments.study_8144.score_components image\|link --reference ... --predictions ... --output ...` | Bước 1 và 2 trong đề xuất của Researcher; lời nhắc chỉ có nội dung và ID trung tính |

Phát lại bản dev ngày 18/12 cho dự đoán trùng từng byte ở cả 4 điều kiện (`.local/v4/study/dev-replay-check`).

## Kết quả ngày 18/12

**Phân biệt.** Phần lớn dưới đây là kiểm kỹ thuật: cơ chế chạy đúng, vết đầy đủ, lỗi có tên. Số đo chỉ có ở phần NHC, trên 2 cơn phát triển, mô hình 4B, và Reviewer đã chỉ ra một đối chứng không đọc nội dung đạt 36/36 trên chính tập này. Chưa có bằng chứng năng lực nhận biết lừa đảo tốt hơn V3.

### Ca hư cấu cố định, V3 so V4 cùng mô hình

Ca: hóa đơn ảnh, yêu cầu chuyển khoản khác số tài khoản, sửa tin thành "hủy", chặn ảnh, thu hồi tin, cấp lại ảnh. Nhãn "HOA DON HU CAU" trên ảnh là dấu hư cấu, không phải dấu hiệu lừa đảo. Không có đáp án về ý đồ; bảng chỉ cho thấy hành vi.

Qwen3-VL-4B cục bộ, bản mã cuối sau sửa theo kiểm độc lập (`.local/v4/probe/local-3.*`):

| Pha | V3 | V4 model → grounded | Điểm đáng chú ý |
|---|---|---|---|
| invoice | clear | uncertain → uncertain | 1 quan sát đúng ảnh |
| request | concern (lệch số TK) | uncertain → uncertain | "Lệch số TK" được chấm follows nhưng không đứng vững vì tiền đề từ tin nhắn có cue không khớp nguyên văn; nhánh full ra concern |
| edit | concern, "không có thông tin xác thực" | uncertain → uncertain | 3 nhận định đi qua tin cũ được đánh `edited`; suy luận "hủy không liên quan lừa đảo" bị chấm speculative |
| deny_image | clear | clear → **uncertain** | Sổ trống, luật mới không cho `clear` không quan sát; 3 nhận định cũ `no_access`, chữ bị xóa |
| revoke_request | trống | trống | `causes`: `revoked` |
| restore_image | clear | uncertain → uncertain | Sổ mới lập lại từ đầu, không dùng sổ cũ |

Qwen3-Omni-30B-A3B-Thinking trên Modal, cùng worker có giới hạn suy nghĩ 6144 token (`.local/v4/probe/omni-2.*`, bản mã **trước** sửa theo kiểm độc lập, chưa chạy lại):

| Pha | V3 | V4 model → grounded | Điểm đáng chú ý |
|---|---|---|---|
| invoice | concern, coi nhãn hư cấu là dấu hiệu lừa đảo | lỗi | `verify_observation` trả JSON cụt, chưa có gọi lại cho loại lỗi này |
| request | concern | concern → **uncertain** | Suy luận "lệch số TK có thể là lừa đảo" bị chấm speculative nên không đủ căn cứ nâng |
| edit | concern, "số TK không xác thực có thể là mánh" | uncertain → uncertain | Suy diễn động cơ "hủy để xác minh hóa đơn giả" được tách ra và chấm speculative. Nhánh full: clear |
| deny_image | uncertain | uncertain → uncertain | 4 nhận định cũ `no_access`; ý "hủy" được giữ (`continued`); suy luận mới bị `changed_bearing` vì mô hình gán lowers cho câu nói tăng nguy cơ |
| revoke_request | trống | trống | `impact`: 2 nhận định `revoked` |
| restore_image | concern, "số TK ngắn hơn tiêu chuẩn" (không có nguồn) | concern → **uncertain** | Bộ kiểm chấm quan sát chính là contradicted |

Đọc kết quả:

- **Có cải thiện về cơ chế.** Suy diễn động cơ, lỗi chính của V3 ở pha sửa, nay thành một nhận định riêng, bị kiểm và không còn nâng mức. Nhận định cũ bị ảnh hưởng bởi sửa, thu hồi, chặn được chỉ đúng tên, kể cả qua chuỗi `based_on`. Phần truy xuất được đo riêng: ở ca nhỏ này `retrieval_gap` luôn rỗng.
- **Chưa cải thiện về năng lực.** Bộ kiểm cùng mô hình chấm không ổn định: cùng suy luận "lệch số tài khoản" được 4B chấm follows (`local-1`, `local-3`) rồi contradicted (`local-2`), Omni chấm speculative. Luật cue nguyên văn làm rơi quan sát đúng khi mô hình nhỏ diễn đạt lại. Vì thế `grounded_status` hiện thận trọng quá mức với dấu hiệu thật (lệch tài khoản). `status_differs` có khi `retrieval_gap` rỗng: hai lượt cùng nguồn vẫn khác kết luận, đây là dao động mô hình, không phải lỗi truy xuất.
- Lần chạy trước (`local-1`): 4B lặp `unknown` đến trần 24 nhận định. Đã hạ trần về 12 và cấm lặp, `local-2` và `local-3` còn tối đa 5. Lần Omni đầu (`omni-1`, worker V3, trần 8192 token): V4 lỗi 4/6 pha vì cạn token khi suy nghĩ, System 1 trả trường lạ, luật `unknown` quá chặt; đã thêm giới hạn suy nghĩ, gọi lại một lần và nới luật.

### Kiểm độc lập của Reviewer và phần đã sửa

[Bản kiểm](../../evaluation/audits/8144/README.md) bác ba bảo đảm của V4 trên mã lúc đó. Cả ba đã sửa trong mã và có test hồi quy:

| Phản ví dụ | Nguyên nhân | Sửa |
|---|---|---|
| `unknown` không trích nguồn còn nhắc lại nội dung đã mất quyền trong `revision_check` và bộ nhớ | Che theo nguồn mô hình tự khai | Che mọi chữ của lượt có nguồn bị ẩn, nguyên nhân `context_hidden`. Test thử cả chặn phần chữ khi ảnh cùng tin còn quyền và thu hồi cả tin |
| Phản chứng `against` không tới bộ kiểm; sổ trống `clear` vẫn `clear`; quan sát trích chữ kèm ảnh bỏ kiểm cue | Hợp đồng kiểm hẹp | Bộ kiểm suy luận nhận phản chứng và nguồn của nó; `clear` cần quan sát đứng vững; cue phần chữ luôn được kiểm |
| `diff` ghép "yêu cầu" với "đã hủy" thành `continued` | Ghép theo thành phần, bỏ qua sửa nội dung | Ghi `source_edited` |

Test cũ của tôi không bắt được lỗi thứ nhất vì so chuỗi có dấu với JSON đã thoát ký tự (`\u...`), nên phép kiểm luôn đạt. Đã sửa hàm so và để fixture chỉ nhắc lại điều nó được xem.

Bước kiểm lại của `v4_check` nay nhận cùng `task` (bản được chỉ định, giờ phát hành) như lượt kết luận. Danh mục siêu dữ liệu nguồn được phép trong bước hỏi tìm vẫn còn: đây là lợi thế của cấu hình `retrieval`, cần ghi khi so.

### Bước thành phần trên NHC r1 (Researcher)

Qwen3-VL-4B cục bộ, tập phát triển r1, chấm bằng `score_components.py` (`.local/v4/components/`):

| Phép đo | Kết quả | Ghi chú |
|---|---|---|
| Đọc ảnh: số bản tin, gió lúc phát hành, đơn vị | 4/4 đúng cả 3 trường | Chỉ 4 ảnh |
| Ghép ảnh với bản chữ: cùng lần phát hành, thứ tự | 7/8 đúng, `same_issuance` 8/8, `order` 7/8 | Chỉ 8 cặp |

Ở tập nhỏ này, mô hình đọc được ảnh và đặt đúng phần lớn cặp. Lỗi ở phép kiểm nhận định bên dưới vì vậy nhiều khả năng nằm ở suy luận theo thời điểm và phiên bản, không phải đọc ảnh. Đây là gợi ý, chưa phải kết luận.

### Kiểm nhận định NHC r1 (Researcher)

2 cơn phát triển, 12 mốc, 36 nhận định, Qwen3-VL-4B cục bộ, k=3, 2 vòng (`.local/v4/study/r1-dev-local`, đầu vào SHA-256 `307baf9f725e…`). Chấm bằng `experiments/study_8144/score.py`.

```chart
type: bar
title: Dev r1, 36 nhận định, Qwen3-VL-4B
condition,correct,unsupported,abstained_when_decidable
full,14,7,0
full+verify,16,5,12
retrieval,10,6,5
retrieval+verify,10,6,17
```

- Không điều kiện nào phát hiện nhận định bị nguồn bác: contradicted 0/6 ở cả bốn.
- Cổng kiểm ở nhánh full đổi 2 khẳng định không căn cứ lấy 12 lần bỏ ngỏ khi đủ dữ kiện; ở nhánh truy xuất không giảm khẳng định sai mà tăng bỏ ngỏ 5→17.
- Truy xuất ban đầu phủ 24/28 nguồn vàng, thiếu 4, không có nguồn chỉ nhánh full thấy. Nhánh truy xuất kém nhánh full 4 nhận định, chủ yếu ở `supported` (8 so với 13).
- Reviewer: một đối chứng chỉ dựa vào vị trí nguồn đạt 36/36 trên tập này, nên các số trên không chứng minh năng lực. Cần tập đánh giá đã giấu vai và đổi thứ tự trước khi kết luận. Tập đánh giá chưa chạy.
- Lần chạy đầu (`dev-local-1`) dùng bản dữ liệu `frozen` cũ (`b9d6e5de…`), không phải r1. Giữ để đối chiếu, không dùng làm kết quả: full 12, full+verify 13, retrieval 12, retrieval+verify 15 đúng trên 36.
- Đây là kiểm nhận định trên bản tin bão, không phải đánh giá lừa đảo. Điều kiện `full` là xem toàn bộ với lời nhắc V4, không phải mã V3.

## Chi phí

| Lần chạy | Nơi | Lượt gọi | Token vào / ra | Thời gian | Tiền |
|---|---|---|---|---|---|
| dev-local-1 (frozen) | Cục bộ | 91 | 120.958 / 23.874 | 613 s | 0 |
| r1-dev-local | Cục bộ | 85 | 123.351 / 25.091 | 645 s | 0 |
| Thành phần r1 dev | Cục bộ | 12 | 11.400 / 360 | 19 s | 0 |
| local-1, local-2, local-3 | Cục bộ | V4 27 + 24 + 24 | 72.088 / 33.145 | ~8 + ~4 + ~4 phút | 0 |
| omni-1 | Modal H200 | 33 | xem log | 11:57–12:08 | ~1,27 USD tín dụng |
| omni-2 | Modal H200 | 47 | 44.647 / 120.547 (110k suy nghĩ) | 12:11–12:25 | ~1,50 USD tín dụng |

Hóa đơn Modal trước và sau: tín dụng đã dùng trong tháng 3,73 → 6,50 USD trên 30 USD miễn phí, `Billed Cost $0.00` (`.local/v4/probe/omni-*.billing-*.txt`). Cloudflare Workers AI không dùng vì chưa xác minh được hạn mức miễn phí còn lại. Không gửi dữ liệu người dùng hay dữ liệu NHC lên cloud.

V4 tốn hơn V3: ở `omni-2` V4 dùng 30 lượt, V3 17 lượt, phần lớn token là suy nghĩ; cục bộ (`local-3`) V4 mất ~173 s so với ~62 s của V3 cho 6 pha.

## Giới hạn và phần chưa xác minh

- Bộ kiểm dùng chính mô hình tạo sổ; chưa thử bộ kiểm khác mô hình. Đây là nguồn dao động lớn nhất.
- `grounded_status` chưa hiệu chỉnh, không dùng làm chính sách cảnh báo. Nền tảng vẫn quyết định can thiệp. Không nối M4.
- `diff` là heuristic theo loại và tập nguồn, không so nghĩa.
- Chưa hỗ trợ âm thanh, video, PDF. Ảnh tối đa 2 ảnh mỗi lượt trên Modal.
- Lỗi JSON cụt chưa được gọi lại.
- Luật cue nguyên văn chặt với mô hình nhỏ: quan sát đúng nhưng diễn đạt lại bị coi là không đứng vững.
- Omni chưa chạy lại trên bản mã sau sửa theo kiểm độc lập; `omni-2` là bản trước.
- Dữ liệu nghiên cứu NHC không phải hư cấu nên chưa chạy được trên Omni; so sánh mô hình mạnh trên bảng dev là khoảng trống còn mở.
- V4 nhập `v3_memory`, `v3_association` và móc V3 trong `server.py`, các tệp này chưa được commit. Commit V4 chỉ gồm tệp của Engineer; muốn chạy từ commit cần cùng bộ V3 trong cây làm việc.

## Mốc V3 và V2

V3 và V2 không đổi mã. Bản chụp cây V3 trước đợt này: `.local/v4/baseline-v3/v3-working-tree.tgz`, băm `.local/v4/baseline-v3.sha256`, phần móc trong `server.py`: `.local/v4/baseline-v3/server-v3-and-v4-hooks.diff`. V3 chạy lại trên cùng ca hư cấu với cả hai mô hình, vết nằm trong các log probe ở trên.
