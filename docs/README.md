# Tra cứu Safeguard

[Trạng thái](../STATES.md) ghi phần đang có. [Tầm nhìn](vision.md) mô tả đích nghiên cứu. [Tổng quan](system/overview.md) phân biệt trách nhiệm của nền tảng, Lab và Core.

| Cần làm gì? | Bắt đầu ở đâu? |
|---|---|
| Dùng Lab hoặc tìm hiểu phiên cũ | [Hướng dẫn](lab/README.md), [hợp đồng phiên](lab/session-contract.md), [định dạng sự kiện](lab/messaging-protocol.md) |
| Chọn dữ liệu và định nghĩa cảnh báo kịp | [Giới hạn dữ liệu](evaluation/datasets.md), [chấm theo thời gian](evaluation/temporal-evaluation.md). Cảnh báo phải đến trước khi người dùng giao thứ kẻ lừa đang nhắm tới. ICFD-31k không có nhãn thích hợp cho mốc này. |
| Kiểm lý do một hướng từng thất bại | [Bài học có đường dẫn gốc](core/lessons.md), [mốc lịch sử](archive.md) |
| Hiểu hướng Core | [Khung và tám câu hỏi mở](core/direction.md), [năng lực theo chủ đề](core/README.md), [thuật ngữ](system/glossary.md) |
| Kiểm căn cứ của một nhận xét | [Thư viện nguồn](sources/README.md), [phạm vi phép đo](evaluation/README.md) |

## Cách đọc bằng chứng

Mỗi chủ đề tổng hợp một câu hỏi và trỏ tới nguồn. Ghi chú nguồn ghi điều tác giả công bố, ngày đọc, điều kiện và giới hạn. Ưu tiên bản kiểm đúng phiên bản khi nhận xét về dữ liệu. Tách điều quan sát được khỏi suy luận, đề xuất và câu hỏi chưa giải quyết.

Khi một kết quả đổi, ghi điều gì đã bác kết luận cũ, dùng trên mẫu nào và đường dẫn để kiểm lại. Ghi trạng thái hiện hành ở một nơi. Với mã quyết định D cũ, tra `git show 9d370ed:docs/decisions.md`. Tài liệu lịch sử không cấp quyền chạy thử, thu thập dữ liệu hay sử dụng dịch vụ.
