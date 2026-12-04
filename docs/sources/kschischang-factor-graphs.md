# Kschischang, Frey và Loeliger (2001), factor graph và sum-product

Tóm tắt: factor graph biểu diễn sự phân rã một hàm toàn cục thành tích các hàm cục bộ trên những nhóm biến. Một factor có thể phụ thuộc nhiều biến. Đọc ngày 2026-12-04. [Factor Graphs and the Sum-Product Algorithm, §II–III và §VI](https://web-static-aws.seas.harvard.edu/courses/cs281/papers/frey2001factor.pdf).

- **Dữ kiện.** Đây là đồ thị hai phía gồm nút biến và nút factor, nối factor với biến mà nó sử dụng. Với mô hình xác suất đã xác định, truyền thông điệp sum-product trên factor graph hữu hạn không chu trình cho các phân phối biên chính xác theo mô hình.
- **Dữ kiện.** Truyền thông điệp trên đồ thị có chu trình thường cho xấp xỉ. Kết quả nói chung không còn là biên chính xác; các cách biến đổi hoặc suy luận chính xác có chi phí phụ thuộc cấu trúc.
- **Giới hạn nguồn.** Bài báo mô tả mô hình và suy luận, không cung cấp factor xác suất hay tham số học được cho hội thoại, quy tắc truy nguyên nguồn hoặc quản lý phiên bản thông tin.
