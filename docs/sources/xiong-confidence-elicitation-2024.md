# Ghi chú nguồn: lấy và tổng hợp độ tự tin từ nhiều mẫu LLM

Tóm tắt: Xiong và cộng sự so cách yêu cầu mô hình báo độ tự tin, lấy nhiều mẫu và gộp điểm. Tự báo có xu hướng quá tự tin. Một số cách gộp giúp giảm lỗi hiệu chỉnh hoặc giúp phát hiện câu trả lời sai.

Nguồn đã mở 2026-12-04. [Can LLMs Express Their Uncertainty?, ICLR 2024, §4–5 và phụ lục](https://proceedings.iclr.cc/paper_files/paper/2024/file/6733cf15e10e2cd1d59af033c3bb8507-Paper-Conference.pdf).

- **Dữ kiện.** Bài thử năm mô hình trên tám bộ dữ liệu thuộc năm nhóm bài suy luận. Tác giả thay prompt, cách lấy mẫu và cách tổng hợp. Cách làm tốt về ECE có thể khác cách làm tốt về phân biệt câu trả lời sai.
- **Dữ kiện.** Phụ lục giải thích tần suất đồng thuận từ ít mẫu bị lượng tử hóa, ví dụ năm lần lấy mẫu chỉ có sáu tỷ lệ khả dĩ. Lấy thêm mẫu và gộp với điểm tự báo có thể cải thiện một số kết quả, với thêm chi phí truy vấn.
- **Giới hạn.** Kết quả phụ thuộc tập câu hỏi, mô hình và ngân sách lấy mẫu. Bài không thiết lập chuẩn xác suất cho đánh giá hội thoại biến đổi.
