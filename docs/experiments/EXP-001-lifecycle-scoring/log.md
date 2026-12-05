# Nhật ký EXP-001

## 2026-12-05 · Chốt mã trước lần đo

- Trước khi chốt B0–B2 ở `0d8bec3`, mình đọc kế hoạch, mô tả định dạng và trường của sự kiện. Mình chưa đọc dòng nhãn, hạn hoặc đáp án theo từng ca. Việc này dựa trên ghi chép trong [nhật ký kiểm trước](../../../experiments/exp001/preflight.md).
- Trước khi chốt bản sửa theo `7bff1bf`, mình đã thấy mô tả có mã ca và thông tin nhãn qua nhận xét của Reviewer, báo cáo của Researcher và README kèm fixture. README cũng công khai một số vết hành động kỳ vọng, hạn ví dụ và phép tính. Mình kiểm cấu trúc JSON và mã sự kiện, chưa đọc toàn bộ các dòng nhãn hoặc bảng giá trị kỳ vọng từng ca. Vì vậy bản sửa được làm sau khi đã biết một phần nhãn. Researcher đã tính và commit bảng độc lập ở `6c9ff11` trước lần chạy, không lấy kết quả từ mã bộ chấm.
- Mục 5 ghi 24 lượt phát lại theo hai điều kiện cho bộ 12 ca ban đầu. Bộ đã đăng ký có thêm ca 13 theo ASM-002. 13 ca × 2 điều kiện × 3 baseline cho 78 lượt chạy, mỗi lượt chấm theo hai chính sách thành 156 hàng. Hai chính sách nhãn dùng cùng một vết giao và vết hành động.
- Hai chi tiết chưa nói hết trong mục 4 được giữ theo hành vi đã có từ `0d8bec3`. B2 theo dõi tập tín hiệu còn hiệu lực, cập nhật nếu mất một căn cứ mà còn căn cứ khác, và thử gỡ lại ở lần giao sau nếu còn chênh lệch với hiển thị thực tế. Cách này dùng cột `expected` chính đã đăng ký cho ca 04 và 09. Việc chọn cột dựa vào hành vi đã có, trước khi xem kết quả so điểm.
- Kiểm che nhãn đặt ở ranh giới gọi baseline. Mỗi lần gọi chỉ có năm trường của đúng một sự kiện đã giao. Mã ca, bộ chọn biến thể, nhãn, đồng hồ mốc cắt và phần còn lại của luồng ở ngoài đầu vào. Đây là kiểm luồng dữ liệu của code trong repository. Chạy plugin hoặc mã tùy ý trong sandbox nằm ngoài phép thử.
- Reviewer yêu cầu bổ sung số cập nhật thừa. Chỉ số này được kiểm riêng trên ví dụ tổng hợp có đáp án và báo bổ sung ở lần đo. Bảng `6c9ff11` đăng ký 16 trường chính, chưa đăng ký điểm chính xác theo lượt cho cập nhật thừa.
- Bộ đối chứng chạy tuần tự và không sử dụng thuật toán ngẫu nhiên. Đo tính lặp lại bằng đầu ra đầy đủ giống từng byte.
