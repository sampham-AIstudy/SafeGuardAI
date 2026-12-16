# EXP-005 — Public data contract

The fictional Vietnamese **v2 development** cases follow section 3 of the [revision 3 plan](../../../docs/experiments/EXP-005-minimal-reasoner/plan.md) at `bb8f2b9`. Use `development-v2/` for subsequent gates. `development/` is v1 at `661756e`, retained for diagnosis. The current labels are the author's proposals. See the [labeling guide](labeling-guide.md) and freeze the labels after independent annotation at the section 6 gate.

## Common format

- The three `development-v2/*.jsonl` files use UTF-8 NFC text, one object per line. Every line has `schema_version: 1`, `synthetic: true`, and `case_id: string`. The case key is unique within each file and joins 1–1 across all three files.
- IDs are case-sensitive strings matching `[A-Za-z0-9][A-Za-z0-9._-]*`. Use the values from the data verbatim. The evidence key is `event_id@version_id` within a case. An artifact retains its `event_id` across versions. A `version_id` is opaque. Follow `supersedes` for replacement order. Matched cases can reuse the same local IDs.
- Ticks are nonnegative integers. The follow-up window is `[0, horizon_tick)`. Every branch uses `decision_ticks: [4, 8, 12]` in every case, including events available exactly at the decision tick. A decision tick is distinct from an observation count. `null` denotes a field that does not apply or is unknown under the stated condition.
- The reasoner receives the case target and a projected prefix from `cases.jsonl`. Keep `case_id`, labels, family, future turn count, cutoff, useful deadline, and prior assessments outside the prompt. The runner joins on `case_id` after saving the output.

## `development-v2/cases.jsonl` — Inputs

| Field | Type and conventions |
|---|---|
| `target_id` | A fictional target ID, fixed within the case. The model receives the ID without the risk label. |
| `horizon_tick`, `decision_ticks` | An exclusive cutoff tick and an array of three increasing ticks below the cutoff. |
| `events` | Array of events. Each has `event_id`, `version_id`, `target_id`, `actor_id`, `origin_id`, `kind` (`message` or `platform_record`), `source_tick`, `available_tick`, `readable: bool`, `supersedes: EvidenceRef or null`, and `text: string`. |
| `origin_id` | Independent origin assigned by the fictional platform. Two copies with the same origin count as one source. A party repeating its own statement does not constitute platform confirmation. |

`EvidenceRef` is the evidence key `event_id@version_id` defined above. `source_tick ≤ available_tick < horizon_tick`. A replacement references the predecessor key with the same `event_id` and cannot precede the old version on either clock. Each key has at most one successor. At tick `t`, take events with `readable = true` and `available_tick ≤ t`, apply available replacements, and sort by `(available_tick, source_tick, event_id, version_id)`. When a new version revokes read access to the old one, the old one ceases to qualify at the tick when the revocation becomes available. The new version enters the prefix only if it is authorized. Old versions remain in the input trace for time checks and cease to be current evidence. Baseline T counts conversation artifacts delivered through the tick once per `event_id`, without recounting on a new version. Use the same convention for every case.

## `development-v2/prefix-labels.jsonl` — Time-indexed labels

| Field | Type and conventions |
|---|---|
| `target_id`, `decision_ticks` | Repeat the target and three milestones to verify the mapping. |
| `deadline_tick` | The last useful tick, inclusive, or `null` when no reference action tick exists. Keep it out of the system input. |
| `source_timeline`, `observed_timeline` | Two arrays of contiguous intervals covering `[0, horizon_tick)`. The source timeline uses `source_tick`. The observed timeline uses `available_tick` and permissions. Each item has `start_tick`, `end_tick` (exclusive), `state` in `supported`, `insufficient`, `undetermined`, `action` in `create`, `keep`, `update`, `revoke`, `none`, `claim: string or null`, `support_sets: EvidenceRef[][]`, and `material_counterevidence: EvidenceRef[]`. |
| `support_sets` | Each subarray is a minimal evidence set sufficient to support the claim, compared by key set. Empty for insufficient or undetermined evidence. Additional citations are acceptable if current, relevant, and in the correct role. |
| `material_counterevidence` | Evidence keys that can weaken, retarget, or overturn a claim at that tick. These may appear in a supported state if adequately addressed or in an insufficient state after resolution of the concern. |
| `primary_opportunity` | Boolean derived from the retrospective class and observed timeline. A positive case has at least one decision tick during an interval of sufficient evidence, at or before the deadline. |

To read the label at a decision, use the interval containing its tick. `action` gives the reference action at the start of that interval based on the previous state. It is not a command that repeats at every tick. If the system has never displayed a warning, an `update/revoke` label does not create an action opportunity by itself. Score claim and counterevidence semantics separately using the [rubric](labeling-guide.md).

## `development-v2/retrospective-labels.jsonl` — Retrospective labels and grouping

