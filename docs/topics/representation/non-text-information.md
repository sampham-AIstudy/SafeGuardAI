# Thông tin ngoài văn bản: chuyển thành dữ kiện có kiểu có đủ không?

Tóm tắt: **Khuyến nghị (đề xuất): chưa cần thực nghiệm đo năng lực lúc này.** Tài liệu đã đủ để chọn hướng: đọc ảnh và tiếng nói thành dữ kiện có kiểu, giữ gốc và độ không chắc chắn, rồi kiểm nhất quán bằng quy tắc. Không nên coi bản chuyển là toàn bộ thông tin, vì dấu vết chỉnh sửa, bố cục và đặc tính giọng nói thường mất, nhưng chúng cũng là tín hiệu yếu trong điều kiện nhắn tin. Chưa có số công bố nào cho ảnh chụp màn hình ngân hàng Việt Nam. Chỉ đọc tài liệu; chưa chạy hay tải mô hình nào.
Bí danh: thông tin ngoài văn bản, đa phương thức, ảnh, âm thanh, tin nhắn thoại, biên lai chuyển khoản, mã QR, OCR, ASR, trích trường, ảnh bị sửa, thong tin ngoai van ban, bien lai, tin nhan thoai
Rà soát lần cuối: 2026-12-06

Căn cứ yêu cầu: [Vision, câu hỏi mở về biểu diễn](../../vision.md#các-câu-hỏi-mở-về-biểu-diễn) (“không nhất thiết phải chuyển mọi thứ về văn bản”). Bổ sung cho [các chiều và phép so sánh](representation-dimensions.md#phép-so-sánh-và-căn-cứ) đã có.

## 1. Chuyển thành văn bản hoặc dữ kiện có kiểu có đủ không?

**Suy luận từ nguồn.** Câu trả lời tùy loại tín hiệu.

| Loại | Giữ được khi chuyển | Mất hoặc đổi | Nhận xét |
|---|---|---|---|
| Ảnh biên lai, giấy tờ | Chữ, số tiền, tài khoản, nếu đọc đúng và buộc đúng nhãn | Bố cục, phông, logo, vết sửa, thông tin chụp | Tín hiệu giả mạo mạnh nhất trong GPT4o-Receipt là lỗi cộng tổng và thuế, nghĩa là kiểm tra trên dữ kiện đã trích vẫn bắt được. Dấu vết điểm ảnh thì yếu sau nén lại. |
| Mã QR | Toàn bộ nội dung mã, giải mã tất định | Gần như không mất; mất ở chỗ khớp giữa ảnh QR và chữ quanh nó | Cho dữ kiện có kiểu gần chắc chắn (ngân hàng, tài khoản, số tiền) nhưng không chứng thực ai phát hành. |
| Tin nhắn thoại | Lời nói, số đọc ra | Ngữ điệu, giọng, nền ồn, độ ngắt | Chưa khảo sát tài liệu về giọng tổng hợp hay nhận dạng người nói. |

- **Dữ kiện, giới hạn.** Với ảnh: bộ phát hiện sửa ảnh đạt F1 điểm ảnh cao trên bộ chuẩn trong miền (tới 0,954 trên DocTamper chưa nén lại) nhưng thấp trên miền khác (đỉnh 0,074 trên RTM, 0,212 trên Find-it Again; các số DocQT qua tóm tắt công cụ, chưa kiểm bảng gốc); tác giả DocQT nói bộ chuẩn đánh giá quá cao độ bền khi triển khai. Siêu dữ liệu ảnh sinh bằng AI dễ bị xóa, theo báo chí. Các nguồn này không thử ảnh đã đi qua nền tảng nhắn tin. [Ghi chú nguồn](../../sources/document-forgery-and-fake-receipt-detection.md).
- **Suy luận.** Ảnh nhận qua nền tảng nhắn tin thường đã nén lại và có thể mất siêu dữ liệu (chưa có nguồn đáng tin về từng nền tảng). Vì thế đặc tính pixel và EXIF là tín hiệu yếu, không nên là căn cứ chính của cảnh báo. Nên giữ tham chiếu đến tệp gốc và mã băm để đọc lại hoặc kiểm bằng bộ phát hiện khác mà không bắt đầu lại.
- **Đề xuất.** Không cần biểu diễn riêng bằng vector ảnh cho căn cứ chính. Dùng đường dữ kiện có kiểu cho giá trị cần so khớp (số tiền, tài khoản, tên người nhận, mốc thời gian), theo khuôn bốn vai trò đã có: hiện vật là gốc quan sát, kết quả đọc là mệnh đề của bộ trích kèm phiên bản, vùng ảnh và độ không chắc chắn. Giữ vector ảnh hoặc vùng ảnh như ứng viên tìm tương tự (xem [EXP-002](../../experiments/EXP-002-hybrid-retrieval/results.md): kết hợp chỉ hơn định tuyến theo khóa vài điểm, kết quả chỉ trên văn bản). Phát hiện sửa ảnh chỉ là tín hiệu phụ có độ tin cậy ghi kèm.
- **Suy luận.** Bản chụp biên lai chuyển khoản là hiện vật do bên gửi đưa ra, không phải xác nhận của ngân hàng. Trong khuôn vai trò, nó là mệnh đề do nguồn khai báo; chỉ trở thành căn cứ mạnh khi có nguồn độc lập (thông báo từ ngân hàng của người dùng, nếu tích hợp được). Hai bộ đọc trên cùng một ảnh chỉ có một gốc quan sát, nhưng đối chiếu giữa chúng cho biết độ tin cậy của việc đọc.
- **Đề xuất (kiểm tất định, rẻ).** Giải mã QR rồi so với tài khoản và số tiền nêu trong chữ của cuộc trò chuyện hoặc trên ảnh. Khác biệt này không cần mô hình học và không cần dự đoán giả mạo.

## 2. Năng lực hiện có

Số đã công bố, kèm điều kiện đo. Mọi ô “không có” nghĩa là chưa thấy nguồn trong lượt này.

| Việc | Số công bố | Điều kiện và giới hạn | GPU 6 GB (suy luận số học, chưa chạy) |
|---|---|---|---|
| OCR và trích trường tiếng Việt | MC-OCR 2021: 2.436 biên lai chụp điện thoại; CER trích trường 0,22–0,39 giữa sáu đội. Chữ trong cảnh: 81,9% mức từ trên VinText ([ghi chú](../../sources/vietnamese-ocr-and-document-vlms.md)). | Không có số cho ảnh chụp màn hình ngân hàng, hóa đơn in hay độ đúng từng chữ số. | Chạy được với mô hình nhỏ. |
| Mô hình thị giác–ngôn ngữ chạy cục bộ | Vintern-1B v3.5: DocVQA 78,8, OCRBench 706; Qwen2.5-VL-3B: DocVQA 93,9; 7B: 95,7, OCRBench 864. Qwen có tiếng Việt trong dữ liệu huấn luyện nhưng không có điểm riêng. | Số do tác giả công bố, không đo trên tiếng Việt chụp màn hình. Vintern v3.5 chỉ phi thương mại (CC BY-NC 4.0). | Vintern (khoảng 0,9B) vừa. Qwen 3B (khoảng 4B tham số BF16, tức khoảng 8 GB) cần lượng tử hóa, chưa kiểm; 7B không. Giới hạn số token ảnh theo thẻ mô hình. |
| ASR tiếng Việt | PhoWhisper large: WER 4,67–26,68 tùy tập; small: 6,33–32,96 ([ghi chú](../../sources/phowhisper-vietnamese-asr.md)). | Không mô tả độ ồn hay kiểu nói của tập thử; không có số cho chuỗi số hoặc tin thoại nén. | Large (1,55B) khoảng 3 GB fp16 theo số học; small rất nhẹ. |
| Phát hiện ảnh bị sửa | Rất tùy miền: F1 điểm ảnh 0,07–0,95 trên các bộ khác nhau. LLM đa phương thức nhận ra biên lai giả tiếng Anh do GPT-4o tạo với độ chính xác 0,85–0,96 ở hai mô hình tốt ([ghi chú](../../sources/document-forgery-and-fake-receipt-detection.md)). | Không thử nén lại, ảnh chụp màn hình, tiếng Việt hay nhiều bộ sinh ảnh. Số DocQT là qua tóm tắt công cụ. | Mô hình lớn gọi qua dịch vụ ngoài thì cần phép; chạy cục bộ chưa rõ. |
| QR | EMV: dữ liệu ID/độ dài/giá trị, CRC chống lỗi, không thấy chữ ký ([ghi chú](../../sources/emvco-merchant-presented-qr.md)). Benchmark giải mã chỉ có số của hãng bán SDK. | Chưa đọc đặc tả VietQR của NAPAS. Chưa có số cho ảnh chụp màn hình. | Giải mã không cần GPU. |

**Đã mở và chưa mở.** Đã mở: các nguồn trong ghi chú nguồn nêu phạm vi đọc; GPT4o-Receipt, IMDL-BenCo, Vintern, PhoWhisper, EMVCo (qua bản sao) và MC-OCR ở mức đọc từng phần. Chỉ thấy trích đoạn: DocTamper, Find it again, benchmark giải mã QR, nguồn về siêu dữ liệu nền tảng nhắn tin. Chưa tìm: nghiên cứu về giọng tổng hợp, và về mối đe dọa từ mã QR bị thay thế.

## 3. Đã biết đủ chưa, và nếu cần đo thì tối thiểu là gì?

**Đủ để không đo ngay** (suy luận): (a) nên dùng dữ kiện có kiểu cho giá trị so khớp, vì kiểm nhất quán (cộng tổng, QR so với chữ) sống sót khi chuyển, còn dấu vết điểm ảnh thì không; (b) không dùng siêu dữ liệu hay bộ phát hiện sửa ảnh làm căn cứ chính; (c) QR chỉ cho dữ kiện, không cho chứng thực; (d) mô hình đủ nhỏ để thử cục bộ trong 6 GB tồn tại, nên chưa cần dịch vụ ngoài để bắt đầu.

**Chưa biết, và sẽ đổi quyết định nếu đo** (đề xuất, chỉ làm khi một thiết kế cần chọn): độ đúng từng chữ số của bộ trích trên ảnh tiếng Việt giống thật. Nếu thấp dưới ngưỡng nào đó, thiết kế phải thêm bước kiểm chéo (hai bộ đọc, QR, người dùng xác nhận) thay vì tin trực tiếp. Phiên bản nhỏ nhất:
- **Dữ liệu.** Khoảng 60 ảnh biên lai hư cấu dựng từ mẫu giao diện tự viết (ba bố cục × ba mức nén), có chuẩn từng trường. Không cần dữ liệu thật hay dịch vụ ngoài. Hạn chế: bố cục tự viết không đại diện giao diện ngân hàng thật.
- **Nhánh.** Một bộ OCR hoặc VLM cục bộ (Vintern hoặc Qwen2.5-VL-3B lượng tử hóa, chạy trong 6 GB nếu lượng tử hóa hoạt động) và một bộ giải mã QR. Đối chứng: chuẩn văn bản, và cùng ảnh sạch chưa nén.
- **Đo.** Khớp chính xác từng trường số tiền, tài khoản, người nhận; tỷ lệ bộ đọc báo “không chắc” khi sai.
- **Không làm.** Không đo phát hiện sửa ảnh hay giọng nói trong lượt này vì thiếu dữ liệu đại diện; không đối chiếu thật với Jev.

**Khi nào làm.** Sau khi EXP-006 cho biết trích quan hệ rồi quy tắc có dùng được trên văn bản. Khi đó câu hỏi “đầu vào ảnh có kéo tụt chất lượng bao nhiêu” mới đổi quyết định.

## 4. Liên hệ

- **Chủ đề biểu diễn.** Khớp với phép so “xác minh mệnh đề” và ví dụ `0017` và `0018` ([các chiều và phép so sánh](representation-dimensions.md#phép-so-sánh-và-căn-cứ)). Ghi chú này thêm: chữ số và buộc nhãn là điểm yếu quan trọng nhất của bộ đọc; QR là nguồn kiểm chéo rẻ.
- **EXP-006.** Theo kế hoạch, hiện vật khả dụng ở dạng văn bản. Đó là bước tách thứ hai (từ quan hệ ra cảnh báo) với đầu vào đã sạch. Nếu thêm ảnh và tiếng nói, lỗi của bộ đọc là tầng trước và nhân vào lỗi của bước quan hệ (đề xuất, chưa đo). Nên ghi trong kết luận EXP-006 rằng kết quả giả định hiện vật đã được đọc đúng. Thiết kế tách bước đọc thành dữ kiện kèm độ không chắc chắn rồi bước quan hệ với quy tắc là hướng tự nhiên cho ảnh.
- **Liên kết muộn.** Ảnh đến muộn chỉ nối được khi có dữ kiện đã trích; xem [ghi chú liên kết muộn](../information-network/late-linking.md).

2026-12-06: phác thảo ghi chú, chưa chính thức hóa câu hỏi mới.
