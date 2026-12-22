# Từ tin nhắn tới nhận định

[Lab](../project/lab-guide.md) mô phỏng nhắn tin và ghi lại sự kiện. Hiện chỉ kiểm được đường giao dữ liệu và hiển thị bằng bộ thử. Chưa có Core thật để kết luận về chất lượng.

| Phần | Trách nhiệm | Cần phân biệt |
|---|---|---|
| Nền tảng | Quản lý tin, phiên bản và phần đính kèm. Quyết định can thiệp. | Đã phát lệnh, thẻ đã hiện, người dùng đã đọc và đã tránh thiệt hại là bốn điều khác nhau. |
| Core dự kiến | Tìm liên hệ, truy nguồn, xét cách giải thích cạnh tranh, trả nhận định có căn cứ. | Thấy hai tin liên quan không xác nhận nội dung đúng. Mất một lý do không bác mọi lý do khác. |
| Evaluation | Giấu đáp án, cố định bài, chấm và so kết quả. | [Bài đo kỹ năng](../../evaluation/datasets.md) chưa chứng minh hệ tự nhận ra nguy cơ trong hội thoại. |

## Điều kiện quan sát

[Hợp đồng Lab](../project/lab-phien-core.md) cấp toàn bộ nội dung mới của phiên, theo đúng mốc, cho bản được chọn. Tin thu hồi theo định dạng mới còn nội dung kèm trạng thái cho Core, Chat giấu nội dung. Phần cũ từng bị chặn vẫn bị chặn. Đó là phạm vi đầu vào mô phỏng. [Định hướng](../project/dinh-huong-core-2026-12-20.md) xét quan hệ trong từng hội thoại. Không suy ra quyền dùng dữ liệu ngoài Lab.

[Điều cần chứng minh](capabilities.md) · [Giới hạn thí nghiệm trước](../project/bai-hoc.md) · [Tầm nhìn](../vision.md)
