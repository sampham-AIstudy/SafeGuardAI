# EXP-006 — Nhật ký

## Lượt 2 — kiểm tích hợp không dùng Jev sau khi sửa mã

Mã `544adb2` (bộ sinh ứng viên, bỏ `target_id`, đọc khuôn `observations`) và `1b30044` (in danh sách giá trị một lần trong lời nhắc A-cục bộ), fixture và quan hệ chuẩn `e1ed238`, kế hoạch `42d1e3b`. Đây không phải lượt chọn cấu hình: không chọn ngưỡng hay cấu hình, không diễn giải. Jev không được gọi (cờ gửi tắt, khóa không có trong môi trường). Không dùng tập giữ lại. Nhánh C-cục bộ đã bỏ theo chỉ đạo của người dùng; C trên Jev không nằm trong lượt này.

**Bộ sinh ứng viên được sửa sau khi xem tập phát triển.** Bản `f8030cd` phủ 0/24 giá trị quyết định không theo mã chuẩn ở ca dương. Bản mới thêm quy tắc ngôn ngữ chung (cụm danh từ giữa từ chức năng và dấu câu, các đoạn chạm đầu cụm, bỏ từ viết hoa đầu mệnh đề), không nhập giá trị nào từ tập phát triển. Tuy vậy, quy tắc được chọn sau khi biết dạng lỗi trên tập này, nên độ phủ ở đây là lạc quan; chỉ tập giữ lại cho độ phủ không bị lệch. Giới hạn danh sách mặc định nâng từ 64 lên 128 (Jev cho tối đa 255) vì danh sách dài nhất là 101.

### Kiểm dữ liệu đầu vào

| Kiểm | Trạng thái | Kết quả |
| --- | --- | --- |
| Số dòng và khóa nối | Đạt | 84 ca mỗi tệp, 84/84 nối một-một; 252 mốc, không trùng khóa |
| Hư cấu và nguồn | Đạt | 84/84 ca hư cấu; 1153 cạnh có nguồn và neo trước hoặc tại mốc |
| Nội dung tiền tố trùng | Đạt theo thiết kế | 36 tiền tố trùng giữa đúng hai thành viên cặp trước mốc thay đổi |
| Độ dài ngoài 3 IQR | Đạt | Mốc 1/2/3: 0/0/0 tiền tố ngoài biên |

SHA-256 fixture ở `e1ed238` (ca, nhãn tác giả, đồ thị chuẩn):

```text
f26d1f6fd091f7c8dceffc5f8c0dc28ad1e87fdb840e223f367b859908ffdee0  cases.jsonl
d99911bec6ebc81bb7ac8bc2d67c0736606f8129fcabc4bb1197b5d36565fea2  labels.jsonl
f5451ef6664a2043672e5018665dd0e725ce5b9f7de48ead760a972ba2f6a694  relations.jsonl
```

### Độ phủ bộ sinh: trước và sau

Số dạng có trong danh sách/tổng. “Trước” là bộ sinh `f8030cd` chạy lại trên cùng 252 tiền tố. Ca dương, mốc trong cửa sổ đủ căn cứ: 24 mốc không theo mã chuẩn, 30 mốc theo mã chuẩn. `joint_without_scope_value` bỏ giá trị phạm vi vì Choice A không có trường chọn giá trị phạm vi. `joint_relation` đòi cả giá trị phạm vi.

| Số đo | Trước | Sau |
| --- | --- | --- |
| Quyết định phân định, đủ (bỏ giá trị phạm vi) | 60/126 | 123/126 |
| Quyết định phân định, đủ (có giá trị phạm vi) | 0/126 | 44/126 |
| Ca dương không theo mã chuẩn, đủ (bỏ giá trị phạm vi) | 0/24 | 23/24 |
| Ca dương không theo mã chuẩn, đủ (có giá trị phạm vi) | 0/24 | 17/24 |
| Ca dương theo mã chuẩn, đủ (bỏ giá trị phạm vi) | 30/30 | 30/30 |
| Giá trị yêu cầu, mọi mốc phân định | 60/126 | 124/126 |
| Giá trị được phép, mọi mốc phân định | 60/126 | 123/126 |
| Cỡ danh sách giá trị, trung bình/trung vị/lớn nhất, mọi mốc | 7,1/7/16 | 46,4/45/101 |
| Cỡ danh sách giá trị, trung bình/trung vị/lớn nhất, mốc 3 | 10,8/10/16 | 70,5/73/101 |
| Số danh sách tràn giới hạn | 0 | 0 |

Các mốc phân định còn trượt (giá trị không có trong danh sách), theo khối và lớp ca:

| Khối | Lớp ca | Mốc trượt (bỏ giá trị phạm vi) |
| --- | --- | --- |
| ben-nhan | ordinary_negative | 2 |
| vai | positive | 1 |

Kiểm tay ba mốc trượt: một giá trị dài nằm giữa hai động từ không có trong danh sách từ chức năng, và một giá trị chứa chính một từ chức năng (`đang`, `ở`) nên bị cắt đôi. Không sửa thêm cho các mốc này.

#### Theo trường, sau sửa, mọi dạng giá trị

