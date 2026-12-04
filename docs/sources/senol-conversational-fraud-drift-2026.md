# Ghi chú nguồn: phát hiện lừa đảo và đổi diễn biến trong hội thoại

Tóm tắt: Şenol và cộng sự so một bộ lọc có LLM làm bộ phán đoán tiếp theo với phương án dùng hai LLM. Bản v2 phân biệt việc khớp biểu diễn có thấy văn bản tập kiểm thử với dự báo ca độc lập.

Nguồn đã mở 2026-12-04. [Şenol, Agrawal và Liu, arXiv:2505.07852v2, 29/10/2026, §4–7](https://arxiv.org/html/2505.07852v2). Bản đầu đăng năm 2025.

- **Dữ kiện.** Ở thiết lập 40 hội thoại huấn luyện chính thức, bài báo ghi macro-F1 0,806 khi khớp biểu diễn với văn bản kiểm thử chưa nhãn (*transductive*) và 0,554 khi không dùng văn bản kiểm thử để khớp biểu diễn (*inductive*).
- **Dữ kiện.** Bộ giữ lại cùng bộ sinh tổng hợp tiếng Anh. Tác giả dùng mốc yêu cầu thông tin cá nhân đầu tiên làm đại diện cho đổi diễn biến và nêu rằng mốc đó không phải nhãn trực tiếp về dịch chuyển khái niệm.
- **Giới hạn.** Chấm hồi cứu trên một bộ sinh. Kết quả ở thiết lập nhìn trước văn bản kiểm thử có điều kiện dữ liệu khác với dự báo theo luồng.
