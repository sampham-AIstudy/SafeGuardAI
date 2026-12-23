# Safeguard

Safeguard nghiên cứu cách nhận ra dấu hiệu lừa đảo khi cuộc trò chuyện còn đang diễn ra. Dự án chưa có Core, tức phần đọc hiểu và suy luận, nên chưa có cảnh báo thật.

## Mở gì trước?

| Bạn muốn biết | Mở trang |
|---|---|
| Đang làm tới đâu, chờ quyết gì | [Trạng thái](STATES.md) |
| Mở và dùng Lab nhắn tin | [Lab](docs/lab/README.md) |
| Đo được gì, chưa đo được gì | [Evaluation](docs/evaluation/README.md) |
| Core sẽ làm gì, đã học được gì | [Core](docs/core/README.md) |
| Dự án muốn đi tới đâu | [Tầm nhìn](docs/vision.md) |

## Ba phần của dự án

| Phần | Trách nhiệm | Cần phân biệt |
|---|---|---|
| **Lab**, nền tảng nhắn tin mô phỏng | Quản lý tin, phiên bản và phần đính kèm. Quyết định có cảnh báo không, cảnh báo ai và lúc nào. | Đã phát lệnh, thẻ đã hiện, người dùng đã đọc và đã tránh thiệt hại là bốn điều khác nhau. |
| **Core**, chưa có | Tìm liên hệ, truy nguồn, xét cách giải thích cạnh tranh. Trả nhận định kèm nguồn ủng hộ, phản chứng và điều chưa rõ. | Thấy hai tin liên quan không xác nhận nội dung đúng. Mất một lý do không bác mọi lý do khác. |
| **Evaluation**, máy chấm | Giấu đáp án, cố định bài, chấm và so kết quả. | [Bài đo kỹ năng](docs/evaluation/README.md) chưa chứng minh hệ tự nhận ra nguy cơ trong hội thoại. |

**Cảnh báo kịp** là đến trước lúc người dùng giao thứ kẻ lừa đang nhắm tới: tiền, thông tin nhạy cảm, mã xác thực, tài khoản hoặc quyền điều khiển máy.

## Từng thư mục là gì?

| Thư mục | Bên trong |
|---|---|
| `docs/` | Tài liệu. `lab/`, `core/`, `evaluation/` đều có trang mở đầu `README.md` |
| `simulator/` | Mã của Lab |
| `evaluation/` | [Máy chấm](evaluation/suite/README.md) và hồ sơ kiểm dữ liệu |
| `data/`, `.local/` | Dữ liệu và kết quả trên máy này, không có trong Git |

Tra cứu thêm: [chủ đề nghiên cứu](docs/core/README.md#năng-lực-cần-có) · [thư viện nguồn và cách đọc bằng chứng](docs/sources/README.md) · [thuật ngữ](docs/glossary.md) · [khôi phục hồ sơ cũ](docs/archive.md)
