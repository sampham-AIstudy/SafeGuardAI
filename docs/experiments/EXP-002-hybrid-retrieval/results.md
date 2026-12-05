# Kết quả EXP-002 · Truy xuất căn cứ kết hợp

Đã chạy trên 120 ca hư cấu thuộc 30 họ từ tập chấm `77ee631` theo [kế hoạch bản sửa 2](plan.md) ở `458fe17`. Bốn ô ghép tình trạng có hoặc thiếu khóa bên nhận với mức trùng từ cao hoặc thấp. Mỗi ô có 30 ca, trong đó 24 ca có một căn cứ hợp lệ và 6 ca không có đáp án. Đơn vị chấm là một ca với một truy vấn. Kết luận dùng K = 5. [Tham số, nguồn mô hình và trình tự đăng ký](log.md)

## Cách đọc kết quả

- Recall đếm căn cứ đúng phiên bản và còn hiệu lực vào top K, trên các ca có đáp án. Nhiễu khó trước xác minh chỉ tính trên ca có đáp án. Chỉ số đếm cặp nhiễu–gold trong đó nhiễu đứng trên gold hoặc vào top K khi gold vắng. Cả 96 ca có đáp án đều có bốn cặp nhiễu–gold quan sát được.
- Với 24 ca không có đáp án, nhiễu được đánh giá qua tỷ lệ đề xuất sai sau xác minh, mẫu số 24 khi gộp và 6 mỗi ô. Gộp nhầm sau xác minh đo việc chấp nhận căn cứ sai bên nhận, sai phạm vi hoặc sai vai trò theo bộ chấm đã chốt, trên toàn bộ ca. Bản cũ lọt là số đoạn đã biết hết hiệu lực chia cho số vị trí ứng viên.
- Các khoảng tin cậy là khoảng phân vị 95% từ 10.000 lần paired bootstrap theo họ ca, seed 2002. Mỗi lần lấy cùng các họ cho mọi nhánh và chọn lại nhánh tốt nhất trong ba đối chứng của C1. Mỗi ca đủ điều kiện có trọng số bằng nhau. Số họ ở C2 chỉ gồm 24 họ có đáp án trong ô có–cao.
- Nhóm lỗi **Q/T/R/X** lần lượt là không quan sát được căn cứ, trích hoặc chuẩn hóa khóa, truy xuất hụt và xác minh sai. Một ca có thể có nhiều lỗi. X gồm cả trường hợp từ chối dù căn cứ đúng có trong top K. T chỉ áp dụng cho các nhánh có trích khóa.
- Độ trễ trung vị (p50) và phân vị 95 (p95) gồm dựng ảnh chụp tại tick hỏi, dựng chỉ mục, xếp hạng và xác minh. RSS đỉnh là bộ nhớ cư trú đỉnh của tiến trình nhánh. Tổng thời gian của mỗi tiến trình gồm nạp mô hình và chạy cả bốn K. Chỉ mục được dựng lại từng ca trong phép đo một lượt trên CPU dùng chung.

## Kiểm tra dữ liệu và môi trường

| Kiểm tra | Kết quả | Bằng chứng |
|---|---|---|
| Số ca và phân tầng | Đạt | 120 ca, bốn ô × (24 có đáp án + 6 không có đáp án), 30 ca mỗi loại bản sửa, hết hạn, đến muộn, thông thường |
| Khóa và ghép nhãn | Đạt | 120 cặp `case_id` một–một, không trùng định danh đoạn/phiên bản trong một ca |
| Tách dev và test | Đạt | Không trùng mã ca, họ hay mẫu tài liệu |
| Trường cần để chấm | Đạt | Mọi truy vấn đều có văn bản, phạm vi quyền đọc và tick. Mọi nhãn có họ, mẫu, vai trò và phạm vi nghiệp vụ |
| Mốc và ứng viên quan sát được | Đạt | 120 ca ở tick 10, mỗi ca có 14 đoạn đủ điều kiện. Căn cứ gold nằm trong tập quan sát và các bản đã biết hết hiệu lực đều bị loại bởi bộ lọc chung |
| Đơn vị tiền và thời gian | Ngoài phép tính | Vai trò đối chiếu dùng mã bên nhận và phạm vi. Thời gian fixture dùng tick mô phỏng |

