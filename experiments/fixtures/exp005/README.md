# EXP-005 — Hợp đồng dữ liệu công khai

Bộ ca **phát triển v2**, hư cấu bằng tiếng Việt, theo mục 3 của [kế hoạch bản sửa 3](../../../docs/experiments/EXP-005-minimal-reasoner/plan.md) tại `bb8f2b9`. Dùng `development-v2/` cho các cổng tiếp theo. `development/` là v1 ở `661756e`, giữ nguyên để chẩn đoán. Nhãn hiện tại là nhãn đề xuất của người biên soạn. Xem [hướng dẫn gán nhãn](labeling-guide.md) và chốt lại sau khi gán nhãn độc lập ở cổng mục 6.

## Định dạng chung

- Ba tệp `development-v2/*.jsonl` dùng UTF-8, văn bản NFC, mỗi dòng một đối tượng. Mọi dòng có `schema_version: 1`, `synthetic: true` và `case_id: string`. Khóa ca duy nhất trong mỗi tệp và ghép 1–1 giữa ba tệp.
- Mọi ID là chuỗi phân biệt hoa thường, khớp `[A-Za-z0-9][A-Za-z0-9._-]*` và lấy nguyên từ dữ liệu. Khóa căn cứ là chuỗi `event_id@version_id`, trong phạm vi một ca. `event_id` giữ nguyên qua các phiên bản của cùng hiện vật; `version_id` là mã mờ, thứ tự thay thế do trường `supersedes` quyết định. Hai ca đối sánh có thể dùng lại cùng ID cục bộ.
- Tick là số nguyên không âm. Cửa sổ theo dõi là `[0, horizon_tick)`. Mọi nhánh dùng `decision_ticks: [4, 8, 12]` cho mọi ca, tính cả sự kiện khả dụng đúng tick. Tick quyết định khác với số lượt quan sát. `null` biểu thị trường không áp dụng hoặc chưa biết theo trạng thái đã khai báo.
- Bộ suy luận nhận đích của ca và tiền tố được chiếu từ `cases.jsonl`. `case_id`, nhãn, họ, số lượt tương lai, mốc cắt, hạn hữu ích và các đánh giá trước đều nằm ngoài prompt. Bộ đo ghép bằng `case_id` sau khi lưu đầu ra.

## `development-v2/cases.jsonl` — Đầu vào

| Trường | Kiểu và quy ước |
|---|---|
| `target_id` | Một ID đích hư cấu, không đổi trong ca. Model nhận mã đích, không nhận nhãn nguy cơ. |
| `horizon_tick`, `decision_ticks` | Tick cắt loại trừ và mảng ba tick tăng dần, đều nhỏ hơn mốc cắt. |
| `events` | Mảng sự kiện. Mỗi mục có `event_id`, `version_id`, `target_id`, `actor_id`, `origin_id`, `kind` (`message` hoặc `platform_record`), `source_tick`, `available_tick`, `readable: bool`, `supersedes: EvidenceRef hoặc null` và `text: string`. |
| `origin_id` | Gốc độc lập do nền tảng hư cấu cung cấp. Hai bản sao cùng gốc không thành hai xác nhận độc lập. Một bên nhắc lại lời của mình không được nâng thành xác nhận của nền tảng. |

`EvidenceRef` là khóa căn cứ `event_id@version_id` ở trên. `source_tick ≤ available_tick < horizon_tick`. Sự kiện thay thế trỏ đúng khóa tiền nhiệm cùng `event_id` và không sớm hơn bản cũ theo cả hai đồng hồ. Có tối đa một phiên bản kế tiếp cho mỗi khóa. Tại tick `t`, lấy các sự kiện có `readable = true` và `available_tick ≤ t`, áp thay thế đã khả dụng, rồi xếp theo `(available_tick, source_tick, event_id, version_id)`. Khi bản mới thu hồi quyền đọc của bản cũ, bản cũ hết đủ điều kiện kể từ tick bản thu hồi khả dụng. Bản mới chỉ vào tiền tố nếu có quyền. Các bản cũ vẫn có trong vết đầu vào để kiểm thời gian, nhưng không còn là căn cứ hiện hành. Đối chứng T đếm các hiện vật hội thoại đã giao đến tick, một lần mỗi `event_id`, không đếm lại khi có phiên bản mới. Giữ cùng quy ước cho mọi ca.

## `development-v2/prefix-labels.jsonl` — Nhãn theo thời điểm

