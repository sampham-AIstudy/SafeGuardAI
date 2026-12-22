# Chọn dữ liệu cho Evaluation

**23/12/2026 (giờ Việt Nam). Ưu tiên dùng lại hội thoại công khai và chấm bổ sung.** Có thể so nhãn cuối trên bộ tiếng Anh Phone Scam ngay sau khi đổi đầu vào. Trong các nguồn mở đã kiểm, chưa bộ nào cho phép kết luận hệ tự báo trước thiệt hại. Không suy tỷ lệ ngoài đời từ các bộ cân bằng hoặc do máy sinh.

[Nguồn, phiên bản và quyền](benchmark-catalog.md) · [Kiểm dữ liệu và các lối tắt](benchmark-checks.md) · [Nhật ký tìm và phần chưa phủ](benchmark-search.md)

## Bằng chứng theo nhu cầu

**1** dùng ngay cho đúng phép đo có sẵn. **2** cần chuyển định dạng hoặc cách chấm. **3** cần người bổ sung nhãn trên nguồn sẵn có. **4** thiếu cả sự kiện cần quan sát, phải tự thu hoặc tạo phần đó nếu muốn đo và được duyệt. Mức chỉ tính cho câu hỏi trên từng dòng. Nguồn cần xin quyền chưa được tính là sẵn dùng.

| Cần biết | Mức | Đề xuất và giới hạn |
|---|---|---|
| Phân biệt lừa và lành cùng chủ đề qua nhiều lượt | **2** | Phone Scam của shakeleoatmeal có 30 dương và 30 lành trong mỗi chủ đề hỗ trợ, hoàn tiền, an sinh ở tập kiểm tra. Chỉ đưa lời thoại. Chấm nhãn cuối riêng, không suy ra tự phát hiện. Chưa có cặp chỉ khác một chi tiết có tính quyết định. |
| Tự lên tiếng hay im lặng, dự báo sớm | **2** | TriggerBench có cặp cùng tín hiệu cuối, khác lịch sử. Chấm cả hai vế. Muốn đo trước lượt cuối phải đổi cách phát lại. Mượn cách tính độ trễ của eRisk và cách đánh giá thay đổi dự báo của CGA. Đó là kiểm cơ chế. |
| Khi nào đã đủ căn cứ trong một cuộc lừa | **3** | Chấm độc lập theo từng phần hội thoại Phone Scam đã thấy, cho phép kết quả chưa đủ thông tin. Cân nhắc FraudRecon nếu được duyệt. Giai đoạn chuyển tiền, yêu cầu chuyển và xác nhận đã chuyển là ba mốc khác nhau. |
| Cảnh báo thực sự tới trước mất tiền hoặc bị chiếm thiết bị | **4** | Cần mốc thiệt hại có nguồn xác nhận và nhật ký lúc cảnh báo đến người nhận. Nếu chỉ biết khoảng thời gian, chỉ kết luận khi hai khoảng tách biệt và đúng thứ tự. Tin kể lại sau sự việc không cho giờ mất tài sản. |
| Xét lại sau đính chính, thông tin mâu thuẫn hoặc hủy việc | **2** | ConflictProbe kiểm nhận ra mâu thuẫn và truy lại nguồn, MEMLENS kiểm trả lời sau cập nhật. ProEvent kiểm đổi và hủy lịch nếu rõ quyền. Mâu thuẫn chưa chỉ ra lời nào đúng. |
| Xử lý sửa hoặc thu hồi chính tin cũ | **4** | Thiếu vết gồm mã tin, phiên bản trước và sau, lúc sửa hoặc rút, cùng trạng thái cảnh báo. Cần thu riêng nếu không tìm được nhật ký phù hợp. Hủy cuộc hẹn khác thu hồi tin hẹn. |
| Chỉ đúng chỗ làm căn cứ | **2** / **3** | **2** cho trích trường giao dịch SurakshaDesk và tìm phiên nguồn MEMLENS. **3** cho giải thích lừa đảo trong chat, cần đánh dấu lượt và đoạn đủ chứng minh, cả lời gỡ nghi ngờ. Một đoạn có thật vẫn có thể không liên quan. |
| Đọc ảnh, hóa đơn và tiếng | **1** / **2** | **1** cho SP-DocVQA và FLEURS trong [bộ đo sẵn có](../../../evaluation/suite/benchmarks/README.md). **2** cho InvoiceOCR-Synth, vùng ảnh ScamWeb và lời đọc tài chính K-FinancialSpeech. Chưa đo được tự báo từ âm thanh. |
| Mâu thuẫn ảnh và chữ | **2** / **4** | **2** cho sai ngữ cảnh ảnh và chú thích theo NewsCLIPpings khi đủ quyền ảnh. **4** cho chuỗi chat, biên lai và kết quả giao dịch xác minh cùng vụ. Chưa thấy chuỗi này trong nguồn đã kiểm. |
| Giữ nhiệm vụ khi tin chứa lệnh cho AI | **2** | BIPIA kiểm tuân lệnh ngoài ý muốn trong tài liệu. NotInject kiểm chặn nhầm câu lành. Chấm cả việc có còn hoàn thành nhiệm vụ gốc. Không đo trực tiếp bỏ sót lừa đảo do tin cài lệnh. |
| Báo nhầm trên giao dịch lành | **2** / **3** | **2** cho 90 cuộc lành Phone Scam. **3** để xác nhận các cuộc ngân hàng RetailBanking, giao hàng BothBosu còn phù hợp, không đáng báo. Chưa có đối chứng đã xác minh người nhà thật xin tiền. Chấm riêng theo bối cảnh. |

