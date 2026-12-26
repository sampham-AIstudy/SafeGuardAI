# Core

Core là phần trí tuệ được thí nghiệm trong Lab. Nó đọc hiểu cuộc trò chuyện và đưa ra nhận định kèm căn cứ. **Hiện chưa có mã Core và chưa chọn mô hình.** Chỉ chủ dự án được cho bắt đầu. Việc đang chờ xem ở [danh sách việc](../../TASKS.md).

| Muốn biết | Mở trang |
|---|---|
| Core sẽ đi hướng nào, còn tám câu hỏi kỹ thuật nào | [Định hướng Core](direction.md) (#8555) |
| Các lần thử trước sai ở đâu | [Bài học thực nghiệm](lessons.md). Đọc trước khi thử một hướng |
| Từng năng lực cần nghiên cứu gì | [Bảng năng lực](#năng-lực-cần-có) bên dưới |

Các Core V1 đến V4.1 đã loại khỏi hướng phát triển và rời kho. Các hướng thực nghiệm cũ, #8144 và M4 đã dừng. Cần tra lại thì xem [khôi phục hồ sơ cũ](../archive.md).

## Hình dung hiện tại

Chưa có mã. Cách chia bên trong vẫn là giả thuyết, chưa kiểm chứng. Lý do và các phương án còn mở nằm ở [định hướng Core](direction.md).

```mermaid
flowchart TB
    V["Tin mới và lịch sử<br/>của riêng một cuộc"]

    subgraph C["CORE"]
        T1["Tầng nhanh<br/>nhận ra tin nào liên quan nhau"]
        W[("Mạng liên kết<br/>giữa các tin")]
        T2["Tầng sâu<br/>suy luận, tìm phản chứng"]
        K["Nhận định<br/>căn cứ, phản chứng, điều chưa rõ"]
    end

    O1["Sessions"]
    O2["Máy chấm"]

    V -.-> T1
    T1 -.-> W
    W -.-> T2
    V -.->|đọc lại tin gốc| T2
    T2 -.->|đề nghị xét lại liên kết| T1
    T2 -.-> K
    K -.-> O1
    K -.-> O2

    classDef xam fill:#616161,color:#ffffff,stroke:#373737
    classDef khung fill:#1565c0,color:#ffffff,stroke:#0d3c75
    class T1,W,T2,K xam
    class V,O1,O2 khung
```

Core nhận riêng từng cuộc trò chuyện (#10474). Ô xám là phần chưa có.

## Giới hạn dịch vụ và mô hình

- Jev tắt. Không dùng Google AI Studio miễn phí.
- Chỉ xét Modal và Cloudflare Workers AI với nội dung hư cấu phù hợp, sau khi xác minh hạn mức miễn phí.
- Không tự chuyển sang mô hình yếu hơn.

## Năng lực cần có

[Vision, mục 3](../vision.md) xác định bảy năng lực cần nghiên cứu. Safeguard cần nhận biết thông tin đa phương thức, liên kết nguồn, duy trì bộ nhớ động, truy xuất theo ngữ cảnh, tự suy luận, điều chỉnh nhận định và truy nguyên căn cứ. Xem [trạng thái](../../STATES.md) để biết phần nào đã được tích hợp hoặc kiểm chứng.

Bảng dưới phân tích các năng lực này cùng điều kiện kỹ thuật hỗ trợ. Trong [Sessions](../lab/session-contract.md), Core được cấp toàn bộ nội dung mới đến từng mốc và tình trạng thu hồi. Thay đổi quyền từng phần chỉ còn liên quan đến kho cũ hoặc nền tảng khác. Nền tảng quyết định và thực hiện can thiệp theo chính sách của mình.
Bí danh: capabilities, yêu cầu năng lực, nang luc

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
| Harness | Điều phối các năng lực; đo chất lượng, độ trễ, tài nguyên | [Đo lường](../evaluation/README.md) |
| Tích hợp | Gắn vào nền tảng nhắn tin; thay thế được từng thành phần | [Tích hợp](../topics/integration-privacy/README.md) |
| Chất lượng phi chức năng | Độ trễ, mở rộng, ổn định, bảo trì, tài nguyên, bảo mật, riêng tư | Mọi chủ đề |

## Cách kiểm

Đo riêng việc đọc nguồn, tìm đúng phiên bản, suy luận trên nguồn đã cấp và tự phát hiện khi chưa có câu hỏi. Đổi một phần của tin rồi kiểm nhận định nào cần đổi, phần nào phải giữ. So [bộ điều phối](../topics/harness/README.md) với đọc lại toàn bộ trên cùng dữ kiện và ngân sách. Kiểm [giới hạn mô phỏng](../topics/simulated-platform/README.md) trước khi suy rộng.

Core sửa nhận định và nền tảng cập nhật [thẻ cảnh báo](../topics/warning-lifecycle/README.md) là hai việc khác nhau. [Cảnh báo kịp](../evaluation/temporal-evaluation.md) phải đến trước khi người dùng giao thứ kẻ lừa đang nhắm tới.
