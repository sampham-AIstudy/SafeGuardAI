# Thông tin có bản chất gì, phân loại thế nào, và biểu diễn ra sao để tính toán và so sánh được với nhau?

Tóm tắt: **Đề xuất, tin cậy trung bình.** Mô tả thông tin hội thoại theo các chiều có thể giao nhau gồm dạng tín hiệu, đơn vị giao tiếp, đối tượng hoặc giá trị được nhắc tới, hành vi giao tiếp và ngữ cảnh. Giữ độc lập vai trò của căn cứ theo Q-001. Phân biệt ba phép toán là tìm tương đồng, đối chiếu chính xác và xác minh một mệnh đề. [EXP-002](../../experiments/EXP-002-hybrid-retrieval/results.md) đã kiểm khả năng tìm căn cứ trên văn bản hư cấu. [Phân tích các chiều biểu diễn](representation-dimensions.md).
Bí danh: vai trò thông tin, vai tro thong tin, unified representation, multimodal embedding, biểu diễn thống nhất, bieu dien thong nhat, bieu dien thong tin, phân loại thông tin, phan loai thong tin, information taxonomy, modality, dạng tín hiệu, dang tin hieu, đơn vị giao tiếp, don vi giao tiep, hành vi giao tiếp, hanh vi giao tiep, speech act, ngữ cảnh, ngu canh, dữ kiện có kiểu, du kien co kieu, định danh, dinh danh, vector
Rà soát lần cuối: 2026-12-09

Một bản chép lời có thể ứng với nhiều giọng nói. Phép chấm chung trên tín hiệu gốc mở thêm cách đánh giá quan hệ xuyên phương thức; chất lượng trên hội thoại còn mở. [Phân tích ngày 12/12](../../project/hieu-hoi-thoai-2026-12-12.md) · [Đối chiếu tài liệu và mã Clef-omni](../../sources/clef-omni-method-evidence.md).

## Vì sao quan trọng với Safeguard

- Mọi phép so sánh, tìm kiếm và suy luận về sau đều dựa trên biểu diễn.
- Cách biểu diễn phụ thuộc vào [ranh giới dữ kiện và diễn giải](../fact-vs-interpretation/README.md).
- Cách biểu diễn ảnh hưởng đến những quan hệ [mạng thông tin](../information-network/README.md) có thể phát hiện, kiểm và truy về nguồn.

## Hiểu biết hiện tại