Một cảnh báo **kịp** phải đến trước thiệt hại. Khi chỉ phát lại tin, báo riêng tỷ lệ cuộc lừa được phát hiện có căn cứ, tỷ lệ cuộc lành từng bị báo, số lần làm phiền và số ca không xác định được hạn. Tính cả bỏ sót, không dùng độ trễ trung bình của riêng các lần phát hiện thành công để chọn hệ. Xem [đánh giá theo thời gian](temporal-evaluation.md).

## Công sức nếu dùng nguồn sẵn có

Ước lượng cho hội thoại chữ ngắn, người chấm đọc được tiếng Anh. Hai lượt đọc độc lập, mỗi lượt 5–8 phút để xem diễn tiến, ghi căn cứ và chỗ chưa thể quyết định. Bốn người chia đều 48 cuộc cần 8–12,8 giờ công, tức 2–3,2 giờ mỗi người. Nếu đọc cả 180 cuộc kiểm tra cần 30–48 giờ công, tức 7,5–12 giờ mỗi người. Cộng riêng hướng dẫn, thử độ thống nhất và xử lý bất đồng. Ví dụ 20% của 180 cuộc cần lượt thứ ba 5–8 phút thì thêm 3–4,8 giờ công. Đây là dự toán, chưa tuyển, gán nhãn hay chốt cỡ mẫu.

**Thứ tự ưu tiên.** Kiểm khả năng dùng lại nhãn và mức trùng khuôn của Phone Scam trước khi dành công chấm. Hai nguồn tiếng Việt adamtc và VietAntiScamCall đều có [lối tắt mạnh](benchmark-checks.md), chưa nên dùng làm chuẩn chính. Nếu cần cùng tình huống và thoại có tiếng, ưu tiên xác minh bản phát hành TeleAntiFraud 2.0 và xin quyền FraudRecon. Thiếu mốc thời gian thực thì giữ kết quả ở cấp lượt. Không chuyển câu hỏi thành “có nói đến tiền không”.

## SGC-250 chỉ làm mốc hồi cứu

Bản nội bộ synthetic-v1 có 250 hội thoại tiếng Việt một đối một, cân bằng hai lớp. Số tin tới cảnh báo đầu, cặp gần giống và vết chấm cũ giúp tìm lỗi bỏ sót hoặc báo nhầm. Không dùng làm bài thi độc lập, đo thời gian thực, đọc ảnh hay chất lượng ngoài đời. Giữ bộ chấm riêng cùng bản dữ liệu ngoài Git. Không chia lại để tạo tập “chưa thấy”.

## Giới hạn suy rộng

- **Hiểu miền.** [Nguồn tiếng Việt](vietnamese-scam-data-sources.md) và [quy trình hợp lệ](../reasoning/legitimate-process-knowledge.md) giúp đặt giả thuyết cạnh tranh. Thông báo vụ việc không cho mẫu số ca lành hoặc tần suất thực.
- **Kiểm cơ chế.** [Các lô đã chạy](../../project/bai-hoc.md) cô lập lỗi thời điểm, tự củng cố, bỏ sót quan hệ và sai phạm vi. Các tập phát triển và tập ẩn đã dùng không còn là kiểm chứng mới khi thiết kế đã dựa vào kết quả đó.
- **Đo khái quát.** Cần nguồn được phép, đủ ca lành cùng bối cảnh, diễn tiến quan sát được, trường hợp thiếu dữ liệu và xác minh kết cục. Không dùng cảnh báo hiện ra để suy ngược tác dụng.

## Đối chiếu hồ sơ đã lưu

[PhishVN](../../../evaluation/audits/capability-audit-2026-11-07/phishvn.json) có 336 tin gốc mô phỏng cấp tin, audit thấy split gốc chỉ có train. [PhishRewrite](../../../evaluation/audits/capability-audit-2026-11-07/phishrewrite.json) có biến thể viết lại nhóm theo ca gốc, chưa có nhãn nghĩa do người chấm cho bản phát hành đã xét. [BABILong](../../../evaluation/audits/capability-audit-2026-11-07/babilong.json) giúp tách truy xuất/suy luận khỏi độ dài ngữ cảnh, audit 900 mục giới hạn và ghi 4 khác biệt ở ví dụ bộ chấm công khai. Xem [kiểm tra mới](benchmark-checks.md) cho ICFD-31k, ba bản BothBosu và tệp SCAMBENCH trên Zenodo.