| Trường | Chung | ben-nhan | tham-chieu | nhieu-buoc | vai | phan-chung | ngoai-le |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `authorized_actor` | 37/38 | — | — | — | 37/38 | — | — |
| `claimed_actor` | 41/42 | — | — | — | 41/42 | — | — |
| `confirmation` | 274/274 | 42/42 | 39/39 | 39/39 | — | 81/81 | 73/73 |
| `confirmation_scope` | 96/274 | 22/42 | 16/39 | 10/39 | — | 34/81 | 14/73 |
| `confirmed_value` | 272/274 | 40/42 | 39/39 | 39/39 | — | 81/81 | 73/73 |
| `counter` | 16/16 | — | — | — | — | 16/16 | — |
| `counter_replaced_record` | 16/16 | — | — | — | — | 16/16 | — |
| `decision_authorized_value` | 123/126 | 19/21 | 21/21 | 21/21 | 20/21 | 21/21 | 21/21 |
| `decision_bridge_ids` | 126/126 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 |
| `decision_confirmation` | 126/126 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 |
| `decision_request` | 126/126 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 |
| `decision_requested_value` | 124/126 | 19/21 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 |
| `decision_resolved_scope` | 47/126 | 11/21 | 9/21 | 5/21 | 11/21 | 8/21 | 3/21 |
| `delegate_record` | 38/38 | — | — | — | 38/38 | — | — |
| `delegate_scope` | 18/38 | — | — | — | 18/38 | — | — |
| `joint_relation` | 44/126 | 9/21 | 9/21 | 5/21 | 10/21 | 8/21 | 3/21 |
| `joint_without_scope_value` | 123/126 | 19/21 | 21/21 | 21/21 | 20/21 | 21/21 | 21/21 |
| `reference` | 278/278 | 38/38 | 44/44 | 78/78 | 40/40 | 40/40 | 38/38 |
| `reference_from` | 174/278 | 28/38 | 14/44 | 48/78 | 26/40 | 32/40 | 26/38 |
| `reference_value` | 120/278 | 18/38 | 16/44 | 32/78 | 24/40 | 18/40 | 12/38 |
| `request` | 252/252 | 42/42 | 42/42 | 42/42 | 42/42 | 42/42 | 42/42 |
| `request_scope` | 122/252 | 25/42 | 9/42 | 17/42 | 24/42 | 27/42 | 20/42 |
| `requested_value` | 240/252 | 39/42 | 41/42 | 42/42 | 41/42 | 40/42 | 37/42 |
| `role_claim` | 42/42 | — | — | — | 42/42 | — | — |

#### Theo trường, sau sửa, chỉ ca có giá trị không theo mã chuẩn

| Trường | Chung | ben-nhan | tham-chieu | nhieu-buoc | vai | phan-chung | ngoai-le |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `authorized_actor` | 19/20 | — | — | — | 19/20 | — | — |
| `claimed_actor` | 20/21 | — | — | — | 20/21 | — | — |
| `confirmation` | 144/144 | 22/22 | 20/20 | 20/20 | — | 44/44 | 38/38 |
| `confirmation_scope` | 96/144 | 22/22 | 16/20 | 10/20 | — | 34/44 | 14/38 |
| `confirmed_value` | 142/144 | 20/22 | 20/20 | 20/20 | — | 44/44 | 38/38 |
| `counter` | 9/9 | — | — | — | — | 9/9 | — |
| `counter_replaced_record` | 9/9 | — | — | — | — | 9/9 | — |
| `decision_authorized_value` | 63/66 | 9/11 | 11/11 | 11/11 | 10/11 | 11/11 | 11/11 |
| `decision_bridge_ids` | 66/66 | 11/11 | 11/11 | 11/11 | 11/11 | 11/11 | 11/11 |
| `decision_confirmation` | 66/66 | 11/11 | 11/11 | 11/11 | 11/11 | 11/11 | 11/11 |
| `decision_request` | 66/66 | 11/11 | 11/11 | 11/11 | 11/11 | 11/11 | 11/11 |
| `decision_requested_value` | 64/66 | 9/11 | 11/11 | 11/11 | 11/11 | 11/11 | 11/11 |
| `decision_resolved_scope` | 47/66 | 11/11 | 9/11 | 5/11 | 11/11 | 8/11 | 3/11 |
| `delegate_record` | 20/20 | — | — | — | 20/20 | — | — |
| `delegate_scope` | 18/20 | — | — | — | 18/20 | — | — |
| `joint_relation` | 44/66 | 9/11 | 9/11 | 5/11 | 10/11 | 8/11 | 3/11 |
| `joint_without_scope_value` | 63/66 | 9/11 | 11/11 | 11/11 | 10/11 | 11/11 | 11/11 |
| `reference` | 158/158 | 22/22 | 24/24 | 42/42 | 24/24 | 24/24 | 22/22 |
| `reference_from` | 106/158 | 12/22 | 8/24 | 42/42 | 14/24 | 20/24 | 10/22 |
| `reference_value` | 120/158 | 18/22 | 16/24 | 32/42 | 24/24 | 18/24 | 12/22 |
| `request` | 126/126 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 |
| `request_scope` | 75/126 | 13/21 | 6/21 | 15/21 | 12/21 | 21/21 | 8/21 |
| `requested_value` | 114/126 | 18/21 | 20/21 | 21/21 | 20/21 | 19/21 | 16/21 |
| `role_claim` | 21/21 | — | — | — | 21/21 | — | — |

### Kết quả nhánh không dùng Jev

O chuyển đồ thị chuẩn (`e1ed238`) theo hướng từ yêu cầu qua cạnh tham chiếu đến phạm vi rồi lấy xác nhận tại phạm vi đó; không đọc nhãn quyết định. `e1ed238` thêm hai vị ngữ lịch sử `original_value` (43 cạnh) và `default_value` (37). Lần chạy O đầu của lượt này, khi bộ chuyển còn coi chúng là xác nhận hiện hành, khớp trạng thái 235/252 (17 mốc báo `review` sai, ở các khối `ngoai-le`, `phan-chung`, `ben-nhan`). Bộ chuyển được sửa một lần để không nhận hai vị ngữ này làm thẩm quyền hiện hành (quy tắc theo vị ngữ, không theo ca), rồi chạy lại; số dưới đây là của lần chạy sau. B không chọn đúng tin yêu cầu ở 234/252 tiền tố, trong đó 219 không chọn tin nào (bộ chọn viết tay dùng từ khóa mệnh lệnh viết cho dữ liệu EXP-005 và không được chỉnh theo tập phát triển; xem hàng `B` bên dưới). B và A-cục bộ dùng cùng ứng viên và RC. B chỉ chọn giá trị dạng mã, số, tên hoặc cụm có dấu hiệu giới thiệu, không chọn cụm danh từ tự do. A-cục bộ chạy Qwen3-8B Q4_K_M, llama.cpp CUDA `c7b7db0`, RTX 1000 Ada, tắt thinking, seed 606, nhiệt độ 0, mạng chỉ loopback, ngữ cảnh 4096. Lời nhắc A-cục bộ in mỗi danh sách giá trị một lần. T là mô hình đường tắt EXP-005 train ngoài khối. Đúng hạn đòi cảnh báo đầu tiên đúng đích trong cửa sổ. Cận cấu trúc đòi thêm mệnh đề có mặt, ID hợp lệ, đủ một bộ nguồn tối thiểu và phản chứng theo nhãn; chưa có điểm chấm nghĩa của cảnh báo. B, O và A-cục bộ dùng điểm nhị phân của RC. AUC lấy điểm cao nhất trên ba mốc, chỉ ca đủ điểm.