- **Đề xuất, tin cậy trung bình** (từ [ranh giới dữ kiện và diễn giải](../fact-vs-interpretation/README.md#hệ-quả-cho-các-chủ-đề-khác)). Một biểu diễn dùng lại cần phân biệt bốn vai trò:
  - Hiện vật quan sát được.
  - Mệnh đề do nguồn hoặc bộ trích xuất đưa ra, kèm phiên bản, vị trí và độ không chắc chắn.
  - Liên kết suy diễn dùng chung có căn cứ.
  - Kết luận rủi ro của từng lần đánh giá. Phần này không thuộc biểu diễn dùng lại.
  Các vai trò này vẫn tách riêng kể cả khi dùng chung mô hình hoặc kho lưu. Cách phân tầng này độc lập với câu hỏi phân loại thông tin (Q-002).
- **Dữ kiện từ nguồn.** MIME cho thấy một đơn vị mang nhiều phần có loại media khác nhau. Nghiên cứu về hành vi hội thoại phân biệt đặc điểm bề mặt với chức năng giao tiếp và mô tả phụ thuộc giữa lượt đáp và hành vi trước. STIX phân biệt thứ quan sát được, mẫu chỉ dấu và nhận định đã thấy chỉ dấu. Các nguồn trả lời những câu hỏi phân loại khác nhau. [MIME và URI](../../sources/rfc-media-and-uri.md), [hành vi hội thoại](../../sources/dialogue-acts-iso-24617-2.md), [STIX và IC3](../../sources/stix-and-ic3-observations.md).
- **Dữ kiện từ nguồn.** ImageBind cho thấy truy xuất chéo phương thức trong các tác vụ đã thử. Thí nghiệm riêng với CLIP cho thấy độ chính xác giảm mạnh khi phải gắn đúng thuộc tính hoặc quan hệ với đối tượng trong bộ ảnh tổng hợp. DocVQA và ColPali cho thấy bố cục và đặc trưng ảnh có ích trong đọc hoặc tìm trang tài liệu. Mỗi kết quả có phạm vi tác vụ riêng. [ImageBind và CLIP](../../sources/multimodal-alignment-and-binding.md), [DocVQA và ColPali](../../sources/visual-document-representation.md).
- **Suy luận, tin cậy cao về phân biệt phép toán.** Hai hiện vật có thể rất giống mà chỉ khác một giá trị có ý nghĩa. Hai mệnh đề chứa cùng định danh trong phạm vi so sánh cũng có thể mô tả cùng một giá trị được trích sai, hoặc là hai bản sao của cùng nguồn. Đối chiếu cần giữ giá trị, kiểu, phạm vi và căn cứ. Điểm gần trong vector giúp tìm ứng viên cần kiểm. [Cách biểu diễn và ví dụ](representation-dimensions.md#phép-so-sánh-và-căn-cứ).
- **Giới hạn logic.** Nếu hai hiện vật dẫn tới đáp án khác nhau nhưng cho hệ cùng bản biểu diễn và cùng ngữ cảnh, suy luận chỉ từ các đầu vào ấy không thể luôn trả đúng cả hai. Ví dụ tổng hợp, hai ảnh đổi chỗ hai ô nhưng cho cùng tập chữ sau trích xuất. Câu “dùng ô bên phải” còn giải được nếu hệ đọc lại ảnh gốc hợp lệ. Nếu toàn bộ quan sát được phép dùng cũng giống nhau, một giả định có thể giúp chọn cách hiểu, nhưng cần thêm căn cứ để xác định cách hiểu nào đúng. [Phép kiểm bảo toàn và giới hạn quan sát](feature-formation-and-meaningful-relations.md#1-đặc-trưng-có-nghĩa-đối-với-phép-hỏi-nào).

- **Ảnh, tiếng nói và QR (2026-12-06).** Khảo sát năng lực OCR, mô hình thị giác–ngôn ngữ, ASR, phát hiện ảnh sửa và QR nằm ở [ghi chú thông tin ngoài văn bản](non-text-information.md). **Đề xuất:** chuyển thành dữ kiện có kiểu kèm gốc và độ không chắc chắn, kiểm nhất quán bằng quy tắc (kể cả so QR với chữ); chưa cần thực nghiệm đo năng lực, chưa có số công bố cho ảnh chụp màn hình ngân hàng Việt Nam.

## Các hướng tiếp cận cần so sánh

| Hướng | Phép toán phục vụ | Đánh đổi cần đo |
|---|---|---|
| Truy xuất bằng vector chung hoặc vector cục bộ | Tìm ứng viên giống về ngữ nghĩa, hình thức hoặc qua các phương thức | Độ nhạy với chi tiết và vai trò, chi phí lập chỉ mục và tìm lại theo phiên bản. Chất lượng xếp hạng phụ thuộc tác vụ. |
| Biểu diễn có kiểu và trích xuất theo nguồn | So định danh theo phạm vi, so giá trị có đơn vị, nối bằng quan hệ và mốc thời gian | Lỗi trích xuất và chuẩn hóa truyền sang so sánh. So khóa và truy xuất từ vựng có thể bỏ qua một số cách diễn đạt hay biểu hiện mới. |
| Kết hợp hai khả năng | Tìm rộng theo ngữ nghĩa rồi xác minh với nguồn, hoặc tra theo khóa rồi đối chiếu ngữ cảnh | Lợi ích so với đối chứng đơn lớp, sai khác giữa hai kết quả truy xuất, độ trễ, chi phí và đồng bộ khi cập nhật. Hai khả năng có thể cùng dùng một mô hình hoặc kho. |

## Câu hỏi và giả thuyết

### HYP-002 — Dữ kiện có kiểu kết hợp vector có thể cải thiện truy xuất căn cứ

Trạng thái: **bị bác bỏ trong phạm vi hẹp** (xem kết quả bên dưới). Phát biểu gốc: **Giả thuyết.** Với cùng quyền, luồng quan sát, ngân sách ứng viên và bộ kiểm chứng, phương án kết hợp giữ tỷ lệ đối chiếu chính xác của đối chứng dữ kiện có kiểu trong dung sai đã chốt. Trên nhóm cần nối khác phương thức hoặc cách diễn đạt, phương án kết hợp tìm được nhiều căn cứ hơn cả hai đối chứng đơn lớp. Phép thử sẽ đánh giá cả lỗi gộp nhầm và chi phí. [Đối chứng và điều kiện cập nhật giả thuyết](representation-dimensions.md#phép-thử-cho-hyp-002).

2026-12-05: phác thảo → mở (đối chiếu nghiên cứu đa phương thức, giới hạn gắn thuộc tính và nhu cầu kiểm chứng giá trị).
2026-12-05: mở → bị bác bỏ, trong phạm vi hẹp ([EXP-002](../../experiments/EXP-002-hybrid-retrieval/results.md); Reviewer đã chạy lại và chấp nhận).

**Kết quả EXP-002 (Dữ kiện, phạm vi: 120 ca văn bản tiếng Việt hư cấu, E5 Small; BGE-M3 cho cùng kết luận).**
- Lợi ích ≥10 điểm của kết hợp so với **quy tắc định tuyến đơn giản** (có khóa thì dùng dữ kiện có kiểu, thiếu khóa thì dùng vector) bị loại trừ: recall@5 ở ô mục tiêu 60/72 so với 58/72, +2,78 điểm, khoảng tin cậy 95% [0,00; +8,00].
- **Không có nghĩa kết hợp vô ích.** So với nhánh đơn tốt nhất, kết hợp hơn +8,33 điểm với khoảng tin cậy không chứa 0. Với BGE-M3, kết hợp hơn định tuyến với khoảng tin cậy không chứa 0.
- **Suy luận.** Trên dữ liệu này, định tuyến theo việc có khóa hay không thu được phần lớn mức tăng recall của nhánh kết hợp so với nhánh đơn tốt nhất theo ước lượng điểm. Kết quả để mở việc có cần cả hai lớp trong điều kiện quan sát hoặc tác vụ khác. [Kết quả chính EXP-002](../../experiments/EXP-002-hybrid-retrieval/results.md#kết-quả-chính--multilingual-e5-small).

**Giới hạn phải đọc kèm:**
- **Bộ ca chạm trần:** nhánh có kiểu đạt 24/24 ở ba ô, nên C1 thực tế chỉ đo một ô (thiếu khóa, trùng từ thấp). Thực nghiệm sau cần các ô có khóa khó hơn: nhiều nhiễu cùng khóa, khóa bị đọc sai.
- **Chỉ số gộp nhầm sau xác minh (0/120) gần như không mang thông tin,** vì bộ xác minh từ chối rất nhiều, kể cả 23–24/24 ca có căn cứ đúng ở ô thiếu khóa–trùng từ cao. Chỉ dựa vào chỉ số trước xác minh. Lần sau cần báo thêm tỷ lệ chấp nhận đúng từ đầu tới cuối.
- Chưa kiểm ảnh, OCR, âm thanh, dữ liệu thật, khóa bị đọc sai, hay quy mô lớn.


### Q-002 — Thông tin liên quan tới hội thoại nên được phân loại theo những chiều nào, và đặc tính nào đáng khai thác cho việc phát hiện lừa đảo?
Trạng thái: mở, **đã trả lời một phần**. **Tin cậy cao** về việc tách các câu hỏi như nội dung được mang bằng gì, đơn vị nào mang nó, nó nói về gì, nó đang làm gì trong hội thoại và hệ thống biết gì về ngữ cảnh. **Tin cậy trung bình** về bộ chiều làm việc và các đặc tính đề xuất cho Safeguard. Chưa biết chiều nào cải thiện cảnh báo đến mức nào. [Vision, câu hỏi mở về biểu diễn](../../vision.md#các-câu-hỏi-mở-về-biểu-diễn), [bộ chiều và đặc tính](representation-dimensions.md#các-chiều-làm-việc).

2026-12-05: phác thảo → mở (đối chiếu MIME, STIX, chú giải hội thoại và các tác vụ đa phương thức).

## Hệ quả cho các chủ đề khác

- **Mạng thông tin.** Tách lần xuất hiện của một định danh, đối tượng mà nó có thể chỉ tới và vai trò của đối tượng trong sự kiện. Giữ phạm vi khóa và gốc căn cứ khi tạo liên kết, kể cả khi ứng viên đến từ vector. [Q-003 và Q-004](../information-network/README.md).
- **Suy luận và vòng đời cảnh báo.** Phân biệt độ giống, độ chắc của trích xuất và căn cứ xác minh. Kiểm lại bằng chứng có hiệu lực khi tài liệu hoặc định danh được sửa. [Suy luận](../reasoning/README.md), [vòng đời cảnh báo](../warning-lifecycle/README.md).
- **Đo lường và môi trường mô phỏng.** Tạo cặp ca chỉ khác một chi tiết, ca bình thường có cùng hành vi giao tiếp và ca đủ căn cứ nhờ nối các phương thức. Đo riêng nhận dạng giá trị, tìm căn cứ và cảnh báo theo thời gian. [Đo lường](../evaluation/temporal-evaluation.md), [môi trường mô phỏng](../simulated-platform/README.md).

## Điều còn thiếu

- **Chưa kiểm.** Chưa có phép đo so sánh độ chính xác trích xuất, độ thu hồi căn cứ, lỗi liên kết, chất lượng cảnh báo và chi phí giữa các ngôn ngữ, dạng tín hiệu và điều kiện quyền quan sát.
- **Chưa biết.** Cần giữ chi tiết tới mức nào, khai thác thêm đặc trưng âm thanh hay hình ảnh nào, và khi nào đối chứng đơn lớp đã đáp ứng mục tiêu. Hệ thống còn ở giai đoạn nghiên cứu.

## Lịch sử hiểu biết

- 2026-12-04: khởi tạo. Cùng ngày, theo D5, đổi câu hỏi lớn để gồm cả bản chất và cách phân loại thông tin.
- 2026-12-04: tổng hợp bốn vai trò của thông tin từ Q-001.
- 2026-12-05: đề xuất bộ chiều có thể giao nhau, tách phép tìm tương đồng khỏi đối chiếu và xác minh, mở phép thử HYP-002.
- 2026-12-05: ghi kết quả EXP-002 cho HYP-002 và các giới hạn mà Reviewer yêu cầu.
- 2026-12-06: thêm [ghi chú thông tin ngoài văn bản](non-text-information.md): năng lực công bố của OCR, ASR, phát hiện ảnh sửa và QR; khuyến nghị chưa cần thực nghiệm.
- 2026-12-09: làm rõ giới hạn của phép rút gọn và giới hạn quan sát. Thu hẹp kết luận EXP-002 về nhu cầu phối hợp hai lớp.
