# Bộ ca hư cấu cho EXP-002

Theo [kế hoạch EXP-002](../../../docs/experiments/EXP-002-hybrid-retrieval/plan.md). Toàn bộ ca là phiếu, sổ và biên mục tiếng Việt viết cho vật phẩm tưởng tượng. Mã `FICT-…` và đơn vị “hạt mô phỏng” chỉ dùng trong bộ thử.

## Files and access

| File | Contents | Use |
|---|---|---|
| `dev/cases.jsonl` | Observations for 40 development cases | Prototype and tune |
| `dev/labels.jsonl` | Labels, scoring slices, and distractors for 40 cases | Check the development split |
| `test/cases.jsonl` | Observations for 120 scoring cases | Run after freezing parameters and reviewing the plan |
| `test/labels.jsonl` | Frozen labels and scoring slices for 120 cases | Read only in the scorer during scoring |

JSON Lines files are UTF-8 with one object per line. Join the two files on `case_id`. Retrieval and verification receive observations available at the query tick. Keep label rows, family IDs, template IDs, slice tags, row order, and no-answer reasons out of the retriever and verifier. Read this README and `dev/` to build the prototype. Keep `test/` separate to preserve blinding as specified in section 4 of the plan.

## Observation input format

| Key | Meaning |
|---|---|
| `case_id` | Join key for the runner. |
| `query.text`, `query.tick`, `query.access_scope` | Question, query tick, and access scope. Typed keys are extracted only from observed content. |
| `passages[]` | Each item has `document_id`, `passage_id`, `version_id`, `access_scope`, `source_kind`, `received_tick`, `effective_from_tick`, and `text`. Passage IDs are stable across edits. Passage boundaries are given for each case. |
| `changes[]` | A notice has `kind` (`superseded` or `expired`), `document_id`, `version_id`, `effective_tick`, and `received_tick`. An expiry notice can arrive before it takes effect. |

Deliver only passages in the same `access_scope` with `received_tick ≤ query.tick` when their `effective_from_tick` has arrived. Deliver same-scope notices when `received_tick ≤ query.tick`, including notices about future expiries. A version is known to be invalid when the invalidation notice has arrived and `effective_tick ≤ query.tick`. Apply this rule to all three branches. The scorer still needs the output trace to detect stale versions returned by the index. A distractor in the wrong **business scope** can be in the same **read access scope**. Business scope, value, and role are in the text. `source_kind` identifies a signed register (`signed_register`), draft (`draft`), single-transaction receipt (`receipt`), or note (`transaction_note`). Validity still depends on the context of the item queried.

## Label format and split

| Key | Meaning |
|---|---|
| `case_id`, `family_id`, `template_id` | Join key and grouping keys for the protocol. A family's four variants share a document template and belong to the same split. |
| `key_status`, `lexical_overlap`, `scenario_kind` | `present/missing` × `high/low`, and `revision/expiry/late_notice/ordinary`. |
| `lexical_anchor`, `lexical_overlap_counts` | The target passage's three-part ID for checking the design, and the overlap count over the query word count. An unanswerable case uses a reference passage for the same item, which can lack a field or arrive after the query tick. |
| `status`, `gold[]`, `required_role`, `business_scope` | `answerable` or `no_answer`. `gold` is empty when no valid evidence is observable. Each correct entry has `document_id`, `passage_id`, `version_id`, `role`, `value`, `valid_from_tick`, `valid_until_tick`, and `received_tick`. Validity is a half-open interval. `null` means no end tick in the case. |
| `no_answer_reason` | `null` if answerable. `not_yet_observed` if the correct version has not arrived. `no_observed_valid_recipient` if the available records do not establish the right recipient for the item and scope. |
| `confusable` | `similar_copy`, `same_amount`, `similar_scope`, and `wrong_role`, each with a three-part distractor passage ID. |
| `stale_known[]`, `stale_unobserved[]` | Old versions invalidated at the source. Each entry has a three-part ID, `role`, `value`, `valid_from_tick`, `valid_until_tick`, and `invalidation_received_tick`. Only `stale_known` counts toward the plan's stale-version leakage metric. |

Họ ca dùng ngữ cảnh, giọng văn và mẫu tài liệu viết riêng. Bốn biến thể là bốn ca độc lập về luồng nhưng có chung họ. Hai tập dùng bố cục và họ khác nhau, cùng từ vựng trường để so nhánh có kiểu trên một quy ước đọc chung. Biến thể có khóa ghi mã giả ở vai trò bên nhận trong câu hỏi. Biến thể thiếu khóa giữ thông tin mô tả và có thể ghi mã ở vai trò đơn vị phát hành. Trùng từ đo bằng tỷ lệ từ phân biệt của câu hỏi có mặt trong đoạn tham chiếu sau khi hạ chữ, bỏ mã `FICT-…` và chữ số, tách chuỗi chữ Unicode. Cao từ 0,65 trở lên. Thấp từ 0,40 trở xuống. Đây là phép kiểm bề mặt có thể lặp lại, chưa phải phân loại độ khó của E5 hay BM25.

| Khóa đúng vai trò | Trùng từ | Ca phát triển | Ca chấm |
|---|---|---:|---:|
| Có | Cao | 10 (2 không có đáp án) | 30 (6 không có đáp án) |
| Có | Thấp | 10 (2 không có đáp án) | 30 (6 không có đáp án) |
| Thiếu | Cao | 10 (2 không có đáp án) | 30 (6 không có đáp án) |
| Thiếu | Thấp | 10 (2 không có đáp án) | 30 (6 không có đáp án) |

Tập phát triển có 10 họ, tập chấm có 30 họ. Ở mỗi tập, bốn loại tình huống (bản sửa, hết hạn, thông báo đến muộn, thông thường) có tổng số ca bằng nhau. Ca thông thường là đối chiếu hồ sơ trong tác vụ hư cấu, có thể có căn cứ hợp lệ để truy xuất. Mỗi ca có đoạn nhiễu về bên nhận, số tiền, phạm vi và vai trò, cùng một đoạn ngoài quyền. Đã kiểm số lượng, họ và mẫu tách giữa hai tập, mốc hiệu lực, nhãn theo tiền tố và hơn 10 ứng viên còn được xét tại mốc hỏi. Kiểm này dùng dữ liệu tĩnh, chưa chạy bất kỳ nhánh truy xuất nào.

Với ca không có đáp án, lát trùng từ mô tả cặp truy vấn và đoạn tham chiếu đã chốt, còn recall chỉ có mẫu số khi `gold` khác rỗng. Báo đề xuất sai trên các ca `no_answer`. Khi lượng hóa bất định, bốn ca cùng họ có chung nội dung nền, nên dùng họ làm đơn vị lấy mẫu theo cặp. [Căn cứ kỹ thuật và cách cân bằng](../../../docs/topics/representation/exp002-technical-options.md#thiên-lệch-cần-chặn-từ-thiết-kế).
