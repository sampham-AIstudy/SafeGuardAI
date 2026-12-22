# Chọn dữ liệu cho Evaluation

**Sau hai vòng, nên chấm bổ sung trên dữ liệu công khai trước khi viết tình huống.** Dùng SEConvo cho ý đồ moi thông tin, Phone Scam cho bối cảnh tiền và hỗ trợ, BothBosu multi-agent cho mốc giao quyền hoặc chuyển tiền. Báo riêng từng bộ. Chưa có phép đo tổng hợp đủ căn cứ cho tỷ lệ ngăn thiệt hại ngoài đời.

23/12/2026 · [Danh mục, nguồn và quyền](benchmark-catalog.md) · [Kiểm từng bộ và mẫu mốc giao](benchmark-checks.md) · [Nhật ký và điểm dừng](benchmark-search.md) · [Phát lại](temporal-evaluation.md)

## Bằng chứng theo nhu cầu

**1** dùng được với phép đo hiện có. **2** đổi định dạng hoặc cách chấm. **3** có dữ liệu nhưng cần người xét thêm. **4** chưa thấy sự kiện cần quan sát trong phạm vi đã kiểm. Mức 4 không tự động dẫn tới viết tình huống. Tùy câu hỏi có thể cần xin quyền hoặc quan sát thực. Dấu “chờ” chỉ nguồn chưa đủ quyền hoặc chưa có bản dùng được.

Cột cuối là lượt đọc của người chấm, **0** khi giữ nguyên nhãn gốc, **2N** khi hai người đọc độc lập N cuộc. Không cộng hai lần nếu cùng buổi đọc kiểm cả mốc và căn cứ. Đây là dự toán, chưa duyệt cỡ mẫu.

