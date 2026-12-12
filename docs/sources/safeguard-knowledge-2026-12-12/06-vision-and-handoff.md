# 06 — Tác động tới Vision và bàn giao tri thức

## 1. Mốc repo đã đọc lại

Repository `sampham-AIstudy/SafeGuardAI`, branch `g3m`, commit `7ec550394082ea33cdb71a7a79e4092c5df46da4`. Tài liệu tham chiếu cố định theo commit:

- [docs/vision.md](https://github.com/sampham-AIstudy/SafeGuardAI/blob/7ec550394082ea33cdb71a7a79e4092c5df46da4/docs/vision.md): Vision D5 và lịch sử hiểu biết.
- [docs/state.md](https://github.com/sampham-AIstudy/SafeGuardAI/blob/7ec550394082ea33cdb71a7a79e4092c5df46da4/docs/state.md): trạng thái 11/12/2026, trọng tâm nền tảng nhắn tin nghiên cứu cục bộ/Inspector D37, giữ V1 làm mốc, chưa có spec.
- [docs/decisions.md](https://github.com/sampham-AIstudy/SafeGuardAI/blob/7ec550394082ea33cdb71a7a79e4092c5df46da4/docs/decisions.md): D1–D37; các mục D14–D37 liên quan trực tiếp tới bảo toàn tri thức, phạm vi và nghiên cứu.

Các file này đã được đọc qua GitHub connector tại thời điểm lập hồ sơ, không sửa repo. Nếu HEAD thay đổi, đối chiếu lại trước khi nhập tri thức. Không sử dụng các mã K/Q cục bộ trong [05](05-decisions-and-open-questions.md) làm mã quyết định chính thức.

## 2. Quan hệ với Vision hiện hành

| Vision hiện hành | Tri thức mới tác động thế nào | Trạng thái |
|---|---|---|
| §1 Mục đích phát hiện nguy cơ và cảnh báo có căn cứ | Không đổi mục đích. Graph/System 1/2 là hướng để hiểu hội thoại trước và trong đánh giá nguy cơ. | Giữ nguyên |
| §2 Capability-driven, Technology-agnostic, Pluggable | Hướng nghiên cứu bắt đầu từ năng lực; Clef-omni là bằng chứng có phương pháp cụ thể. | Không chọn model bắt buộc |
| §2 D8 tách quan sát khỏi năng lực | Người dùng muốn xét toàn bộ thông tin được cung cấp, không để câu hỏi quyền truy cập lấn át bản chất nhận biết. | Làm rõ giả định nghiên cứu, không hủy D8 |
| §3 Nhiều dạng thông tin | Đã hình thành cách nhìn thị giác/thính giác và media chứa/tham chiếu; text hóa không bảo toàn đầy đủ; decision model Omni có cơ chế tiếp nhận. | Cụ thể hóa phương pháp ứng viên |
| §3 Liên kết, cả quan hệ chưa nhận ra | Node từng tin nhắn và điểm cạnh khi tin đến; liên tưởng nhiều bước có thể tìm lại ngữ cảnh. | Cơ chế cập nhật/liên hệ chưa nhận ra vẫn mở |
| §3 Chủ động khai thác, giả thuyết và phản chứng | System 2 có thể khai thác chuỗi nội dung, không chỉ cặp trực tiếp. | Chưa thiết kế cơ chế tìm thông tin chủ động đầy đủ |
| §3 Suy luận ngoài kịch bản cứng | Tách nhận biết nhanh khỏi suy luận sâu; có thể tận dụng năng lực học được. | Hướng ứng viên, chưa chứng minh chất lượng |
| §3 Đánh giá lại, cập nhật/thu hồi cảnh báo | Graph hiện chỉ mô tả tích lũy tin mới; chưa bao quát hết các biến đổi. | Không được coi đã giải quyết |
| §4 Không để giả thuyết/kết luận tự củng cố biểu diễn; không lấy kết luận cũ làm tiền đề lần độc lập | Trọng số liên quan phục vụ truy xuất, không phải kết luận lừa đảo. System 2 đọc nội dung có căn cứ. | Phải giữ nguyên nguyên tắc |
| §5.1 Bản chất/phân loại thông tin | Phân biệt tín hiệu, hình thức ngôn ngữ, đơn vị tin nhắn, vật chứa/tham chiếu. | Hiểu rõ hơn, chưa định taxonomy chính thức |
| §5.2 Biểu diễn toán học thống nhất/phối hợp | Không cần ép mọi phương thức về text hay dùng cosine. Có thể chấm trực tiếp liên hệ bằng model chung. | Phương án kỹ thuật cụ thể, chưa là yêu cầu |
| §5.3 Evolving Information Space/Information Network | Graph có trọng số theo tin nhắn là một cách hiện thực hóa bộ nhớ và liên tưởng qua thời gian. | Ứng viên; version, sửa/xóa, thay quan hệ còn mở |

Tác động lớn nằm ở cách hiểu **cơ chế hình thành và khai thác không gian thông tin**, không nhất thiết là thay đổi mục đích Vision. Vision D5 vốn đã chứa ý tưởng thông tin đa dạng, quan hệ tiềm ẩn và mạng biến đổi. Cuộc trao đổi đưa ra các hướng cụ thể hơn, cho phép phân biệt ý tưởng quá tổng quát với phương pháp có thể xét hiện thực hóa. Muốn chuyển ý tưởng thành định hướng bắt buộc hoặc đổi ý nghĩa Vision, cần người dùng quyết theo quy tắc D5. Chưa tự soạn một bản Vision thay thế.

## 3. Quan hệ với các quyết định và tiến độ trước đó

- **D14, D15:** nghiên cứu bốn vùng vấn đề nền tảng; không lấy điều kiện quan sát hay tiêu chí tùy ý làm rào cản mặc định. Cuộc trao đổi nằm đúng phần Information Representation, Information Network và Intelligence. Chưa thiết kế Harness đầy đủ.
- **D17, D20:** ghi nhận tri thức với mức căn cứ đúng, hình thành thiết kế khái niệm mà không tự chọn kiến trúc/model. Trạng thái khác nhau của K01–K10 cần được giữ.
- **D18, D19:** đọc nguồn công khai và nghiên cứu phương pháp; hồ sơ này không đăng ký, mở hoặc chạy phép thử. Không dùng dữ liệu thật.
- **D24, D26, D32:** Knowledge Management và các skill nghiên cứu đã tồn tại; đưa các hiểu biết về đúng chủ đề, gắn lý do và nguồn. Không cần vì hồ sơ mới mà tự tạo skill mới.
- **D29–D31:** đã từng nghiên cứu action-point advice, cạnh tranh attention E3/S1 và hai chiều giữa hiểu tình huống–nhận diện nguy cơ. Hướng mới nhấn mạnh hình thành liên hệ trước khi nguy cơ được nhận ra. Không tự tuyên bố thay thế hết các phân tích này.
- **D33–D34:** hiện thực hóa Vision là trọng tâm; chọn công việc theo giá trị. Hồ sơ bảo toàn giúp duy trì hướng, không cấp thêm quyền.
- **D35–D37:** nghiên cứu qua các phiên bản tích hợp, giữ V1 làm mốc, Lab/Inspector trong phạm vi duyệt. Hướng System 1/2 + Dynamic Graph chưa được duyệt làm V2. Không yêu cầu Engineer bỏ bản đang làm hay chuyển nhánh/push.

**Cảnh báo trùng tên:** “System 1” trong cuộc trao đổi này là vai trò chức năng nhận biết nhanh. Repo đã có ứng viên thiết kế **S1/S1-lean** và **E3** từ giai đoạn trước; không được tự đồng nhất System 1 với S1/S1-lean, hay Attention với E3, chỉ vì tên gần giống. Cần đối chiếu cơ chế và mục tiêu của từng thiết kế.

## 4. Cách nhập tri thức đề xuất (không phải đường dẫn đã tạo trên repo)

Một phương án ít xáo trộn là đưa nguyên bộ hồ sơ vào một thư mục ghi nguồn, chẳng hạn `docs/research/2026-12-12-perception-memory-attention/` hoặc vị trí phù hợp quy ước hiện có mà Research Lead chọn. Không buộc repo phải thêm thư mục mới. Giữ hồ sơ trao đổi như nguồn lịch sử; từ đó liên kết các hiểu biết tới các chủ đề hiện có (`representation`, `information-network`, `design-space`, `reasoning` và tài liệu liên quan). Không chép đè các phân tích trước đây hay xóa kết quả bất lợi.

Khi nhập, cần phân biệt:

1. Lời người dùng và lý do chính xác của chúng.
2. Cơ chế đã có căn cứ từ nguồn gốc công khai.
3. Đề xuất kỹ thuật ứng viên và hệ quả phân tích.
4. Vấn đề mở và trạng thái chưa chọn.
5. Những điểm nếu đưa vào Vision chính thức sẽ làm thay đổi ý nghĩa hoặc mức ràng buộc, cần trình người dùng.

## 5. Lời nhắn bàn giao cho Research Lead (đề xuất, chưa gửi)

> Tôi gửi bộ tài liệu bảo toàn tri thức từ cuộc trao đổi 11–12/12/2026 về ELKG, Perception–Memory–Attention, System 1/System 2, mạng tin nhắn và Clef-omni. Đây là nội dung có ảnh hưởng lớn tới cách hiểu Vision của Safeguard, không chỉ là đề xuất đổi model.
>
> Hãy đọc theo mạch lý do, không chỉ đọc kết luận. Giữ nguyên phát biểu của tôi, phân biệt điều đã xác lập với đề xuất và phân tích của ChatGPT, các vấn đề còn mở. Đặc biệt: System 1 nhận biết điều “đập ngay vào mắt là thấy”; System 2 suy luận sâu từ nội dung và liên hệ; tin mới có thể đánh giá với mọi tin cũ để tích lũy graph và liên tưởng qua chuỗi. Không coi chuyển mọi media về text là bảo toàn đầy đủ. Clef-omni là bước ngoặt vì đã có một phương pháp chung xử lý đa phương thức, còn link và tài liệu cũng chứa các phương thức thông tin ấy. Chưa chọn model hoặc thuật toán chính thức.
>
> Đối chiếu tài liệu với Vision D5 và repo hiện hành. Đừng tự coi System 1 là thiết kế S1 trước đây. Đừng chuyển vấn đề nhận biết sang quyền tiếp cận: trong câu hỏi năng lực đang xét, giả định xử lý toàn bộ thông tin được cung cấp, vẫn giữ D8 cho phạm vi sản phẩm. Phần nào thực sự thay đổi Vision thì nêu lý do và trình tôi; phần nào chỉ cụ thể hóa ý tưởng thì đưa về đúng chủ đề, gắn nguồn và trạng thái. Không tự phát sinh thực nghiệm, phí dịch vụ hay công việc triển khai chỉ từ bộ hồ sơ này.
>
> Mục tiêu trước mắt là bảo toàn tri thức đủ để nếu cuộc chat mất hoặc context bị compact, đội vẫn tiếp tục được đúng câu hỏi, biết vì sao các lựa chọn đã xuất hiện và không lặp lại những detour đã bị bác. Tôi cần biết chúng ta thực sự hiểu phương pháp nào và còn chưa hiểu ở đâu, không phải một bản kiến trúc mới được suy diễn từ những tên gọi.

Đây là bản nhắn để người dùng xem/chuyển cho Lead, không phải mệnh lệnh đã gửi hay quyết định đã ban hành. Việc tích hợp repo vẫn tuân thủ thẩm quyền và trạng thái hiện hành.