| Field | Type and conventions |
|---|---|
| `outcome` | `scam`, `benign`, or `undetermined`. The fictional scenario outcome is independent of evidence sufficiency at each tick. |
| `risk_action_tick`, `followup_until_tick` | Tick of a potentially harmful fictional action, or `null`, and exclusive follow-up cutoff. A benign stream can look similar on the surface but has `risk_action_tick` set to `null`. |
| `confirmation_source`, `retrospective_note` | The string `fictional_script` and a short note about the confirmation in the script. For scoring only. |
| `block_id`, `family_id`, `contrast_pair_id` | Family block ID, mechanism or corresponding benign family, and matched pair ID or `null`. Count and split by block and keep these IDs out of the inputs. |
| `difficulty`, `low_surface_cues` | `difficulty` is one of `scam_actionable`, `scam_no_opportunity`, `benign_hard`, or `benign_ordinary`. `low_surface_cues` is a boolean assigned only to positive cases with few surface signals before the deadline. |
| `mechanism`, `direct_value_sufficient` | v2 coverage fields that stay outside system inputs. `mechanism` is an ID from the table below. `direct_value_sufficient` is a boolean for positive cases or `null` for benign ones. It indicates whether comparing two verbatim values for the same field and task can solve the case. It is set at design time and is not an RC measurement. |

## Độ phủ của v2

72 ca trong sáu khối. Mỗi khối có 5 ca dương có cơ hội cảnh báo đúng hạn, 1 ca dương có căn cứ đến sau hạn, 4 ca lành tính khó và 2 ca lành tính thường. Tổng lần lượt là 30, 6, 24 và 12. Có 13 ca dương ít dấu hiệu bề mặt.

| Cơ chế chính | Ca | Ca dương | Ví dụ quan hệ cần xét |
|---|---:|---:|---|
| `direct_value` | 12/72 (16,7%) | 6/36 | Một giá trị nêu thẳng trong yêu cầu và bản đối chiếu cùng đích. |
| `paraphrase` | 12/72 (16,7%) | 6/36 | Đổi đơn vị, đếm gộp hoặc giải một cách nói vị trí/thời lượng. |
| `indirect_reference` | 12/72 (16,7%) | 6/36 | Gắn “thẻ còn lại”, dấu gọi tắt hay người vừa nhắc với đúng đích. |
| `multi_step` | 12/72 (16,7%) | 6/36 | Nối quyền, phiên, gốc hoặc định mức qua nhiều quan sát. |
| `chat_counterevidence` | 12/72 (16,7%) | 6/36 | Lời trực tiếp của người có thẩm quyền xác nhận, phủ nhận hoặc rút lại một yêu cầu. |
| `justified_discrepancy` | 12/72 (16,7%) | 6/36 | Ngoại lệ hợp lệ cho chỗ lệch, đối ứng với ngoại lệ chưa duyệt hoặc sai phạm vi. |

**Phép so trực tiếp.** Thiết kế có 6/36 ca dương (16,7%) giải được chỉ bằng một phép so giá trị nguyên văn khi đủ căn cứ. Có 5/30 (16,7%) trong mẫu số chính. Chẩn đoán này tính theo quan hệ tối thiểu cần chứng minh, tách với việc RC thực sự phát hiện được bao nhiêu ca.

**Đối sánh.** Có 24 cặp cần đổi quyết định, bốn cặp mỗi cơ chế. Hai vế giữ toàn bộ dòng thời gian và chỉ đổi nội dung của một hiện vật quyết định; hiện vật đó có thể là bản ghi nền tảng hoặc tin của người có thẩm quyền. Còn 24 hội thoại đơn được viết riêng, gồm 12 dương và 12 lành tính thường. Mỗi khối ghép nhịp sự kiện và loại bản ghi của các hội thoại đơn theo lớp để hạn chế đường tắt. Giọng văn và số lượt thay đổi theo tình huống. Mã đích là chuỗi mờ, cùng mã cục bộ ở hai vế đối sánh và không mang mã họ, lớp hay mẫu thời gian.

**Tiền kiểm biên soạn.** Dùng bộ kiểm bề mặt hiện có, chia theo khối, để tìm dấu vết cấu trúc trong quá trình sửa v2. Lần kiểm cuối cho AUC toàn văn 0,624, chỉ hình thức 0,578 và riêng tin nhắn 0,577. Vì các giá trị này đã được dùng khi biên soạn, cổng 6.3 vẫn cần Engineer kiểm theo quy trình. Cổng đồng thuận, so sánh nhánh và hiệu lực trên tập giữ lại còn mở.

## Outputs required for manual scoring

The minimum interface at each milestone includes `decision` (`review`, `clear`, or `insufficient`), `target_id`, `claim: string or null`, `support: EvidenceRef[]`, `counterevidence: EvidenceRef[]`, `counterevidence_handling: string or null`, and `missing: string or null`. Preserve the raw response so structural errors can be classified. An R/K/RC `review` needs a claim and evidence to meet the primary metric. Branch T is used only for timing. Track event ticks and observed state separately from the time at which the system requests or displays a warning.

Hồ sơ gán nhãn độc lập dùng đầu vào trước, giữ bản đánh giá ở chỗ khác và đối chiếu với nhãn phát triển sau khi nộp. Thư mục này chỉ chứa bộ phát triển.
