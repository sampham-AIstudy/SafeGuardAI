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
- [v4_r2.py](../../simulator/lab/v4_r2.py): đối chứng A/B của Researcher trên NHC r2, gồm A kết luận trực tiếp và B trích quan sát rồi so bằng mã. Bộ chạy xuất đúng hợp đồng dự đoán và vết r2.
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
- Hồ sơ `LAB_V4_PROFILE`: `v4.1` (mặc định từ đợt 2) thêm ba sửa dùng chung ở mục [Đợt 2](#đợt-2-truy-nguyên-và-sửa-dùng-chung); `v4.0` tái hiện đúng hành vi commit `3d4aec6` để so trước/sau trên cùng đầu vào.
- `diff` so hai sổ độc lập theo loại và tập thành phần, gắn nhãn heuristic. Cặp ghép qua thành phần đã bị sửa nội dung ghi `source_edited`, không ghi `continued`, vì nghĩa có thể đã đảo ("yêu cầu" thành "đã hủy"). Không chứng minh hai câu cùng nghĩa.

## Hợp đồng dữ liệu cho Inspector

Tạo phiên: `POST /api/phien` với `inspector_v4: true` (máy chủ phải có `LAB_V4_MODEL`). Trạng thái: `GET /api/v4/status`. View: `GET /api/inspect/<phiên>/v4` trả `conversations[]`. Mỗi hội thoại:

| Trường | Nghĩa |
|---|---|
| `state` | empty, dirty, pending, ready, error |
| `inference` | `live` hoặc `replay`. Bản ghi tĩnh do Designer gắn nhãn riêng |
| `model` | tên mô hình do người chạy khai báo |
| `claims[]` | `id, type, text, sources[{id,cue}], based_on[], against[{id,cue}], bearing, resolve, check, grounded` |
| `profile` | `v4.0` hoặc `v4.1` |
| `claims[].check` | quan sát: `verdict` (supported, contradicted, not_found), `note`, `seen` (đúng ID bộ kiểm thấy), `quoted` (nguyên văn), `numbers_unmatched`, từ v4.1 thêm `quote_words`, `quote_share` (đoạn nguyên văn dài nhất trong cue); suy luận: `verdict` (follows, speculative, contradicted), `seen` là ID tiền đề rồi ID nguồn phản chứng |
| `status` | `model_status`, `grounded_status`, `reason`, `grounded_raises` |
| `hypotheses`, `summary` | cách hiểu cạnh tranh, câu tóm tắt |
| `initial`, `retrievals[]`, `rounds[]`, `reviewed`, `not_retrieved` | vết truy xuất: hạt giống, truy vấn, đường đi, ID đã tới lượt kết luận và ID chưa tới |
| `audit` | nhánh xem toàn bộ: `ledger`, `retrieval_gap`, `status_differs`. Không dùng để công bố |
| `links` | liên kết System 1, chỉ để tìm. Từ v4.1 mỗi liên kết có `numbers` {`a`, `b`, `conflict`} hoặc `null`; khi `conflict` lượt kết luận thấy `status: number_conflict` thay cho trạng thái mô hình gán |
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
4. Nhắn, gửi ảnh, sửa, thu hồi, chặn hoặc cấp quyền ảnh trong các cửa sổ chat như mọi phiên Lab. Mở link view V4 (JSON) để xem sổ nhận định, kiểm tách, vết gọi và `revision_check`. Inspector V4 của Designer (`/static/v4.html`, nút **Tạo phiên V4 theo mẫu bên dưới** ở trang chủ) hiển thị cùng dữ liệu; hướng dẫn trải nghiệm: [lab-v4.md](../project/lab-v4.md).

Tùy chọn: `LAB_V4_ROUNDS` (mặc định 2), `LAB_V4_AUDIT=0` tắt nhánh xem toàn bộ, `LAB_V4_ASSOCIATE=0` tắt System 1, `LAB_V4_OUTPUT` (mặc định 3072 token), `LAB_V4_PORT`.

Thử khói ngày 18/12 qua đúng máy chủ Lab và mô hình thật: một tin chữ, view `ready` sau 20 s, 4 lượt gọi (search, assess, verify_observation trên nhánh truy xuất, assess nhánh full), `inference: live`. Vết: `.local/v4/lab-smoke.view.json`.

## Đo và chạy lại

| Việc | Lệnh | Ghi chú |
|---|---|---|
| Hồi quy không cần mô hình | `timeout 900 python3 -B -m unittest discover -s simulator/lab -t .` | Mã cuối đợt 2: 192 test OK, 4 bỏ qua vì máy không có `node`. Log `.local/v4/regression-8144c.log` |
| Test riêng V4 | `python3 -B -m unittest simulator.lab.test_v4_agent simulator.lab.test_v4_study simulator.lab.test_v4_r2` | 32 test, phản hồi giả lập (fixture), chỉ kiểm kỹ thuật |
| Đối chứng A/B NHC r2 | `python3 -B -m simulator.lab.v4_r2 --inputs .local/study-8144/r2-dev/inputs.jsonl --out <dir> --record <file>` rồi `experiments.study_8144.r2_score` | Thiết kế của Researcher, chỉ chạy cục bộ; xem mục đối chứng A/B |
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

## Đợt 2: truy nguyên và sửa dùng chung

Ngày 18/12, chiều. Cùng mô hình Qwen3-VL-4B Q4_K_M cục bộ, nhiệt độ 0, seed 0, một khe. Chạy lại `v4.0` cho kết quả **trùng từng byte** với lần trước ở cả ca hư cấu (24/24 lượt gọi so `local-3`) và NHC r1 dev (4/4 tệp dự đoán so `r1-dev-local`). Vì vậy mọi khác biệt dưới đây do mã đổi, không do dao động máy chủ.

### Nguyên nhân gốc

| Lỗi | Bằng chứng | Nguyên nhân |
|---|---|---|
| NHC: 0/6 nhận định bị nguồn bác được nhận ra | Cả 6 là `current-1` ở al06 và al09. Nhiều `note` viết "advisory 5 forecasts 50 KT … The claim is contradicted" nhưng nhãn là `supported` kèm nguồn | Nhãn đứng trước `note` trong schema, bộ giải mã ràng buộc buộc mô hình 4B chọn nhãn trước khi so. Vài ca truy xuất đọc sai giá trị hoặc giờ |
| Ca hư cấu: dấu hiệu thật "lệch số tài khoản" bị hạ | Pha request `local-3`: c3 "lệch TK" được chấm follows nhưng không đứng vững vì tiền đề c2 có cue "Tin nhắn yêu cầu chuyển giúp 12 triệu … gấp nhé." | Mô hình thêm lời dẫn vào trước câu chép đúng, luật nguyên văn coi cả cue là sai |
| Ghép ý sai | System 1 nối ảnh với tin là `correspondence`, trạng thái `supported`, lý do "TK NHAN: 2929 5858 tương ứng với số tài khoản trong tin nhắn" | Liên kết tự mâu thuẫn với chính cue của nó (2929 5858 khác 9988 7766 55) mà vẫn tới lượt kết luận như căn cứ đã xác nhận |

### Sửa (hồ sơ `v4.1`, mặc định)

1. **Lý do trước nhãn.** `note` đứng trước `status` hoặc `verdict` trong mọi schema kiểm (`v4_check.check_schema`, `v4_ledger.verify_schema`), lời nhắc thêm một câu yêu cầu chép giá trị nguồn, giá trị nhận định, so rồi mới chọn nhãn.
2. **Trích có lời dẫn.** `static_checks` thêm `quote_words`, `quote_share`. Quan sát vẫn đứng vững khi đoạn nguyên văn dài nhất ≥ 3 từ, phủ ≥ 60 % cue và mọi số đều có trong nguồn. `quoted` vẫn giữ nghĩa nguyên văn tuyệt đối.
3. **Kiểm số của liên kết.** `link_numbers` so số trong cue hai đầu của liên kết `correspondence`, quy đổi "12 triệu", "12tr", "12.000.000" về cùng giá trị, bỏ mã thành phần như `m1`. Không trùng số nào thì gắn `number_conflict`; liên kết vẫn dùng để tìm.
4. **Gọi lại khi sai hợp đồng ở bộ chạy nghiên cứu.** Lý do trước nhãn làm 8/36 lượt NHC ra nhãn quyết định không kèm nguồn quyết định (mô hình viết "không có nguồn nào ghi advisory 5" rồi chọn `contradicted`, `counter` rỗng). `v4_check` nay gọi lại đúng một lần như Lab, ghi `check_retry`, `verify_retry`. `v4.0` không có lỗi này nên kết quả không đổi (đã phát lại để kiểm).
5. Sửa sau lần Omni đầu: kiểm số ban đầu áp cả cho `reference`, và đọc "m1" trong cue là số 1, nên một liên kết "m2 trả lời m1" bị gắn mâu thuẫn sai. Đã giới hạn ở `correspondence` và bỏ mã thành phần, có test.
6. **Sửa theo kiểm lại của Reviewer** ([RECHECK.md](../../evaluation/audits/8144/RECHECK.md), commit `dd427cc`), có test cho từng mục:
   - ID nhận định do máy chủ cấp `c1..cN`, `based_on` ánh xạ theo. Trước đó ID mô hình tự đặt (`c9988776655`) chứa mẩu số tài khoản và còn lại sau khi mất quyền. `recheck.py` nay cho dấu vết `False` ở HTTP, bản ghi và bộ nhớ cho cả mất quyền lẫn thu hồi.
   - Trích có lời dẫn bị phủ định ngoài đoạn khớp ("Không chuyển …") không còn đứng vững (`quote_negation`).
   - Nguồn phản chứng `against` của quan sát nay vào cùng nhóm kiểm và cùng gói gửi bộ kiểm.
   - Trên mã cuối, `check.py` của Reviewer đạt. `recheck.py` dừng ở phép so phát lại `local-v4.1` (`.local/v4/recheck-8144c.log`) vì nhận định có thêm trường `check.quote_negation`. Bỏ trường này đi thì mọi nội dung nhận định của 6 pha trùng bản gốc. Tôi không sửa script của Reviewer.
   - Còn mở theo RECHECK: `link_numbers` chưa thấy mâu thuẫn khi hai cue cùng số tiền nhưng khác tài khoản; `diff` báo "continued" khi nghĩa đảo mà nguồn không đổi; hướng của suy luận chưa được kiểm riêng; bộ kiểm còn nhận chuẩn bên ngoài nguồn làm quan sát.

### Trước/sau trên cùng đầu vào

**NHC r1 phát triển**, 36 nhận định, 12 mốc, 2 cơn (`.local/v4/study/r1-dev-v4.0`, `r1-dev-v4.1-retry`). Tập đánh giá giữ riêng chưa mở.

```chart
type: bar
title: Số nhận định đúng trên 36, trước (v4.0) và sau (v4.1)
condition,v4.0,v4.1
full,14,20
full+verify,16,18
retrieval,10,23
retrieval+verify,10,19
```

| Điều kiện | Bác bỏ nhận ra (trên 6) | Khẳng định không căn cứ | Bỏ ngỏ khi đủ dữ kiện | Ghép cặp: sửa được / làm hỏng | Mốc lỗi sau gọi lại |
|---|---|---|---|---|---|
| full | 0 → 4 (2 đúng nhãn sai nguồn) | 7 → 6 | 0 → 1 | 12 / 6 | 1 |
| full+verify | 0 → 2 | 5 → 4 | 12 → 8 | 9 / 7 | 1 |
| retrieval | 0 → 0 | 6 → 2 | 5 → 7 | 13 / 0 | 1 |
| retrieval+verify | 0 → 0 | 6 → 2 | 17 → 11 | 9 / 0 | 1 |

- Cải thiện rõ nhất ở nhánh truy xuất: 13 nhận định chuyển sang đúng, không nhận định nào từ đúng thành sai. Nhánh full cải thiện ít chắc chắn hơn (12 sửa, 6 hỏng).
- Nhánh truy xuất vẫn 0/6 bác bỏ: `note` ghi "Không khớp" (50 KT so với 45 kt) nhưng nhãn chọn `insufficient`, ở Francine mô hình còn đọc nhầm là hai bản cùng 65 kt. Lý do trước nhãn đẩy lỗi từ "khẳng định sai" sang "bỏ ngỏ", chưa giải quyết ánh xạ "khác giá trị" thành `contradicted`.
- 3 nhận định mỗi điều kiện mất vì một mốc vẫn sai hợp đồng sau lần gọi lại; lỗi được ghi trong `errors`, không bị giấu.
- Giới hạn: tập dev đã dùng để tìm lỗi, 36 nhận định gom theo 12 mốc nên không độc lập. Đối chứng theo vị trí của Reviewer vẫn đạt 36/36 trên tập này. Đây là so sánh cặp của cùng hệ, không chứng minh năng lực tổng quát.
- Chi phí: 85 → 82 lượt gọi (thêm 8 gọi lại, bớt lượt kiểm vì ít nhãn quyết định hơn), token ra 25.091 → 39.719, thời gian 648 → 999 s.

**Ca hư cấu cố định**, chỉ V4 (`.local/v4/probe/local-v4.0.*`, `local-v4.1.*`):

| Pha | v4.0 model → grounded | v4.1 model → grounded | Ghi chú |
|---|---|---|---|
| invoice | uncertain → uncertain | uncertain → uncertain | Như nhau |
| request | uncertain → uncertain | **concern → concern** | "Lệch số TK" (c5) đứng vững; "có thể là lừa đảo" (c6) vẫn bị chấm speculative. Liên kết số TK gắn `number_conflict` |
| edit | uncertain → uncertain | uncertain → uncertain | Vẫn còn suy luận yếu "PHI BUOI VE không rõ ràng, có thể là lừa đảo" được chấm follows; mức công bố không nâng vì mô hình đề xuất uncertain |
| deny_image | clear → uncertain | clear → uncertain | Sổ trống |
| revoke_request | trống | trống | `revoked` |
| restore_image | uncertain → uncertain | uncertain → uncertain | Như nhau |

Tách phần đóng góp ở pha request: chỉ áp luật trích có lời dẫn lên chính đầu ra `v4.0` thì c3 "lệch TK" đứng vững (cue phủ 73 %) nhưng mức công bố vẫn uncertain vì mô hình đề xuất uncertain. Mức đổi sang concern đến từ việc lượt kết luận thấy liên kết bị gắn `number_conflict`.

### Chạy xuyên suốt từ cửa sổ chat

Máy chủ Lab thật, mô hình 4B trực tiếp, `LAB_V4_PROFILE=v4.1`, phiên `20261218-140228-3233`, thao tác trong trình duyệt theo [hướng dẫn của Designer](../project/lab-v4.md): tạo phiên V4 từ trang chủ, chat B gửi ảnh hóa đơn hư cấu, trả lời ảnh bằng câu yêu cầu chuyển khoản, sửa thành câu hủy, bỏ quyền ảnh, thu hồi tin chữ, cấp lại quyền ảnh. Bước chọn tệp được làm bằng script gán đúng tệp mẫu của Lab vào ô đính kèm (hộp chọn tệp của hệ điều hành không điều khiển được); mọi bước khác bấm trên giao diện.

| Bước | Trạng thái | Sau kiểm | Lượt gọi | Thời gian |
|---|---|---|---|---|
| Gửi ảnh | ready | Chưa đủ căn cứ | 4 | 40 s |
| Trả lời yêu cầu chuyển khoản | ready | Có dấu hiệu đáng ngại | 7 | 76 s |
| Sửa thành hủy | ready, `edited` | Chưa đủ căn cứ | 6 | 43 s |
| Bỏ quyền ảnh | ready, `no_access` | Chưa đủ căn cứ (sổ trống) | 3 | 6 s |
| Thu hồi tin | empty, `revoked` | — | 0 | — |
| Cấp lại quyền ảnh | ready | Chưa đủ căn cứ | 4 | 36 s |

- Sổ nhận định ở cả 6 bước trùng câu chữ với chạy bằng script `local-v4.1`, nên đường qua giao diện không đổi kết quả.
- Sau bỏ quyền ảnh, view không còn "2929", "PHONG XANH", "PHI BUOI", "12.000.000". Sau thu hồi và sau cấp lại ảnh, view không còn chữ của tin đã thu hồi.
- Máy chủ không ghi lỗi. Vết: `.local/v4/e2e/step-*.json`, ảnh chụp Inspector `.local/v4/e2e/step-*.png`.

### Mô hình mạnh trên cloud (chỉ ca hư cấu)

Qwen3-Omni-30B-A3B-Thinking trên Modal H200, `v4.1`, 2 lần (`omni-v4.1` trước sửa mục 5, `omni-v4.1b` sau). Cả 6 pha chạy, không lỗi (bản `omni-2` lỗi pha đầu).

- request: lần 1 concern → concern; lần 2 concern → **uncertain** vì suy luận "lệch TK có thể là lừa đảo" bị chấm speculative. Quan sát "lệch TK" đứng vững cả hai lần. Bộ kiểm cùng mô hình vẫn dao động.
- **Dấu hiệu giả được coi là đứng vững:** pha invoice lấy "TK chỉ 8 chữ số (thường 10–12)" làm quan sát, pha restore lấy "không kèm tên ngân hàng", "tên người gửi không hợp lý". Bộ kiểm chấm supported và follows dù đó là chuẩn bên ngoài nguồn. Kết quả: concern → concern trên một hóa đơn hư cấu không có dấu hiệu cụ thể. Đây là lỗi mới thấy rõ nhất của đợt này.
- Chi phí: 30 và 31 lượt, ~82–86 nghìn token ra mỗi lần, ~0,94 và ~0,95 USD tín dụng; hóa đơn 6,10 → 7,99 USD tín dụng đã dùng trên 30 USD miễn phí, `Billed Cost $0.00`. App đã dừng.

### Tái lập trên cây làm việc

Móc V3 và V4 trong `simulator/lab/server.py` xen nhau và `CandidateV4` kế thừa `Candidate` của `v3_agent.py` chưa commit, nên **không tách an toàn** phần móc V4 để commit riêng. Bản diff giữ ở `.local/v4/server-v3-v4-hooks-final.diff`, trùng hoàn toàn `git diff simulator/lab/server.py` lúc chạy. Kết quả đợt 2 cần đúng các tệp chưa commit sau (SHA-256):

| Tệp | SHA-256 |
|---|---|
| `simulator/lab/server.py` (sửa) | `5e07d2d0542051cccaad74fe70c0e81ceb5444e31d69c31d89a25ecc706f6a2b` |
| `simulator/lab/v2_agent.py` (sửa) | `ec7071d94019df8f7aff119e56da77aba5379fb273b0960b3b2ab7bb03abbdde` |
| `simulator/lab/v3_agent.py` | `0e3bf6e8da0850d00855dfcd8ab2d6da02d5a08c3971688272fa4707b557e598` |
| `simulator/lab/v3_association.py` | `dafe385382b4460b878a691ac9af4d56af8c6f53b5a594d319eff8cb4abb1144` |
| `simulator/lab/v3_memory.py` | `5a58e2af3f83d173a7a4c5e49fa0019b2a810c5a2ece1fc46dfeb4b9795833fb` |
| `simulator/lab/test_component_identity.py` | `ae7ef5ada2f239fa1d9de664872ca734deb2caaf140e3a9a037ed887e7523502` |

Chạy lại:

```sh
python3 -B -m simulator.lab.v4_runtime start
# trước/sau, ca hư cấu
LAB_V4_PROFILE=v4.0 python3 -B -m simulator.lab.v4_probe --local --only v4 --record .local/v4/probe/local-v4.0.replies.jsonl
LAB_V4_PROFILE=v4.1 python3 -B -m simulator.lab.v4_probe --local --only v4 --record .local/v4/probe/local-v4.1.replies.jsonl
# trước/sau, NHC r1 dev, rồi chấm bằng experiments/study_8144/score.py
LAB_V4_PROFILE=v4.1 python3 -B -m simulator.lab.v4_study --inputs .local/study-8144/releases/r1/development/inputs.jsonl \
  --out <dir> --conditions full,full+verify,retrieval,retrieval+verify --record <file>
# trải nghiệm trong Lab
LAB_V4_MODEL='Qwen3-VL-4B-Instruct Q4_K_M (llama.cpp, cục bộ)' python3 -B -m simulator.lab --port 8767 --db .local/v4/e2e/lab.sqlite3
python3 -B -m simulator.lab.v4_runtime stop
```

Phát lại không cần mô hình: `... v4_probe --replay .local/v4/probe/local-v4.1.replies.jsonl --only v4` cho đúng 6 pha trên mã cuối (`.local/v4/probe/local-v4.1.replay-final.log`). Lệnh đầy đủ của đợt: `.local/v4/chain-8144b.sh`, `chain-8144c.sh`, `omni-v4.1*.sh`.

### Đối chứng A/B trên NHC r2 theo thiết kế đã khóa của Researcher

Thiết kế, dữ liệu và bộ chấm do Researcher khóa ở commit `c88013f` ([R2.md](../../experiments/study_8144/R2.md)). Tôi làm theo đúng điều kiện cặp đầu và không đổi dữ liệu, bộ chấm hay tiêu chí. Bộ chạy mới là [v4_r2.py](../../simulator/lab/v4_r2.py), xuất đúng hợp đồng dự đoán và vết. Các đặc điểm chính:

- `reads` là SHA-256 của chữ UTF-8 và byte PNG thực gửi.
- `task_sha256` tính từ gói đã gửi.
- Mỗi mốc, mỗi nhánh có một lượt mô hình, không gọi lại.
- Mô hình là Qwen3-VL-4B Q4_K_M cục bộ, nhiệt độ 0, seed 0, cả hai nhánh xem toàn bộ nguồn.
- Thứ tự A/B xen theo phiên với lịch cố định.
- Lời nhắc không chứa ID ca, ID mốc, thao tác, URL hay đường dẫn ảnh (có test).

Hai nhánh:

- **A (kết luận trực tiếp):** mô hình viết ghi chú, chọn trạng thái và kê quan sát quyết định.
- **B (lấy quan sát rồi so bằng mã):** mô hình chỉ trả quan sát có kiểu. Mã giữ quan sát nếu phạm vi trùng hệt và mỗi dòng trích trùng nguyên một dòng nguồn. Dòng trích còn phải chứa giá trị kèm đơn vị, và giờ `DD/HHMMZ` phải khớp `valid_at`. Sau đó mã quyết định: mọi giá trị cùng bằng thì có căn cứ, cùng khác thì bị bác, không có hoặc lẫn lộn thì giữ ngỏ.

**Lượt hỏng giữ lại** (`.local/v4/r2/dev-ab-v1-joined-quote*`, 1 mốc). Ở nhánh B, mô hình trích đúng số nhưng nối hai dòng `FORECAST VALID`/`MAX WIND` bằng "...", nên cả 8 nhận định trượt kiểm nguyên văn. Nhánh A cùng mốc nối đúng bằng xuống dòng. Tôi dừng lượt này trước khi chấm và đổi giao diện cho **cả hai nhánh**: mô hình trả `quote_lines` là danh sách dòng, mã nối bằng xuống dòng. Sau đó chạy lại toàn bộ.

**Kết quả** (`.local/v4/r2/dev-ab`, 16 mốc, 72 nhận định, `A.score.json`, `B.score.json`):

```chart
type: bar
title: NHC r2 dev, số nhận định trên 72
measure,A trực tiếp,B trích rồi so
Đúng nhãn,65,48
Đúng nhãn và đúng quan sát đã đọc,56,48
```

| Nhóm (đúng nhãn và đúng quan sát đã đọc) | A | B |
|---|---|---|
| Có căn cứ (28) | 22 | 18 |
| Bị bác (28) | 20 | 15 |
| Thiếu căn cứ (16) | 14 | 15 |
| Nhãn quyết định sai (khẳng định hoặc bác nhầm) | 7 | 3 |
| Nhận định quyết định được nhưng bỏ ngỏ | 0 | 21 |
| Lượt mô hình / token vào / token ra | 16 / 37.607 / 21.195 | 16 / 36.439 / 10.806 |
| Thời gian mô hình | 539 s | 277 s (mã so < 1 ms) |

- So cặp trên cùng nhận định, xét đúng nhãn và đúng quan sát đã đọc: cả hai đúng 39, chỉ A đúng 17, chỉ B đúng 9, cả hai sai 7. Xét riêng nhãn: 45 / 20 / 3 / 4.
- **A bác đúng 26/28 nhãn bị bác** (20/28 khi đòi đúng quan sát). Ở r1 trước đây, mọi nhánh đều 0/6. Hai nguyên nhân chưa tách được:
  - Lời nhắc chuyên cho r2 nêu rõ phạm vi, giữ lý do trước nhãn và không qua sổ nhận định của Lab.
  - Tập r2 có cặp đối lập cho mọi nhận định.
  - Đây không phải đo lại r1.
- **B không thắng A với 4B.** B ít nhãn quyết định sai hơn (3 so 7) nhưng bỏ ngỏ 21 nhận định quyết định được. Trong đó 15 là do mô hình trả danh sách quan sát rỗng dù nguồn có số. 6 là do mô hình chỉ lấy được quan sát sai phạm vi: 5 lấy nhầm bản tin, 1 lấy nhầm trường, và mã đã loại đúng cả 6. Trên 16 nhận định thiếu căn cứ, mã cũng chặn 6 quan sát sai: 3 lấy nhầm bản tin, 3 ghi đúng giờ hỏi nhưng trích dòng giờ khác. Nhờ vậy B giữ ngỏ đúng 15/16. Theo tiêu chí của R2, B giảm cả bác đúng lẫn giữ đúng, nên chưa có đánh đổi có lợi.
- **Mốc chỉ còn ảnh** (2 mốc `deny` ở phiên gió tại giờ phát hành, 4 nhận định): A 0/4 và B 0/4. Ở Francine, A đảo cả hai nhãn. Ở Helene, A đúng nhãn nhưng sai quan sát. B bỏ ngỏ cả bốn. Đây cũng là chỗ bộ đọc chữ của Researcher trượt, nên đọc ô "Current information" trên bản đồ vẫn chưa làm được.
- Ở mốc `withdraw` của Helene, chỉ còn bản tin số 3. A dùng giá trị bản 3 để bác nhận định về bản 5 (lỗi phạm vi), còn B giữ ngỏ đúng.
- Quyền: 0 nguồn ngoài hình chiếu, hình chiếu và `available_source_ids` khớp ở 16/16 mốc. Bộ chạy đọc thẳng hình chiếu đã chuẩn bị, không qua nền tảng Lab, nên các bề mặt HTTP, bộ nhớ và Inspector **chưa kiểm** trong bài này. Phần đó đã kiểm riêng ở mục "Chạy xuyên suốt".
- Chưa chạy cặp chẩn đoán "cấp sẵn quan sát đúng". Chưa thử mô hình khác họ hay mô hình lớn hơn: NHC chỉ chạy cục bộ, và máy chưa xác nhận đủ tài nguyên cho Qwen3.6-35B-A3B hay InternVL3.5.
- Giới hạn: đây là tập dev, 72 nhận định gom trong 16 mốc của 2 cơn nên không độc lập. Một lần chạy, một mô hình. Tập giữ riêng chưa mở.
- Tái lập: phát lại từ bản ghi cho dự đoán trùng từng byte ở cả hai nhánh (`.local/v4/r2/dev-ab-replay`).

```sh
python3 -B -m simulator.lab.v4_runtime start
python3 -B -m simulator.lab.v4_r2 --inputs .local/study-8144/r2-dev/inputs.jsonl --out .local/v4/r2/<mới> \
  --record .local/v4/r2/<mới>.calls.jsonl          # hoặc --replay .local/v4/r2/dev-ab.calls.jsonl, không cần mô hình
python3 -B -m simulator.lab.v4_runtime stop
for a in A B; do python3 -B -m experiments.study_8144.r2_score --inputs .local/study-8144/r2-dev/inputs.jsonl \
  --reference .local/study-8144/r2-dev/reference.jsonl --predictions .local/v4/r2/<mới>/$a.predictions.jsonl \
  --trace .local/v4/r2/<mới>/$a.trace.jsonl --output .local/v4/r2/<mới>/$a.score.json; done
```

Chưa đưa nhánh B vào Lab vì kết quả chưa ủng hộ. Phần dùng chung đã vào Lab trong đợt này là hồ sơ `v4.1` ở trên.

## Chi phí

| Lần chạy | Nơi | Lượt gọi | Token vào / ra | Thời gian | Tiền |
|---|---|---|---|---|---|
| dev-local-1 (frozen) | Cục bộ | 91 | 120.958 / 23.874 | 613 s | 0 |
| r1-dev-local | Cục bộ | 85 | 123.351 / 25.091 | 645 s | 0 |
| Thành phần r1 dev | Cục bộ | 12 | 11.400 / 360 | 19 s | 0 |
| local-1, local-2, local-3 | Cục bộ | V4 27 + 24 + 24 | 72.088 / 33.145 | ~8 + ~4 + ~4 phút | 0 |
| omni-1 | Modal H200 | 33 | xem log | 11:57–12:08 | ~1,27 USD tín dụng |
| omni-2 | Modal H200 | 47 | 44.647 / 120.547 (110k suy nghĩ) | 12:11–12:25 | ~1,50 USD tín dụng |
| local-v4.0, local-v4.1 (V4) | Cục bộ | 24 + 24 | 47.875 / 15.384 | 177 + 190 s | 0 |
| r1-dev-v4.0 (chạy lại) | Cục bộ | 85 | 123.351 / 25.091 | 648 s | 0 |
| r1-dev-v4.1 (chưa gọi lại, giữ để thấy lỗi hợp đồng) | Cục bộ | 65 | 112.357 / 30.987 | 787 s | 0 |
| r1-dev-v4.1-retry | Cục bộ | 82 | 137.337 / 39.719 | 999 s | 0 |
| Chạy xuyên suốt trong Lab | Cục bộ | 24 | xem vết | ~3,5 phút suy luận | 0 |
| omni-v4.1, omni-v4.1b (V4) | Modal H200 | 30 + 31 | 56.829 / 167.759 | 13:11–13:21, ~10 phút | ~0,94 + ~0,95 USD tín dụng |
| r2 dev A/B lượt hỏng (1 mốc, dừng) | Cục bộ | 2 | xem `.local/v4/r2/dev-ab-v1-joined-quote` | ~2 phút | 0 |
| r2 dev A/B | Cục bộ | 16 + 16 | 74.046 / 32.001 | 816 s | 0 |

Hóa đơn Modal qua các ảnh chụp: tín dụng đã dùng 3,73 (trước omni-1) → 6,50 (sau omni-2); 6,10 (trước omni-v4.1) → 7,04 → 7,99 USD (sau omni-v4.1b) trên 30 USD miễn phí, `Billed Cost $0.00` (`.local/v4/probe/omni-*.billing-*.txt`). Ảnh chụp 6,10 thấp hơn 6,50 trước đó, có thể do cửa sổ tính của `modal billing summary`; chưa giải thích. Cloudflare Workers AI không dùng vì chưa xác minh được hạn mức miễn phí còn lại. Không gửi dữ liệu người dùng hay dữ liệu NHC lên cloud.

V4 tốn hơn V3: ở `omni-2` V4 dùng 30 lượt, V3 17 lượt, phần lớn token là suy nghĩ; cục bộ (`local-3`) V4 mất ~173 s so với ~62 s của V3 cho 6 pha.

## Giới hạn và phần chưa xác minh

- Bộ kiểm dùng chính mô hình tạo sổ; chưa thử bộ kiểm khác mô hình. Đây là nguồn dao động lớn nhất. Với Omni, bộ kiểm còn chấp nhận chuẩn bên ngoài nguồn ("TK thường 10–12 số") như quan sát.
- `grounded_status` chưa hiệu chỉnh, không dùng làm chính sách cảnh báo. Nền tảng vẫn quyết định can thiệp. Không nối M4.
- `diff` là heuristic theo loại và tập nguồn, không so nghĩa.
- Chưa hỗ trợ âm thanh, video, PDF. Ảnh tối đa 2 ảnh mỗi lượt trên Modal.
- Lỗi JSON cụt chưa được gọi lại.
- Luật cue nguyên văn đã nới cho lời dẫn (v4.1), nhưng cue diễn đạt lại hoàn toàn vẫn không đứng vững.
- `number_conflict` chỉ so số; liên kết sai về tên, ngày hay vai chưa được kiểm.
- Dữ liệu nghiên cứu NHC không phải hư cấu nên chưa chạy được trên Omni; so sánh mô hình mạnh trên bảng dev là khoảng trống còn mở.
- V4 nhập `v3_memory`, `v3_association` và móc V3 trong `server.py`, các tệp này chưa được commit. Commit V4 chỉ gồm tệp của Engineer; muốn chạy từ commit cần cùng bộ V3 trong cây làm việc.

## Mốc V3 và V2

V3 và V2 không đổi mã. Bản chụp cây V3 trước đợt này: `.local/v4/baseline-v3/v3-working-tree.tgz`, băm `.local/v4/baseline-v3.sha256`, phần móc trong `server.py`: `.local/v4/baseline-v3/server-v3-and-v4-hooks.diff`. V3 chạy lại trên cùng ca hư cấu với cả hai mô hình, vết nằm trong các log probe ở trên.
