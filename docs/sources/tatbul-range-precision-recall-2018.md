# Ghi chú nguồn: precision và recall cho khoảng thời gian

Tóm tắt: Tatbul và cộng sự mở rộng precision và recall để chấm các khoảng bất thường, với điểm cho việc phát hiện một khoảng, mức chồng lấp, vị trí và số mảnh dự đoán.

Nguồn đã mở 2026-12-04. [Tatbul, Lee, Zdonik, Alam và Gottschlich, Precision and Recall for Time Series, NeurIPS 2018, §3–4](https://proceedings.neurips.cc/paper_files/paper/2018/file/8f468c873a32bb0619eaeb2050ba45d1-Paper.pdf).

- **Dữ kiện.** Điểm recall của một khoảng thật có thể tách phần ghi nhận phát hiện khỏi phần mức chồng lấp. Điểm chồng lấp có thể ưu tiên đầu, giữa hoặc cuối khoảng. Hàm cardinality có thể giảm điểm khi hệ thống chia một khoảng thật thành nhiều đoạn dự đoán. Precision tính trên các khoảng dự đoán.
- **Dữ kiện.** Họ trình bày một họ chỉ số với cách đặt tham số theo mục đích và minh họa ảnh hưởng của các lựa chọn này. Đơn vị chấm của bài là khoảng bất thường, không có phân loại riêng cho loại sự kiện thay đổi cảnh báo.

Giới hạn phạm vi: đồng hồ, ưu tiên vị trí và chính sách chấm chồng lấp do ứng dụng quy định. Nguồn không cung cấp trọng số cho tình huống cảnh báo lừa đảo.
