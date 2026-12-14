# Trạng thái
Cập nhật: 2026-12-14

**Đã mở lại theo [D45](decisions.md#d45-mở-lại-nghiên-cứu-theo-mốc). Mốc 1 đang thực hiện.** Đích là phát lại cùng một diễn tiến và lần từ quyết định trên màn hình người nhận về cách hiểu, căn cứ và phản chứng hệ thực sự đã mở ở thời điểm đó.

- **Engineer** đã nhận phần ghép đường nhận nguồn, nhận biết, trí nhớ, tìm lại, suy luận và quyết định với màn hình Lab. Vết phải ghi mô hình thực chạy, người nhận, thời điểm hành động và hiển thị. Kiểm riêng kết quả về muộn và việc thu quyền sau khi thẻ đã hiện.
- **Researcher** đã nhận phần chốt cách chọn tiền tố từ dữ liệu có sẵn, so với V1 trên cùng đầu vào và đối chiếu trường hợp tự tìm nguồn với trường hợp được cấp đủ căn cứ. Nhãn chỉ dùng để chấm.
- **Lead** chịu trách nhiệm phát lại bản ghép, đối chiếu lời trên màn hình với nguồn còn quyền và ghi sai khác. **Reviewer** sẽ nhận bản chạy có phiên bản để kiểm độc lập trước kết luận.
- **Tiêu chí xét mốc.** Kiểm được hệ giữ hay loại giả thuyết nào, lấy lại nguồn nào, lý do chọn im lặng, hỏi hoặc cảnh báo, và người nhận thực thấy gì. So với V1 về bỏ sót và làm phiền trong phạm vi nhãn cho phép. Ca kỹ thuật chỉ chứng minh hành vi tích hợp. Nếu thất bại, xác định bước đầu tiên có bằng chứng sai để chọn vòng tiếp. Chưa có kết quả M1 hay quyết định cần người dùng.

Mục tiêu theo [Vision](vision.md), D5 và D35/D39. Nền tham chiếu là V1, EXP-017 và Messaging Platform đã nghiệm thu D38. Spec sản phẩm chưa có. [Hướng dẫn Lab](project/lab-guide.md).

Quyền nghiên cứu tích hợp, dữ liệu công khai, kiểm chứng theo rủi ro, giới hạn dịch vụ và điều kiện dừng toàn đội theo [D41](decisions.md#d41-quyền-vận-hành-và-thực-nghiệm-nghiên-cứu). Lead cập nhật thực trạng và ghi quyết định đã xác lập. Các quyết định về sản phẩm và quyền quan sát thực tế còn mở. Bản sao mã cũ vẫn cùng máy.

Thăm dò chữ–ảnh đầu tiên trên dữ liệu phát triển: khi hoán đổi hai bên nhận trên phiếu, Clef-omni đổi đúng cả bốn lựa chọn nêu rõ khoản, nhưng vẫn chọn một bên ở cả hai lượt thiếu dấu phân biệt. [Thiết kế và vết](../experiments/clef_quy_chieu/ket-qua.md). Chưa có kết quả của vòng Clef–Qwen đến màn hình người nhận.

Theo [D43](decisions.md#d43-dùng-dữ-liệu-nghiên-cứu-đã-có), dùng SGC-250 và bộ ngoài có sẵn. Chỉ tạo ca tối thiểu để kiểm thử kỹ thuật.

Hai mốc đã hoàn thành trước khi dừng là [V1 trên SGC-250](../experiments/sgc_v1/README.md) và [bộ đọc cùng hai cách tìm trên BABILong](experiments/babilong-truy-xuat-cuc-bo.md). Phần còn dở là ghép đường giao nguồn, nhận biết, trí nhớ và suy luận với quyết định và vòng đời thẻ trên cùng một phiên.

Đọc tiếp tại [bản đồ tri thức](README.md).
