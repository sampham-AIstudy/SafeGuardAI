# Ghi chú nguồn: độ phủ của conformal prediction

Tóm tắt: conformal prediction dùng mẫu hiệu chỉnh để tạo tập dự đoán. Độ phủ biên mô tả khả năng tập chứa nhãn đúng qua các lần lặp lấy mẫu, với giả định phù hợp.

Nguồn đã mở 2026-12-04. [Angelopoulos và Bates, Conformal Prediction: A Gentle Introduction, Foundations and Trends in Machine Learning, 2023, §1–3](https://arxiv.org/html/2107.07511), [Quach và cộng sự, Conformal Language Modeling, ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/hash/31421b112e5f7faf4fc577b74e45dab2-Abstract-Conference.html).

- **Dữ kiện.** Split conformal lấy một phân vị đã hiệu chỉnh hữu hạn mẫu từ điểm sai khác trên tập hiệu chỉnh để tạo tập nhãn. Với điểm hiệu chỉnh và điểm thử hoán đổi được theo thiết kế, độ phủ biên có cận dưới theo mức lỗi đã chọn.
- **Dữ kiện.** Độ phủ biên và độ phủ có điều kiện theo nhóm hoặc từng đầu vào là hai tiêu chí khác nhau. Một tập luôn chứa tất cả nhãn vẫn có độ phủ cao, nên tác giả hướng dẫn báo cả kích thước tập và độ phủ theo lát.
- **Dữ kiện.** Quach và cộng sự hiệu chỉnh quy tắc dừng khi lấy mẫu câu trả lời, với mục tiêu tập câu trả lời có ít nhất một lời giải chấp nhận được. Đích là tập câu trả lời, khác với độ đúng của một lời giải bất kỳ trong tập.
