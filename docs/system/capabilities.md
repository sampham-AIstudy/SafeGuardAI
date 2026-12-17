# Năng lực Safeguard cần có

[Vision, mục 3](../vision.md) xác định bảy năng lực cần nghiên cứu. Safeguard cần nhận biết thông tin đa phương thức, liên kết nguồn, duy trì bộ nhớ động, truy xuất theo ngữ cảnh, tự suy luận, điều chỉnh nhận định và truy nguyên căn cứ. Xem [State](../state.md) để biết phần nào đã được tích hợp hoặc kiểm chứng.

Bảng dưới phân tích các năng lực này cùng điều kiện kỹ thuật hỗ trợ. Nền tảng quản lý nguồn và quyền, cung cấp sự kiện tạo, sửa, thu hồi và thay đổi quyền. Nền tảng quyết định và thực hiện can thiệp theo chính sách của mình.
Bí danh: capabilities, yêu cầu năng lực, nang luc
Rà soát lần cuối: 2026-12-17

| Năng lực | Ý nghĩa | Chủ đề liên quan |
|---|---|---|
| Tiếp nhận theo thời gian | Nhận văn bản, ảnh, âm thanh, video, metadata theo thứ tự xuất hiện; truy nguyên phiên bản và chỉ lưu trong phạm vi được phép | [Tích hợp](../topics/integration-privacy/README.md), [Dữ kiện và diễn giải](../topics/fact-vs-interpretation/README.md) |
| Biểu diễn theo từng loại thông tin | Khai thác đặc tính riêng của mỗi loại, không ép tất cả thành văn bản | [Biểu diễn](../topics/representation/README.md) |
| Biểu diễn thống nhất hoặc phối hợp | Tính toán, so sánh, tìm kiếm được giữa các loại thông tin | [Biểu diễn](../topics/representation/README.md) |
| Mạng thông tin | Quan hệ tường minh và tiềm ẩn; phát hiện được quan hệ muộn | [Mạng thông tin](../topics/information-network/README.md) |
| Khai thác chủ động | Tìm kiếm, mở rộng ngữ cảnh, thu thêm thông tin khi cần | [Thu thập](../topics/information-gathering/README.md), [Suy luận](../topics/reasoning/README.md) |
| Suy luận mở | Không giới hạn ở kịch bản đã biết; xét nhiều cách diễn giải, cả bằng chứng lẫn phản chứng | [Suy luận](../topics/reasoning/README.md) |
| Đánh giá độc lập | Giả thuyết không chi phối biểu diễn; không kế thừa kết luận cũ làm tiền đề | [Suy luận](../topics/reasoning/README.md), [Dữ kiện và diễn giải](../topics/fact-vs-interpretation/README.md) |
| Xét lại nhận định | Trả nhận định, nguy cơ suy ra và điều chưa xác định. Cập nhật hoặc rút nhận định khi nguồn, phiên bản hoặc quyền thay đổi | [Suy luận](../topics/reasoning/README.md) |
| Truy nguyên căn cứ | Đối chiếu từng nhận định với nguồn và phiên bản còn được phép dùng, phân biệt quan sát với suy diễn | [Dữ kiện và diễn giải](../topics/fact-vs-interpretation/README.md) |
| Harness | Điều phối các năng lực; đo chất lượng, độ trễ, tài nguyên | [Đo lường](../topics/evaluation/README.md) |
| Tích hợp | Gắn vào nền tảng nhắn tin; thay thế được từng thành phần | [Tích hợp](../topics/integration-privacy/README.md) |
| Chất lượng phi chức năng | Độ trễ, mở rộng, ổn định, bảo trì, tài nguyên, bảo mật, riêng tư | Mọi chủ đề |

## Lịch sử hiểu biết

- 2026-12-17: tách việc xét lại nhận định của lõi khỏi [vòng đời cảnh báo](../topics/warning-lifecycle/README.md) của nền tảng. Bảng ngày 04/12 từng gộp hai việc này.

- 2026-12-04: khởi tạo từ bản phân tích ngày 2026-12-04.
