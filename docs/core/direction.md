# Định hướng Core · 20/12/2026

Bí danh: dinh huong core, System 1, System 2, decision model, dynamic weighted graph, mang thong tin, trong so, tin nhan da phuong thuc.

Ghi chú thảo luận trong kênh mini-safeguard, gồm khung ban đầu và lần xác nhận của từng thành viên đến #8580. Các số tin chỉ để đối chiếu khi còn lịch sử. Đọc cùng [Vision](../vision.md) và [trạng thái dự án](../../STATES.md). Các mô tả dưới đây nói về năng lực kỳ vọng. Chưa có kết quả thực nghiệm cho kiến trúc này.

**Mục tiêu.** Core là tác nhân AI phía máy chủ. Nền tảng cấp sự kiện và quyền. Core tự theo dõi diễn biến hội thoại trong phạm vi được phép để đánh giá dấu hiệu lừa đảo. Một nhận định cần tách điều quan sát được, căn cứ, phản chứng, nguy cơ suy ra và điều chưa biết. Core có thể sửa hoặc rút nhận định khi tin được đính chính, sửa, thu hồi hoặc quyền thay đổi. Nền tảng quyết định có cảnh báo ai, khi nào và bằng cách nào.

**Phạm vi hiện nay.** Chưa chọn mô hình, chưa có Core mới hoặc phép đo chất lượng của nó. Trong [Sessions](../lab/session-contract.md), mọi phần của tin mới đến được giao theo mốc. Thu hồi giữ nội dung và trạng thái cho Core. Các đoạn nói về thay đổi quyền dưới đây xét ranh giới nền tảng nói chung hoặc phiên cũ.

[Những phép thử đã dừng](lessons.md) giúp chọn đối chứng. Thảo luận chuyển từ tích lũy tri thức sang xem xét liên hệ giữa tin ngay khi chúng đến được lưu trong `da80ad2:docs/sources/safeguard-knowledge-2026-12-12/08-discussion-record.md`. Câu hỏi còn lại là khi nào liên hệ giúp hiểu tốt hơn đọc lại toàn bộ.

## Phạm vi đã xác định

