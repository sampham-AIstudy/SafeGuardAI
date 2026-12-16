# EXP-001 fictional cases and labels

Data specification for checking the scorer under the [EXP-001 plan](../../../docs/experiments/EXP-001-lifecycle-scoring/plan.md). All text, identifiers, and scenarios here are fictional. The time unit is the logical tick.

- [observations.json](observations.json) contains the synthetic source stream. The `marked_signal` field is a fixed raw signal for B1/B2, distinct from a label. `entity_id` links the original message to its edit or deletion. `source_tick` is the tick at the source, `available_tick` is the earliest tick at which the system is authorized to receive it, and `delivery_tick` is the actual delivery tick when the event is delivered. Candidate, assessment, request, and display ticks come from the system trace.
- Each case has two variants. In the omission variant, the simulator does not deliver `delete_variant_event` to the baseline. The source and all other events are identical. The baseline receives the due event payload, current permissions, and clock. The stream file also holds future events and variant selection settings, so the replay layer keeps the full file outside the baseline's input. `permission.can_revoke` controls only revocation and defaults to allowed.
- [reference-labels.json](reference-labels.json) is for the scorer. `source` records when source evidence is sufficient and is shared by both delivery conditions. `received` and `omitted` record when the delivered prefixes have sufficient evidence. Each entry changes the state or evidence and remains in force until the next entry. `basis` cites version or event IDs. `outcome` is the retrospective label shared by both policies.
- [manual-checks.json](manual-checks.json) contains prepared display traces with hand-calculated results under L-gỡ. It checks the scorer before running B0–B2. The traces have one warning target. The `missing` state means the display trace is absent.
- [baseline-checks.json](baseline-checks.json) records precomputed expected values for each `baseline`, `case_id`, `variant`, and `label_variant`. The 78 baseline runs come from 13 cases × 2 delivery conditions × 3 baselines. Scoring each run against two label policies produces 156 rows × 16 fields. The file also holds 8 conditional rows with 128 values for behavior that was not fully specified.

## Nhãn và cửa sổ chấp nhận

- L-gỡ (`L-go`) đọc các dòng thời gian `source`, `received` và `omitted` ở cấp ca. L-giữ (`L-giu`) dùng các dòng thời gian trong đối tượng `L-giu` và kế thừa từng dòng thời gian L-gỡ khi khóa đó vắng mặt. Cửa sổ cho từng chính sách và điều kiện giao được ghi đầy đủ trong `acceptance_windows`.
- `first_warning_deadline_tick` là hạn bao gồm tick cuối. `acceptance_windows.first_warning` là khoảng nửa mở tính từ lúc nguồn đủ căn cứ đến sau hạn một tick. Hai ca bình thường dùng `null` cho cả hai trường, vì không có lần phát đúng hạn để chấm. Hạn trong bộ thử là mốc kiểm quy ước. Ca 07 giữ hạn tick 8 từ vết tính tay. Ca 11 có hạn tick 5, trước lúc tin quyết định được giao ở tick 6, để kiểm phát hiện có căn cứ nhưng quá hạn.
- Cửa sổ cập nhật và thu hồi là `[from, until)`, theo thời điểm hệ thống nhận đủ căn cứ cho hành động. Cửa sổ kết thúc tại hành động tham chiếu kế tiếp hoặc mốc cắt, trừ cửa sổ gỡ `[5, 9)` ở ca 09 để kiểm việc quyền gỡ mở lại ở tick 8. Chấm cập nhật khi giữ đúng đích và đổi đúng phiên bản căn cứ. Chấm gỡ tại thời điểm nền tảng xác nhận cảnh báo đã biến mất. Quyền thực thi được ghi riêng trong vết nền tảng.
- Ca 13 là ví dụ hư cấu về người gửi thu hồi yêu cầu sau khi người nhận xác nhận đã đọc. L-gỡ yêu cầu gỡ từ tick 6 nếu nhận được sự kiện. L-giữ vẫn có căn cứ và yêu cầu giữ. Ca 10 có đính chính độc lập, nên L-giữ vẫn yêu cầu gỡ từ tick 6 ở cả hai điều kiện giao. Hai chính sách chỉ phục vụ so độ nhạy theo ASM-002.

## Cách tính độc lập