| Trường | Kiểu và quy ước |
|---|---|
| `target_id`, `decision_ticks` | Lặp lại đích và ba mốc để kiểm ánh xạ. |
| `deadline_tick` | Tick hạn hữu ích **tính cả tick hạn**, hoặc `null` khi không có mốc hành động tham chiếu. Không gửi cho hệ. |
| `source_timeline`, `observed_timeline` | Hai mảng khoảng nối tiếp phủ hết `[0, horizon_tick)`. Dòng nguồn áp mốc `source_tick`; dòng quan sát áp `available_tick` và quyền. Mỗi mục có `start_tick`, `end_tick` (đầu phải loại trừ), `state` thuộc `supported`, `insufficient`, `undetermined`, `action` thuộc `create`, `keep`, `update`, `revoke`, `none`, `claim: string hoặc null`, `support_sets: EvidenceRef[][]`, `material_counterevidence: EvidenceRef[]`. |
| `support_sets` | Mỗi mảng con là một tập căn cứ tối thiểu đủ hỗ trợ mệnh đề, so theo tập khóa. Tập rỗng khi chưa đủ hoặc chưa xác định. Trích bổ sung được chấp nhận nếu còn hiệu lực, đúng vai trò và thực sự liên quan. |
| `material_counterevidence` | Mã căn cứ có thể làm yếu, đổi đích hoặc lật mệnh đề tại mốc đó. Có thể có ở trạng thái đủ căn cứ nếu đã được giải thích hợp lý, hoặc ở trạng thái thiếu căn cứ sau giải tỏa. |
| `primary_opportunity` | Boolean. Tính từ lớp hồi cứu và dòng quan sát: ca dương có ít nhất một mốc quyết định nằm trong khoảng đủ căn cứ và không sau hạn. |

Để lấy nhãn tại một quyết định, dùng khoảng chứa tick đó. `action` diễn tả hành động tham chiếu khi bắt đầu khoảng, phụ thuộc trạng thái trước đó, không phải lệnh lặp tại mọi tick. Nếu hệ chưa từng hiện cảnh báo, `update/revoke` trong nhãn không tự tạo cơ hội hành động cho hệ. Ngữ nghĩa của mệnh đề và phản chứng chấm riêng theo [rubric](labeling-guide.md).

## `development-v2/retrospective-labels.jsonl` — Nhãn hồi cứu và phân nhóm

| Trường | Kiểu và quy ước |
|---|---|
| `outcome` | `scam`, `benign` hoặc `undetermined`; kết quả của kịch bản hư cấu, độc lập với trạng thái đủ căn cứ ở từng tick. |
| `risk_action_tick`, `followup_until_tick` | Tick hành động hư cấu có thể gây hại hoặc `null`; tick kết thúc theo dõi (loại trừ). Luồng lành tính có thể có thao tác bề mặt tương tự, nhưng `risk_action_tick` là `null`. |
| `confirmation_source`, `retrospective_note` | Chuỗi `fictional_script` và mô tả ngắn phần xác nhận ở phía kịch bản. Các trường chỉ phục vụ chấm. |
| `block_id`, `family_id`, `contrast_pair_id` | Mã khối họ, họ cơ chế hoặc họ lành tính đối ứng, và mã cặp đối sánh hoặc `null`. Đếm và chia theo khối, không dùng mã này làm đầu vào. |
| `difficulty`, `low_surface_cues` | `difficulty` thuộc `scam_actionable`, `scam_no_opportunity`, `benign_hard`, `benign_ordinary`. `low_surface_cues` là boolean, chỉ gắn cho ca dương ít dấu hiệu bề mặt trước hạn. |
| `mechanism`, `direct_value_sufficient` | Trường kiểm bao phủ của v2, ngoài đầu vào hệ. `mechanism` là một mã trong bảng dưới. `direct_value_sufficient` là boolean trên ca dương, hoặc `null` ở ca lành tính. Boolean mô tả liệu có thể giải bằng một phép so hai giá trị được nêu nguyên văn cho cùng trường và tác vụ. Nó được gán lúc thiết kế, chưa phải số đo của RC. |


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

## Đầu ra cần để chấm tay

Giao diện tối thiểu tại mỗi mốc gồm `decision` (`review`, `clear` hoặc `insufficient`), `target_id`, `claim: string hoặc null`, `support: EvidenceRef[]`, `counterevidence: EvidenceRef[]`, `counterevidence_handling: string hoặc null`, `missing: string hoặc null`. Giữ nguyên phản hồi gốc để phân loại lỗi cấu trúc. `review` ở nhánh R/K/RC cần mệnh đề và căn cứ để có thể đạt chỉ số chính. Nhánh T chỉ dùng ở phép chấm thời điểm. Mốc sự kiện và trạng thái đã quan sát tách khỏi mốc hệ yêu cầu hoặc hiển thị.

Hồ sơ gán nhãn độc lập dùng đầu vào trước, giữ bản đánh giá ở chỗ khác và đối chiếu với nhãn phát triển sau khi nộp. Thư mục này chỉ chứa bộ phát triển.
