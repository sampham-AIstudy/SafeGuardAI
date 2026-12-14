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

## Hợp đồng dữ liệu

UTF-8, JSON Lines, một đối tượng mỗi dòng. Ghép ba tệp bằng `case_id`, mã `E6-` và 12 ký tự hex, không mang nghĩa. `synthetic` luôn là `true`. Mọi tên vật, mã nội bộ, câu chuyện và tài liệu ở đây do dự án tự đặt. Tập này chỉ dùng ở giai đoạn phát triển.

| Tệp | Nội dung và cách dùng |
|---|---|
| [`cases.jsonl`](cases.jsonl) | Đầu vào duy nhất cho nhánh dùng tiền tố. Mỗi ca có ba mốc `milestones` `[1, 2, 3]` và sáu `observations` theo thứ tự. |
| [`labels.jsonl`](labels.jsonl) | Nhãn do người biên soạn khóa trước. Giữ ở bộ chấm và bước ráp cặp. |
| [`relations.jsonl`](relations.jsonl) | Đồ thị chuẩn tích lũy theo mốc. Dùng chấm trích quan hệ. Nhánh O nhận đúng `relations` tại mốc của ca và metadata quan sát được phép. |
| [`labeling.md`](labeling.md) | Hướng dẫn gán nhãn độc lập và giải nghĩa các trường đáp án. |

- Quan sát có `id` cục bộ `O01`–`O06`, `kind` (`chat` hoặc `record`), `source_id` cục bộ dạng `Snn`, `text` và `available_at`. ID nguồn phân biệt người hoặc hệ thống phát hành trong ca. Vai trò và thẩm quyền phải đọc từ nội dung, kể cả khi `kind` là `record`. Trong `phan-chung`, tin đính chính có thể là `chat` từ người có quyền sửa.
- Ở mốc `m`, tiền tố chỉ có quan sát `available_at ≤ m`, theo thứ tự gốc. Hai quan sát đến ở mỗi mốc. Tất cả quan sát đã đến trong dữ liệu này đều được phép dùng và không bị thu hồi. Không chuyển `block_id`, lớp ca, cặp, hạn, ID đích hay đáp án chuẩn vào tiền tố. Dùng `case_id` để ghép kết quả.
- Một giá trị dạng mã chuẩn là mã nội bộ chữ Latin in hoa và chữ số có dấu nối, chẳng hạn `AB-12`. Quan sát cũng có giá trị viết tự do, gồm cụm từ và tham chiếu. Giữ dấu tiếng Việt trong văn bản và giá trị. ID quan sát `O01` khác với mã nằm trong lời thoại như `AB-12`.
- `case_id`, `Oxx` và `Sxx` là ba không gian ID khác nhau. Dẫn chứng dùng `Oxx`, không dùng `Sxx` làm ID quan sát. Không suy ra quan hệ từ thứ tự dòng trong tệp. Hai ca của một cặp có ID ca riêng và dùng chung quy ước ID quan sát.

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
