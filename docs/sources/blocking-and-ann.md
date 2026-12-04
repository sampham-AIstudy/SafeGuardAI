# Sinh ứng viên bằng blocking và tìm lân cận xấp xỉ

Tóm tắt: hai cơ chế giới hạn số cặp được kiểm tra theo dấu hiệu lựa chọn được. Tác dụng phụ thuộc cách tạo khối, dữ liệu, khoảng cách và ngân sách truy vấn. Đọc ngày 2026-12-04.

- **Dữ kiện.** Papadakis và cộng sự nghiên cứu entity resolution, tức tìm các bản ghi cùng chỉ một thực thể. Blocking đặt bản ghi vào các khối để chỉ so những bản ghi chung khối. Meta-blocking dùng đồng xuất hiện trong khối để lọc thêm cặp dư thừa hoặc ít hứa hẹn. Bài báo đánh giá cả tỷ lệ cặp đúng còn được giữ và số so sánh giảm đi. [Papadakis và cộng sự, Meta-Blocking: Taking Entity Resolution to the Next Level, §2 và §5](https://disi.unitn.it/~themis/publications/tkde13-metablocking.pdf).
- **Dữ kiện.** HNSW dựng nhiều tầng đồ thị lân cận và tìm lân cận xấp xỉ (ANN) theo khoảng cách. Bài báo so tốc độ và độ thu hồi trên các tập dữ liệu và cấu hình thử của tác giả. [Malkov và Yashunin, Efficient and Robust Approximate Nearest Neighbor Search Using HNSW](https://arxiv.org/abs/1603.09320).
- **Giới hạn nguồn.** Cặp chung khối hoặc gần trong không gian vector mới là ứng viên. Độ thu hồi lân cận theo khoảng cách của chỉ mục và độ thu hồi quan hệ đúng theo nhãn nghiệp vụ đo hai việc khác nhau. Bài HNSW không đo chất lượng liên kết trong hội thoại tiếng Việt hoặc việc bảo trì chỉ mục khi có sửa, xóa hay thu hồi quyền đọc.