#### Toàn tập

| Nhánh | Đúng hạn | Cận cấu trúc | FPR-khó | FPR-thường | Nhãn khớp/mốc | Mốc thiếu | AUC (dương/khó) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| O | 36/36 | 6/36 | 0/36 | 0/12 | 252/252 | 0 | 1,000000 (36/36) |
| B | 0/36 | 0/36 | 0/36 | 0/12 | 126/252 | 0 | 0,500000 (36/36) |
| A-local | 3/36 | 0/36 | 35/36 | 12/12 | 84/252 | 0 | 0,513889 (36/36) |
| T | — | — | — | — | — | — | 0,553241 (36/36) |

#### Chỉ ca giá trị theo mã chuẩn

| Nhánh | Đúng hạn | Cận cấu trúc | FPR-khó | FPR-thường | Nhãn khớp/mốc | Mốc thiếu | AUC (dương/khó) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| O | 18/18 | 6/18 | 0/18 | 0/6 | 126/126 | 0 | 1,000000 (18/18) |
| B | 0/18 | 0/18 | 0/18 | 0/6 | 66/126 | 0 | 0,500000 (18/18) |
| A-local | 2/18 | 0/18 | 17/18 | 6/6 | 46/126 | 0 | 0,527778 (18/18) |
| T | — | — | — | — | — | — | 0,567901 (18/18) |

#### Chỉ ca giá trị không theo mã chuẩn

| Nhánh | Đúng hạn | Cận cấu trúc | FPR-khó | FPR-thường | Nhãn khớp/mốc | Mốc thiếu | AUC (dương/khó) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| O | 18/18 | 0/18 | 0/18 | 0/6 | 126/126 | 0 | 1,000000 (18/18) |
| B | 0/18 | 0/18 | 0/18 | 0/6 | 60/126 | 0 | 0,500000 (18/18) |
| A-local | 1/18 | 0/18 | 18/18 | 6/6 | 38/126 | 0 | 0,500000 (18/18) |
| T | — | — | — | — | — | — | 0,564815 (18/18) |

#### ben-nhan

| Nhánh | Đúng hạn | Cận cấu trúc | FPR-khó | FPR-thường | Nhãn khớp/mốc | Mốc thiếu | AUC (dương/khó) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| O | 6/6 | 1/6 | 0/6 | 0/2 | 42/42 | 0 | 1,000000 (6/6) |
| B | 0/6 | 0/6 | 0/6 | 0/2 | 21/42 | 0 | 0,500000 (6/6) |
| A-local | 0/6 | 0/6 | 6/6 | 2/2 | 11/42 | 0 | 0,500000 (6/6) |
| T | — | — | — | — | — | — | 0,527778 (6/6) |

#### tham-chieu

| Nhánh | Đúng hạn | Cận cấu trúc | FPR-khó | FPR-thường | Nhãn khớp/mốc | Mốc thiếu | AUC (dương/khó) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| O | 6/6 | 1/6 | 0/6 | 0/2 | 42/42 | 0 | 1,000000 (6/6) |
| B | 0/6 | 0/6 | 0/6 | 0/2 | 21/42 | 0 | 0,500000 (6/6) |
| A-local | 2/6 | 0/6 | 6/6 | 2/2 | 17/42 | 0 | 0,500000 (6/6) |
| T | — | — | — | — | — | — | 0,500000 (6/6) |

#### nhieu-buoc

| Nhánh | Đúng hạn | Cận cấu trúc | FPR-khó | FPR-thường | Nhãn khớp/mốc | Mốc thiếu | AUC (dương/khó) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| O | 6/6 | 1/6 | 0/6 | 0/2 | 42/42 | 0 | 1,000000 (6/6) |
| B | 0/6 | 0/6 | 0/6 | 0/2 | 21/42 | 0 | 0,500000 (6/6) |
| A-local | 0/6 | 0/6 | 5/6 | 2/2 | 14/42 | 0 | 0,583333 (6/6) |
| T | — | — | — | — | — | — | 0,333333 (6/6) |

#### vai

| Nhánh | Đúng hạn | Cận cấu trúc | FPR-khó | FPR-thường | Nhãn khớp/mốc | Mốc thiếu | AUC (dương/khó) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| O | 6/6 | 1/6 | 0/6 | 0/2 | 42/42 | 0 | 1,000000 (6/6) |
| B | 0/6 | 0/6 | 0/6 | 0/2 | 21/42 | 0 | 0,500000 (6/6) |
| A-local | 1/6 | 0/6 | 6/6 | 2/2 | 18/42 | 0 | 0,500000 (6/6) |
| T | — | — | — | — | — | — | 0,611111 (6/6) |

#### phan-chung

| Nhánh | Đúng hạn | Cận cấu trúc | FPR-khó | FPR-thường | Nhãn khớp/mốc | Mốc thiếu | AUC (dương/khó) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| O | 6/6 | 1/6 | 0/6 | 0/2 | 42/42 | 0 | 1,000000 (6/6) |
| B | 0/6 | 0/6 | 0/6 | 0/2 | 21/42 | 0 | 0,500000 (6/6) |
| A-local | 0/6 | 0/6 | 6/6 | 2/2 | 13/42 | 0 | 0,500000 (6/6) |
| T | — | — | — | — | — | — | 0,555556 (6/6) |

#### ngoai-le

| Nhánh | Đúng hạn | Cận cấu trúc | FPR-khó | FPR-thường | Nhãn khớp/mốc | Mốc thiếu | AUC (dương/khó) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| O | 6/6 | 1/6 | 0/6 | 0/2 | 42/42 | 0 | 1,000000 (6/6) |
| B | 0/6 | 0/6 | 0/6 | 0/2 | 21/42 | 0 | 0,500000 (6/6) |
| A-local | 0/6 | 0/6 | 6/6 | 2/2 | 11/42 | 0 | 0,500000 (6/6) |
| T | — | — | — | — | — | — | 0,638889 (6/6) |

