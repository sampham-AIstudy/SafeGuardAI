# EXP-006 — Nhật ký

## Kiểm tích hợp cục bộ trên tập phát triển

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
