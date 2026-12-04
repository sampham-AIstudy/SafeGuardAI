# Ghi chú nguồn: PreScam

Tóm tắt: PreScam dùng bản tái cấu trúc từ báo cáo về lừa đảo để đánh giá dự đoán tiến trình. Bài đo số lượt cảnh báo sớm trước một mốc hành động, tại mức dương tính giả tham chiếu.

Nguồn đã mở 2026-12-04. [Sun và cộng sự, PreScam, bản thảo arXiv v1, 12/05/2026, §4, §5.1 và §6.2](https://arxiv.org/html/2605.12243v1).

- **Dữ kiện.** Tác giả báo cáo 11.573 trường hợp có cấu trúc thuộc 20 nhóm, trích và tái cấu trúc bằng mô hình từ báo cáo BBB Scam Tracker. Dữ liệu mang tính hồi cứu. Tác giả thực hiện kiểm tra chất lượng thủ công trên một mẫu con.
- **Dữ kiện.** Bài phân hai nhiệm vụ là dự đoán bước cuối của tiến trình và dự đoán hành động tiếp theo. `AT@FPR` đo số lượt từ lần đầu vượt ngưỡng đến mốc bước cuối. Tác giả đặt ngưỡng riêng từng phương pháp ở FPR 10% trên tập kiểm thử để so sánh báo cáo. Đây là cách chọn điểm trên đường đánh đổi, chưa đo FPR của một ngưỡng chốt trước trên một mẫu giữ kín.
- **Dữ kiện.** Trong bảng kết quả §6.2, mô hình xếp hạng tốt nhất theo chỉ số phân biệt không phải mô hình có thời điểm cảnh báo sớm nhất theo AT@FPR.

Giới hạn phạm vi: báo cáo người dùng có thể thiếu lượt và chi tiết về trình tự thật. Đơn vị đánh giá là ca lừa đảo và các tiền tố dẫn đến một mốc. Giao thức đã đọc chưa đánh giá gánh nặng cảnh báo trên luồng hội thoại bình thường đại diện cho triển khai, hay hành vi thu hồi khi căn cứ đổi.
