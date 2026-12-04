# Ghi chú nguồn: PreScam

Tóm tắt: PreScam dùng bản tái cấu trúc từ báo cáo về lừa đảo để đánh giá dự đoán tiến trình. Bài đo số lượt cảnh báo sớm trước một mốc hành động, tại mức dương tính giả tham chiếu.

Nguồn đã mở 2026-12-04. [Sun và cộng sự, PreScam, bản thảo arXiv v1, 12/05/2026, §4, §5.1 và §6.2](https://arxiv.org/html/2605.12243v1).

- **Dữ kiện.** Tác giả báo cáo 11.573 trường hợp có cấu trúc thuộc 20 nhóm, trích và tái cấu trúc bằng mô hình từ báo cáo BBB Scam Tracker. Dữ liệu mang tính hồi cứu. Tác giả thực hiện kiểm tra chất lượng thủ công trên một mẫu con.
- **Dữ kiện.** Bài phân hai nhiệm vụ là dự đoán bước cuối của tiến trình (Real-time Termination Prediction) và dự đoán hành động tiếp theo. `AT@FPR` đo số lượt từ lần đầu vượt ngưỡng đến mốc bước cuối. Tác giả đặt ngưỡng riêng từng phương pháp sao cho FPR trên tập kiểm thử không vượt 10% để so sánh báo cáo. Đây là cách chọn điểm trên đường đánh đổi, chưa đo FPR của một ngưỡng chốt trước trên một mẫu giữ kín.
- **Dữ kiện.** Bảng 1 (§6.1–6.2) có đối chứng `position_only`, là hồi quy logistic chỉ dùng chỉ số lượt (AUC 77,6, AUPR 53,3). Cả bốn LLM zero-shot được thử (GPT-4o-mini, DeepSeek-V3.2, Qwen3-235B-A22, Grok-4.1-fast) có AUC 63,3–69,9 và AUPR 41,9–47,3, đều thấp hơn đối chứng này ở cả hai chỉ số. Bảng báo một giá trị cho mỗi phương pháp, không kèm độ biến thiên.
- **Dữ kiện.** Trong Bảng 1, mô hình xếp hạng tốt nhất theo chỉ số phân biệt (BERT) không phải mô hình có thời điểm cảnh báo sớm nhất theo AT@FPR (Grok-4.1-fast).

Giới hạn phạm vi: báo cáo người dùng có thể thiếu lượt và chi tiết về trình tự thật. Đơn vị đánh giá là ca lừa đảo và các tiền tố dẫn đến một mốc. Giao thức đã đọc chưa đánh giá gánh nặng cảnh báo trên luồng hội thoại bình thường đại diện cho triển khai, hay hành vi thu hồi khi căn cứ đổi.