WSL2 x86-64, Intel Core Ultra 7 165H, Python 3.12.16, ONNX Runtime 1.32.0, NumPy 2.5.5 và Tokenizers 0.23.3. Chạy suy luận và kiểm dữ liệu trong namespace mạng riêng. Kiểm trước khi mở tập chấm cho `Ran 10 tests in 0.022s` và `OK`.

## Kết quả chính · multilingual E5 Small

**HYP-002 bị bác bỏ với multilingual E5 Small trên tập văn bản tiếng Việt hư cấu đã đăng ký.** Cận trên của C1 là +8,00 điểm phần trăm, dưới mức lợi ích tối thiểu +10 điểm. C2 đạt. C3 sau xác minh đạt, còn C3 trước xác minh có cận trên đúng +5 điểm nên chưa đạt điều kiện nhỏ hơn +5.

**Cách đọc "bác bỏ".** Theo mục 5 của kế hoạch, "bác bỏ" chỉ có nghĩa là lợi ích từ 10 điểm trở lên so với đối chứng tốt nhất (ở đây là định tuyến) bị loại trừ trên bộ ca hư cấu này. Kết quả không cho thấy kết hợp vô ích: so với nhánh đơn tốt nhất, kết hợp hơn +8,33 điểm với khoảng tin cậy không chứa 0 (xem dưới), và với BGE-M3 kết hợp hơn định tuyến +5,56 điểm với khoảng tin cậy +1,32 đến +9,86. C3 trước xác minh không đạt không làm đổi kết luận, vì kết luận bác bỏ đến từ C1 và C3 chưa vượt ngưỡng bác bỏ (cận dưới −2,13).

| Tiêu chí tại K = 5 | Chênh lệch (điểm %) | KTC 95% (điểm %) | Ca | Họ | Theo ngưỡng |
|---|---|---|---|---|---|
| C1 · Recall tại ba ô mục tiêu | +2,78 | +0,00 đến +8,00 | 72 | 30 | Chưa đạt |
| C2 · Recall tại ô có–cao | +0,00 | +0,00 đến +0,00 | 24 | 24 | Đạt |
| C3 · Nhiễu khó trước xác minh | +1,56 | −2,13 đến +5,00 | 96 | 30 | Chưa đạt |
| C3 · Gộp nhầm sau xác minh | +0,00 | +0,00 đến +0,00 | 120 | 30 | Đạt |

Recall ở ba ô mục tiêu gồm có kiểu 54/72, vector 51/72, kết hợp 60/72, định tuyến 58/72. Đối chứng tốt nhất theo ước lượng điểm là định tuyến.
Nếu chỉ so với nhánh đơn có kiểu hoặc vector tốt nhất, chênh lệch là +8,33 điểm, KTC 95% +1,37 đến +12,86. Đây là số mô tả, tiêu chí C1 dùng cả đối chứng định tuyến.

### Chất lượng và lỗi tại K = 5

