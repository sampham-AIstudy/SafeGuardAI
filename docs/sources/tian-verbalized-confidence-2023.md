# Ghi chú nguồn: verbalized confidence và xác suất token

Tóm tắt: Tian và cộng sự thử yêu cầu mô hình đã tinh chỉnh theo phản hồi người tự báo xác suất một câu trả lời đúng. Trên một số bài hỏi–đáp, điểm tự báo khớp tần suất tốt hơn xác suất token dùng làm đối chứng.

Nguồn đã mở 2026-12-04. [Just Ask for Calibration, EMNLP 2023](https://aclanthology.org/2023.emnlp-main.330/).

- **Dữ kiện.** Tác giả so các chiến lược lấy điểm bằng prompt với xác suất điều kiện từ mô hình, trên TriviaQA, SciQ và TruthfulQA. Ở các mô hình đã tinh chỉnh theo phản hồi người được thử, điểm phát bằng lời thường có ECE thấp hơn, một số kết quả giảm lớn theo tỷ lệ tương đối.
- **Giới hạn.** Đích là câu trả lời đúng trên các bài hỏi–đáp và prompt của nghiên cứu. So sánh tương đối với xác suất token không cung cấp độ hiệu chỉnh cho cảnh báo theo thời điểm hoặc cho một miền mới.