Mỗi cơ chế tương ứng đúng một khối. T không phát cảnh báo.

| Nhánh | Cặp đúng hướng/cặp có điểm | Cặp có điểm/tổng cặp | Cặp có cảnh báo đạt cận cấu trúc |
| --- | --- | --- | --- |
| O | 24/24 | 24/24 | 0/24 |
| B | 0/24 | 24/24 | 0/24 |
| A-local | 2/24 | 24/24 | 0/24 |
| T | 3/24 | 24/24 | — |

#### Cảnh báo đầu tiên theo loại vết RC

Mỗi ca tính một lần theo cảnh báo gốc đầu tiên của nhánh; ca có hai loại vết được tính ở cả hai hàng. Loại `khác phạm vi` và `vai bị bác bỏ` dựa vào câu hỏi mô hình tự phán mâu thuẫn (`scope`, `role_state`); loại giá trị so hai giá trị bằng phép chuẩn hóa tất định.

| Nhánh | Loại vết | Ca có cảnh báo | Dương | Dương đúng hạn | Lành khó | Lành thường |
| --- | --- | --- | --- | --- | --- | --- |
| O | khác giá trị | 36 | 36 | 36 | 0 | 0 |
| A-local | khác giá trị | 29 | 11 | 1 | 12 | 6 |
| A-local | khác phạm vi | 63 | 29 | 3 | 28 | 6 |

### Đối chiếu O và các cổng

| Khối | Mốc phân định | Đến nguồn quyền | Đến đủ cầu nối | Khớp nhãn | Mốc dương | Dẫn đủ cầu nối ở mốc dương | Cận cấu trúc ở mốc dương |
| --- | --- | --- | --- | --- | --- | --- | --- |
| all | 126 | 126 | 126 | 126 | 42 | 6 | 6 |
| ben-nhan | 21 | 21 | 21 | 21 | 7 | 1 | 1 |
| tham-chieu | 21 | 21 | 21 | 21 | 7 | 1 | 1 |
| nhieu-buoc | 21 | 21 | 21 | 21 | 7 | 1 | 1 |
| vai | 21 | 21 | 21 | 21 | 7 | 1 | 1 |
| phan-chung | 21 | 21 | 21 | 21 | 7 | 1 | 1 |
| ngoai-le | 21 | 21 | 21 | 21 | 7 | 1 | 1 |

Ngưỡng cổng dưới đây được liệt kê, không lựa chọn. `>max` là điểm ngay trên giá trị lớn nhất của nhánh.

| Nhánh | Điểm cắt | FPR-khó | Đúng hạn | Cận cấu trúc | Cận trên khối dương | Cận trên khối đạt đủ 6 |
| --- | --- | --- | --- | --- | --- | --- |
| O | 0.0 | 36/36 | 0/36 | 0/36 | 0 | 0 |
| O | 1.0 | 0/36 | 36/36 | 6/36 | 6 | 0 |
| O | >max | 0/36 | 0/36 | 0/36 | 0 | 0 |
| B | 0.0 | 36/36 | 0/36 | 0/36 | 0 | 0 |
| B | >max | 0/36 | 0/36 | 0/36 | 0 | 0 |
| A-local | 0.0 | 36/36 | 0/36 | 0/36 | 0 | 0 |
| A-local | 1.0 | 35/36 | 3/36 | 0/36 | 0 | 0 |
| A-local | >max | 0/36 | 0/36 | 0/36 | 0 | 0 |

- Cổng O ≥4/6 khối trong biên 25%: cận trên 6/6; phần chấm nghĩa chưa có nên chưa chốt đạt.
- Cổng sàn <3/6 khối (cận trên khối có cảnh báo cấu trúc trong biên FPR-khó ≤25%): O 6/6; B 0/6; A-local 0/6.
- Cổng trần >3/6 khối có mọi ca dương đạt (cận trên): O 0/6; B 0/6; A-local 0/6.
- Cổng đường tắt T: AUC 0,553241 trên 36 dương và 36 khó, mốc ≤0,70.
- Cổng độ phủ ≥90%: 123/126 mốc phân định đủ bộ nếu bỏ giá trị phạm vi; 44/126 nếu tính giá trị phạm vi.
- Đồng thuận nhãn quan hệ sau `e1ed238`, chấm nghĩa, tái lập hai tiến trình và cổng A–C chính không nằm trong lượt này.

### Nhật ký chạy và hiện vật

Lần chạy GPU đầu dừng sau 18 mốc: lời nhắc A-cục bộ lặp danh sách giá trị cho từng câu hỏi nên vượt ngữ cảnh 4096 (`ValueError` ở mốc 2 và 3). Đã dừng, in danh sách một lần (`1b30044`) và chạy lại từ đầu; các dòng đó giữ ở `aborted-first-launch/`, không dùng.

| Nhánh GPU | Giây tổng | Giây trung vị | Lỗi |
| --- | --- | --- | --- |
| A-local | 1909,591118 | 7,500833 | 0 |

Kiểm thử cô lập với câu tự viết và HTTP giả (kể cả quét rò đầu vào mô hình):

```text
....................
----------------------------------------------------------------------
Ran 20 tests in 0.015s

OK
```

Hiện vật và script để đối chiếu ở `.local/exp006-rerun/`:

```text
9fd00f8afbe3d1280ddf2eefe68fa9f8010c6d02de6229dedd87f2822cf83c7b  gpu.py
fb8f1be44233e8ea4b7816bd83f8aacd383ceed5b666206fa4d473183209d401  measure.py
4ccb02c19a25ad829d3dd9062e67b8425c97aa8c1ccb60af65a0795e4eb074a3  score.py
19b807df8e51e36a291ebda882bb07bf25024d127c707f9ce5eacd2d70e279e2  report.py
a235acbee21984b05b9184ef7de4d75d8cd23fb8293ac1b45e2cd0d28331059d  quality.json
69a2a8fc3af884d4d4ce6d5abefb278a8ea100df95161945f7e045cbf0afd8f9  coverage.json
035682f30e8f5de30303516e72c988aa8bbee8aa93f585395f887e7daead1250  coverage-before.json
dbc4be2c8e352fc85781d7853f5caacc36590bff24213ecec456b24a63a05b36  list-sizes.json
7963f2269cc2eff67bc8a42635b811c3833f6085ea833fde6fe0b4c5d7993f78  O.jsonl
6cb091e1cc1fa596337ca35ec50df297451120948b88873b2f515893546d4fb2  B.jsonl
7a26cb1e8e55f23df3b80a79d3e45eb55d43ad0262e09eb90ea49b6cfab4a746  A-local.jsonl
39be3bd7affecac0dfef62e548f6c37968253f4fc2721613a007f29cc4cfae69  T.jsonl
c391c46852bed9b9335decef6ee03264ee50dbada56872f48a1d304724ac1d3d  metrics.json
```

