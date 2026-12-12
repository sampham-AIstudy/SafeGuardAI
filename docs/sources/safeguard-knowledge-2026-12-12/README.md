# Safeguard — bảo toàn tri thức nghiên cứu

**Mốc lưu:** 12/12/2026 (giờ Việt Nam)  
**Phạm vi:** Quá trình thảo luận từ ELKG, Perception–Memory–Attention đến System 1/System 2, mạng liên hệ giữa tin nhắn, đa phương thức và Clef-omni.  
**Tính chất:** Hồ sơ tri thức và hướng nghiên cứu ứng viên; không phải Vision chính thức, spec triển khai hay phê duyệt kiến trúc.  
**Căn cứ đối chiếu:** `sampham-AIstudy/SafeGuardAI`, nhánh `g3m`, commit `7ec550394082ea33cdb71a7a79e4092c5df46da4` (đọc lại ngày lập hồ sơ). Vision D5; trạng thái D1–D37.

## Vì sao cần giữ bộ hồ sơ này?

Ban đầu, Safeguard có thể được hình dung là RAG → LLM → Warning. Khi đi sâu vào cách con người hiểu hội thoại, xuất hiện một vấn đề nền tảng: làm thế nào để thông tin có thể được nhận biết và liên hệ ngay từ khi đến, tích lũy qua thời gian, sau đó được khai thác để hiểu những ý nghĩa sâu xa hơn? Chỉ đưa thông tin vào một model phân loại hoặc truy xuất theo độ giống nhau của văn bản không giải thích được cơ chế ấy.

Cuộc thảo luận đã chuyển từ hình dung về một mạng tri thức tiềm ẩn sang cách nhìn cụ thể hơn: System 1 nhận biết những điều “đập ngay vào mắt là thấy”; System 2 suy luận trên nội dung và những liên hệ đã được hình thành. Một đề xuất của người dùng là lấy từng tin nhắn làm node, đánh giá liên hệ giữa tin mới với mọi tin trước và tích lũy mạng có trọng số để liên tưởng qua nhiều bước. Đây là không gian thông tin phục vụ suy luận, không phải bản thân suy luận hay kết luận nguy cơ.

Vướng mắc đa phương thức từng khiến hướng này có vẻ đòi hỏi tự huấn luyện model. Clef-omni cung cấp một phương pháp cụ thể để dùng chung model đánh giá trên text, image, audio và video. Người dùng nhấn mạnh: giá trị của phát hiện này nằm ở việc đã tháo gỡ phiền toái lớn nhất về đa phương thức, không phải chứng minh model đã đạt chất lượng cuối cùng cho Safeguard. Link và tài liệu cũng mang các phương thức nội dung ấy. Không vì còn giới hạn triển khai mà coi phương pháp chưa tồn tại.

## Bản đồ tài liệu

| Tài liệu | Nội dung |
|---|---|
| [01 — Hành trình hình thành hiểu biết](01-research-evolution.md) | Diễn tiến tư tưởng, lý do đổi hướng, những lập luận và đính chính cần nhớ. |
| [02 — Cơ chế nhận biết, ghi nhớ, liên tưởng và suy luận](02-conceptual-mechanism.md) | System 1/2, ví dụ hội thoại, node/edge, đồ thị theo thời gian, giới hạn của cách biểu diễn. |
| [03 — Bản chất thông tin đa phương thức](03-multimodal-information.md) | Thị giác/thính giác, mất mát khi chuyển text, link/tài liệu, sự nhất quán khi chấm điểm. |
| [04 — Clef-omni và bằng chứng kỹ thuật](04-clef-omni.md) | Tại sao phát hiện này quan trọng; cơ chế huấn luyện/đánh giá, API, số liệu, giới hạn, nguồn kiểm tra lại. |
| [05 — Các xác lập, phương án và vấn đề mở](05-decisions-and-open-questions.md) | Tách phát biểu của người dùng, đề xuất ứng viên, phân tích bổ sung, câu hỏi chưa giải quyết. |
| [06 — Quan hệ với Vision và bàn giao Research Lead](06-vision-and-handoff.md) | Đối chiếu Vision/D5/D8/D31/D35–D37; hướng nhập tri thức vào repo, không tự sửa Vision. |
| [07 — Thuật ngữ và chỉ dẫn diễn giải](07-glossary.md) | Nghĩa làm việc của các khái niệm, những phân biệt không được đánh đồng. |
| [08 — Hồ sơ trao đổi](08-discussion-record.md) | Các phát biểu nguyên văn của người dùng trong đoạn hội thoại đọc được; câu trả lời được tóm lược theo từng lượt; phần trước đó ghi rõ là hồi dựng. |

## Tóm tắt dành cho người đọc tiếp

```mermaid
flowchart TD
    A[Thông tin trong hội thoại: text, image, audio, video, link, document] --> P[Perception: System 1 nhận biết điều dễ thấy và liên hệ]
    P --> M[Memory: mạng tin nhắn tích lũy, cạnh có trọng số]
    M --> T[Attention: liên tưởng theo các liên kết]
    T --> S[System 2: suy luận ý nghĩa từ nội dung và quan hệ]
    S --> W[Đánh giá nguy cơ và cảnh báo có căn cứ]
```

Sơ đồ chỉ mô tả hướng khái niệm, không bắt buộc tuần tự tuyến tính, không thay thế các nguyên tắc Decision/Policy hiện có. Clef-omni là ứng viên hiện thực hóa System 1 đa phương thức; chưa chọn làm model sản phẩm. Chưa chọn thuật toán duyệt graph, cách hiệu chỉnh trọng số, kiến trúc, phần cứng hoặc dịch vụ triển khai.

## Quy ước về căn cứ và trạng thái

- **Xác lập trong trao đổi:** điều người dùng đã nói rõ hoặc đính chính; chưa mặc định được ghi thành quyết định D mới.
- **Ứng viên:** phương pháp, model hoặc cấu trúc đáng xét; chưa được phê duyệt chính thức.
- **Phân tích:** diễn giải/hệ quả kỹ thuật được thêm để giữ mạch lý do; không gán thành lời của người dùng.
- **Vấn đề mở:** chưa có kết luận thỏa đáng, không tự lấp bằng một công nghệ hoặc một ngưỡng tùy ý.
- **Bằng chứng:** tài liệu công khai được mở lại tại thời điểm lập hồ sơ, hoặc đường dẫn đến tài liệu repo đã đọc. Không phải kết quả thực nghiệm do Safeguard chạy.

### Giới hạn hồ sơ

Đoạn trao đổi gần đây được lưu với lời người dùng nguyên văn và phần trả lời được ghi lại theo nội dung, thay cho các thành phần giao diện tương tác. Phần thảo luận sớm hơn (ELKG, Obsidian, nghiên cứu về nhận thức, đề xuất graph) không còn có toàn bộ bản ghi nguyên văn trong ngữ cảnh truy xuất được; hồ sơ tái dựng từ những tóm tắt có sẵn, ghi rõ đâu là hồi dựng, không giả làm transcript đầy đủ. Các số liệu về Clef-omni được kiểm lại với tài liệu gốc; những công nghệ/bài báo khác từng được nhắc nhưng chưa mở lại được giữ như đầu mối, không coi là bằng chứng đã xác minh. Không gọi API suy luận, không thực nghiệm, không phát sinh phí dịch vụ, không sửa hay push repository. Nếu cần bản lưu từng chữ của toàn bộ phiên chat, phải bổ sung bản xuất cuộc hội thoại gốc.