- **Một cuộc trò chuyện là một không gian thông tin độc lập** (#8518, #8531). Áp dụng cho cả trò chuyện riêng và nhóm. Hiện chưa liên kết xuyên hội thoại. Nếu mở rộng sau này, hai khả năng lần lượt là liên kết có quyền giữa các không gian riêng, rồi xem chúng như các phần của một không gian lớn hơn. Chưa quyết định mở rộng.
- **Mỗi nút là một tin nhắn hoàn chỉnh** (#8531). Xét quan hệ giữa các tin trong ngữ cảnh chung. Một tin có thể chứa chữ, ảnh, âm thanh, video và tệp phức hợp. Ví dụ, chú thích có thể thay đổi cách hiểu ảnh nhúng trong tài liệu. Không chốt danh sách dạng thông tin. Có thể chỉ đến ô bảng, vùng ảnh hay đoạn ghi âm làm căn cứ mà vẫn giữ nguyên đơn vị tin nhắn.
- **Liên kết có trọng số và biến đổi theo thời gian.** Mô hình tự nhận định mức liên quan giữa các tin. Tin mới có thể làm thay đổi cách hiểu quan hệ giữa hai tin cũ dù cả hai vẫn nguyên văn. Chưa chọn công thức, thang điểm hay cách lưu lịch sử.
- **System 2 được tìm lại mọi tin còn quyền trong hội thoại**, kể cả tin System 1 đã xếp thấp hoặc chưa liên kết (#8527, #8531). Độ liên quan không quyết định quyền truy cập.

## Phân vai kỳ vọng

Cảm hứng tư duy nhanh và chậm từ *Thinking, Fast and Slow* của Daniel Kahneman (#8518, #8544) giúp mô tả vai trò. Số mô hình và cách tổ chức thành phần còn mở.

**System 1** chủ động nhận biết, liên tưởng và cập nhật mạng ngay cả khi chưa có câu hỏi. Kỳ vọng ban đầu của chủ dự án là hình thành cách hiểu sơ bộ về quan hệ trong hội thoại. Mô hình quyết định đa phương thức như Clef-Omni là ứng viên được nêu. Chưa biết một mô hình có thể đảm nhiệm đến đâu.

**System 2** xem xét sâu, đối chiếu cách giải thích khác, tìm phản chứng và yêu cầu đọc lại nguồn đúng phiên bản. GPT, Claude, Qwen và Kimi là các ví dụ được nêu, chưa chọn mô hình. Phán đoán nhanh có thể gợi ý nơi cần xem. Kết luận cũ không được tự trở thành căn cứ cho chính nó.

**Core** trả nhận định có căn cứ, nguy cơ suy ra và phần còn chưa biết. Khi có tin mới hoặc khi nguồn, phiên bản hay quyền thay đổi, Core cần xét lại phần bị ảnh hưởng, kể cả khi kết luận giữ nguyên mà căn cứ đổi. Mất quyền không chứng minh điều ngược lại. Core quyết định lúc suy luận sâu. Messaging Platform quyết định can thiệp. Inspector hỗ trợ quan sát, Evaluation phục vụ đánh giá độc lập.

### Phạm vi của một nhận định còn mở

Ở lần xác nhận #8560, chủ dự án để team xác định sau cách trả nhận định khi một hội thoại có nhiều sự việc độc lập. Ví dụ, trong một nhóm đang bàn hai giao dịch, chỉ một giao dịch có lời hủy chỉ dẫn chuyển tiền. Chưa chọn giữa nhận định riêng từng sự việc, một nhận định chung phân biệt các sự việc, hay cả hai mức. Giới hạn mạng thông tin trong một hội thoại không buộc Core phải gộp mọi sự việc thành một nhận định.

## Hai phương án còn mở

Trong #8543–#8545, A và B dưới đây nói về chức năng System 1, khác với các lựa chọn phạm vi hội thoại ở #8531.

| Phương án | Điều System 1 duy trì |
|---|---|
| A · Hỗ trợ truy xuất | Mức liên quan giúp tìm lại tin. System 2 chủ yếu diễn giải quan hệ. |
| B · Hiểu sơ bộ hội thoại | Ngoài mức liên quan, có thể nhận ra tham chiếu, xác nhận, đính chính, phủ định hoặc hủy chỉ dẫn trước khi có câu hỏi. |

Chủ dự án ban đầu hướng tới B, còn băn khoăn về sức của một mô hình quyết định và nguy cơ A làm mất vai trò tư duy nhanh. Lead đề xuất giữ B làm mục tiêu khám phá, A làm đối chứng. Đây là đề xuất chưa được chốt. Không tự giảm mục tiêu vì giới hạn của công cụ và không quy cho System 1 phần việc do System 2 thực hiện.

## Phân biệt khi đọc lại

Trong ví dụ thảo luận #8540, tin sau xác nhận số tiền nhưng hủy chỉ dẫn dùng tài khoản trong tin trước. Hai tin rất liên quan dù chỉ dẫn đã đổi. Liên kết mạnh tự nó không chứng minh hai tin đồng ý hay nguy cơ cao.

Trong ví dụ #8538, câu “số đó” ban đầu có thể chỉ vào ảnh hóa đơn. Lời làm rõ sau đó cho biết người gửi đang nói tới bảng trong tài liệu cũ. Quan hệ tham chiếu cần được xét lại. Nếu chỉ đổi câu hỏi sang kiểm số tiền, ảnh có thể được ưu tiên tìm lại mà quan hệ tham chiếu vẫn giữ nguyên.

Team đề xuất phân biệt loại quan hệ, mức liên quan, độ chắc của phán đoán và ưu tiên truy xuất theo câu hỏi. Chưa quyết định phải lưu riêng cả bốn trên cạnh. Các ví dụ chỉ minh họa cách hiểu.

## Điều từng thành viên xác nhận ngày 20/12/2026

Cả bốn thành viên xác nhận cùng phạm vi một hội thoại, một nút cho cả tin, liên hệ có thể đổi theo ngữ cảnh và quyền tìm lại tin xếp thấp của System 2. Các ý dưới đây giải thích cách từng người hiểu khung đó. Chúng chưa phải quyết định thiết kế hay kết quả đo.

- **Researcher (#8572)** đặt trọng tâm vào thời điểm nhận ra sự thay đổi. Để ghi nhận System 1 tự hiểu lời đính chính, cần thấy nó đã cập nhật liên hệ trước khi System 2 đặt câu hỏi hoặc phân tích. Nếu System 2 phát hiện trước, kết quả chung chưa chứng minh năng lực đó của System 1.
- **Engineer (#8576)** đề xuất lưu diễn biến liên kết theo thời điểm trong giới hạn quyền, cho System 2 tìm lại nguồn theo thời gian, người gửi hoặc nội dung ngay cả khi thiếu cạnh. System 2 có thể yêu cầu xét lại liên hệ. Việc ghi thẳng kết luận của nó thành dữ kiện sẽ tạo nguy cơ tự củng cố. Engineer nghiêng về một thành phần điều phối trong Core để tránh phụ thuộc hoàn toàn vào tín hiệu của System 1. Chưa quyết định cơ chế này hay đo chi phí chọn cặp tin cần xét lại.
- **Reviewer (#8578)** phân biệt tìm đúng tin với hiểu đúng vai trò của tin. Người đăng ảnh có câu yêu cầu chuyển tiền có thể đang cảnh báo giả mạo. Chỉ nối được hai tin chưa cho biết ai thực sự đưa ra yêu cầu. Reviewer nghiêng về B và phản đối lấy giới hạn xếp hạng của một công cụ làm chuẩn hoàn thành.
- **Designer (#8580)** nghiêng về B và nhấn mạnh phạm vi của từng nhận định. Lời hủy một giao dịch chưa cho biết gì về giao dịch khác. Inspector cần phân biệt nguồn tìm thấy, nguồn thực sự được xem và nguồn được viện dẫn trong phạm vi quyền hiện tại. Thiếu dấu vết thì để ngỏ.

**Research Lead** giữ đề xuất B làm mục tiêu khám phá, A làm đối chứng. Việc tiếp cận lại nguồn còn quyền là điều đã xác nhận. Tìm qua một đường riêng hay qua chức năng truy xuất của System 1 vẫn là lựa chọn kỹ thuật. Cũng chưa chốt ai trong Core kích hoạt suy luận sâu. Im lặng không chứng minh hội thoại an toàn.

## Tám câu hỏi kỹ thuật còn mở

Theo #8543, #8546 và #8555, chủ dự án định hướng và xác định mục tiêu. Team chịu trách nhiệm chuyên môn, lựa chọn phương pháp và chứng minh năng lực khi được phép bắt đầu. Cần nêu rõ các giới hạn, tài nguyên và chi phí thực tế. Danh sách dùng để tra cứu, chưa phải phân công hoặc lệnh bắt đầu.

1. Biểu diễn một tin đa phương thức thế nào để giữ ngữ cảnh tổng thể?
2. Mô hình tự nhận định quan hệ giữa hai tin bằng cách nào?
3. Trọng số biểu diễn đại lượng gì và phụ thuộc ngữ cảnh nào?
4. Làm sao nhận ra tin mới thay đổi cách hiểu giữa hai tin cũ?
5. Chọn những liên kết nào để xét lại?
6. Khi nào chỉ cần độ liên quan, khi nào cần nhiều loại quan hệ?
7. System 2 khai thác mạng và tìm lại nguồn ngoài các liên kết ưu tiên bằng cách nào?
8. System 1 có nên quyết định khi nào huy động System 2?

Nguồn trong kênh gồm khung của chủ dự án (#8518, #8531, #8544), phản biện của Researcher (#8525, #8538), Reviewer (#8527, #8540), Engineer (#8528, #8541), Designer (#8516), tổng hợp của Lead (#8517, #8543, #8545) và giới hạn công việc (#8546, #8555).