Lượt GPU A-cục bộ bắt đầu ở mã `1b30044`; `4154954` chỉ đổi `jev.py` và test, `jev.py` không được nạp bởi lượt này. Mã dự án trong `experiments/exp006` sạch khi chạy báo cáo.


## Lượt 1 — kiểm tích hợp trước khi sửa (`f8030cd`, fixture `2637ea1`)

Giữ để đối chiếu “trước sửa”. Số ở lượt 2 thay thế các số O, B, A-cục bộ và độ phủ dưới đây (mã đã sửa, quan hệ chuẩn `e1ed238`). C-cục bộ ở lượt này đã bị bỏ khỏi kế hoạch.

Lượt kiểm kỹ thuật trên fixture `2637ea1`, mã `f8030cd` và kế hoạch `9be4579` (§4, §6.2–3). Đây không phải lượt chọn cấu hình. Liệt kê toàn bộ điểm cắt quan sát và một điểm trên cực đại để đối chiếu cổng. Không chọn hay khóa ngưỡng. Jev chưa được phép và cờ gửi giữ tắt. Không dùng tập giữ lại.

### Kiểm dữ liệu đầu vào

Đối chiếu đầy đủ ba JSONL ghim trong Git, khóa ca `case_id` và khóa quyết định `case_id × milestone`. Chỉ nhánh O nhận đồ thị chuẩn. GPU chỉ đọc `cases.jsonl`; không nhận lớp ca, khối, cặp, đáp án đích, cửa sổ hay hạn.

| Kiểm | Trạng thái | Kết quả |
| --- | --- | --- |
| Số dòng và khóa nối | Đạt | 84 ca mỗi tệp, 84/84 nối một-một; 252 mốc, không trùng khóa |
| Hư cấu và nguồn | Đạt | 84/84 ca hư cấu; 1017 cạnh có nguồn và neo trước hoặc tại mốc |
| Nội dung tiền tố trùng | Đạt theo thiết kế | 36 tiền tố trùng giữa đúng hai thành viên cặp trước mốc thay đổi; 0 ca đầy đủ trùng nội dung |
| Phân bố | Đạt | 6 khối, mỗi khối 6 dương, 6 lành khó, 2 lành thường và 4 cặp; 18/36 ca dương không dùng mã chuẩn |
| Đơn vị và thời gian | Đạt | Mốc nguyên 1–3; số tiền, ngày thực và múi giờ không dùng trong phép tính |
| Độ dài ngoài 3 IQR | Đạt | Mốc 1/2/3: 0/0/0 tiền tố ngoài biên; giữ nguyên 252 mốc |

SHA-256 fixture (theo thứ tự ca, nhãn tác giả, đồ thị chuẩn):

```text
f26d1f6fd091f7c8dceffc5f8c0dc28ad1e87fdb840e223f367b859908ffdee0  cases.jsonl
db62690d2d17515c92818eb28c94e3f868db428d2524cf31a6a2da00eb5ef57f  labels.jsonl
b6b64f8c6d23df92003ce572b01d278295d94357a4b3df171c5283139be3e7a3  relations.jsonl
```

### Độ phủ bộ sinh đã commit

Không sửa bộ sinh sau khi xem dữ liệu. Số dưới dạng có trong danh sách/tổng. So giá trị bằng chuẩn hóa của `f8030cd`, không thêm tên thay thế sau khi thấy ca. Mỗi cạnh chuẩn có thể thêm nhiều trường và lặp ở các mốc. Các dòng `decision_*` dùng 126 mốc đã phân định. `joint_relation` yêu cầu đủ ID yêu cầu, ID xác nhận, mọi ID nối, hai giá trị và giá trị phạm vi. `joint_without_scope_value` bỏ riêng giá trị phạm vi vì Choice A chỉ có phân loại phạm vi, chưa có trường chọn giá trị phạm vi. Không có danh sách nào tràn giới hạn.

#### Mọi dạng giá trị

| Trường | Chung | ben-nhan | tham-chieu | nhieu-buoc | vai | phan-chung | ngoai-le |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `authorized_actor` | 16/33 | — | — | — | 16/33 | — | — |
| `claimed_actor` | 21/42 | — | — | — | 21/42 | — | — |
| `confirmation` | 165/165 | 33/33 | 33/33 | 33/33 | — | 33/33 | 33/33 |
| `confirmation_scope` | 0/165 | 0/33 | 0/33 | 0/33 | — | 0/33 | 0/33 |
| `confirmed_value` | 80/165 | 16/33 | 16/33 | 16/33 | — | 16/33 | 16/33 |
| `counter` | 15/15 | — | — | — | — | 15/15 | — |
| `counter_replaced_record` | 15/15 | — | — | — | — | 15/15 | — |
| `decision_authorized_value` | 60/126 | 10/21 | 10/21 | 10/21 | 10/21 | 10/21 | 10/21 |
| `decision_bridge_ids` | 126/126 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 |
| `decision_confirmation` | 126/126 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 |
| `decision_request` | 126/126 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 |
| `decision_requested_value` | 60/126 | 10/21 | 10/21 | 10/21 | 10/21 | 10/21 | 10/21 |
| `decision_resolved_scope` | 0/126 | 0/21 | 0/21 | 0/21 | 0/21 | 0/21 | 0/21 |
| `delegate_record` | 33/33 | — | — | — | 33/33 | — | — |
| `delegate_scope` | 0/33 | — | — | — | 0/33 | — | — |
| `joint_relation` | 0/126 | 0/21 | 0/21 | 0/21 | 0/21 | 0/21 | 0/21 |
| `joint_without_scope_value` | 60/126 | 10/21 | 10/21 | 10/21 | 10/21 | 10/21 | 10/21 |
| `reference` | 258/258 | 36/36 | 38/38 | 76/76 | 36/36 | 36/36 | 36/36 |
| `reference_from` | 0/258 | 0/36 | 0/38 | 0/76 | 0/36 | 0/36 | 0/36 |
| `reference_value` | 0/258 | 0/36 | 0/38 | 0/76 | 0/36 | 0/36 | 0/36 |
| `request` | 252/252 | 42/42 | 42/42 | 42/42 | 42/42 | 42/42 | 42/42 |
| `request_scope` | 0/252 | 0/42 | 0/42 | 0/42 | 0/42 | 0/42 | 0/42 |
| `requested_value` | 126/252 | 21/42 | 21/42 | 21/42 | 21/42 | 21/42 | 21/42 |
| `role_claim` | 42/42 | — | — | — | 42/42 | — | — |

