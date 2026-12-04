# Rost và cộng sự (2021), đồ thị thuộc tính hai trục thời gian

Tóm tắt: mô hình thực nghiệm của Gradoop thêm thời gian hiệu lực và thời gian giao dịch để truy vấn lịch sử của nút, cạnh và đồ thị logic. Đọc ngày 2026-12-04. [Rost và cộng sự, Distributed temporal graph analytics with Gradoop, §4 và §6](https://doi.org/10.1007/s00778-021-00667-4).

- **Dữ kiện.** Cạnh có mã riêng và hai đầu, mỗi đầu là một nút. Có thể có nhiều cạnh giữa cùng hai nút. Mỗi nút, cạnh và đồ thị logic có khoảng thời gian hiệu lực và khoảng thời gian giao dịch. Mô hình dùng khoảng nửa mở, lấy mốc đầu và loại mốc cuối.
- **Dữ kiện.** Phép `asOf` có thể áp dụng theo từng trục. Bài báo minh họa truy vấn cùng một mốc hiệu lực với hai mốc giao dịch khác nhau để quan sát những cạnh đã được ghi vào hệ thống ở mỗi mốc.
- **Giới hạn nguồn.** Kết quả hiệu năng của bài báo thuộc hệ thống Gradoop và các tải phân tích đồ thị được thử. Mô hình hai trục được định nghĩa ở mức đồ thị. Việc mã hóa vai trò trong quan hệ nhiều ngôi, đường hỗ trợ và độ tin cậy của một mệnh đề cần ngữ nghĩa bổ sung.