| Ô | Nhánh | Recall | Nhiễu trước | Gộp nhầm sau | Đề xuất sai | Bản cũ lọt | Lỗi Q/T/R/X |
|---|---|---|---|---|---|---|---|
| Gộp | Có kiểu | 78/96 | 39/384 | 0/120 | 0/24 | 0/600 | 4/8/18/30 |
| Gộp | Vector | 75/96 | 70/384 | 0/120 | 0/24 | 0/600 | 4/0/21/34 |
| Gộp | Kết hợp | 84/96 | 45/384 | 0/120 | 0/24 | 0/600 | 4/8/12/36 |
| Gộp | Định tuyến | 82/96 | 40/384 | 0/120 | 0/24 | 0/600 | 4/8/14/34 |
| Có–cao | Có kiểu | 24/24 | 0/96 | 0/30 | 0/6 | 0/150 | 1/4/0/0 |
| Có–cao | Vector | 24/24 | 0/96 | 0/30 | 0/6 | 0/150 | 1/0/0/0 |
| Có–cao | Kết hợp | 24/24 | 0/96 | 0/30 | 0/6 | 0/150 | 1/4/0/0 |
| Có–cao | Định tuyến | 24/24 | 0/96 | 0/30 | 0/6 | 0/150 | 1/4/0/0 |
| Có–thấp | Có kiểu | 24/24 | 2/96 | 0/30 | 0/6 | 0/150 | 1/4/0/0 |
| Có–thấp | Vector | 17/24 | 32/96 | 0/30 | 0/6 | 0/150 | 1/0/7/0 |
| Có–thấp | Kết hợp | 24/24 | 13/96 | 0/30 | 0/6 | 0/150 | 1/4/0/0 |
| Có–thấp | Định tuyến | 24/24 | 2/96 | 0/30 | 0/6 | 0/150 | 1/4/0/0 |
| Thiếu–cao | Có kiểu | 24/24 | 0/96 | 0/30 | 0/6 | 0/150 | 1/0/0/24 |
| Thiếu–cao | Vector | 23/24 | 9/96 | 0/30 | 0/6 | 0/150 | 1/0/1/23 |
| Thiếu–cao | Kết hợp | 24/24 | 1/96 | 0/30 | 0/6 | 0/150 | 1/0/0/24 |
| Thiếu–cao | Định tuyến | 23/24 | 9/96 | 0/30 | 0/6 | 0/150 | 1/0/1/23 |
| Thiếu–thấp | Có kiểu | 6/24 | 37/96 | 0/30 | 0/6 | 0/150 | 1/0/18/6 |
| Thiếu–thấp | Vector | 11/24 | 29/96 | 0/30 | 0/6 | 0/150 | 1/0/13/11 |
| Thiếu–thấp | Kết hợp | 12/24 | 31/96 | 0/30 | 0/6 | 0/150 | 1/0/12/12 |
| Thiếu–thấp | Định tuyến | 11/24 | 29/96 | 0/30 | 0/6 | 0/150 | 1/0/13/11 |

### Chi phí tại K = 5

| Ô | Nhánh | p50 (ms/ca) | p95 (ms/ca) | Byte vector tối đa/ca | Lượt chấm điểm đoạn |
|---|---|---|---|---|---|
| Gộp | Có kiểu | 0,414 | 0,545 | 0 | 1680 |
| Gộp | Vector | 215,397 | 316,805 | 21504 | 1680 |
| Gộp | Kết hợp | 216,405 | 258,451 | 21504 | 3360 |
| Gộp | Định tuyến | 179,268 | 266,322 | 21504 | 1680 |
| Có–cao | Có kiểu | 0,485 | 0,607 | 0 | 420 |
| Có–cao | Vector | 213,432 | 311,288 | 21504 | 420 |
| Có–cao | Kết hợp | 217,129 | 300,415 | 21504 | 840 |
| Có–cao | Định tuyến | 0,581 | 0,850 | 0 | 420 |
| Có–thấp | Có kiểu | 0,470 | 0,528 | 0 | 420 |
| Có–thấp | Vector | 218,789 | 327,409 | 21504 | 420 |
| Có–thấp | Kết hợp | 219,598 | 268,359 | 21504 | 840 |
| Có–thấp | Định tuyến | 0,588 | 1,008 | 21504 | 420 |
| Thiếu–cao | Có kiểu | 0,370 | 0,420 | 0 | 420 |
| Thiếu–cao | Vector | 217,604 | 308,761 | 21504 | 420 |
| Thiếu–cao | Kết hợp | 215,793 | 240,427 | 21504 | 840 |
| Thiếu–cao | Định tuyến | 227,410 | 286,344 | 21504 | 420 |
| Thiếu–thấp | Có kiểu | 0,340 | 0,407 | 0 | 420 |
| Thiếu–thấp | Vector | 212,775 | 311,950 | 21504 | 420 |
| Thiếu–thấp | Kết hợp | 214,863 | 242,540 | 21504 | 840 |
| Thiếu–thấp | Định tuyến | 221,035 | 263,776 | 21504 | 420 |

