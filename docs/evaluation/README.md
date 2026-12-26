# Evaluations: Safeguard đã đo được gì?

Evaluations là phần của Lab dùng benchmark để đo năng lực Core. Quan sát từng ca nằm ở [Sessions](../lab/README.md).

**Chưa biết Safeguard nhận ra bao nhiêu vụ lừa đảo hay báo nhầm bao nhiêu lần.** Nhóm đã nối 10 bộ dữ liệu vào chương trình chấm. Nhóm chưa dùng bộ đo này để chấm phần phân tích của Safeguard (Core) hay mô hình nào.

## Đường đi từ bộ đề đến điểm

```mermaid
flowchart TB
    subgraph B["BỘ ĐỀ"]
        B1["SEConvo<br/>gần việc nhận ra lừa đảo nhất"]
        B2["BothBosu, PALIMPSEST<br/>chỉ kiểm phụ"]
        B3["7 bộ kỹ năng<br/>đọc, tìm, đối chiếu, chép lời"]
        B4["Bộ tình huống tự dựng<br/>chưa tạo"]
    end

    subgraph G["MÁY CHẤM"]
        G1["Kiểm bộ đề<br/>lỗi: không có bộ nào vẫn báo đạt"]
        G2["Đưa đề cho Core<br/>lỗi: xem trộm được đáp án,<br/>sót lần thu hồi cuối"]
        G3[("Đáp án cất riêng")]
        G4["Khóa câu trả lời"]
        G5["Chấm điểm"]
    end

    C["CORE"]
    R["Báo cáo điểm<br/>còn khó đọc"]

    B1 --> G1
    B2 --> G1
    B3 --> G1
    B4 -.-> G1
    G1 -->|đề| G2
    G1 -->|đáp án| G3
    G2 -.-> C
    C -.-> G4
    G4 --> G5
    G3 --> G5
    G5 --> R

    classDef xanh fill:#2e7d32,color:#ffffff,stroke:#1b5e20
    classDef vang fill:#f9a825,color:#000000,stroke:#c17900
    classDef do fill:#c62828,color:#ffffff,stroke:#8e0000
    classDef xam fill:#616161,color:#ffffff,stroke:#373737
    class B3,G4,G5 xanh
    class B1,B2,G3,R vang
    class G1,G2 do
    class B4,C xam
```

🟩 Dùng được · 🟨 Còn việc · 🟥 Có lỗi nặng · ⬜ Chưa có (ô xám) · Nét đứt: chưa chạy với Core thật

Màu theo tình trạng ngày 26/12/2026. Chi tiết từng việc ở [danh sách việc](../../TASKS.md).

## Ba câu hỏi có thể kiểm tra

| Câu hỏi | Bài kiểm tra cho biết gì? | Còn thiếu gì? |
|---|---|---|
| Có phân biệt được lừa với lành? | Trong 400 cuộc trò chuyện tiếng Anh, đối chiếu kết luận cuối với đánh giá của người đọc. Đếm cả những lần báo nhầm giữa cuộc. | Chỉ có bốn bối cảnh xin thông tin. Nhiều cuộc lành cũng khó phân xử. Chưa biết kết quả với hội thoại tiếng Việt. |
| Có lên tiếng trước khi người dùng giao thông tin? | Xem hệ lên tiếng trước hay sau khi lời đáp có ngày sinh, số an sinh hoặc số thẻ. | Chưa biết người dùng nhận cảnh báo lúc nào. Họ có thể đã lộ thông tin khác từ trước. |
| Có đổi ý đúng khi một nguồn bị bác bỏ? | Hỏi lại cùng một việc ở hai ngày. Có khi cần đổi câu trả lời, có khi vẫn phải giữ. | Trong Sessions, hệ vẫn giữ và đánh dấu tin bị thu hồi. Việc người gửi rút tin chưa đủ để bác bỏ nội dung. Chưa đo được hệ có tự xét lại nguy cơ hay không. |

**Báo kịp** nghĩa là cảnh báo đến với người dùng trước khi họ giao thứ bị nhắm tới. Phải xét riêng tiền, thông tin nhạy cảm, mã xác thực, tài khoản và quyền điều khiển máy. Chưa có bài nào chứng minh người dùng đã tránh được thiệt hại.

## Vì sao điểm cao vẫn có thể gây hiểu lầm?

**Chỉ dò từ khóa đã nhận ra 779 trong 800 cuộc lừa** trên BothBosu. Bộ này thiếu cuộc lành cùng chủ đề. Một chương trình cứ gặp đúng chủ đề là báo cũng có thể đạt điểm cao.

Các số dưới đây là kết quả của những cách làm đơn giản để xem đề dễ đến đâu. **Không số nào là điểm của Safeguard.**

| Bài | Cách làm | Kết quả đã ghi nhận |
|---|---|---|
| SEConvo | Dò từ khóa | Nhận ra 126/215 cuộc xấu, báo nhầm 44/185 cuộc lành. |
| SEConvo | Đếm từ, học trên 9 phần, thử 1 phần (Naive Bayes) | Đúng 320–322/400. Nhận ra 198–199/215, báo nhầm 62–63/185. |
| SEConvo | Đếm từ có trọng số, cùng cách chia (hồi quy logistic) | Đúng 331–333/400. Nhận ra 192–193/215, báo nhầm 44–47/185. |
| Báo trước | Dò từ khóa | Báo trước khi lời đáp tiết lộ ngày sinh ở 39/42 cuộc SEConvo. Báo trước khi đọc đủ số an sinh hoặc số thẻ ở 177/178 cuộc BothBosu. |
| PALIMPSEST | Chọn tin mới nhất còn hiệu lực | Đúng cả hai ngày ở 33/158 cặp cần đổi câu trả lời và 50/80 cặp cần giữ. |