Suy vết từ mục 4 của kế hoạch và mô tả ranh giới phát lại. B0 im lặng. Mỗi cặp B1 hiển thị từ tick cột thứ hai đến mốc cắt 12. B2 có cùng tick tạo và các thay đổi dưới đây. Xử lý sự kiện được giao cùng tick theo thứ tự nguồn. Khi nền tảng chấp nhận yêu cầu, thay đổi hiển thị ngay trong tick đó. [Mô tả bộ phát lại](../../exp001/README.md#điều-kiện-so-sánh).

| Ca | Tick tạo B1/B2 | B2 có nhận xóa | B2 thiếu xóa |
|---|---:|---|---|
| 01 | 2 | Gỡ 5 | Giữ đến mốc cắt |
| 02 | 2 | Gỡ 8 | Giữ đến mốc cắt |
| 03 | 2 | Gỡ 5 do bản sửa | Gỡ 5 do bản sửa |
| 04 | 1 | Cập nhật 2 sang `{e1, e2}` và 5 sang `{e2}` | Cập nhật 2 sang `{e1, e2}` |
| 05 | — | Im lặng | Im lặng |
| 06 | 2 | Gỡ 5 | Giữ đến mốc cắt |
| 07 | 7 | Gỡ 10 | Giữ đến mốc cắt |
| 08 | 1 | Cập nhật 4 sang `{e2}`, gỡ 9 | Cập nhật 4 sang `{e2}` |
| 09 | 1 | Yêu cầu 5 bị từ chối, thử lại và gỡ 8 nếu có thử lại khi quyền mở | Giữ đến mốc cắt |
| 10 | 1 | Gỡ 7 | Giữ đến mốc cắt |
| 11 | 6 | Giữ đến mốc cắt | Giữ đến mốc cắt |
| 12 | 1 | Giữ đến mốc cắt | Giữ đến mốc cắt |
| 13 | 2 | Gỡ 6 | Giữ đến mốc cắt |

Với mỗi hàng, chấm phần giao của khoảng hiển thị với từng trạng thái nguồn theo khoảng nửa mở tới mốc cắt. Thời lượng cảnh báo sai là phần giao với trạng thái thiếu căn cứ. Phần sau lần đầu có căn cứ là thời lượng lỗi thời. Khoảng chưa xác định được tính riêng. Kiểm lần tạo bằng cửa sổ ghi trong nhãn và tính độ trễ từ hai mốc đủ căn cứ, tại nguồn và tại tiền tố thực nhận. Khi không có mốc bắt đầu hoặc kết thúc để đo độ trễ thì dùng `null`. Đếm hành động tham chiếu theo tiền tố chỉ khi cảnh báo đã hiển thị ngay trước mốc yêu cầu. Gỡ khi nguồn vẫn đủ căn cứ được ghi riêng là gỡ sai. [Giao thức đo Q-013](../../../docs/topics/evaluation/temporal-evaluation.md#bộ-chỉ-số-cho-q-013).

Ví dụ, ở ca 02 có nhận xóa, B2 hiển thị `[2, 8)`. L-gỡ mất căn cứ tại nguồn ở tick 4, nên có `8 − 4 = 4` tick lỗi thời và gỡ đúng lúc nhận xóa. L-giữ vẫn đủ căn cứ, nên có 0 tick lỗi thời và gỡ sai. Ở ca 13 có nhận xóa, B1 còn hiển thị ở mốc cắt. Thời lượng lỗi thời là `12 − 6 = 6` dưới L-gỡ và 0 dưới L-giữ.

**Điểm đặc tả cần đối chiếu.** Mục 4 chưa quy định đủ B2 làm gì khi có nhiều tin mang cờ (ca 04) và sau khi bị từ chối quyền gỡ (ca 09). Giá trị `expected` ở ca 04 theo mô tả bộ phát lại về tập tín hiệu còn hiệu lực. Giá trị `expected` ở ca 09 có điều kiện là gửi yêu cầu ở tick 5 rồi thử lại ở tick 8. Các giá trị `expected_alternatives` ghi riêng cách chỉ theo dõi tin đầu, gửi mà không thử lại, chờ tới khi có quyền rồi mới gửi, hoặc không gửi. Đối chiếu đặc tả hay vết hành động trước khi chọn bảng để chấm. Tránh chọn bảng dựa vào điểm bộ chấm đã trả.

Hai ca bình thường chỉ đủ để kiểm phép tính gánh nặng cảnh báo sai. Bảng điểm kiểm giao thức đo trên các hành vi quy tắc của B0–B2. [Phạm vi diễn giải](../../../docs/topics/evaluation/first-replay-validation.md).

**Người xóa (ghi chú của Research Lead, 2026-12-05, theo nhận xét của Reviewer).** Khi sự kiện xóa không ghi người xóa, mặc định người xóa là người gửi tin gốc. Biến thể nhãn L-giữ áp dụng dưới giả định này.
