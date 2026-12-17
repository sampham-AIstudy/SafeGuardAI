# Tổng thể Safeguard: năng lực, vấn đề và quan hệ

Tóm tắt: theo cách nhóm hiểu hiện nay (**Suy luận**), lõi của Safeguard là bài toán **suy luận có thể rút lại kết luận trên một không gian thông tin nhiều dạng, liên tục biến đổi theo thời gian** (Evolving Information Space), chứ không phải bài toán phân loại hội thoại. Hệ thống có hai quá trình cần được phân biệt:
- **Xây dựng biểu diễn bền vững:** tiếp nhận, biểu diễn và liên kết thông tin; giả thuyết và kết luận đánh giá không được chi phối nó theo hướng tự củng cố.
- **Đánh giá độc lập:** đặt giả thuyết, tìm bằng chứng và phản chứng, rồi trả nhận định kèm căn cứ, nguy cơ suy ra và điều chưa xác định. Khi nguồn hoặc quyền thay đổi, lõi xét lại và có thể rút nhận định.

Phân biệt hai quá trình không bắt buộc tách chúng thành các thành phần kiến trúc riêng, và không cấm dùng suy luận khi xây dựng biểu diễn ([vision.md](../vision.md), mục 5).

**Messaging Platform** quản lý hội thoại, cung cấp thông tin và sự kiện theo quyền, đặt chính sách và quyết định có can thiệp hay không. Nền tảng chọn người nhận, thời điểm, nội dung và hình thức cảnh báo, đồng thời thực hiện việc can thiệp. [Lab](../project/lab-guide.md) mô phỏng nền tảng để tích hợp, quan sát và đánh giá.

