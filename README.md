# Safeguard

Safeguard nghiên cứu cách nhận ra dấu hiệu lừa đảo khi cuộc trò chuyện còn đang diễn ra. Dự án chưa có Core, tức phần đọc hiểu và suy luận, nên chưa có cảnh báo thật.

## Mở gì trước?

| Bạn muốn biết | Mở trang |
|---|---|
| Đang làm tới đâu, giới hạn nào đang có hiệu lực | [Trạng thái](STATES.md) |
| Còn những việc gì, làm nhóm nào trước | [Danh sách việc](TASKS.md) |
| Mở và dùng Sessions, nơi mô phỏng cuộc trò chuyện | [Sessions](docs/lab/README.md) |
| Đo được gì, chưa đo được gì | [Evaluations](docs/evaluation/README.md) |
| Core sẽ làm gì, đã học được gì | [Core](docs/core/README.md) |
| Dự án muốn đi tới đâu | [Tầm nhìn](docs/vision.md) |

## Dự án được chia thế nào?

`Lab` là phòng thí nghiệm để phát triển và kiểm chứng `Core`. `Core` là phần trí tuệ được thí nghiệm (#10036).

```mermaid
flowchart TD
    C[Core: thứ được thí nghiệm] --> S
    C --> E
    subgraph L[Lab: phòng thí nghiệm]
        S[Sessions: môi trường mô phỏng]
        S --> M[Messages: tạo tình huống]
        S --> I[Inspector: quan sát Core]
        E[Evaluations: đo năng lực bằng benchmark]
    end
```

| Phần | Trách nhiệm | Cần phân biệt |
|---|---|---|
| **Core**, chưa có | Tìm liên hệ, truy nguồn, xét cách giải thích cạnh tranh. Trả nhận định kèm nguồn ủng hộ, phản chứng và điều chưa rõ. | Thấy hai tin liên quan không xác nhận nội dung đúng. Mất một lý do không bác mọi lý do khác. |
| **Lab › Sessions** | Mô phỏng nền tảng nhắn tin. Quản lý tin, phiên bản và phần đính kèm. Quyết định có cảnh báo không, cảnh báo ai và lúc nào. | Phiên chạy đẹp chưa chứng minh năng lực. Đã phát lệnh, thẻ đã hiện, người dùng đã đọc và đã tránh thiệt hại là bốn điều khác nhau. |
| **Sessions › Messages** | Tạo tình huống: đóng vai, nhắn, sửa, thu hồi. Màn hình hiện ghi là "Chat". | Tình huống là hư cấu, không cho biết tần suất ngoài đời. |
| **Sessions › Inspector** | Cho thấy Core đã nhận gì, trả gì và dựa vào đâu, tại từng mốc. | Chỉ hiện điều hệ thống ghi lại, không phải mọi điều diễn ra trong mô hình. |
| **Lab › Evaluations** | Mục tiêu là đo Core trên các benchmark đáng tin và phù hợp với điều cần đo. Không gửi đáp án cho hệ được chấm, cố định bài, chấm và so với cách làm đơn giản. | Mười bộ đang nối chưa bộ nào đủ cả hai điều đó cho việc nhận ra lừa đảo. [Bài đo kỹ năng](docs/evaluation/README.md) chưa chứng minh hệ tự nhận ra nguy cơ trong hội thoại. |

Cùng một bản Core phải chạy được ở cả Sessions và Evaluations. Hiện hai bên chưa dùng chung đầu vào.

**Cảnh báo kịp** là đến trước lúc người dùng giao thứ kẻ lừa đang nhắm tới: tiền, thông tin nhạy cảm, mã xác thực, tài khoản hoặc quyền điều khiển máy.

## Từng thư mục là gì?

| Thư mục | Bên trong |
|---|---|
| `docs/` | Tài liệu. `lab/` nói về Sessions, `evaluation/` về Evaluations, `core/` về Core. Mỗi thư mục mở đầu bằng `README.md` |
| `simulator/` | Mã của Sessions |
| `evaluation/` | Mã của Evaluations, gồm [máy chấm](evaluation/suite/README.md) và hồ sơ kiểm dữ liệu |
| `data/`, `.local/` | Dữ liệu và kết quả trên máy này, không có trong Git |

Tra cứu thêm: [chủ đề nghiên cứu](docs/core/README.md#năng-lực-cần-có) · [thư viện nguồn và cách đọc bằng chứng](docs/sources/README.md) · [thuật ngữ](docs/glossary.md) · [khôi phục hồ sơ cũ](docs/archive.md)
