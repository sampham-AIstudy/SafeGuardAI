# Ghi chú nguồn: event sourcing và phát lại

Tóm tắt: event sourcing lưu sự kiện thay đổi trạng thái và cho phép dựng lại trạng thái từ chuỗi ấy. Phát lại cần xử lý phản hồi bên ngoài, thứ tự sự kiện và tác dụng phụ.

Nguồn đã mở 2026-12-04. [Martin Fowler, Event Sourcing, 12/12/2005](https://martinfowler.com/eaaDev/EventSourcing.html), [Microsoft Azure Architecture Center, Event Sourcing pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing).

- **Dữ kiện.** Fowler mô tả dựng lại trạng thái, đọc trạng thái lịch sử và phát lại sau khi có hiệu chỉnh hoặc sự kiện đến sai thứ tự. Ông phân biệt truy vấn ngoài cần phản hồi tại thời điểm cũ với thao tác có tác dụng phụ, vốn cần được xử lý riêng khi phát lại.
- **Dữ kiện.** Tài liệu Microsoft nêu cần xử lý trùng sự kiện, tiến hóa schema và chi phí duy trì các view dựng từ sự kiện. Tài liệu cũng nêu mâu thuẫn giữa nhật ký chỉ ghi thêm và yêu cầu xóa dữ liệu cá nhân, đồng thời mô tả cách tách dữ liệu cá nhân khỏi nhật ký và chỉ giữ tham chiếu.
- **Giới hạn phạm vi.** Phát lại dựng lại từ chuỗi thu được. Sự kiện bên ngoài chưa từng được ghi và nội dung đã không còn truy cập được là giới hạn của việc dựng lại.