Theo [giả thuyết kiến trúc](../vision.md#4-kiến-trúc-tham-chiếu), System 1 nhận biết và duy trì liên hệ trước khi có nghi vấn. System 2 suy luận sâu, có thể yêu cầu System 1 truy xuất thêm và trả nhận định cho nền tảng. Sơ đồ dưới mô tả chức năng. [V2](../state.md) mới là mốc tích hợp kỹ thuật, chưa chứng minh hiệu quả của từng cơ chế.
Bí danh: kiến trúc tổng thể, system overview, bản đồ vấn đề, problem map, tong the
Rà soát lần cuối: 2026-12-17

## Hai quá trình và các năng lực

```mermaid
graph LR
  subgraph Biểu diễn bền vững
    A[Tiếp nhận theo thời gian] --> B[Biểu diễn theo từng loại thông tin]
    B --> C[Biểu diễn thống nhất / phối hợp]
    C --> D[Mạng thông tin]
  end
  subgraph Đánh giá độc lập
    E[Khai thác chủ động] --> F[Suy luận mở]
    F --> G[Nhận định và căn cứ]
  end
  P[Nền tảng nhắn tin] -->|Nguồn, sự kiện và quyền| A
  G -->|Cập nhật hoặc rút nhận định| P
  P --> J[Áp dụng chính sách và can thiệp nếu cần]
  D --> E
  E -. thu thập thêm .-> A
  H[Harness & đo lường] -.-> B & D & F & G
  I[Tích hợp & quyền riêng tư] -.-> A & G
```

Mô tả từng năng lực ở [capabilities.md](capabilities.md).

## Các chủ đề

Mỗi chủ đề là một vùng vấn đề cần hiểu. Danh sách dưới đây là điểm xuất phát, lấy từ bản phân tích ngày 2026-12-04, và sẽ được thêm, tách, gộp hoặc tổ chức lại khi hiểu biết thay đổi.

| Chủ đề | Câu hỏi lớn | Mức độ (Suy luận) |
|---|---|---|
| [Ranh giới dữ kiện và diễn giải](../topics/fact-vs-interpretation/README.md) | Phần nào của biểu diễn là dữ kiện, phần nào đã là diễn giải? | Còn mở, là vấn đề gốc |
| [Biểu diễn thông tin](../topics/representation/README.md) | Thông tin có bản chất gì, phân loại thế nào, và biểu diễn ra sao để tính toán và so sánh được với nhau? | Còn mở |
| [Mạng thông tin](../topics/information-network/README.md) | Cấu trúc nào chứa được quan hệ tường minh, tiềm ẩn, phát hiện muộn, trong một không gian thông tin liên tục biến đổi? | Còn mở |
| [Suy luận và đánh giá](../topics/reasoning/README.md) | Suy luận mở, có hiệu chỉnh, độc lập giữa các lần, mà vẫn đủ nhanh, bằng cách nào? | Còn mở |
| [Vòng đời cảnh báo](../topics/warning-lifecycle/README.md) | Nền tảng xử lý cảnh báo thế nào khi nhận định thay đổi? | Vấn đề tích hợp |
| [Thu thập thêm thông tin](../topics/information-gathering/README.md) | Được thu thập gì, từ đâu, với quyền nào? | Cần làm rõ phạm vi |
| [Tích hợp và quyền riêng tư](../topics/integration-privacy/README.md) | Nhận dữ liệu từ nền tảng thế nào, với ràng buộc bảo mật và riêng tư nào? | Ràng buộc nền tảng |
| [Nền tảng mô phỏng](../topics/simulated-platform/README.md) | Môi trường nhắn tin mô phỏng cần tái hiện và kiểm soát những gì để nghiên cứu, đánh giá và trình diễn Safeguard? | Mới mở theo D7; không thuộc lõi Safeguard |
| [Đo lường](../topics/evaluation/README.md) | Đo chất lượng, độ trễ, tài nguyên của lõi và đo riêng hành vi cảnh báo của nền tảng theo thời gian bằng cách nào? | Còn mở, là vấn đề gốc |

**Quan hệ chính (Suy luận):**
- Ranh giới dữ kiện và diễn giải quyết định cách biểu diễn.
- Biểu diễn quyết định cấu trúc mạng.
- Mạng thông tin là nền cho suy luận.
- Suy luận tạo ra nhận định. Chính sách của nền tảng quyết định cách sử dụng nhận định đó.
- Tích hợp và quyền riêng tư đặt ra ngân sách tài nguyên, độ trễ và quyền truy cập cho mọi phần.
- Đo lường kiểm chứng mọi phần.

## Phân tích lịch sử

Các ghi chép từ 04/12 dưới đây giữ nguyên giả định khi phân tích, kể cả chỗ gộp cảnh báo vào Safeguard. Ranh giới hiện hành theo [Vision, mục 2](../vision.md#2-ranh-giới-hệ-thống).

**Hiểu biết xuyên chủ đề (2026-12-04):**
- **Phạm vi quan sát.** Với nền tảng thực tế qua API công khai, Safeguard chỉ thấy phần hội thoại được cấp quyền, có thể thiếu sự kiện sửa hoặc xóa, và bị giới hạn thời gian gửi (**Dữ kiện**, [tích hợp](../topics/integration-privacy/README.md)). Theo D7, đây không phải ràng buộc mặc định: nhóm nghiên cứu trên một [nền tảng mô phỏng](../topics/simulated-platform/README.md), nơi phạm vi quan sát là một điều kiện có thể cấu hình. Dù vậy, biểu diễn, suy luận và đo lường vẫn nên mô hình hóa được *điều hệ thống không biết*, vì kể cả khi tích hợp với nhà vận hành, dữ liệu vẫn có thể đến muộn, thiếu hoặc mất hiệu lực (**Suy luận**).
- **Bốn vai trò của thông tin và hai trục thời gian.** Hiện vật quan sát, mệnh đề trích xuất, liên kết suy diễn dùng chung và kết luận của từng lần đánh giá có địa vị khác nhau. Cần ghi riêng lúc thông tin có hiệu lực và lúc Safeguard biết được. Chỉ tái tạo được từng kết quả là chưa đủ để chứng minh không có vòng tự củng cố (HYP-001 bị bác bỏ với tư cách điều kiện đủ); cần thêm phép thử đối chứng (HYP-005). Xem [ranh giới dữ kiện và diễn giải](../topics/fact-vs-interpretation/README.md).
- **Hai lớp nhãn.** Kết luận hồi cứu về cả hội thoại khác với việc một cảnh báo có đủ căn cứ tại từng thời điểm ([đo lường](../topics/evaluation/README.md)). Cách hiểu này nối đo lường với [vòng đời cảnh báo](../topics/warning-lifecycle/README.md).

- **Một nền thực nghiệm chung.** Đo lường, suy luận, mạng thông tin, ranh giới dữ kiện và vòng đời cảnh báo đều cần cùng một thứ: luồng sự kiện có kiểm soát, phát lại được, có chú giải theo từng thời điểm. Nền tảng mô phỏng (D7) cùng giao thức đo là nền thực nghiệm chung cho cả nhóm ([nền tảng mô phỏng](../topics/simulated-platform/README.md#yêu-cầu-thực-nghiệm-đã-rút-ra-2026-12-05)).

- **Phân loại thông tin theo nhiều chiều.** Thông tin không xếp được vào một cây phân loại duy nhất. Đề xuất với độ tin cậy trung bình gồm năm chiều có thể giao nhau: dạng tín hiệu, đơn vị giao tiếp, đối tượng hoặc giá trị, hành vi giao tiếp, và ngữ cảnh. Nguồn gốc và vai trò của căn cứ được ghi riêng. Tìm căn cứ tương tự, đối chiếu giá trị chính xác và xác minh mệnh đề là ba việc khác nhau, cần đo riêng ([biểu diễn](../topics/representation/README.md)).
- **Ranh giới Safeguard với môi trường tích hợp.** Ranh giới được đề xuất theo *nghĩa* của sự kiện, quyền và kết quả cảnh báo. Khác biệt riêng của từng nền tảng do adapter xử lý. Kịch bản và nhãn nằm ở bộ thử, không đi vào Safeguard. Độ trung thực cần có của mô phỏng tùy theo kết luận cần rút ra: phát lại để kiểm logic, chạy với đồng hồ thật để đo độ trễ, và đối chiếu độc lập để nói về nền tảng thật ([nền tảng mô phỏng](../topics/simulated-platform/README.md)).

- **Mức nhìn thấy nội dung.** Với chat mã hóa đầu cuối, kể cả khi tích hợp với nhà vận hành, Safeguard phía máy chủ chỉ có metadata và phần được báo cáo hoặc chuyển tiếp (**Suy luận, tin cậy cao**, [tích hợp](../topics/integration-privacy/README.md#hệ-quả-của-mã-hóa-đầu-cuối-đối-với-d7-2026-12-05)). Đây là một chiều cần mô phỏng.
- **Vòng hở và vòng kín.** Các phép thử phát lại hiện giả định cảnh báo không làm đổi hội thoại. Thực tế, người dùng và kẻ gian phản ứng với cảnh báo, nên cần thêm nhánh thử vòng kín.
- **Ràng buộc pháp lý ảnh hưởng thiết kế.** Theo Luật 91 và Nghị định 356, có hiệu lực từ 01/01/2026, xử lý dữ liệu cá nhân tự động bằng AI cần tính tới thông báo, giải thích và lựa chọn không tham gia, kể cả khi Safeguard chỉ cảnh báo (**phân tích nghiên cứu, không phải ý kiến pháp lý**). Quyền đọc, hạn lưu bản gốc và dữ liệu dẫn xuất, và quyền gửi URL, số tài khoản hoặc prompt ra ngoài cần tách riêng ([Q-011](../topics/integration-privacy/processing-conversation-data.md)).

Trong bản phân tích ngày 04/12/2026, ba chủ đề được chọn để làm rõ trước là **ranh giới dữ kiện và diễn giải**, **tích hợp và quyền riêng tư**, và **đo lường**.

## Phân tích cho D1

- **Bối cảnh:**
  - Mã nguồn trên `g3m` có hai luồng xử lý song song, không thống nhất.
  - Chưa từng đo chất lượng phát hiện.
  - Người dùng đánh giá là đã xây dựng trước khi hiểu hệ thống cần gì. Xem [sources/g3m-codebase-2026-12-03.md](../sources/g3m-codebase-2026-12-03.md).
- **Lựa chọn:** quay lại hiểu bài toán, để quyết định công nghệ hình thành dần từ tri thức và bằng chứng.
- **Hệ quả:**
  - Mã hiện có chỉ là tài liệu tham khảo.
  - Bản phân tích này đi trước các nguyên mẫu tích hợp về sau. [Hồi cứu và hồ sơ mã cũ](../project/retrospective-2026-12-09.md).

## Lịch sử hiểu biết

- 2026-12-05: thêm hiểu biết xuyên chủ đề về mức nhìn thấy nội dung, vòng hở và vòng kín, và ràng buộc pháp lý (từ kiểm chéo của Reviewer và Q-011).

- 2026-12-05: thêm hai hiểu biết xuyên chủ đề, từ Q-002, Q-016 và Q-017: thông tin nhiều chiều, và ranh giới Safeguard với môi trường tích hợp.

- 2026-12-05: thêm hiểu biết xuyên chủ đề về một nền thực nghiệm chung (từ Q-003 tới Q-006).

- 2026-12-04: theo D7, thêm chủ đề nền tảng mô phỏng; phạm vi quan sát hạn chế không còn là ràng buộc mặc định, mà là điều kiện có thể cấu hình.

- 2026-12-04: thêm hiểu biết xuyên chủ đề về bốn vai trò của thông tin và hai trục thời gian (từ Q-001, HYP-001, HYP-005).

- 2026-12-04: thêm hai hiểu biết xuyên chủ đề, từ kết quả của Q-010 và Q-012/Q-013: phạm vi quan sát có giới hạn, và hai lớp nhãn.

- 2026-12-04: theo D5, sửa cách diễn đạt về không gian thông tin biến đổi, về việc phân biệt biểu diễn với đánh giá, và câu hỏi của chủ đề biểu diễn và mạng thông tin.

- 2026-12-04: khởi tạo từ bản phân tích của Research Lead (11 năng lực, 10 vấn đề) và các câu trả lời của người dùng. Mười vấn đề được gom vào 8 chủ đề:
  - Biểu diễn thống nhất → biểu diễn thông tin.
  - Ranh giới dữ kiện và diễn giải → giữ thành chủ đề riêng.
  - Cấu trúc mạng và quan hệ tiềm ẩn → mạng thông tin.
  - Suy luận mở và đánh giá độc lập → suy luận và đánh giá.
  - Thu hồi cảnh báo → vòng đời cảnh báo.
  - Thu thập thông tin → giữ thành chủ đề riêng.
  - Tích hợp → tích hợp và quyền riêng tư.
  - Đo lường → giữ thành chủ đề riêng.