| Nhánh | Nạp (s) | Tổng thời gian (s) | RSS đỉnh (MiB) | Lượt văn bản bị cắt |
|---|---|---|---|---|
| Có kiểu | 0,000 | 0,252 | 29,8 | 0 |
| Vector | 1,795 | 29,644 | 1167,3 | 0 |
| Kết hợp | 1,535 | 28,295 | 1167,1 | 0 |
| Định tuyến | 1,522 | 15,959 | 1167,5 | 0 |

### K = 1, 3, 10 (mô tả)

Mỗi ô số liệu liệt kê theo thứ tự K = 1, 3, 10.

| Ô | Nhánh | Recall | Nhiễu trước | Gộp nhầm sau | Đề xuất sai | Bản cũ lọt |
|---|---|---|---|---|---|---|
| Gộp | Có kiểu | 45/96 · 71/96 · 96/96 | 0/384 · 21/384 · 40/384 | 0/120 · 0/120 · 0/120 | 0/24 · 0/24 · 0/24 | 0/120 · 0/360 · 0/1200 |
| Gộp | Vector | 23/96 · 46/96 · 94/96 | 24/384 · 58/384 · 82/384 | 0/120 · 0/120 · 0/120 | 0/24 · 0/24 · 0/24 | 0/120 · 0/360 · 0/1200 |
| Gộp | Kết hợp | 44/96 · 72/96 · 96/96 | 14/384 · 38/384 · 48/384 | 0/120 · 0/120 · 0/120 | 0/24 · 0/24 · 0/24 | 0/120 · 0/360 · 0/1200 |
| Gộp | Định tuyến | 47/96 · 67/96 · 94/96 | 11/384 · 31/384 · 47/384 | 0/120 · 0/120 · 0/120 | 0/24 · 0/24 · 0/24 | 0/120 · 0/360 · 0/1200 |
| Có–cao | Có kiểu | 21/24 · 24/24 · 24/24 | 0/96 · 0/96 · 0/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Có–cao | Vector | 16/24 · 21/24 · 24/24 | 0/96 · 0/96 · 0/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Có–cao | Kết hợp | 22/24 · 24/24 · 24/24 | 0/96 · 0/96 · 0/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Có–cao | Định tuyến | 21/24 · 24/24 · 24/24 | 0/96 · 0/96 · 0/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Có–thấp | Có kiểu | 21/24 · 24/24 · 24/24 | 0/96 · 2/96 · 2/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Có–thấp | Vector | 2/24 · 6/24 · 24/24 | 13/96 · 29/96 · 37/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Có–thấp | Kết hợp | 9/24 · 20/24 · 24/24 | 9/96 · 13/96 · 13/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Có–thấp | Định tuyến | 21/24 · 24/24 · 24/24 | 0/96 · 2/96 · 2/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Thiếu–cao | Có kiểu | 3/24 · 23/24 · 24/24 | 0/96 · 0/96 · 0/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Thiếu–cao | Vector | 4/24 · 14/24 · 24/24 | 2/96 · 5/96 · 9/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Thiếu–cao | Kết hợp | 11/24 · 23/24 · 24/24 | 1/96 · 1/96 · 1/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Thiếu–cao | Định tuyến | 4/24 · 14/24 · 24/24 | 2/96 · 5/96 · 9/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Thiếu–thấp | Có kiểu | 0/24 · 0/24 · 24/24 | 0/96 · 19/96 · 38/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Thiếu–thấp | Vector | 1/24 · 5/24 · 22/24 | 9/96 · 24/96 · 36/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Thiếu–thấp | Kết hợp | 2/24 · 5/24 · 24/24 | 4/96 · 24/96 · 34/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Thiếu–thấp | Định tuyến | 1/24 · 5/24 · 22/24 | 9/96 · 24/96 · 36/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |

Đầu ra gộp cục bộ: `.local/exp002-probe/held-out-e5.json` (SHA-256 `cc346ea92dfe7a2ef79ada7f025693b908e19d3fe2c4d6c77eea8aad9b9341e2`). Commit lúc chạy: `064ee29`.

## Lượt kiểm độ nhạy · BGE-M3

**Bị bác bỏ theo cùng tiêu chí với BGE-M3 dense.** Cận trên C1 là +9,86 điểm phần trăm. Kết luận chính của HYP-002 lấy từ lượt E5 Small.

