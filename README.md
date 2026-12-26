# Safeguard

Safeguard nghiên cứu cách nhận ra dấu hiệu lừa đảo khi cuộc trò chuyện còn đang diễn ra. Dự án chưa có Core, tức phần đọc hiểu và suy luận, nên chưa có cảnh báo thật.

## Mở gì trước?

| Bạn muốn biết | Mở trang |
|---|---|
| Đang làm tới đâu, giới hạn nào đang có hiệu lực | [Trạng thái](STATES.md) |
| Mỗi phần còn những việc gì | [Danh sách việc](TASKS.md) |
| Mở và dùng Sessions, nơi mô phỏng cuộc trò chuyện | [Sessions](docs/lab/README.md) |
| Đo được gì, chưa đo được gì | [Evaluations](docs/evaluation/README.md) |
| Core sẽ làm gì, đã học được gì | [Core](docs/core/README.md) |
| Dự án muốn đi tới đâu | [Tầm nhìn](docs/vision.md) |

## Dự án được chia thế nào?

`Lab` là phòng thí nghiệm để phát triển và kiểm chứng `Core`. `Core` là phần trí tuệ được thí nghiệm (#10036).

Khung lồng nhau là phân cấp, mũi tên là đường đi của dữ liệu.

```mermaid
flowchart TB
    U(["Người dùng Lab"])

    subgraph P["SAFEGUARD"]
        subgraph L["LAB · phòng thí nghiệm"]
            subgraph S["SESSIONS · mô phỏng"]
                M["Messages<br/>tạo tình huống"]
                N["Phần nền<br/>lưu và chuyển tin"]
                I["Inspector<br/>quan sát Core"]
                Q["Quy tắc cảnh báo<br/>khi nào lên tiếng"]
            end
            subgraph E["EVALUATIONS · đo điểm"]
                B["Bộ đề<br/>câu hỏi và đáp án"]
                G["Máy chấm<br/>đưa đề, chấm điểm"]
                R["Báo cáo điểm"]
            end
        end
        C["CORE · vật thí nghiệm<br/>đọc hiểu và nhận định"]
    end

    U -->|đóng vai, nhắn tin| M
    M -->|tin nhắn| N
    N -.->|từng tin| C
    C -.->|nhận định| N
    N -->|từng bước xử lý| I
    N -.->|nhận định| Q
    Q -.->|thẻ cảnh báo| M
    B -->|đề và đáp án| G
    G -.->|chỉ đưa đề| C
    C -.->|câu trả lời| G
    G -->|điểm| R
    I -->|xem Core nghĩ gì| U
    R -->|xem Core giỏi đến đâu| U

    classDef xanh fill:#2e7d32,color:#ffffff,stroke:#1b5e20
    classDef vang fill:#f9a825,color:#000000,stroke:#c17900
    classDef do fill:#c62828,color:#ffffff,stroke:#8e0000
    classDef xam fill:#616161,color:#ffffff,stroke:#373737
    class M xanh
    class N,I,B,R vang
    class G do
    class C,Q xam
```

🟩 Dùng được · 🟨 Còn việc · 🟥 Có lỗi nặng · ⬜ Chưa có (ô xám) · Nét đứt: chưa chạy với Core thật

Màu theo tình trạng ngày 26/12/2026. Chi tiết từng việc ở [danh sách việc](TASKS.md).

Xem từng phần: [Sessions](docs/lab/README.md#các-phần-của-sessions) · [Evaluations](docs/evaluation/README.md#đường-đi-từ-bộ-đề-đến-điểm) · [Core](docs/core/README.md#hình-dung-hiện-tại)

| Phần | Trách nhiệm | Cần phân biệt |
|---|---|---|
| **Core**, chưa có | Tìm liên hệ, truy nguồn, xét cách giải thích cạnh tranh. Trả nhận định kèm nguồn ủng hộ, phản chứng và điều chưa rõ. | Thấy hai tin liên quan không xác nhận nội dung đúng. Mất một lý do không bác mọi lý do khác. |
| **Lab › Sessions** | Mô phỏng nền tảng nhắn tin. Quản lý tin, phiên bản và phần đính kèm. Quyết định có cảnh báo không, cảnh báo ai và lúc nào. | Phiên chạy đẹp chưa chứng minh năng lực. Đã phát lệnh, thẻ đã hiện, người dùng đã đọc và đã tránh thiệt hại là bốn điều khác nhau. |
| **Sessions › Messages** | Tạo tình huống: đóng vai, nhắn, sửa, thu hồi. Màn hình hiện ghi là "Chat". | Tình huống là hư cấu, không cho biết tần suất ngoài đời. |
| **Sessions › Inspector** | Cho thấy Core đã nhận gì, trả gì và dựa vào đâu, tại từng mốc. | Chỉ hiện điều hệ thống ghi lại, không phải mọi điều diễn ra trong mô hình. |
| **Sessions › Phần nền** | Chạy ngầm: lưu tin, đưa từng tin cho Core, giữ kết quả từng bước. | Không có màn hình riêng. |
| **Sessions › Quy tắc cảnh báo**, chưa có | Đổi nhận định của Core thành cảnh báo: có lên tiếng không, với ai, lúc nào. | Hiện luôn trả "không cảnh báo". Core chỉ nhận định, không tự cảnh báo. |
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
