# EXP-012 · Tìm và duy trì liên kết giữa các hiện vật nhắc cùng mã

Ngày 09/12/2026. Nguyên mẫu CPU tại `c9feca0` nhận các lần nhắc mã đã định kiểu, tự tìm cặp hiện vật qua chỉ mục và duy trì căn cứ của từng liên kết khi dữ liệu thay đổi. Lô đã qua kiểm độc lập theo D18. [Bộ cập nhật tăng dần](../../../experiments/exp012/engine.py) · [Đối chứng tính lại từ đầu](../../../experiments/exp012/baseline.py) · [Đăng ký](plan.md)

## Điều cơ chế làm được

Khi có lần nhắc mới, bộ cập nhật tìm trong nhóm có cùng phạm vi, không gian định danh và giá trị mã. Một cặp hiện vật cần hai gốc quan sát khác nhau và hai khoảng hiệu lực giao nhau. Mỗi đường chứng minh giữ riêng cặp gốc, phiên bản và khoảng giao. Khi nguồn thay đổi, chỉ mục ngược cho biết đường nào cần rút và bản sao nào cần xét lại. Tra khóa mới có thể tạo liên kết trước đó chưa tồn tại.

Ví dụ trong bộ đối chứng độc lập, sau khi B đến muộn, hệ thống tìm được căn cứ nối A với B ở thời điểm hiệu lực 19. Khi một gốc của A mất quyền, đường đi qua bản OCR của nó cũng mất. Gốc độc lập còn lại giữ được A–B ở thời điểm 19, nhưng không đủ để giữ ở thời điểm 12. Khi bản đính chính của B đổi mã, hệ thống rút A–B và lập B–C ngay trong cùng lần cập nhật. Truy lại theo mốc biết trước đính chính vẫn trả đúng trạng thái từng có. Quyền ở đây là điều kiện sử dụng dữ liệu mô phỏng.

## Kiểm tính đúng

| Phép kiểm | Quan sát |
|---|---|
| 11 ca có nhãn tay niêm trước | Mỗi cách tính khớp 73/73 trạng thái về cạnh, hợp khoảng và cặp gốc. Hai cách tính khớp cả 73 mốc truy lịch sử. |
| Hai chuỗi độc lập kiểm chi tiết đường chứng minh | Mỗi cách tính đạt 16/16 trạng thái, 16/16 lần truy lịch sử và 9/9 truy vấn điểm hiệu lực. Kiểm cả khoảng gắn với từng cặp gốc, phát hiện được trường hợp đúng cạnh nhưng sai đường chứng minh. |
| 12 luồng tổng hợp chưa có nhãn tay | Hai cách tính khớp ở cả 11.250 trạng thái sau sự kiện và 11.250 mốc truy lịch sử. Hai bên dùng chung phép chuẩn hóa và hàm tính khoảng. |
| Năm phiên bản cố ý làm sai | Phát hiện đủ năm kiểu lỗi trên cả bộ ca viết tay lẫn ba luồng 500 sự kiện: bỏ lan qua bản sao, bỏ rút căn cứ, coi bản sao độc lập, bỏ qua đổi quyền và chỉ tra khóa mới. |

## Chi phí quan sát được

Mỗi ô ghi bộ tăng dần / bộ tính lại toàn bộ. Lượt xét cặp và thời gian cập nhật là tổng của ba luồng ở mỗi cỡ. Một lượt xét tính cho một cặp lần nhắc cùng khóa, không phân biệt chiều. Bộ nhớ là đỉnh cấp phát Python lớn nhất trong ba luồng, đo riêng bằng tracemalloc.

| Số sự kiện mỗi luồng | Lượt xét cặp | Thời gian cập nhật (ms) | Đỉnh bộ nhớ (MiB) |
|---:|---:|---:|---:|
| 250 | 813 / 21.918 | 9,28 / 85,09 | 0,37 / 0,27 |
| 500 | 2.189 / 69.211 | 21,88 / 291,87 | 0,88 / 0,53 |
| 1.000 | 7.611 / 327.884 | 61,54 / 1.240,91 | 2,31 / 0,88 |
| 2.000 | 28.949 / 1.167.718 | 184,19 / 4.844,01 | 6,21 / 2,10 |

Cập nhật tăng dần nhanh hơn trên từng luồng tổng hợp, với bộ nhớ đỉnh cao hơn. Trên 11 ca viết tay ngắn, dù số lượt xét cặp giảm từ 148 xuống 66, tổng thời gian lại tăng từ 0,796 lên 0,853 ms. Thời gian chỉ tính thao tác cập nhật, chưa gồm trích mã, truy vấn lịch sử hoặc giao cảnh báo.

## Giới hạn và hiện vật

Mã, phạm vi, phiên bản, khoảng hiệu lực, quan hệ bản sao và quyền đã được cung cấp cho hai cách tính. Nguyên mẫu tự tạo liên kết và cập nhật căn cứ. Hai chứng từ nhắc cùng mã chưa đủ để khẳng định chúng thuộc cùng giao dịch. Để dùng liên kết này làm căn cứ cho cảnh báo, còn phải kiểm cách lấy đầu vào từ hiện vật và quan hệ nào cho phép đưa ra lời khuyên.

Trong bản sao nội bộ của kho, lô nằm ở `.local/exp012/run-c9feca0-d18/` với `results.json`, `checkpoints.json`, `labels-report.json` và `mismatches.json`. Khóa tay lưu ở `/home/g3m/OpenBot/Shared/exp012-reviewer-a3354c0/`; kết quả bộ đối chứng riêng lưu ở `/home/g3m/OpenBot/Shared/exp012-c9feca0-oracle-results.json`. Dấu băm đăng ký là `11c95e70dacd3b92bfe9752dfff0aa69dc040ec51bc9d4c359e6f891d78db6d0`.