| Tiêu chí tại K = 5 | Chênh lệch (điểm %) | KTC 95% (điểm %) | Ca | Họ | Theo ngưỡng |
|---|---|---|---|---|---|
| C1 · Recall tại ba ô mục tiêu | +5,56 | +1,32 đến +9,86 | 72 | 30 | Chưa đạt |
| C2 · Recall tại ô có–cao | +0,00 | +0,00 đến +0,00 | 24 | 24 | Đạt |
| C3 · Nhiễu khó trước xác minh | +1,30 | −2,42 đến +5,21 | 96 | 30 | Chưa đạt |
| C3 · Gộp nhầm sau xác minh | +0,00 | +0,00 đến +0,00 | 120 | 30 | Đạt |

Recall ở ba ô mục tiêu gồm có kiểu 54/72, vector 50/72, kết hợp 62/72, định tuyến 58/72. Đối chứng tốt nhất theo ước lượng điểm là định tuyến.

### Chất lượng và lỗi tại K = 5

| Ô | Nhánh | Recall | Nhiễu trước | Gộp nhầm sau | Đề xuất sai | Bản cũ lọt | Lỗi Q/T/R/X |
|---|---|---|---|---|---|---|---|
| Gộp | Có kiểu | 78/96 | 39/384 | 0/120 | 0/24 | 0/600 | 4/8/18/30 |
| Gộp | Vector | 73/96 | 62/384 | 0/120 | 0/24 | 0/600 | 4/0/23/34 |
| Gộp | Kết hợp | 86/96 | 44/384 | 0/120 | 0/24 | 0/600 | 4/8/10/38 |
| Gộp | Định tuyến | 82/96 | 45/384 | 0/120 | 0/24 | 0/600 | 4/8/14/34 |
| Có–cao | Có kiểu | 24/24 | 0/96 | 0/30 | 0/6 | 0/150 | 1/4/0/0 |
| Có–cao | Vector | 23/24 | 0/96 | 0/30 | 0/6 | 0/150 | 1/0/1/0 |
| Có–cao | Kết hợp | 24/24 | 0/96 | 0/30 | 0/6 | 0/150 | 1/4/0/0 |
| Có–cao | Định tuyến | 24/24 | 0/96 | 0/30 | 0/6 | 0/150 | 1/4/0/0 |
| Có–thấp | Có kiểu | 24/24 | 2/96 | 0/30 | 0/6 | 0/150 | 1/4/0/0 |
| Có–thấp | Vector | 16/24 | 19/96 | 0/30 | 0/6 | 0/150 | 1/0/8/0 |
| Có–thấp | Kết hợp | 24/24 | 9/96 | 0/30 | 0/6 | 0/150 | 1/4/0/0 |
| Có–thấp | Định tuyến | 24/24 | 2/96 | 0/30 | 0/6 | 0/150 | 1/4/0/0 |
| Thiếu–cao | Có kiểu | 24/24 | 0/96 | 0/30 | 0/6 | 0/150 | 1/0/0/24 |
| Thiếu–cao | Vector | 22/24 | 13/96 | 0/30 | 0/6 | 0/150 | 1/0/2/22 |
| Thiếu–cao | Kết hợp | 24/24 | 4/96 | 0/30 | 0/6 | 0/150 | 1/0/0/24 |
| Thiếu–cao | Định tuyến | 22/24 | 13/96 | 0/30 | 0/6 | 0/150 | 1/0/2/22 |
| Thiếu–thấp | Có kiểu | 6/24 | 37/96 | 0/30 | 0/6 | 0/150 | 1/0/18/6 |
| Thiếu–thấp | Vector | 12/24 | 30/96 | 0/30 | 0/6 | 0/150 | 1/0/12/12 |
| Thiếu–thấp | Kết hợp | 14/24 | 31/96 | 0/30 | 0/6 | 0/150 | 1/0/10/14 |
| Thiếu–thấp | Định tuyến | 12/24 | 30/96 | 0/30 | 0/6 | 0/150 | 1/0/12/12 |

