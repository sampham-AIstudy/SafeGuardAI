# Ghi chú nguồn: WILDS và đánh giá dịch chuyển phân phối

Tóm tắt: WILDS tập hợp các bài đánh giá dịch chuyển miền và tiểu quần thể trong thực tế. Giao thức giữ thông tin nhóm để báo cáo hiệu năng ngoài miền và hiệu năng thấp theo nhóm khi phù hợp.

Nguồn đã mở 2026-12-04. [Koh và cộng sự, WILDS: A Benchmark of in-the-Wild Distribution Shifts, ICML 2021](https://proceedings.mlr.press/v139/koh21a.html).

- **Dữ kiện.** Bộ chuẩn gồm mười bộ dữ liệu có các trục đổi như thời gian, địa điểm hoặc cơ sở. Tác giả so hiệu năng trong và ngoài miền, gồm kết quả thấp nhất theo nhóm trong các bài toán thích hợp.
- **Giới hạn.** Hiệu năng ngoài miền được hiểu theo cách chia và các miền được chọn trong từng bộ. WILDS không xem xét trực tiếp họ lừa đảo hội thoại.
