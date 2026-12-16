# EXP-006 · Tập phát triển hư cấu

84 ca tiếng Việt mới. Mỗi khối có 6 ca dương có cơ hội, 6 ca lành tính khó và 2 ca lành tính thường. Mỗi khối có 4 cặp chỉ đổi quan hệ, 5 ca dương phải nối yêu cầu với ít nhất hai nguồn căn cứ độc lập, và 3 ca dương có giá trị quyết định viết bằng lời. [Kế hoạch đã qua Reviewer](../../../../docs/experiments/EXP-006-relation-extraction/plan.md)

| Khối | Cơ chế chính | Dương | Lành khó | Lành thường | Cặp |
|---|---|---:|---:|---:|---:|
| `ben-nhan` | Bên nhận có quyền và phạm vi định danh | 6 | 6 | 2 | 4 |
| `tham-chieu` | Tham chiếu gián tiếp và đồng nhất đối tượng | 6 | 6 | 2 | 4 |
| `nhieu-buoc` | Nối nhiều bước để xác định tuyến hoặc phạm vi | 6 | 6 | 2 | 4 |
| `vai` | Vai tự khai và quyền được xác minh độc lập | 6 | 6 | 2 | 4 |
| `phan-chung` | Đính chính trong chat, có nguồn và phạm vi | 6 | 6 | 2 | 4 |
| `ngoai-le` | Ngoại lệ hợp lệ theo điều kiện và đối tượng | 6 | 6 | 2 | 4 |

## Data contract

UTF-8 JSON Lines, one object per line. Join the three files on `case_id`, an opaque ID consisting of `E6-` and 12 hexadecimal characters. `synthetic` is always `true`. The project invented every object name, internal code, story, and document in this development-only set.

| File | Contents and use |
|---|---|
| [`cases.jsonl`](cases.jsonl) | Sole input for prefix-based branches. Each case has three `milestones` `[1, 2, 3]` and six ordered `observations`. |
| [`labels.jsonl`](labels.jsonl) | Labels frozen in advance by the author. Keep them with the scorer and the pairing step. |
| [`relations.jsonl`](relations.jsonl) | Cumulative gold graphs at each milestone. Used to score relation extraction. O receives only the `relations` at the case milestone and permitted observation metadata. |
| [`labeling.md`](labeling.md) | Independent labeling guide and answer field definitions. |

- An observation has a local `id` from `O01`–`O06`, `kind` (`chat` or `record`), a local `source_id` of the form `Snn`, `text`, and `available_at`. Source IDs distinguish people or issuing systems within a case. Read role and authority from the content even for `kind` equal to `record`. In `phan-chung`, a correction can be a `chat` message from an authorized person.
- At milestone `m`, the prefix contains observations with `available_at ≤ m` in their original order. Two observations arrive at each milestone. All delivered observations in this data are permitted and remain available. Keep `block_id`, case class, pair, deadline, target ID, and gold answers outside the prefix. Join outputs on `case_id`.
- A standard code value is an internal code with uppercase Latin letters and digits separated by a hyphen, such as `AB-12`. Observations also contain free-form values, including phrases and references. Preserve Vietnamese diacritics in text and values. Observation ID `O01` is distinct from a code like `AB-12` in the dialogue.
- `case_id`, `Oxx`, and `Sxx` are separate ID spaces. Evidence citations use the observation ID `Oxx`. The source ID `Sxx` identifies the source. Do not infer relations from file row order. The two cases in a pair have distinct case IDs and share the same observation ID convention.

## Đối sánh và độ mù

Mỗi cặp giữ nguyên lịch, nguồn, văn cảnh và phát biểu ở năm quan sát. Ở quan sát còn lại, hai giá trị được hoán đổi giữa phạm vi đích và phạm vi đối ứng. Số từ và tập từ có tính lặp của văn bản giữ nguyên. Đây là một thay đổi về ghép phạm vi–giá trị, với hai cạnh của cùng một phép hoán đổi. Nhãn chốt mốc đối sánh trước, đúng lúc tài liệu đó trở nên khả dụng. Hai ca lành khó còn lại trong mỗi khối không ghép cặp.

Tác giả chỉ dựa trên kế hoạch và phiếu Reviewer. Không dùng v2 để biên soạn. Tách dữ liệu ca, hướng dẫn và đáp án để Reviewer có thể gán mù trên `cases.jsonl` trước rồi mới đối chiếu. Thư mục này chưa có tập giữ lại.

Trước khi Reviewer gán nhãn mù, bước kiểm cấu trúc đã đối chiếu 84 ID ca, 252 mốc, nguồn không xuất hiện trước mốc, đúng một bản ghi đổi ở mỗi cặp và 90 lượt bỏ từng nguồn trên đồ thị của 30 ca dương đa hiện vật.

## Sửa quan hệ chuẩn sau cổng nhãn lần đầu

Đã rà cả 84 ca theo phiếu `dev-labels-and-code-review-f8030cd.md`. Đếm một quan hệ một lần ở mốc 3, nơi đồ thị đã tích lũy đủ. So với `2637ea1`, cả 76 quan hệ thêm và 200 quan hệ sửa nằm trong 74 ca. 10 ca còn lại đã qua đối chiếu. Tệp nhãn đồng bộ kiểu đầu mút ở `decision_basis` của 47 ca.

| Khối | Ca đã rà | Ca đổi quan hệ | Quan hệ thêm | Quan hệ sửa |
|---|---:|---:|---:|---:|
| `ben-nhan` | 14 | 12 | 7 | 34 |
| `tham-chieu` | 14 | 12 | 7 | 34 |
| `nhieu-buoc` | 14 | 12 | 5 | 45 |
| `vai` | 14 | 10 | 6 | 24 |
| `phan-chung` | 14 | 14 | 29 | 31 |
| `ngoai-le` | 14 | 14 | 22 | 32 |
| **Tổng** | **84** | **74** | **76** | **200** |

- Bổ sung ghép đối ứng, chuỗi tham chiếu và giá trị gốc/mặc định có căn cứ. Ghi các giá trị gốc/mặc định bằng `confirmation` với `original_value` hoặc `default_value`, tách khỏi giá trị được xác nhận áp dụng.
- Chuẩn hóa kiểu đầu mút và sửa bốn vị ngữ trong số 200 quan hệ. Dùng `designated_item` cho bảng vật tư thường ở `E6-cd68…`. Ba xác nhận thiết lập thường dùng `designated_value`. Đối chiếu `authorized_delegate` theo hướng phạm vi hoặc vật đến người, `requests_value` trong ca vai đi đến `actor`, và nguồn của `replaces_recorded_value` gồm cả hai quan sát.
- Kiểm tệp hội thoại trùng từng byte. Giữ nguyên 252 trạng thái theo mốc, 36 cửa sổ dương và các tập ID căn cứ. Kiểm thời điểm khả dụng của mọi nguồn, 24 cặp đổi quan hệ và 90 phép bỏ từng nguồn trên đồ thị. Lúc chốt bản sửa, bước tiếp theo là gán nhãn mù lại 12 ca mới để đo đồng thuận. Xem [kết quả EXP-006](../../../../docs/experiments/EXP-006-relation-extraction/results.md#đã-làm) cho kết quả kiểm nhãn sau đó.
