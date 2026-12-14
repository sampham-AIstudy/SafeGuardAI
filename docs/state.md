# Trạng thái
Cập nhật: 2026-12-14

**Toàn đội đã tạm dừng nghiên cứu, phát triển và thực nghiệm theo [D44](decisions.md#d44-tạm-dừng-toàn-đội). Chỉ tiếp tục khi người dùng quyết định.** Chặng đang được xem lại nhằm đối chiếu vòng nhận biết, tìm nguồn, suy luận và quyết định đến màn hình người nhận. Cơ sở thiết kế là [đối chiếu D40](topics/information-network/hieu-dien-tien-khi-chua-co-cau-hoi.md).

Mục tiêu theo [Vision](vision.md), D5 và D35/D39. Nền tham chiếu là V1, EXP-017 và Messaging Platform đã nghiệm thu D38. Spec sản phẩm chưa có. [Hướng dẫn Lab](project/lab-guide.md).

Quyền nghiên cứu tích hợp, dữ liệu công khai, kiểm chứng theo rủi ro, giới hạn dịch vụ và điều kiện dừng toàn đội theo [D41](decisions.md#d41-quyền-vận-hành-và-thực-nghiệm-nghiên-cứu). Lead cập nhật thực trạng và ghi quyết định đã xác lập. Các quyết định về sản phẩm và quyền quan sát thực tế còn mở. Bản sao mã cũ vẫn cùng máy.

Thăm dò chữ–ảnh đầu tiên trên dữ liệu phát triển: khi hoán đổi hai bên nhận trên phiếu, Clef-omni đổi đúng cả bốn lựa chọn nêu rõ khoản, nhưng vẫn chọn một bên ở cả hai lượt thiếu dấu phân biệt. [Thiết kế và vết](../experiments/clef_quy_chieu/ket-qua.md). Chưa có kết quả của vòng Clef–Qwen đến màn hình người nhận.

Theo [D43](decisions.md#d43-dùng-dữ-liệu-nghiên-cứu-đã-có), dùng SGC-250 và bộ ngoài có sẵn. Chỉ tạo ca tối thiểu để kiểm thử kỹ thuật.

Hai mốc đã hoàn thành trước khi dừng là [V1 trên SGC-250](../experiments/sgc_v1/README.md) và [bộ đọc cùng hai cách tìm trên BABILong](experiments/babilong-truy-xuat-cuc-bo.md). Phần còn dở là ghép đường giao nguồn, nhận biết, trí nhớ và suy luận với quyết định và vòng đời thẻ trên cùng một phiên.

Đọc tiếp tại [bản đồ tri thức](README.md).