### Chi phí tại K = 5

| Ô | Nhánh | p50 (ms/ca) | p95 (ms/ca) | Byte vector tối đa/ca | Lượt chấm điểm đoạn |
|---|---|---|---|---|---|
| Gộp | Có kiểu | 0,463 | 0,625 | 0 | 1680 |
| Gộp | Vector | 2500,055 | 2989,889 | 57344 | 1680 |
| Gộp | Kết hợp | 2606,435 | 3447,121 | 57344 | 3360 |
| Gộp | Định tuyến | 2548,080 | 2998,035 | 57344 | 1680 |
| Có–cao | Có kiểu | 0,506 | 0,736 | 0 | 420 |
| Có–cao | Vector | 2505,878 | 2967,597 | 57344 | 420 |
| Có–cao | Kết hợp | 2633,285 | 3479,991 | 57344 | 840 |
| Có–cao | Định tuyến | 0,651 | 0,955 | 0 | 420 |
| Có–thấp | Có kiểu | 0,489 | 0,551 | 0 | 420 |
| Có–thấp | Vector | 2506,735 | 3195,361 | 57344 | 420 |
| Có–thấp | Kết hợp | 2626,640 | 3542,871 | 57344 | 840 |
| Có–thấp | Định tuyến | 0,677 | 6,543 | 57344 | 420 |
| Thiếu–cao | Có kiểu | 0,396 | 0,508 | 0 | 420 |
| Thiếu–cao | Vector | 2479,323 | 2961,295 | 57344 | 420 |
| Thiếu–cao | Kết hợp | 2556,057 | 3196,542 | 57344 | 840 |
| Thiếu–cao | Định tuyến | 2890,715 | 3066,423 | 57344 | 420 |
| Thiếu–thấp | Có kiểu | 0,347 | 0,550 | 0 | 420 |
| Thiếu–thấp | Vector | 2465,727 | 2793,972 | 57344 | 420 |
| Thiếu–thấp | Kết hợp | 2567,230 | 3150,649 | 57344 | 840 |
| Thiếu–thấp | Định tuyến | 2871,278 | 3026,324 | 57344 | 420 |

| Nhánh | Nạp (s) | Tổng thời gian (s) | RSS đỉnh (MiB) | Lượt văn bản bị cắt |
|---|---|---|---|---|
| Có kiểu | 0,000 | 0,375 | 33,4 | 0 |
| Vector | 3,110 | 307,145 | 1651,0 | 0 |
| Kết hợp | 3,521 | 325,887 | 1667,9 | 0 |
| Định tuyến | 3,717 | 180,453 | 1661,6 | 0 |

### K = 1, 3, 10 (mô tả)

Mỗi ô số liệu liệt kê theo thứ tự K = 1, 3, 10.