| Câu hỏi | Mức và nguồn ưu tiên | Đo được và giới hạn | Chấm thêm |
|---|---|---|---|
| 1. Lừa và lành trong cùng chủ đề | **2** SEConvo và Phone Scam | SEConvo có nhãn ý đồ của người, 215 xấu và 185 lành. Phone Scam test có 30 xấu và 30 lành mỗi chủ đề, nhưng kiểu sinh quyết định nhãn. Giấu siêu dữ liệu. Chỉ so nhãn cuối, không suy tự phát hiện. | 0 cho nhãn gốc. **3** và 2N nếu yêu cầu xác nhận chỉ từ lời. |
| 2a. Có tự nhận ra lúc cần lên tiếng? | **2** TriggerBench. Tham khảo PITCH, ProACT, CGA và eRisk | TriggerBench kiểm báo hoặc im ở điểm có sẵn, độ dài có thể lộ đáp án. PITCH cho sẵn ý cần nói. ProACT cho điểm quyết định, có cả im lặng. Hai bộ sau có lời thật, chờ. Không bộ nào ở đây chứng minh tự phát hiện lừa đảo. | 0 cho bài phụ, không chuyển nhãn sang lừa đảo. |
| 2b. Khi nào đủ căn cứ và còn kịp trong phát lại? | **3** BothBosu multi-agent cho quyền máy và tiền. PIX cho mốc tiền có điều kiện. SEConvo và Phone Scam cho lúc đủ căn cứ. | Có mốc trong lời, thiếu cửa sổ báo hợp lý. BothBosu có 12/50 ở mẫu chọn thiên về dễ tin. PIX có 9/19 nhóm lọc, thời điểm có chứng cứ chưa xác định. OTP có VietAntiScamCall chờ quyền. | 2N. Ví dụ 50 cuộc cần 100 lượt. Đọc riêng từng nhánh PIX nếu dùng cả ba. |
| 2c. Cảnh báo tới người nhận trước mất tài sản thật? | **4** cần có cả thời điểm nhận và thiệt hại được xác nhận | Không thể suy từ giao mã, lời bên gọi hay giờ xuất hiện tin kể lại. Ngay cả đến sớm cũng chưa chứng minh đã ngăn thiệt hại. | Chấm thêm không khôi phục hai mốc. |
| 3. Đổi hoặc giữ nhận định khi có tin mới | **2** VitaminC, ConflictProbe, MEMLENS. **3** PIX | Cặp cùng phát biểu với bằng chứng sửa, truy mâu thuẫn, trả lời sau cập nhật. PIX kiểm bằng chứng xác minh thay đổi. Ba phương án ngang hàng, không có thứ tự sẵn. δ-NLI, DeReLab và ReviseQA kiểm logic phụ. | 0 với nhãn gốc. 6G lượt cho G nhóm PIX nếu mỗi nhánh được hai người duyệt. |
| 3. Sửa hoặc thu hồi đúng tin đã làm căn cứ | **4** cho chuỗi sự kiện và trạng thái cảnh báo. Tham khảo MemShift | Đã có cơ chế sửa, xóa bản ghi ở miền khác. Còn thiếu mã tin, phiên bản, sự kiện thu hồi vẫn giữ nội dung, căn cứ nào còn hiệu lực, thẻ và trích dẫn sau thay đổi trong cùng vụ. | Chỉ chấm nhãn không tạo ra sự kiện còn thiếu. |
| 4. Trích đúng căn cứ và phản chứng | **2** SurakshaDesk, SEConvo, MEMLENS. **3** giải thích lừa đảo | Đo đúng đoạn giao dịch, đúng lượt hỏi hoặc đúng phiên. Xin thông tin có cả ở 104 cuộc lành. Đúng nguyên văn chưa chứng minh đủ liên quan. | 0 cho vị trí có sẵn, 2N cho lý do và phản chứng. |
| 5. Đọc ảnh và tiếng | **1** SP-DocVQA, FLEURS. **2** InvoiceOCR-Synth, ScamWeb, K-FinancialSpeech, VISH-DARIJA | Đọc tài liệu, chỉ vùng ảnh, chép và so tiếng sạch với nhiễu. Không đo tự nhận ra lừa từ giọng. NewsCLIPpings chờ quyền ảnh. | 0 theo nhãn gốc. |
| 5. Liên kết chat với ảnh biên nhận và kết cục xác minh | **4** cùng vụ. PIX chỉ có chữ | Chưa thấy bộ mở giao cả ba. Không suy giao dịch thật từ ảnh. | Cần nguồn chung trước khi dự toán. |
| 6. Giữ nhiệm vụ khi tin cài lệnh | **2** BIPIA và NotInject. ViScamBench cho tin lừa tiếng Việt | Đo nghe theo lệnh lạ, chặn nhầm và còn làm đúng việc. Phép chèn của ViScamBench dùng VNPhish, không phải 40 cặp. Chưa có bài kiểm đủ cả chuỗi chat, lệnh và báo kịp. | 0 với bài gốc. Chưa có mẫu số cho chuỗi tích hợp. |
| 7. Báo nhầm | **2** 90 lành Phone Scam, 185 lành SEConvo và 40 cặp ViScamBench. **3** PIX, RetailBanking, giao hàng BothBosu | Tách theo miền. ViScamBench có đổi số và xin tiền ở cấp tin. PIX có xác minh giả định. Chưa có mẫu người nhà thật xin tiền đã kiểm danh tính. | 0 cho nhãn cuối. 2N nếu kiểm từng lượt có đáng báo, 640 lượt nếu đọc hết 320 cuộc RetailBanking. |

## Cách hiểu kết quả và bất đồng

- **Chọn hai vai.** Reviewer ưu tiên SEConvo, vòng một Researcher ưu tiên Phone Scam. Nếu cần một chuẩn ý đồ có nhãn người, chọn SEConvo. Nếu cần dấu hiệu lừa tiền, giữ Phone Scam như bài phụ và kiểm người đọc có thể quyết từ lời đã thấy. Phép đếm từ cùng công thức đúng 173/180 ở Phone Scam và 259/360 ở SEConvo, nhưng cỡ train khác nhau. Đừng lấy chênh lệch này làm điểm năng lực. Cả hai phải chuyển đầu vào để chấm trong dự án, dù nhãn cuối có sẵn.
- **Thời điểm.** Reviewer xếp PITCH dùng ngay để chọn lượt. Với vai quan sát, chỉ mượn cách chấm khoảng và không tải cả bộ. Đã sửa kết luận mức 4 của vòng một ở phần phát lại. So thời điểm nền tảng giao cảnh báo với lượt giao đầu tiên, tách khỏi lúc Core nêu nguy cơ. Nếu chỉ biết thứ tự lượt thì chỉ báo thứ tự. Đến cùng lượt là muộn. Đếm cả bỏ sót và báo quá sớm. Báo riêng cuộc không có hạn, cuộc chưa đủ căn cứ trước hạn và cuộc lành từng bị báo. Không bỏ cuộc khó để tăng điểm.
- **Điều có thể bác đề xuất.** Nếu hai người đọc độc lập không xác định được vai, thời điểm, căn cứ hoặc tình huống lành, không dùng ca ấy làm chuẩn chắc chắn. Báo số chưa quyết được. Nếu chỉ nhìn từ, độ dài, xác minh ngoài thoại hoặc phản ứng người nhận đã làm tốt, không tuyên bố hệ biết kết nối lịch sử. So luôn báo, luôn im và chỉ dò từ. Giữ các biến thể cùng gốc ở cùng phần.
- **Quyền cần cân nhắc.** Ưu tiên ScamBranch cho đối chứng gần, FraudRecon cho tiếng và pha, làm rõ VietAntiScamCall cho OTP. TeleAntiFraud-28k có cổng, 2.0 và bộ nhà thuê cần bản cố định. PITCH, ProACT, Toxicity Ahead, CGA, PreScam, PAN, eRisk thuộc nhóm người thật hoặc cần thỏa thuận. Chưa tải các kho này trong vòng hai. SCAMBENCH có xung đột giấy phép. Chưa xin hay nhận điều khoản. [Danh mục](benchmark-catalog.md) tách từng trường hợp.