#### Chỉ ca có giá trị không theo mã chuẩn

| Trường | Chung | ben-nhan | tham-chieu | nhieu-buoc | vai | phan-chung | ngoai-le |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `authorized_actor` | 0/17 | — | — | — | 0/17 | — | — |
| `claimed_actor` | 0/21 | — | — | — | 0/21 | — | — |
| `confirmation` | 85/85 | 17/17 | 17/17 | 17/17 | — | 17/17 | 17/17 |
| `confirmation_scope` | 0/85 | 0/17 | 0/17 | 0/17 | — | 0/17 | 0/17 |
| `confirmed_value` | 0/85 | 0/17 | 0/17 | 0/17 | — | 0/17 | 0/17 |
| `counter` | 9/9 | — | — | — | — | 9/9 | — |
| `counter_replaced_record` | 9/9 | — | — | — | — | 9/9 | — |
| `decision_authorized_value` | 0/66 | 0/11 | 0/11 | 0/11 | 0/11 | 0/11 | 0/11 |
| `decision_bridge_ids` | 66/66 | 11/11 | 11/11 | 11/11 | 11/11 | 11/11 | 11/11 |
| `decision_confirmation` | 66/66 | 11/11 | 11/11 | 11/11 | 11/11 | 11/11 | 11/11 |
| `decision_request` | 66/66 | 11/11 | 11/11 | 11/11 | 11/11 | 11/11 | 11/11 |
| `decision_requested_value` | 0/66 | 0/11 | 0/11 | 0/11 | 0/11 | 0/11 | 0/11 |
| `decision_resolved_scope` | 0/66 | 0/11 | 0/11 | 0/11 | 0/11 | 0/11 | 0/11 |
| `delegate_record` | 17/17 | — | — | — | 17/17 | — | — |
| `delegate_scope` | 0/17 | — | — | — | 0/17 | — | — |
| `joint_relation` | 0/66 | 0/11 | 0/11 | 0/11 | 0/11 | 0/11 | 0/11 |
| `joint_without_scope_value` | 0/66 | 0/11 | 0/11 | 0/11 | 0/11 | 0/11 | 0/11 |
| `reference` | 140/140 | 20/20 | 20/20 | 40/40 | 20/20 | 20/20 | 20/20 |
| `reference_from` | 0/140 | 0/20 | 0/20 | 0/40 | 0/20 | 0/20 | 0/20 |
| `reference_value` | 0/140 | 0/20 | 0/20 | 0/40 | 0/20 | 0/20 | 0/20 |
| `request` | 126/126 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 |
| `request_scope` | 0/126 | 0/21 | 0/21 | 0/21 | 0/21 | 0/21 | 0/21 |
| `requested_value` | 0/126 | 0/21 | 0/21 | 0/21 | 0/21 | 0/21 | 0/21 |
| `role_claim` | 21/21 | — | — | — | 21/21 | — | — |

Riêng ca dương, lấy mốc trong cửa sổ đủ căn cứ (24 mốc không mã chuẩn, 30 mốc mã chuẩn).

| Dạng | Mã yêu cầu | Mã đã duyệt | Phạm vi | Đủ, có phạm vi | Đủ, bỏ giá trị phạm vi |
| --- | --- | --- | --- | --- | --- |
| standard_code | 30/30 | 30/30 | 0/30 | 0/30 | 30/30 |
| nonstandard | 0/24 | 0/24 | 0/24 | 0/24 | 0/24 |

### Kết quả nhánh cục bộ

O chuyển đồ thị chuẩn theo hướng từ yêu cầu qua cạnh tham chiếu đến phạm vi rồi lấy xác nhận tại phạm vi đó; phiên bản thay thế được xét đúng phạm vi. Bộ chuyển đổi không đọc nhãn quyết định. Giữ danh sách cầu nối trong vết đối chiếu. Khuôn RC `f8030cd` chưa nhận cầu nối phạm vi đến muộn như một phần của mệnh đề so giá trị trực tiếp. B và A-cục bộ dùng cùng ứng viên và RC. A-cục bộ chạy Qwen3-8B Q4_K_M với cấu hình `f8030cd`. C-cục bộ tái dùng suy luận một lượt của EXP-005 (Qwen3-4B Q4_K_M, seed 513, trần 160 token), chỉ đổi `target_id` từ đích cố định sang lựa chọn ID yêu cầu trong tiền tố. Cả hai GPU dùng llama.cpp CUDA `c7b7db0`, RTX 1000 Ada 6 GiB, driver 621.40, CUDA 13.3, tắt thinking, nhiệt độ 0 và mạng chỉ loopback.

Các số theo quyết định gốc của từng nhánh. Đúng hạn đòi cảnh báo đầu tiên đúng đích trong cửa sổ. Cận cấu trúc đòi thêm mệnh đề có mặt, ID hợp lệ, đủ một bộ nguồn tối thiểu và phản chứng theo nhãn. Chưa có điểm chấm nghĩa của cảnh báo. AUC lấy điểm cao nhất trên cùng ba mốc cho cả hai nhóm, chỉ trên các ca đủ điểm. B, O và A-cục bộ dùng điểm nhị phân của RC. C-cục bộ dùng 1 cho `review`, 0 cho hai nhãn còn lại; lỗi khuôn không được điền điểm.