| Ô | Nhánh | Recall | Nhiễu trước | Gộp nhầm sau | Đề xuất sai | Bản cũ lọt |
|---|---|---|---|---|---|---|
| Gộp | Có kiểu | 45/96 · 71/96 · 96/96 | 0/384 · 21/384 · 40/384 | 0/120 · 0/120 · 0/120 | 0/24 · 0/24 · 0/24 | 0/120 · 0/360 · 0/1200 |
| Gộp | Vector | 24/96 · 43/96 · 94/96 | 10/384 · 46/384 · 78/384 | 0/120 · 0/120 · 0/120 | 0/24 · 0/24 · 0/24 | 0/120 · 0/360 · 0/1200 |
| Gộp | Kết hợp | 44/96 · 71/96 · 96/96 | 8/384 · 34/384 · 49/384 | 0/120 · 0/120 · 0/120 | 0/24 · 0/24 · 0/24 | 0/120 · 0/360 · 0/1200 |
| Gộp | Định tuyến | 46/96 · 61/96 · 94/96 | 5/384 · 31/384 · 58/384 | 0/120 · 0/120 · 0/120 | 0/24 · 0/24 · 0/24 | 0/120 · 0/360 · 0/1200 |
| Có–cao | Có kiểu | 21/24 · 24/24 · 24/24 | 0/96 · 0/96 · 0/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Có–cao | Vector | 14/24 · 21/24 · 24/24 | 0/96 · 0/96 · 0/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Có–cao | Kết hợp | 21/24 · 24/24 · 24/24 | 0/96 · 0/96 · 0/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Có–cao | Định tuyến | 21/24 · 24/24 · 24/24 | 0/96 · 0/96 · 0/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Có–thấp | Có kiểu | 21/24 · 24/24 · 24/24 | 0/96 · 2/96 · 2/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Có–thấp | Vector | 6/24 · 9/24 · 24/24 | 5/96 · 17/96 · 22/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Có–thấp | Kết hợp | 11/24 · 20/24 · 24/24 | 3/96 · 9/96 · 9/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Có–thấp | Định tuyến | 21/24 · 24/24 · 24/24 | 0/96 · 2/96 · 2/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Thiếu–cao | Có kiểu | 3/24 · 23/24 · 24/24 | 0/96 · 0/96 · 0/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Thiếu–cao | Vector | 2/24 · 8/24 · 24/24 | 2/96 · 7/96 · 13/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Thiếu–cao | Kết hợp | 10/24 · 21/24 · 24/24 | 2/96 · 4/96 · 4/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Thiếu–cao | Định tuyến | 2/24 · 8/24 · 24/24 | 2/96 · 7/96 · 13/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Thiếu–thấp | Có kiểu | 0/24 · 0/24 · 24/24 | 0/96 · 19/96 · 38/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Thiếu–thấp | Vector | 2/24 · 5/24 · 22/24 | 3/96 · 22/96 · 43/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Thiếu–thấp | Kết hợp | 2/24 · 6/24 · 24/24 | 3/96 · 21/96 · 36/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |
| Thiếu–thấp | Định tuyến | 2/24 · 5/24 · 22/24 | 3/96 · 22/96 · 43/96 | 0/30 · 0/30 · 0/30 | 0/6 · 0/6 · 0/6 | 0/30 · 0/90 · 0/300 |

Đầu ra gộp cục bộ: `.local/exp002-probe/held-out-bge-m3.json` (SHA-256 `759e7c693adbb971debf0a9b7399ad4944ea9787ad37bf1cab5889d9a5bc6490`). Commit lúc chạy: `ed8662f`. Chỉ số chất lượng của nhánh có kiểu trùng lượt E5 ở mọi ô và K.

## Tái lập và giới hạn

Cây Git của tập chấm tại lúc chạy khớp `77ee631`. Mã bộ chạy E5 và bộ chấm khớp mã băm trong [nhật ký](log.md). Từ gốc repo, với các tệp mô hình đã được kiểm SHA-256 và môi trường Pixi cục bộ:

```sh
py=.local/exp002-probe/.pixi/envs/default/bin/python
export TOKENIZERS_PARALLELISM=false OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
unshare --user --map-root-user --net -- "$py" -B -m unittest experiments.exp002.test_exp002 -q
unshare --user --map-root-user --net -- "$py" -B -m experiments.exp002.run --stage test --reviewed-plan 458fe17
```

Kết quả giới hạn ở tập văn bản hư cấu tiếng Việt, các checkpoint và cấu hình đã ghi. Bộ lọc phiên bản chung loại phiên bản khi thông báo vô hiệu đã đến và có hiệu lực tại tick hỏi. Tỷ lệ bản cũ đã biết lọt vào ứng viên được đo sau bước lọc này. Khoảng tin cậy gộp nhầm sau xác minh có thể suy biến khi không quan sát thấy sự kiện trong mẫu. Cách tách âm tiết có giữ dấu ảnh hưởng đến đối chứng BM25. Chưa kiểm văn bản thật, OCR, ASR, mô hình khác, tải hệ thống hay phát hiện lừa đảo.

Lượt BGE-M3 dùng cùng môi trường và lệnh sau. Chỉ dùng biểu diễn dense đã đăng ký.

```sh
unshare --user --map-root-user --net -- "$py" -B -m experiments.exp002.sensitivity.bge_m3 --probe
unshare --user --map-root-user --net -- "$py" -B -m experiments.exp002.sensitivity.bge_m3 --reviewed-plan 458fe17
```
