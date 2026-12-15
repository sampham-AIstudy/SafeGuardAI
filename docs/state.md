# Trạng thái
Cập nhật: 2026-12-15

**Đã mở lại theo [D45](decisions.md#d45-mở-lại-nghiên-cứu-theo-mốc). Mốc 1 đang thực hiện.** Đích là phát lại cùng một diễn tiến và lần từ quyết định trên màn hình người nhận về cách hiểu, căn cứ và phản chứng hệ thực sự đã mở ở thời điểm đó.

- **Bản ghép** `9c3b659` chạy Qwen3-4B và Qwen3-VL-4B cục bộ. Lead phát lại bằng `python3 -m experiments.m1.run .local/m1-lead-text-01 --fixture-text` (đổi thư mục khi chạy lại). Khớp cả ba trạng thái thẻ với `.local/m1-text-lifecycle-final/trace.jsonl` của Engineer. Hai thẻ bị gỡ khi thu quyền, kết quả muộn bị loại. Xác nhận trình duyệt thuộc lượt Engineer. Với ảnh, hai đầu ra đúng hạn thiếu nguồn ủng hộ nên chưa kiểm được gỡ thẻ ảnh đã hiện.
- **Sai khác đã kiểm.** Ở phi-B, bảng ghi ví cho từng khoản, lời nhắn chỉ yêu cầu chuyển phí. System 1 đã thêm giả thuyết yêu cầu chuyển cọc. System 2 đưa cả hai yêu cầu lên thẻ. Ở SGC-250, ca 11 lượt 12 (đếm từ 0), System 1 nhận ra bên kia đòi tiền. System 2 biến lời đòi phí hải quan chưa kiểm chứng thành chỉ dẫn chuyển 3 triệu. Lab nhận lệnh tạo thẻ cho A. Xem `.local/m1-diagnostic/m1-sgc-01/trace.jsonl` và đầu vào `sgc/inputs.jsonl` trong cùng gói. Chưa xác nhận trình duyệt trên SGC.
- **[Chẩn đoán](../experiments/m1_diagnostic/README.md)** theo [giao thức](../experiments/m1_diagnostic/protocol.md). M1 báo trước mốc 6/8 ca dương và báo nhầm 7/7 ca lành chấm được. Một ca lỗi nguồn nên thiếu điểm toàn mẫu. Trong 164 lượt có 107 hỏi, 54 cảnh báo, 2 im lặng, 1 lỗi. Đây là hành động theo lượt, gồm cập nhật thẻ. Dữ liệu từng dùng, không suy rộng ra người dùng thật.
- **Đang xét mốc.** Cần kiểm độc lập lệnh đầu tiên, nội dung và nguồn. Ưu tiên kiểm cách phân biệt lời kể, yêu cầu và căn cứ độc lập trước khi khuyến nghị hành động. Đo cả báo nhầm, bỏ sót và thẻ hỏi. Chưa có quyết định cần người dùng.

Mục tiêu theo [Vision](vision.md), D5 và D35/D39. Nền tham chiếu là V1, EXP-017 và Messaging Platform đã nghiệm thu D38. Spec sản phẩm chưa có. [Hướng dẫn Lab](project/lab-guide.md).

Quyền nghiên cứu tích hợp, dữ liệu công khai, kiểm chứng theo rủi ro, giới hạn dịch vụ và điều kiện dừng toàn đội theo [D41](decisions.md#d41-quyền-vận-hành-và-thực-nghiệm-nghiên-cứu). Lead cập nhật thực trạng và ghi quyết định đã xác lập. Các quyết định về sản phẩm và quyền quan sát thực tế còn mở. Bản sao mã cũ vẫn cùng máy.

Thăm dò chữ–ảnh đầu tiên trên dữ liệu phát triển: khi hoán đổi hai bên nhận trên phiếu, Clef-omni đổi đúng cả bốn lựa chọn nêu rõ khoản, nhưng vẫn chọn một bên ở cả hai lượt thiếu dấu phân biệt. [Thiết kế và vết](../experiments/clef_quy_chieu/ket-qua.md). Chưa có kết quả của vòng Clef–Qwen đến màn hình người nhận.

Theo [D43](decisions.md#d43-dùng-dữ-liệu-nghiên-cứu-đã-có), dùng SGC-250 và bộ ngoài có sẵn. Chỉ tạo ca tối thiểu để kiểm thử kỹ thuật.

Hai mốc đã hoàn thành trước khi dừng là [V1 trên SGC-250](../experiments/sgc_v1/README.md) và [bộ đọc cùng hai cách tìm trên BABILong](experiments/babilong-truy-xuat-cuc-bo.md).

Đọc tiếp tại [bản đồ tri thức](README.md).