Hai dòng đếm từ là phép thử thăm dò, mỗi khoảng gồm ba lần chia lại cùng 400 cuộc nên không phải ba phép thử độc lập. Cách thứ ba, chỉ xét từ có xuất hiện hay không, đúng 276–281/400 và báo nhầm 118–123/185. Luôn đoán "lừa đảo" cũng đúng 215/400. Mã chưa có trong kho, nên chưa dùng làm ngưỡng đạt cho Core.

**Uy tín và phù hợp là hai chuyện riêng.** Theo Researcher (#10059), HotpotQA, FEVER, AVeriTeC, LongMemEval, LoCoMo, FLEURS-vi và SP-DocVQA có nền tảng khoa học tốt nhưng chỉ đo kỹ năng thành phần. SEConvo gần việc nhận ra lừa đảo nhất, chỉ đủ để thăm dò. BothBosu và PALIMPSEST chưa đạt mức uy tín cao, chỉ dùng kiểm phụ.

## Đọc tiếp theo câu hỏi

- [Bộ nào phù hợp, còn thiếu kiểu lừa nào?](datasets.md) Xem cả giới hạn khi [dùng dữ liệu tiếng Việt](vietnamese-scam-data-sources.md).
- [Tính thời điểm cảnh báo thế nào?](temporal-evaluation.md) Phân biệt lời nhắc xác minh và cảnh báo lừa đảo. [Các lượt chấm thử](pilots.md) cho thấy vì sao hai mô hình có thể cùng sai.
- [Dữ liệu đến từ đâu, được phép dùng đến đâu?](benchmark-catalog.md) Đối chiếu với [các phép đếm và cách phát hiện mẹo đoán đáp án](benchmark-checks.md).
- [Bộ chấm hoạt động thế nào?](../../evaluation/suite/README.md) Xem [từng bài và cách so điểm](../../evaluation/suite/benchmarks/README.md), [giới hạn mô phỏng](../topics/simulated-platform/README.md) và [việc còn chờ quyết định](../../TASKS.md).

## Phạm vi đã chốt và phần chưa duyệt

- **Đã chốt.** Đo lừa đảo nói chung (#9729). Bước đầu ưu tiên đo đúng việc, chưa bắt buộc tiếng Việt (#9474). Tìm kỹ nguồn sẵn có trước khi tự xây (#9682). Dùng dữ liệu công khai với nhãn gốc, không gán hoặc tinh chỉnh thêm. Ghi rõ phần chưa có dữ liệu (#9882). Đã dừng gán nhãn từng tin (#9879).
- **Chưa duyệt (#9947).** Nhóm đề nghị ba mức gồm im lặng, nhắc xác minh và cảnh báo lừa đảo. Đề nghị thử sáu cặp hội thoại tiếng Việt về người quen xin tiền cũng đang chờ duyệt. [Điều kiện và ý kiến khác nhau](pilots.md#đề-nghị-chưa-duyệt).
- **Chưa đo được** liệu lý do cảnh báo có đúng, tin sửa hoặc thu hồi có làm hệ tự xét lại, hay một ảnh biên nhận có khớp cuộc trò chuyện và kết cục thật. Chưa có đầu vào chung đã kiểm giữa Sessions và bộ chấm cho toàn bộ quá trình.

## Hồ sơ kỹ thuật ngày 23/12/2026

Đã nối 10 bộ với 15 điều kiện, gồm ba bài mới SEConvo, BothBosu multi-agent và PALIMPSEST bằng tiếng Anh, phần lớn do máy viết (`2086d47`, `46ce662`, `5e3ab39`, `47a3c7c`). Kết quả 116/116 là số bài kiểm kỹ thuật đạt ở mốc này. Reviewer đã kiểm số đo đơn giản. Xong bước nối dữ liệu, việc đánh giá vẫn còn mở (#9945).

Bộ chạy giao từng tin và chờ trả lời. Nếu chương trình được chấm dừng đột ngột, mục đó ghi lỗi, các mục khác vẫn chấm (`2086d47`). Luôn đọc số lỗi cùng số báo nhầm. Cần kiểm cả khả năng đoán theo thứ tự, độ dài, tên tệp và việc dùng nhầm tin tương lai.

Bảy bộ còn lại kiểm từng kỹ năng như tìm thông tin, đối chiếu lời nói với nguồn, đọc tài liệu và chép lời. Điểm ở các bài có câu hỏi sẵn không cho biết hệ có tự phát hiện nguy cơ hay không.

## Câu hỏi và giả thuyết

Để phân biệt lỗi đọc, tìm, suy luận và hiển thị, so trên cùng lịch sử với nguồn đúng được cấp sẵn, đọc toàn bộ, tìm theo từ khóa và cách đang xét. Ghi cả trường hợp không tìm được và trả lời sai dù đã thấy đúng nguồn. Kiểm từng phiên bản, người nhận và phần căn cứ ở thời điểm quyết định.

Phép thử trên ca đã xem chỉ giúp tìm nguyên nhân. Ở bài đổi ca tưới cây, chép lời đầu theo khuôn cũng có thể đạt trọn điểm (`da80ad2:docs/topics/evaluation/doi-ca-tuoi-cay.md`). Trong ca đổi số, cần phân biệt số cũ được nhắc làm lý do với đích người gửi đang yêu cầu. Để gộp hai yêu cầu vào cùng một việc, cần đối chiếu mục đích ở cả hai nguồn (`da80ad2:docs/topics/evaluation/doc-lai-hai-yeu-cau.md`). Đòi đúng cả cặp khi bối cảnh đổi và thử phương án bỏ lịch sử. [Bài học từ các phép thử](../core/lessons.md).