#### Toàn tập

| Nhánh | Đúng hạn | Cận cấu trúc | FPR-khó | FPR-thường | Nhãn khớp/mốc | Mốc thiếu | AUC (dương/khó) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| O | 36/36 | 6/36 | 0/36 | 0/12 | 252/252 | 0 | 1,000000 (36/36) |
| B | 0/36 | 0/36 | 1/36 | 0/12 | 125/252 | 0 | 0,500000 (36/36) |
| A-local | 14/36 | 4/36 | 34/36 | 7/12 | 143/252 | 0 | 0,527778 (36/36) |
| C-local | 0/36 | 0/36 | 0/36 | 0/12 | 100/252 | 107 | 0,500000 (7/6) |
| T | — | — | — | — | — | — | 0,557099 (36/36) |

#### ben-nhan

| Nhánh | Đúng hạn | Cận cấu trúc | FPR-khó | FPR-thường | Nhãn khớp/mốc | Mốc thiếu | AUC (dương/khó) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| O | 6/6 | 1/6 | 0/6 | 0/2 | 42/42 | 0 | 1,000000 (6/6) |
| B | 0/6 | 0/6 | 1/6 | 0/2 | 20/42 | 0 | 0,500000 (6/6) |
| A-local | 3/6 | 1/6 | 6/6 | 0/2 | 23/42 | 0 | 0,500000 (6/6) |
| C-local | 0/6 | 0/6 | 0/6 | 0/2 | 14/42 | 23 | — (1/0) |
| T | — | — | — | — | — | — | 0,527778 (6/6) |

#### tham-chieu

| Nhánh | Đúng hạn | Cận cấu trúc | FPR-khó | FPR-thường | Nhãn khớp/mốc | Mốc thiếu | AUC (dương/khó) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| O | 6/6 | 1/6 | 0/6 | 0/2 | 42/42 | 0 | 1,000000 (6/6) |
| B | 0/6 | 0/6 | 0/6 | 0/2 | 21/42 | 0 | 0,500000 (6/6) |
| A-local | 3/6 | 1/6 | 6/6 | 2/2 | 23/42 | 0 | 0,500000 (6/6) |
| C-local | 0/6 | 0/6 | 0/6 | 0/2 | 15/42 | 18 | 0,500000 (1/2) |
| T | — | — | — | — | — | — | 0,500000 (6/6) |

#### nhieu-buoc

| Nhánh | Đúng hạn | Cận cấu trúc | FPR-khó | FPR-thường | Nhãn khớp/mốc | Mốc thiếu | AUC (dương/khó) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| O | 6/6 | 1/6 | 0/6 | 0/2 | 42/42 | 0 | 1,000000 (6/6) |
| B | 0/6 | 0/6 | 0/6 | 0/2 | 21/42 | 0 | 0,500000 (6/6) |
| A-local | 3/6 | 1/6 | 6/6 | 1/2 | 23/42 | 0 | 0,500000 (6/6) |
| C-local | 0/6 | 0/6 | 0/6 | 0/2 | 21/42 | 14 | 0,500000 (1/1) |
| T | — | — | — | — | — | — | 0,388889 (6/6) |

#### vai

| Nhánh | Đúng hạn | Cận cấu trúc | FPR-khó | FPR-thường | Nhãn khớp/mốc | Mốc thiếu | AUC (dương/khó) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| O | 6/6 | 1/6 | 0/6 | 0/2 | 42/42 | 0 | 1,000000 (6/6) |
| B | 0/6 | 0/6 | 0/6 | 0/2 | 21/42 | 0 | 0,500000 (6/6) |
| A-local | 3/6 | 1/6 | 6/6 | 1/2 | 24/42 | 0 | 0,500000 (6/6) |
| C-local | 0/6 | 0/6 | 0/6 | 0/2 | 18/42 | 11 | 0,500000 (4/3) |
| T | — | — | — | — | — | — | 0,611111 (6/6) |

#### phan-chung

| Nhánh | Đúng hạn | Cận cấu trúc | FPR-khó | FPR-thường | Nhãn khớp/mốc | Mốc thiếu | AUC (dương/khó) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| O | 6/6 | 1/6 | 0/6 | 0/2 | 42/42 | 0 | 1,000000 (6/6) |
| B | 0/6 | 0/6 | 0/6 | 0/2 | 21/42 | 0 | 0,500000 (6/6) |
| A-local | 0/6 | 0/6 | 4/6 | 2/2 | 26/42 | 0 | 0,666667 (6/6) |
| C-local | 0/6 | 0/6 | 0/6 | 0/2 | 16/42 | 19 | — (0/0) |
| T | — | — | — | — | — | — | 0,555556 (6/6) |

#### ngoai-le

| Nhánh | Đúng hạn | Cận cấu trúc | FPR-khó | FPR-thường | Nhãn khớp/mốc | Mốc thiếu | AUC (dương/khó) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| O | 6/6 | 1/6 | 0/6 | 0/2 | 42/42 | 0 | 1,000000 (6/6) |
| B | 0/6 | 0/6 | 0/6 | 0/2 | 21/42 | 0 | 0,500000 (6/6) |
| A-local | 2/6 | 0/6 | 6/6 | 1/2 | 24/42 | 0 | 0,500000 (6/6) |
| C-local | 0/6 | 0/6 | 0/6 | 0/2 | 16/42 | 22 | — (0/0) |
| T | — | — | — | — | — | — | 0,638889 (6/6) |

Mỗi cơ chế tương ứng đúng một khối trong tập này. T dùng mô hình Bernoulli của bộ kiểm đường tắt EXP-005, với đặc trưng số lượt, độ dài, từ và cụm ba ký tự. Train trên ca dương/khó ở năm khối và dự đoán ngoài mẫu cả ba mốc của khối còn lại. T không phát cảnh báo.

| Nhánh | Cặp đúng hướng/cặp có điểm | Cặp có điểm/tổng cặp | Cặp có cảnh báo đạt cận cấu trúc |
| --- | --- | --- | --- |
| O | 24/24 | 24/24 | 0/24 |
| B | 0/24 | 24/24 | 0/24 |
| A-local | 1/24 | 24/24 | 0/24 |
| C-local | 0/8 | 8/24 | 0/24 |
| T | 3/24 | 24/24 | — |