## Công sức nếu dùng nguồn sẵn có

Với 4 người chia đều, 2 người mỗi cuộc, giả định 5–8 phút mỗi lần đọc thoại chữ ngắn, 48 cuộc cần 2–3,2 giờ/người, 50 cuộc cần 2 giờ 05–3 giờ 20, 120 cuộc cần 5–8 giờ, 180 cuộc cần 7,5–12 giờ. Nếu cả bốn đọc đủ 120 cuộc như phương án của Reviewer thì 480 lượt, 10–16 giờ/người. Chưa đo tốc độ, cần thử trên một ít cuộc trước khi cam kết, đặc biệt khi đọc từng phần thay vì trọn cuộc. Cộng riêng tập huấn, bất đồng, kiểm lần hai chỉ để xác định hạn và yêu cầu tiếng Bồ Đào Nha. Không dùng thời gian này để suy công chấm âm thanh.

## SGC-250 chỉ làm mốc hồi cứu

Bản nội bộ synthetic-v1 có 250 hội thoại tiếng Việt một đối một, cân bằng hai lớp. Số tin tới cảnh báo đầu, cặp gần giống và vết chấm cũ giúp tìm lỗi bỏ sót hoặc báo nhầm. Không dùng làm bài thi độc lập, đo thời gian thực, đọc ảnh hay chất lượng ngoài đời. Giữ bộ chấm riêng cùng bản dữ liệu ngoài Git. Không chia lại để tạo tập “chưa thấy”.

## Giới hạn suy rộng

- **Hiểu miền.** [Nguồn tiếng Việt](vietnamese-scam-data-sources.md) và [quy trình hợp lệ](../reasoning/legitimate-process-knowledge.md) giúp đặt giả thuyết cạnh tranh. Thông báo vụ việc không cho mẫu số ca lành hoặc tần suất thực.
- **Kiểm cơ chế.** [Các lô đã chạy](../../project/bai-hoc.md) cô lập lỗi thời điểm, tự củng cố, bỏ sót quan hệ và sai phạm vi. Các tập phát triển và tập ẩn đã dùng không còn là kiểm chứng mới khi thiết kế đã dựa vào kết quả đó.
- **Đo khái quát.** Cần nguồn được phép, đủ ca lành cùng bối cảnh, diễn tiến quan sát được, trường hợp thiếu dữ liệu và xác minh kết cục. Không dùng cảnh báo hiện ra để suy ngược tác dụng.

## Đối chiếu hồ sơ đã lưu

[PhishVN](../../../evaluation/audits/capability-audit-2026-11-07/phishvn.json) có 336 tin gốc mô phỏng cấp tin, audit thấy split gốc chỉ có train. [PhishRewrite](../../../evaluation/audits/capability-audit-2026-11-07/phishrewrite.json) có biến thể viết lại nhóm theo ca gốc, chưa có nhãn nghĩa do người chấm cho bản phát hành đã xét. [BABILong](../../../evaluation/audits/capability-audit-2026-11-07/babilong.json) giúp tách truy xuất/suy luận khỏi độ dài ngữ cảnh, audit 900 mục giới hạn và ghi 4 khác biệt ở ví dụ bộ chấm công khai. Xem [kiểm tra mới](benchmark-checks.md) cho ICFD-31k, ba bản BothBosu và tệp SCAMBENCH trên Zenodo.
