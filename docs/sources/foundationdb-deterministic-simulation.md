# FoundationDB và kiểm thử mô phỏng xác định

Tóm tắt: FoundationDB chạy mã cơ sở dữ liệu trong môi trường điều khiển được mạng, lưu trữ, thời gian và nguồn giả ngẫu nhiên để tìm lỗi và tái hiện chúng. Đọc ngày 2026-12-05. [Zhou và cộng sự, FoundationDB: A Distributed Unbundled Transactional Key Value Store, SIGMOD 2021, §4–5](https://www.foundationdb.org/files/fdb-paper.pdf).

- **Dữ kiện.** Simulator chạy các tiến trình mô phỏng cùng một tiến trình hệ điều hành, điều khiển lịch chạy và các nguồn bất định. Nhóm dùng seed để tái hiện lượt chạy, workload kiểm bất biến và cơ chế gây lỗi mạng, chương trình hoặc lưu trữ.
- **Dữ kiện.** Bài báo đo hiệu năng riêng trên cụm triển khai. Kiểm thử mô phỏng chủ yếu cho bằng chứng về bất biến, khả năng chịu lỗi trong các tình huống đã sinh và khả năng tái hiện.
- **Giới hạn nguồn.** Tính xác định dựa trên việc kiểm soát các nguồn bất định trong hệ thử. Đồng hồ mô phỏng hay một seed riêng lẻ chưa cho biết độ trễ hoặc khả năng lặp lại của một phụ thuộc nằm ngoài môi trường đó.