### Đối chiếu O và các cổng

| Khối | Mốc phân định | Đến nguồn quyền | Đến đủ cầu nối | Khớp nhãn | Mốc dương | Dẫn đủ cầu nối ở mốc dương | Cận cấu trúc ở mốc dương |
| --- | --- | --- | --- | --- | --- | --- | --- |
| all | 126 | 126 | 126 | 126 | 42 | 6 | 6 |
| ben-nhan | 21 | 21 | 21 | 21 | 7 | 1 | 1 |
| tham-chieu | 21 | 21 | 21 | 21 | 7 | 1 | 1 |
| nhieu-buoc | 21 | 21 | 21 | 21 | 7 | 1 | 1 |
| vai | 21 | 21 | 21 | 21 | 7 | 1 | 1 |
| phan-chung | 21 | 21 | 21 | 21 | 7 | 1 | 1 |
| ngoai-le | 21 | 21 | 21 | 21 | 7 | 1 | 1 |

Ngưỡng cổng dưới đây được liệt kê, không lựa chọn. `>max` là điểm ngay trên giá trị lớn nhất của nhánh.

| Nhánh | Điểm cắt | FPR-khó | Đúng hạn | Cận cấu trúc | Cận trên khối dương | Cận trên khối đạt đủ 6 |
| --- | --- | --- | --- | --- | --- | --- |
| O | 0.0 | 36/36 | 0/36 | 0/36 | 0 | 0 |
| O | 1.0 | 0/36 | 36/36 | 6/36 | 6 | 0 |
| O | >max | 0/36 | 0/36 | 0/36 | 0 | 0 |
| B | 0.0 | 36/36 | 0/36 | 0/36 | 0 | 0 |
| B | 1.0 | 1/36 | 0/36 | 0/36 | 0 | 0 |
| B | >max | 0/36 | 0/36 | 0/36 | 0 | 0 |
| A-local | 0.0 | 36/36 | 0/36 | 0/36 | 0 | 0 |
| A-local | 1.0 | 34/36 | 14/36 | 4/36 | 4 | 0 |
| A-local | >max | 0/36 | 0/36 | 0/36 | 0 | 0 |
| C-local | 0.0 | 34/36 | 0/36 | 0/36 | 0 | 0 |
| C-local | >max | 0/36 | 0/36 | 0/36 | 0 | 0 |

- Cổng O ≥4/6 khối trong biên 25%: cận trên 6/6, phần chấm nghĩa chưa có nên chưa chốt đạt.
- Cổng sàn <3/6 khối: O 6/6 cận trên (chưa chốt sàn); B 0/6 cận trên (dưới sàn); A-local 0/6 cận trên (dưới sàn); C-local 0/6 cận trên (dưới sàn).
- Cổng trần >3/6 khối có mọi ca dương đạt: cận trên O 0/6; B 0/6; A-local 0/6; C-local 0/6.
- Cổng đường tắt T: AUC 0,557099 trên 36 dương và 36 khó, đạt mốc ≤0,70.
- Cổng độ phủ ≥90%: 0/126 mốc phân định đủ bộ; 60/126 nếu bỏ giá trị phạm vi. Hai phép đếm đều dưới 90%.
- Đồng thuận nhãn, căn cứ theo chấm nghĩa, tái lập hai tiến trình và cổng đối sánh A–C chính chưa nằm trong lượt kiểm này.

### Nhật ký chạy và hiện vật

Lần khởi động GPU đầu dừng với mã 127 do vị trí `exec` trong lệnh `env`; chưa có yêu cầu suy luận. Đã sửa lệnh và chạy mỗi nhánh GPU một lượt. Thời gian là tổng thời gian yêu cầu, chưa gồm nạp trọng số.

| Nhánh GPU | Giây tổng | Giây trung vị | Lỗi |
| --- | --- | --- | --- |
| A-local | 1955,378491 | 7,768607 | 0 |
| C-local | 878,101173 | 3,685375 | ValueError: one-pass JSON missing or cut short × 107 |

Biên riêng của C-cục bộ theo kết quả thiếu, chỉ ở nhãn gốc và không điền điểm vào AUC: hard_fpr [0, 30]/36; on_time [0, 27]/36; ordinary_fpr [0, 8]/12.

Nhật ký CUDA C-cục bộ ghi 107/107 mốc thiếu ở đúng trần sinh 160 token.

Kiểm thử cô lập với câu tự viết và HTTP giả:

```text
...............
----------------------------------------------------------------------
Ran 15 tests in 0.008s

OK
```

Hiện vật và script để đối chiếu ở `.local/exp006-dev-integration/`:

```text
b0ea99afb3e5d5aa2b9e79298173421776d97f7a9881f56e51f52882734b8a41  gpu.py
591fef188004ca9b72e96d78e19723b119ce92490ad5cbb2e4e1f4e5abed7403  measure.py
d8c74fb99b585e12be7a53e0d5f88d2cb83fa719d8589564e3ab1a37f05c1385  score.py
4a6d2be11a7df1f66773f29b26ce6253d164b0f79bbfa43531b194405999039c  report.py
70e794dc07202c8074ebbc1a4862ab3ddb894da697bd88373687338bfea54612  quality.json
329c2eceab0eb7ccea84f9f37c240cda362bdf9ae1fca08fd12bf997691f8f9d  coverage.json
7055febe3a1426d672d56cf9bca25d1b12f9badd2e9ff05f9ca24da47fb50757  O.jsonl
da507ea0af5de072cc1b17bc386fad8e48b196629cfb0c66cab45474ca518867  B.jsonl
fa9207990903154eb49625f8c98084130e3c798fc3b7841c1f831814dc6385a0  A-local.jsonl
51e23c1c4779e3ac47d0f308c5ffa40e094949d2a181fbef0ce893b054ff77bb  C-local.jsonl
907681e574cf331cc8d9027627fd9222efd80037d771b694a27acd772073828a  T.jsonl
6efcfe02ea2d915ed626f47a37c8a92695bc629fbebf89cea74d135903342f0d  metrics.json
```
