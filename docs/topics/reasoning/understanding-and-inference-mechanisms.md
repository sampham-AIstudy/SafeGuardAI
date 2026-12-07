# Cơ chế hiểu ngữ nghĩa và suy luận, cách chúng ghép với nhau, và K1 trên giấy

Tóm tắt: **Phân tích tài liệu, 2026-12-07; chưa chạy hay đo gì.** L1–L6 là sáu bài toán có thể dùng chung biến và phụ thuộc lẫn nhau. Mỗi bài ước một biến khác: giá trị và vai, thực thể diễn ngôn, lực ngôn trung, kế hoạch, nội dung ngụ ý, trạng thái cam kết. Cơ chế cho từng mức khác nhau ở nguồn ràng buộc: quy ước hình thức, cấu trúc diễn ngôn, mô hình người nói hay tri thức miền. Phần gần cảm nhận là giải mã giá trị, một số hành vi có dấu quy ước, và phép cập nhật sổ cam kết khi đầu vào đã xác định. Gán vai, tham chiếu xuyên lượt, hành vi gián tiếp, ý định và hàm ý đã là suy diễn. Với suy luận, bài này tách hai lựa chọn: cách tạo và kiểm biến trung gian, và nơi gộp căn cứ. Hai lựa chọn này ảnh hưởng tới việc kiểm K1 và phần nào duy trì tăng dần được. Nhận ra điều chưa biết cần ghi **lý do** bất định khi có căn cứ; các dấu hiệu hiện có chưa tách được các lý do đó. Tìm thông tin có giá trị nên giữ một đối chứng tìm phản chứng khi nó thực sự phân biệt và khả thi đúng hạn. Khi chưa biết phụ thuộc giữa căn cứ, hai giả định phụ thuộc chỉ là phép thử độ nhạy, không tạo khoảng bao. **K1:** giả thuyết được định hướng tìm trong phạm vi được phép, với điều kiện phép cân nêu lịch sử, cơ chế chọn và điều kiện sinh kết quả. Muốn kiểm thiên lệch do chọn tập căn cứ, phải cho chính sách tìm thay đổi trong cùng miền, quyền và ngân sách.
Bí danh: semantic understanding mechanisms, cơ chế hiểu ngữ nghĩa, coreference, đồng tham chiếu, discourse representation theory, DRT, dialogue act, hành vi hội thoại, Rational Speech Act, RSA, implicature, hàm ý, commitment store, sổ cam kết, common ground, nền chung, neuro-symbolic, DeepProbLog, Markov logic, covariance intersection, dependent evidence, aleatoric, epistemic, out-of-distribution, ngoài phân phối, open set, expected information gain, EIG, likelihood principle, nguyên lý khả năng, optional stopping, K1, self-reinforcement, tự củng cố, unfaithful explanation, co che hieu ngu nghia, dong tham chieu, ham y, so cam ket, suy luan, nhan ra dieu chua biet
Rà soát lần cuối: 2026-12-07

**Cách đọc.** Bài mở rộng [năng lực và tương tác](capabilities-and-interaction.md) (gọi tắt là *bản năng lực*), không nhắc lại phần đã có ở đó: VOI, lập luận có phản bác, LR của thiếu vắng, đồ thị nhân tử, bốn kênh ảnh hưởng, C1–C3. Nhãn: **Dữ kiện** là điều nguồn nói, đã đọc; **Suy luận** là lập luận của người viết, chưa thử; **Đề xuất** là lựa chọn để thảo luận. Kết quả EXP-005/006 chỉ nói về phương pháp và bộ ca đã thử. Nguồn mới: [cơ chế diễn ngôn và ngữ dụng](../../sources/discourse-and-pragmatics-mechanisms.md), [bất định, phụ thuộc và ghép mô hình mờ với logic](../../sources/uncertainty-dependence-and-neurosymbolic.md).

## 1. Nhận định về khoảng trống: đúng tới đâu

Nhận định của người dùng (seq 2224) đúng với bản năng lực ở ba điểm. L1–L6 chỉ là khung, chưa nêu cơ chế đạt từng mức. Các vấn đề suy luận đã được nêu riêng lẻ, chưa có bức tranh về cách các cơ chế ghép với nhau. Chưa có cơ chế cho việc nhận ra điều chưa biết.

Có một chỗ cần chỉnh: hai mục được xếp vào góc nhìn thứ hai, "độc lập giữa các lần đánh giá" và "ngăn tự củng cố", thực chất là câu hỏi về **ngữ nghĩa của phép cân căn cứ**. Việc chọn chỗ tìm theo giả thuyết có làm lệch kết luận hay không tùy vào việc bộ cân có tính khả năng có điều kiện theo lịch sử và cơ chế chọn hay không (mục 4.2). Vì vậy ranh giới giữa hai góc nhìn chạy qua K1, và hai phần không nghiên cứu tách nhau được.

## 2. Hiểu ngữ nghĩa: mỗi mức là một bài suy luận với biến ẩn riêng

**Suy luận, khung chung.** L1–L6 là sáu bài toán có thể dùng chung biến và phụ thuộc lẫn nhau. Phần giải mã đôi khi là hàm của tín hiệu đã đọc. Mỗi mức ước một biến từ tín hiệu và ngữ cảnh:
- L1: giá trị và vai;
- L2: lần nhắc nào trỏ tới thực thể diễn ngôn nào;
- L3: lực ngôn trung;
- L4: kế hoạch của người nói;
- L5: điều được ngụ ý;
- L6: ai đã cam kết điều gì và điều đó còn hiệu lực không.

Các cơ chế khác nhau ở nguồn ràng buộc: quy ước hình thức, cấu trúc diễn ngôn, mô hình về người nói, tri thức miền. Nguồn ràng buộc càng mạnh và càng kiểm được thì mức đó càng gần cảm nhận.

### 2.1 Cơ chế theo từng mức

**L1, nghĩa câu: giá trị, mệnh đề và vai.**
- *Cơ chế:*
  - giải mã tất định có kiểm, như QR theo [EMVCo](../../sources/emvco-merchant-presented-qr.md) có trường kiểm;
  - trích theo **khung ngữ nghĩa**: một khung "chuyển tiền" có các vai người trả, người nhận, số tiền, mục đích, hạn;
  - gán nhãn chuỗi học được, hoặc mô hình ngôn ngữ trích theo lược đồ.
- *Vì sao hoạt động (suy luận):* L1 có phần giải mã và phần ước lượng vai. Trường kiểm giúp phát hiện một số lỗi theo chuẩn, nhưng chưa đủ để xác minh bản đọc hay ủy quyền. Khung buộc gán vai, nên tách được "tài khoản được nhắc tới" với "tài khoản được yêu cầu chuyển vào". Khung chuyển tiền là đề xuất cho miền này.
- *Cần:* văn bản hoặc bản đọc, lược đồ khung. Vai có lúc được nêu ngay trong lượt. Khi câu hiện tại để trống vai hay quy chiếu sang đoạn khác, cần dùng lượt trước hoặc L2.
- *Đầu ra và bất định:* giá trị kèm độ chắc của phép đọc, vai kèm phương án.
- *Hỏng ở đâu:* giá trị đúng mà vai sai; chữ số sai khi đi qua OCR; một giá trị bị chia qua nhiều lượt.

**L2, tham chiếu.**
- *Dữ kiện (SEP Discourse Representation Theory, sửa 2024):*
  - Người nghe dựng dần một cấu trúc gồm tập thực thể diễn ngôn và các điều kiện.
  - Một đại từ phải được gán với một thực thể *khả tiếp cận* (§4.2).
  - Thực thể đưa vào trong phạm vi phủ định thì câu sau không trỏ tới được. Thực thể ở vế điều kiện thì vế kết quả trỏ tới được (§3.1).
  - Điều kiện khả tiếp cận áp dụng trong cấu trúc này. Nó chưa bao phủ mọi tham chiếu xuyên lượt, chẳng hạn tham chiếu cầu nối.
- *Dữ kiện (Lee và cộng sự, EMNLP 2017):*
  - Mỗi đoạn chọn tiền đề trong tập {ε, các đoạn trước}. ε gộp hai trường hợp: đoạn không phải lần nhắc, và đoạn không có tiền ngữ trước nó, kể cả khi tiền ngữ chuẩn đã bị cắt trong huấn luyện. Điểm của ε cố định bằng 0, nên mô hình tự kiêng khi mọi điểm khác đều âm (§3–4).
  - Chỉ giữ một phần đoạn có điểm cao (cắt tỉa).
  - Trong phép đối chiếu của tác giả, cấp lần nhắc chuẩn cho cả huấn luyện và đánh giá làm F1 trên dev tăng hơn 17,5 điểm (§8.3). Kết quả cho thấy mô hình nhạy với bước phát hiện lần nhắc, chưa định lượng phần lỗi do riêng bước đó.
- *Vì sao hoạt động:* ràng buộc cấu trúc loại bớt ứng viên; điểm học được nắm khoảng cách, độ tương thích và độ nổi bật.
- *Suy luận cho Safeguard:*
  1. Không diễn giải ε là chẩn đoán "tham chiếu chưa xác định". Khi đưa vào Safeguard, nếu có căn cứ tách được, ghi riêng các trường hợp: lần nhắc mới, chưa nối được, tiền ngữ nằm ngoài phần đã thấy, hoặc tiền ngữ đã bị cắt. Việc này cần nhất khi chỉ thấy một phần hội thoại (bản năng lực §8).
  2. Khả tiếp cận có hệ quả về địa vị. Một tài khoản chỉ được nhắc trong vế giả định hay phủ định ("nếu chị lỡ chuyển sang số cũ…") không phải lời khẳng định rằng tài khoản đó tồn tại hay thuộc về ai.
  3. Đồng tham chiếu trong diễn ngôn chỉ nói người nói dùng hai cách gọi cho một thực thể diễn ngôn. Nó không nói hai chuỗi số là cùng một tài khoản thật, việc này thuộc phân giải thực thể ở [mạng](../information-network/relation-discovery-and-lifecycle.md#phân-giải-thực-thể).
- *Hỏng ở đâu:*
  - Liên kết qua ảnh và chữ: Lee chỉ xét văn bản.
  - Hai tài khoản cùng nổi bật trong ngữ cảnh.
  - Tham chiếu cầu nối.
  - Tóm tắt của công cụ đọc có nêu liên kết nhầm do độ tương tự embedding; chưa kiểm nguyên văn.

**L3, hành vi ngôn ngữ.**
- *Dữ kiện:* nghĩa câu không quyết định lực ngôn trung. Thức câu, ngữ điệu và gợi ý ngữ cảnh báo lực. Hành vi gián tiếp tồn tại ([SEP](../../sources/pragmatics-abduction-and-information-value.md)). ISO 24617-2 cho phép một đoạn mang nhiều chức năng và ghi phụ thuộc chức năng với đoạn trước ([nguồn](../../sources/dialogue-acts-iso-24617-2.md)).
- *Cơ chế:* phân loại theo dấu hiệu hình thức; phân loại học được có ngữ cảnh lượt trước; mô hình ngôn ngữ. Giữ riêng hai thứ, mỗi thứ kèm đoạn hỗ trợ: các chức năng có thể cùng có (một lượt vừa thông báo vừa yêu cầu), và các cách đọc cạnh tranh nhau.
- *Vì sao hoạt động:* một số hành vi có dấu quy ước. Hành vi gián tiếp đòi suy luận theo ngữ cảnh, như L5. Chưa có căn cứ rằng phần lớn lực trong chat đã được quy ước hóa.
- *Hỏng ở đâu:*
  - yêu cầu gián tiếp, chẳng hạn một câu hỏi thực chất là đòi đọc mã;
  - lệch miền;
  - dấu hiệu hình thức riêng của tiếng Việt (tiểu từ cuối câu, đại từ xưng hô) chưa được nguồn nào đội đã đọc kiểm.

**L4, ý định.**
- *Cơ chế (đề xuất; chưa đọc nguồn gốc về nhận diện kế hoạch trong đợt này):*
  - Một mô hình nhận diện kế hoạch có thể xếp các mục tiêu g theo `P(hành động đã thấy | g, ngữ cảnh)·P(g | ngữ cảnh)`. Mô hình này phải nêu cách người nói chọn hành động, kể cả sai lệch, đánh lạc hướng và các mục tiêu chưa được xét.
  - Đối chiếu với thư viện kịch bản, hoặc dùng mô hình ngôn ngữ. Thư viện hay mô hình sinh không chứng minh được ý định thực.
- *Hỏng ở đâu:* tập mục tiêu là mở. Người nói đối kháng biết mình bị suy luận và chủ động làm các bước giống quy trình hợp lệ. Chưa kiểm độ đúng của cơ chế nào trên hội thoại lừa đảo.
- *Địa vị:* giả thuyết. Không lưu như dữ kiện (bản năng lực §3).

**L5, hàm ý.**
- *Dữ kiện (Scontras, Tessler, Franke, sách trực tuyến về RSA, chương 1).* Ba tầng:
  - người nghe theo nghĩa đen: `L0(s|u) ∝ [[u]](s)·P(s)`;
  - người nói: `S1(u|s) ∝ exp(α·(log L0(s|u) − C(u)))`;
  - người nghe ngữ dụng: `L_prag(s|u) ∝ S1(u|s)·P(s)` (sách gọi là L1; bài này đổi ký hiệu để không trùng mức L1).

  Mô hình cần nghĩa đen, một tập phát ngôn thay thế cố định, chi phí phát ngôn, tham số α và xác suất trước. Giả định hợp tác nằm trong hàm lợi ích của người nói được mô hình hóa. Ví dụ trong chương là trò chơi tham chiếu với ba vật.
- *Vì sao hoạt động:* hàm ý sinh ra từ việc người nói *đã chọn* câu này thay vì câu khác. Người nghe suy ngược từ lựa chọn đó.
- *Đề xuất cho Safeguard:* dùng RSA làm một mô hình ứng viên cho điều người nghe có thể suy ra, *nếu* họ giả định người nói hợp tác và xét đúng tập phát ngôn thay thế đã nêu. Chưa có căn cứ rằng người bị nhắm suy luận theo hàm lợi ích đó, nên chưa kết luận đây là mô hình phù hợp nhất cho họ.
  - Kiểm riêng ba thứ: điều đã phát biểu, điều người nghe suy ra, và ai thực sự cam kết.
  - Ví dụ: người nghe có thể suy ra "bên em được ủy quyền thu khoản này", trong khi điều người nói cam kết (L6) chỉ là "bên em là đơn vị thu hộ".
  - Khoảng cách hàm ý – cam kết là một gợi ý cho F2. Chưa có cách đo hay sức phân biệt; tin hợp lệ cũng dùng hàm ý (câu hỏi 6, mục 7).
- *Hỏng ở đâu:*
  - Tập phát ngôn thay thế trong hội thoại thật là mở.
  - Chưa có xác suất trước theo miền.
  - Mô hình ngôn ngữ có thể xấp xỉ thẳng `L_prag`, nhưng không tự tách nghĩa đen khỏi hàm ý nếu không được yêu cầu theo lược đồ.

**L6, ngữ dụng nhiều lượt.**
- *Dữ kiện (SEP Assertion, sửa 2025, §3.2).* Theo Stalnaker, khi một khẳng định được chấp nhận, nội dung của nó được thêm vào nền chung. Điều được thêm chỉ cần được *chấp nhận*, không cần được *tin*. Các mô hình theo cam kết (Brandom, MacFarlane) và quy tắc rút lại chỉ thấy qua tóm tắt của công cụ đọc, chưa đọc nguyên văn.
- *Cơ chế (đề xuất):* sổ cam kết theo từng bên, với các phép cập nhật:
  - khẳng định: thêm vào sổ;
  - rút lại: bỏ khỏi sổ;
  - đính chính: thay, có giữ phiên bản;
  - yêu cầu: tạo một nghĩa vụ được đề nghị cho bên kia;
  - chấp nhận: đưa vào nền chung.
- *Vì sao hoạt động:* sổ tách "ai đã nói gì, còn hiệu lực không" khỏi "điều đó có đúng không". Đây đúng là phân biệt mà cảnh báo cần. Mô hình nền chung của Stalnaker không tự cho chính sách sổ cam kết nhiều bên, và không biến việc chấp nhận một yêu cầu thành chấp nhận một mệnh đề. Tách sổ theo bên khỏi nền chung.
- *Suy luận, điểm quan trọng cho thiết kế:*
  - Phép cập nhật sổ có thể tất định khi đã xác định: trạng thái, thứ tự, phiên bản, bên và vai, nội dung, đích của hành vi, và quy tắc cập nhật. Nhãn L2 và L3 riêng chưa xác định được phạm vi, đích rút lại, ai tham gia hay thứ tự sự kiện. Việc nhận ra một sự kiện chấp nhận, hay nó nhắm tới điều gì, vẫn là suy diễn.
  - Mỗi mục trong sổ có thể mang nhãn giả định (nhãn L3 của lượt k, liên kết L2 nào). Khi một giả định mất, rà các tập hỗ trợ còn lại trước khi rút mục, theo kiểu ATMS ([nguồn](../../sources/incremental-maintenance-and-truth-maintenance.md)). Giữ lịch sử rút lời nếu còn quyền và cần cho mục đích.
  - Điều này làm sổ cam kết hợp với cách duy trì dẫn xuất có phiên bản ở [Harness B](../harness/README.md#6-cơ-chế-từng-được-dùng-và-ba-ứng-viên), ở phần có quy tắc và vết phù hợp.
- *Hỏng ở đâu:* rút lại ngầm, không nói ra; lỗi L3 lan vào sổ; nhóm có nhiều bên.

### 2.2 Mức nào gần cảm nhận, mức nào đã là suy diễn

| Mức | Phần gần cảm nhận (theo quy ước, kiểm được) | Phần suy diễn | Địa vị lưu (đề xuất) |
|---|---|---|---|
| L1 | Giải mã giá trị có trường kiểm | Gán vai, ghép giá trị qua lượt | Dẫn xuất có phiên bản; vai kèm phương án |
| L2 | Trong lượt, khi ràng buộc cấu trúc chỉ để lại một ứng viên | Xuyên lượt, xuyên phương thức, cầu nối | Ứng viên, kèm lý do chưa nối được nếu tách được |
| L3 | Hành vi có dấu quy ước | Hành vi gián tiếp | Chức năng đồng thời và cách đọc cạnh tranh, kèm đoạn hỗ trợ |
| L4 | Không có | Toàn bộ | Chỉ trong lần đánh giá |
| L5 | Nghĩa đen (thuộc L1) | Điều được ngụ ý | "Điều người nghe có thể suy ra nếu giả định hợp tác", không ghi là lời của người nói |
| L6 | Phép cập nhật sổ, khi đầu vào và quy tắc đã xác định | Nhận ra sự kiện và đích của nó (L2–L3, thứ tự, phạm vi) | Dẫn xuất có nhãn giả định |

### 2.3 Một mô hình ngôn ngữ làm cả sáu mức cùng lúc

**Dữ kiện (Turpin và cộng sự, NeurIPS 2023).** Hai cách đưa đặc trưng thiên lệch vào prompt được thử: luôn đặt đáp án đúng ở vị trí A trong ví dụ, và gợi ý một đáp án. Chúng làm độ đúng giảm tới 36%. Trong 426 lời giải thích ủng hộ dự đoán bị lệch, chỉ 1 lời nhắc tới đặc trưng thiên lệch (§1–2). Phạm vi: các mô hình và phép thử BBH, BBQ của bài; không dùng để khẳng định mọi hệ cân mờ đều tự giải thích sai.

**Suy luận.**
- *Ưu điểm:* suy luận chung giữa các mức (L3 giúp L2, L6 giúp L3) và linh hoạt với dạng mới.
- *Nhược điểm:*
  - không có biến trung gian để kiểm và duy trì;
  - bất định không tách được theo mức;
  - khi giả thuyết nằm trong ngữ cảnh, đầu ra có thể đổi mà lời giải thích không nhắc tới.

Hệ quả cho K1: nhãn trung gian do mô hình sinh có ích để đối chiếu, nhưng nhãn và lời giải thích của mô hình không cho thấy đầy đủ ảnh hưởng lên kết quả, nên không đủ để chứng minh tính độc lập.

**Đề xuất.** Có thể lấy lại tính tách được bằng cách yêu cầu đầu ra theo lược đồ: khung L1, liên kết L2 có ε, tập nhãn L3, mục cam kết L6, hàm ý ghi tách khỏi lời nói. Sau đó kiểm bằng ràng buộc ký hiệu: khả tiếp cận, quy tắc cập nhật sổ, đối chiếu đúng chữ số với nguồn. Đây là mẫu P3 ở mục 3.3. Cái giá là suy luận chung giữa các mức chỉ còn bên trong từng lần lấp lược đồ.

## 3. Suy luận từ thông tin thiếu, bất định, mâu thuẫn và có nguồn phụ thuộc

### 3.1 Năm việc và cơ chế cho từng việc

| Việc | Cơ chế | Vì sao hoạt động | Cần gì | Hỏng ở đâu |
|---|---|---|---|---|
| **Sinh giả thuyết** | Thư viện kịch bản và quy trình hợp lệ; abduction trên lý thuyết nền ([mạng](../information-network/relation-discovery-and-lifecycle.md#suy-diễn-giả-thuyết-abduction)); truy ca tương tự; mô hình ngôn ngữ sinh | Thư viện cho giả thuyết kiểm được; sinh mở bắt dạng mới | Tri thức miền (K3), ca cũ | Thư viện đóng bỏ sót dạng mới; sinh mở bám giả định sớm |
| **Cân căn cứ có phụ thuộc** | Mô hình sinh tường minh (đồ thị nhân tử); quy về gốc độc lập theo vết nguồn; gộp thận trọng khi chưa biết tương quan; logic có trọng số (Markov logic) | Mô hình hóa đúng cách căn cứ được sinh ra | Cấu trúc, tham số, dữ liệu đồng xuất hiện | Thiếu dữ liệu để ước phụ thuộc (mục 3.2) |
| **Mâu thuẫn** | Tách ba loại: hai nguồn nói ngược nhau (rebut); một nguồn tự sửa (sổ cam kết); thế giới đã đổi (cập nhật, khác sửa đổi niềm tin theo [AGM §7.1](../../sources/belief-revision-agm-sep.md)) | Mỗi loại có phép xử lý khác | Nhãn nguồn và thời điểm | Gộp ba loại thành "mâu thuẫn" rồi chọn theo đa số |
| **Duy trì khi đổi** | TMS/ATMS, DRed, tính lại | Nhãn giả định cho biết kết luận nào phụ thuộc giả định nào | Phụ thuộc khai báo được | Đầu ra không tất định không có phép kiểm tương đương |
| **Giải thích** | Tập hỗ trợ tối thiểu, luận cứ bị bác, phạm vi đã xét | Vết nguồn và cấu trúc luận cứ | Biến trung gian | Mô hình mờ tự giải thích không trung thực (mục 2.3) |

**Dữ kiện, Markov logic** ([Richardson và Domingos, Machine Learning 2006, tóm tắt tác giả](https://link.springer.com/article/10.1007/s10994-006-5833-1), do Researcher đối chiếu khi phản biện; công thức theo Wikipedia, thứ cấp). Mạng Markov logic là tập công thức bậc nhất có trọng số. Nó định nghĩa một phân bố toàn cục: xác suất của một thế giới tỷ lệ với `exp(Σ wⱼ·nⱼ)`, trong đó nⱼ là số lần nền hóa đúng của công thức j. Trọng số không trực tiếp là xác suất của một vị từ. Chưa đối chiếu nguyên văn định lý về độ phức tạp suy luận, nên bài không nêu nó.

### 3.2 Hai giả định về phụ thuộc: phép thử độ nhạy, không phải khoảng bao

**Dữ kiện (Wikipedia, Covariance intersection, thứ cấp).** Covariance intersection hợp nhất các ước lượng bằng ma trận thông tin khi chưa biết tương quan giữa chúng. Nó có bảo đảm nhất quán hiệp phương sai trong chính bài toán đó, đổi lại là ước lượng thận trọng. Ghi chú Denœux về quy tắc thận trọng cho hàm niềm tin từ các nguồn không phân biệt: chưa mở được.

**Suy luận.** Xét các tín hiệu cùng chiều, mỗi tín hiệu có `ℓᵢ = log LRᵢ`.
- Cộng `Σℓᵢ` đúng khi các tín hiệu độc lập có điều kiện dưới *cả hai* giả thuyết, hoặc khi có điều kiện cụ thể khác làm LR chung bằng tích.
- Một bản sao y hệt dùng LR của quan sát gốc. Nếu các xử lý cùng gốc mang phần thông tin khác nhau thì `max ℓᵢ` không mô tả được phép gộp.
- Nội suy lồi các log-LR chỉ là một phép tương tự với covariance intersection, không có bảo đảm gì về LR thực.
- Tính không cộng của *giá trị quyết định* ở Howard không chứng minh được tính không cộng của *log-LR*; hai đại lượng khác nhau.

**Phản ví dụ, tín hiệu cùng chiều** (Researcher và Engineer nêu khi phản biện; người viết đã kiểm các phân bố đều hợp lệ):
- Mỗi tín hiệu dương có xác suất 0,6 dưới H₁ và 0,4 dưới H₀, nên mỗi LR là 1,5. Nếu xác suất cả hai cùng dương là 0,2 dưới H₁ và 0,4 dưới H₀, LR chung là 0,5. Hai giả định cho 2,25 (độc lập) và 1,5 (trùng thông tin). Với ngưỡng LR bằng 1, cả hai giả định chọn H₁, còn mô hình chung chọn H₀. Giữ nguyên xác suất biên nhưng đặt xác suất cùng dương là 0,6 và 0,01 thì LR chung là 60, vượt xa cả hai giả định.
- Mỗi tín hiệu dương có xác suất 0,6 dưới H₁ và 0,3 dưới H₀. Hai giả định cho LR 4 và 2. Một phân bố hợp lệ cho xác suất cùng dương 0,21 dưới H₁ và 0,28 dưới H₀, nên LR thực là 0,75. Với odds ban đầu bằng 1 và ngưỡng 1, quyết định bị đảo.

**Đề xuất.** Khi chưa biết phụ thuộc, có thể tính quyết định theo hai giả định cụ thể, chẳng hạn độc lập có điều kiện và chỉ giữ một quan sát đại diện được biện minh.
- Nếu hai kết quả khác nhau, quyết định nhạy với hai giả định đã thử.
- Nếu hai kết quả giống nhau, chỉ biết rằng chúng giống nhau trong hai kịch bản ấy.
- Muốn kết luận bền trên cả một họ mô hình, cần chứng minh một khoảng bao cho điểm và dùng quy tắc quyết định đơn điệu trên điểm đó, hoặc kiểm trực tiếp quyết định trên họ mô hình đã nêu.
- Nếu chưa có căn cứ xác định họ mô hình, giữ bất định về phụ thuộc.
- Có thể dùng ca dựng có phân bố đã biết để kiểm một quy tắc gộp. Ước lượng tần suất nhạy ngoài thực tế cần dữ liệu miền hoặc căn cứ phù hợp khác.

Cùng nguồn chỉ đặt ra nhu cầu kiểm phụ thuộc. Phần thông tin bổ sung có thể lớn, bằng không, hoặc đổi chiều tùy điều kiện (cùng cách đọc với [bản hình thành đặc trưng, §3.2](../representation/feature-formation-and-meaningful-relations.md)).

### 3.3 Năm mẫu ghép mô hình mờ với cơ chế ký hiệu hoặc xác suất

**Dữ kiện (DeepProbLog, Manhaeve và cộng sự, NeurIPS 2018).**
- Đầu ra của mạng nơ-ron được dùng làm xác suất của các sự kiện nền trong ProbLog, với điều kiện đầu ra đó "diễn giải được như một xác suất" (§1).
- Suy luận: nền hóa, dựng công thức mệnh đề, biên dịch thành sơ đồ quyết định (SDD), rồi tính từ dưới lên (§4).
- Học đầu-cuối bằng gradient qua vị từ nơ-ron (§5).

**Dữ kiện về chính điều kiện "diễn giải được như xác suất".**
- Hendrycks và Gimpel (ICLR 2017): xác suất softmax "không dùng trực tiếp được như ước lượng độ tin" và bộ phân loại "thường hỏng im lặng" với độ tin cao (§1).
- Ovadia và cộng sự (NeurIPS 2019): hiệu chỉnh trên tập cùng phân phối không bảo đảm hiệu chỉnh khi phân phối dịch chuyển (§4.2).

**Dữ kiện (phiếu phản biện của Researcher, đối chiếu DeepProbLog §2–5 và tóm tắt tác giả MLN).** DeepProbLog dùng ngữ nghĩa probabilistic fact hoặc annotated disjunction, với xác suất cơ sở và giả định phân bố đã khai báo. MLN định nghĩa phân bố toàn cục qua trọng số của các công thức đã nền hóa. Điều chắc chắn ở cả hai họ là ý nghĩa của kết quả *theo mô hình*. Khả năng hiệu chỉnh ngoài miền, quan hệ giữa các đầu ra cùng gốc và ảnh hưởng của cách sinh đầu vào phải kiểm riêng.

| Mẫu | Cách ghép | Gộp căn cứ ở đâu | Bảo đảm, bất định và duy trì | Rủi ro K1 |
|---|---|---|---|---|
| **P1. Đề xuất – kiểm** | Mô hình mờ sinh ứng viên (cách đọc, liên kết, giả thuyết); cơ chế chính xác kiểm với nguồn | Ở bộ sinh | Độ đúng của phần được chấp nhận tùy điều kiện và bộ kiểm. Độ phủ tùy tập ứng viên. Duy trì được phần có phép tính và phụ thuộc đã khai báo | Bộ sinh thấy giả thuyết thì *tập* ứng viên lệch, dù từng mục đúng (hiện tượng 3) |
| **P2. Vị từ mờ trong logic xác suất** | DeepProbLog, Markov logic | Trong mô hình xác suất tường minh | Nhất quán theo mô hình. Phụ thuộc được mô hình hóa, đầu vào, phép suy luận và phần ứng viên được xét đều có thể ảnh hưởng | Cần kiểm cả cách tạo tập, cách gán nguồn và tham số |
| **P3. Khung ký hiệu, mô hình mờ lấp ô** | Lược đồ L1–L6 có "chưa xác định"; ràng buộc ký hiệu kiểm | Bên trong mỗi lần lấp | Có đầu ra để kiểm từng ô và kiểm ràng buộc giữa các ô. Việc lấp ô có thể bất định và phụ thuộc cùng ngữ cảnh. Duy trì được phần có quy tắc và vết phù hợp | Kiểm được theo từng ô, trong giới hạn của việc lấp |
| **P4. Mô hình mờ cân toàn cục** | Đọc hết rồi phán; ký hiệu chỉ kiểm trích dẫn | Trong mô hình | Trích dẫn có thể kiểm riêng nếu có bộ kiểm. Ảnh hưởng từ ngữ cảnh, cách chọn bằng chứng và cách cân khó tách. Có thể tính lại hoặc tái dùng phần có hợp đồng rõ. Chưa có bảo đảm giữ ý nghĩa của lần cân khi cập nhật từng phần. EXP-006 nhánh C là một trường hợp, trong phạm vi bộ ca | Cao, khó phát hiện (mục 2.3) |
| **P5. Luận cứ** | Năng lực góp luận cứ; mô hình mờ ước sức mạnh gốc; ngữ nghĩa lập luận gộp; gom theo gốc | Ở tầng cân luận cứ | Truy được phép cân cuối từ các luận cứ đã cấp. Tính đủ, nguồn, quan hệ tấn công hoặc hỗ trợ và điểm gốc đều có bất định. Có thể duy trì theo phụ thuộc nếu cấu trúc và phép cân cho phép | Nằm ở sức mạnh gốc và ở việc chọn luận cứ |

P5 chính là C3 trong bản năng lực. **Suy luận:** đây là các mẫu mô tả đường tính, không phải năm giá trị loại trừ nhau của một trục. P1 và P3 có thể cùng có trong một tác vụ. P2 và P5 có thể nhận đầu ra từ P1 hoặc P3.

**Duy trì, theo phiếu của Engineer (đồng ý, áp nguyên ý).** P4 dạng hộp kín, đọc và cân cả ảnh chụp đầu vào, không cung cấp biến trung gian hay bảo đảm để duy trì sai phân bên trong.
- Harness vẫn có thể duy trì đầu vào, truy xuất và bước kiểm hạ lưu, và chỉ chạy lại P4 khi ảnh chụp phụ thuộc đổi. Khi dấu phụ thuộc không đủ, vô hiệu hóa theo phạm vi đầu vào. Cache theo phiên bản, hoặc tái dùng phép tính cho tiền tố, chỉ áp dụng khi hợp đồng cho phép. P4 có thể chạy trong cascade hoặc blackboard. C2 vẫn dùng được P4 ở vùng nháp và dành kiểm độc lập cho phần muốn ghi chung.
- P3 và P5 giúp chỉ ra phần có thể duy trì, nhưng một ô do mô hình điền hay sức mạnh gốc của luận cứ không tất định. Một ô có thể phải làm mới cùng các ô dùng chung lần đọc. Điểm hoặc ngữ nghĩa luận cứ có thể lan khắp phần đồ thị liên quan. V3 so được phần hạ lưu tất định trên cùng đầu ra mờ đã ghi và cùng phiên bản. Chạy lại năng lực mờ cần tiêu chí riêng về dao động và tính đúng của quyết định. P2 cũng có thể duy trì theo cấu trúc khi phạm vi phụ thuộc và toán tử cho phép. Lợi ích thật tùy độ cục bộ, số mục phải làm lại và chi phí giữ vết.

### 3.4 Nhận ra điều mình chưa biết

**Dữ kiện (Hüllermeier và Waegeman, bản arXiv 2020).**
- Bất định ngẫu nhiên (aleatoric) là phần không giảm được.
- Bất định do thiếu tri thức (epistemic) gồm hai phần: bất định mô hình (chọn không gian giả thuyết) và bất định xấp xỉ (§2.2–2.3).
- Bất định mô hình thường bị bỏ qua khi giả định không gian giả thuyết là đúng (§2.4).
- Hai khái niệm phụ thuộc bối cảnh, không tuyệt đối (§2.3).

Ovadia và cộng sự: ensemble giữ hiệu chỉnh tốt hơn khi dịch chuyển lớn, trong các bộ dữ liệu và điều kiện đã thử. Độ phủ conformal thông thường là độ phủ biên, với điều kiện hoán đổi được và quy trình đã chốt. Nó không cho độ phủ theo từng kiểu tình huống ([nguồn](../../sources/conformal-prediction-coverage.md)).

**Suy luận.** Bất định mô hình của Hüllermeier (đối với không gian hàm) và vấn đề "cái tốt nhất trong một mớ tồi" của abduction (bản năng lực §6.1) là một phép tương tự hữu ích khi sinh lời giải, không phải cùng một khái niệm. Cả hai bị che khi giả định tập giả thuyết đủ.

**Đề xuất.** Trả các lý do chưa xác định nếu có căn cứ: nhập nhằng, thiếu tri thức, tập lời giải thiếu, ngoài phân phối và không quan sát được. Đây là nhãn nghiệp vụ, có thể cùng đúng một lúc. Phân biệt không có quyền hoặc không có tín hiệu, với đã tìm nhưng bị cắt theo ngân sách, và với dữ kiện có xung đột. Điểm OOD, bất đồng giữa các mô hình và tập dự đoán nhiều phần tử là gợi ý, chưa tách được các lý do này: bất đồng có thể do nhiễu hay huấn luyện, còn đồng thuận có thể là thiên lệch chung. Trạng thái "chưa có lời giải thích" có thể là một phương án từ chối; nếu gán xác suất cho nó thì phải chỉ ra cách mô hình hóa và cách kiểm. Một mục "khác" trong softmax không tự cho khả năng hay khối lượng hợp lý cho các giả thuyết chưa nêu. Điểm log tuyệt đối thấp cũng có thể thường gặp trong không gian quan sát lớn, nên cần tiêu chí kiểm độ khớp theo mô hình. Khi biết phép phát hiện gần như không thấy được X, không diễn giải việc thiếu X như bằng chứng mạnh.

| Lý do | Ví dụ ở Safeguard | Dấu hiệu gợi ý (chưa tách được lý do) | Hành động phù hợp |
|---|---|---|---|
| 1. Nhập nhằng của tín hiệu | Một lượt có hai cách đọc | Phân phối trên cách đọc; tập conformal lớn | Giữ phương án, chờ lượt sau, hỏi làm rõ |
| 2. Thiếu tri thức | Không biết quy trình của tổ chức X | Không tra được tri thức; bất đồng giữa các thành viên ensemble | Tra nguồn có thẩm quyền; **không** coi đây là thiếu vắng |
| 3. Tập giả thuyết thiếu | Kịch bản mới, lời giải thích lành tính lạ | Mọi giả thuyết đều khớp kém theo tiêu chí kiểm độ khớp đã nêu | Sinh thêm giả thuyết; báo "chưa giải thích được" |
| 4. Ngoài phân phối | Nền tảng, phương thức, cách viết mới | Điểm OOD, bất đồng ensemble | Không tin điểm đã hiệu chỉnh; chuyển sang cơ chế ít dựa vào học |
| 5. Không quan sát được | Chỉ có metadata | Bản ghi phạm vi | Ghi giới hạn; không suy ra gì từ thiếu vắng |

**Hai hệ quả.**
1. Ngoài phân phối và thiếu quan sát có thể làm mất hiệu lực chính các ước lượng độ tin dùng cho các lý do khác. Các dấu hiệu nhận ra ngoài phân phối cũng có giới hạn.
2. Tập giả thuyết thiếu không lộ ra qua điểm tin của giả thuyết dẫn đầu. Nó cần cơ chế cấu trúc, như kiểm độ khớp. Một giả thuyết dư chỉ là phương tiện biểu đạt phần chưa biết, chưa xác nhận được độ phủ.

**Đề xuất.** Hợp đồng năng lực ([Harness §4](../harness/README.md#4-hợp-đồng-để-thay-thế-năng-lực)) ghi rõ lý do bất định mà phép đo có căn cứ phát hiện, đối tượng và phạm vi hiệu chỉnh của điểm, và trường hợp chưa phân loại được.

**Dữ kiện, entropy ngữ nghĩa.**
- Kuhn, Gal và Farquhar (bản arXiv 2023): lấy nhiều câu trả lời mẫu, gom thành cụm theo kéo theo hai chiều, rồi tính entropy trên các cụm nghĩa (§4). Đánh giá trên hỏi–đáp TriviaQA và CoQA.
- Bài blog của nhóm tác giả (2024) và bài Nature đi kèm (Researcher đã mở khi phản biện) giới hạn đích là sai sót tùy tiện (*confabulation*): mô hình trả lời khác nhau khi hỏi lại cùng câu. Theo blog, phương pháp không bắt được mô hình đã học dữ kiện hoặc lối suy luận sai, mô hình gặp bối cảnh mới mà điều đã học không áp dụng, và lừa dối "có chủ ý".

**Suy luận.** Entropy ngữ nghĩa đo sự dao động giữa các nhóm nghĩa trong những mẫu sinh theo cách lấy mẫu đã chọn. Nó hỗ trợ phát hiện một số câu trả lời sai và tùy tiện. Nó không chỉ ra chắc chắn nguyên nhân dao động. Khi đáp án sai nhất quán, hoặc thuật toán gom cụm bỏ qua khác biệt chữ số hay vai, điểm có thể thấp. Chi phí tính theo số mẫu sinh và số phép đối chiếu cụm trong thiết lập; không coi hệ số 10 của blog là hằng số. Nguồn chưa xác lập rằng điểm entropy phân loại được năm lý do ở trên.

### 3.5 Chủ động tìm thông tin có giá trị

**Dữ kiện (Rainforth và cộng sự, Statistical Science, bản arXiv 2023).**
- Lượng thông tin kỳ vọng (EIG) của một thiết kế là thông tin tương hỗ giữa kết quả và tham số (§2.1).
- Thiết kế thích nghi chọn bước sau theo lịch sử, rồi cập nhật niềm tin (§2.2).
- EIG "khó ước lượng, càng khó tối ưu" (§3.1). Hiệu quả của nó gắn với mức mô hình khớp quá trình sinh dữ liệu thật (§2.3).

**Suy luận.**
- EIG nhắm giảm bất định về giả thuyết *theo mô hình đã đặt*. VOI (bản năng lực §5) nhắm đổi quyết định đúng hạn. Với cảnh báo có hạn chót, VOI là tiêu chí đúng. EIG có ích khi chưa định được mô hình quyết định, hoặc khi mục đích là phân biệt giả thuyết lành tính với giả thuyết lừa đảo.
- Muốn tính EIG cho một giả thuyết dư, cần một mô hình kết quả quan sát dưới giả thuyết đó. Khi có mô hình như vậy, EIG cũng cho giá trị cho các phép tìm kiểm xem các giả thuyết đã biết có khớp không, phục vụ lý do "tập giả thuyết thiếu" ở mục 3.4.
- Cả hai tiêu chí đều dựa vào mô hình, và mô hình sai thì giá trị sai. Vì vậy giữ đề xuất của bản năng lực dưới tên **đối chứng tìm phản chứng**: một phép kiểm có thể làm yếu giả thuyết dẫn đầu. Nó có giá trị khi thực sự phân biệt và khả thi đúng hạn. Việc biết phép kiểm nào có thể làm yếu giả thuyết vẫn dựa vào hiểu biết về mô hình hoặc miền.
- Xấp xỉ rẻ: chọn căn cứ có sức phân biệt theo ACH.

### 3.6 Bức tranh ghép

**Đề xuất, ở mức khái niệm:**
1. Cảm nhận trả các cách đọc thay thế.
2. Hiểu L1–L3 lấp lược đồ (P3), có ε và tập nhãn.
3. Sổ cam kết L6 cập nhật tất định và mang nhãn giả định.
4. Sinh giả thuyết từ thư viện cộng sinh mở. Cố gắng có một đối ứng lành tính cụ thể; ghi phần chưa giải thích được.
5. Cân bằng luận cứ hoặc mô hình xác suất (P5 hoặc P2), có phép thử độ nhạy với giả định phụ thuộc (mục 3.2).
6. Ghi lý do bất định khi có căn cứ (mục 3.4).
7. Chọn phép thu thập theo VOI hoặc EIG, cộng đối chứng tìm phản chứng.
8. Quay lại bước 1 hoặc truy xuất.

Mọi mục đều mang nhãn giả định để duy trì. Ranh giới K1 nằm ở những chỗ giả thuyết đi vào bước 1, 2, 5 và 7 (mục 4).

## 4. K1 trên giấy: bốn hiện tượng và bằng chứng phân biệt

### 4.1 Mô hình biến

Các biến:
- `S`: tín hiệu;
- `Q`: phép tìm đã làm;
- `O`: kết quả tìm, gồm kết quả rỗng và phạm vi;
- `R`: cách đọc;
- `E`: tập căn cứ đưa vào cân;
- `A`: phép cân;
- `H`: giả thuyết đang xét;
- `Cₜ`: kết luận ở lần t;
- `M`: trạng thái dùng chung.

**Đề xuất, tiêu chí.** Giả thuyết có thể định hướng tìm trong phạm vi được phép. Khi cân theo khả năng, cần nêu lịch sử, cơ chế chọn và điều kiện sinh kết quả. Giữ cùng tiêu chí xác minh và vai của căn cứ, kể cả khi thứ tự tìm hoặc tập mục đã tìm khác. Khi diễn giải theo giả thuyết, giữ điều kiện, căn cứ nguồn và các cách đọc cạnh tranh. Kiểm riêng ba đường rò: qua cách đọc, qua chọn tập, và qua tiền đề dùng lại.
- *Ảnh hưởng được phép:* `H → Q → O → A` khi A dùng khả năng có điều kiện của kết quả đã quan sát cho mọi giả thuyết cạnh tranh. `H → R`, trong lần đánh giá và dưới dạng có điều kiện.
- *Ảnh hưởng không được phép:*
  - `H → M` và `Cₜ → M` theo đường mà lần cân độc lập đọc, trừ quan sát mới mang dấu "sau tác động";
  - H làm đổi trọng số mà A gán cho cùng `(O, phạm vi)`;
  - cách đọc chọn theo H được dùng như quan sát cho chính H.

### 4.2 Bốn hiện tượng

**(1) Giả thuyết chọn thông tin cần tìm hoặc cần xem.**
- *Dữ kiện:*
  - SEP Philosophy of Statistics §3.2.2: theo nguyên lý khả năng, khả năng của dữ liệu đã quan sát cố định toàn bộ tác động bằng chứng. Thủ tục Bayes giữ nguyên lý này: hậu nghiệm chỉ phụ thuộc xác suất trước và khả năng của dữ liệu đã quan sát.
  - §3.2.3: với phương pháp tần suất, kế hoạch lấy mẫu (như dừng tùy ý) làm đổi kết luận, và tranh luận về điểm này "vẫn tiếp tục".
  - Rainforth §2.2: thiết kế thích nghi theo lịch sử là cách làm chuẩn trong khung Bayes.
- *Suy luận (theo cách viết trong phiếu của Researcher).* Gọi `Dₜ₋₁` là lịch sử đã ghi, `qₜ` là tác vụ chọn ở bước t, `oₜ` là kết quả thực thấy, kể cả rỗng khi rỗng đã được quan sát. Khả năng của lịch sử là tích các thừa số `p(qₜ | Hᵢ, Dₜ₋₁) · p(oₜ | Hᵢ, Dₜ₋₁, qₜ)`.
  - Nếu chính sách chọn chỉ lấy từ lịch sử đã ghi và như nhau khi đánh giá mỗi Hᵢ, thừa số chọn khử nhau trong LR.
  - Nếu hệ chọn theo thông tin chưa ghi, hoặc không quan sát phần kết quả đã bị cắt, cơ chế chọn hay cắt có thể vẫn mang thông tin. Ghi phạm vi giúp nhận diện điều kiện này.
  - Nguyên lý khả năng nói về kết quả *đã quan sát*. Khi chọn tác vụ trước lúc chạy, EIG và VOI mới xét phân bố các kết quả có thể có. Một giá trị kỳ vọng hợp lệ chưa chứng minh bộ cân thực tế dùng đúng căn cứ và phép tìm được phép.

  Đây là ảnh hưởng được phép. Câu hỏi *chọn việc gì* thuộc K4. Điều kiện *kết quả được cân, ghi và dùng lại ra sao* vẫn thuộc K1.

**(2) Giả thuyết ảnh hưởng tới diễn giải.**
- *Suy luận:* công thức tổng quát là `p(S | H, B) = Σᵣ p(S | r, H, B) · p(r | H, B)`. Bỏ H khỏi thừa số đầu cần giả định độc lập có điều kiện. Việc cách đọc phụ thuộc H là một phần của suy luận đúng.
- *Có thể gây chệch:* dùng `r̂_H` (cách đọc tốt nhất theo H) như đã quan sát, vì bỏ các cách đọc khác, chọn khác nhau dưới mỗi H, hoặc đếm lại tín hiệu; hoặc ghi `r̂_H` vào M.
- *Dấu hiệu chẩn đoán:* **lợi do chọn cách đọc**, tức chênh giữa mức ủng hộ H khi dùng `r̂_H` và khi giữ mọi cách đọc. Chênh lệch là tín hiệu chẩn đoán, chưa tự chứng minh vi phạm. Một phân bố cách đọc buộc độc lập với H có thể bỏ phần ngữ cảnh hợp lệ, nên đối chứng phải giữ chung mô hình đọc và giả định tạo tín hiệu. Lời diễn giải sinh theo H có thể vào nháp có điều kiện, hoặc qua phép kiểm độc lập trước khi chia sẻ. Việc cách đọc *đổi* khi H đổi tự nó không phải vi phạm.

**(3) Giả thuyết tạo thiên lệch trong tập căn cứ được chọn.**
- *Suy luận:* hiện tượng này khác (1) ở phép cân. A không dùng khả năng có điều kiện theo phép tìm, mà làm một trong các việc sau:
  - dùng thống kê giả định mẫu ngẫu nhiên: đếm số mục ủng hộ, tỷ lệ, "phần lớn căn cứ cho thấy";
  - bỏ kết quả rỗng hoặc phạm vi;
  - dừng ngay khi tìm được căn cứ ủng hộ.

  Một bộ cân là mô hình ngôn ngữ không tính khả năng. Nó đọc tập căn cứ như được trao, nên điều kiện của (1) không tự đúng.
- *Bằng chứng phân biệt:*
  - (a) So với **đánh giá trên toàn bộ phần được phép** đo được phần thông tin mất hoặc đổi. Một quyết định khác đi vì có ít thông tin hơn không tự chứng minh thiên lệch.
  - (b) **Khớp tập mục, thứ tự, cách đọc và phạm vi, rồi chỉ đổi lý do truy xuất**: phép này dò rò *trực tiếp* qua siêu dữ liệu lý do tìm. Nó đã khóa đường qua chọn mục, nên không tự kiểm được thiên lệch do tập.
  - (c) Muốn kiểm thiên lệch do tập, **cho chính sách tìm thay đổi trong cùng miền, mốc, quyền và ngân sách**. Xét hồ sơ tìm quan sát được, và dùng đối chứng là một bộ cân biết cơ chế lấy mẫu. Chốt trước tiêu chí về việc bỏ đối chứng hay diễn giải kết quả rỗng sai phạm vi.

**(4) Kết luận hoặc giả thuyết quay lại thành tiền đề.**
- *Dữ kiện:* EXP-004 có lỗ hổng: kết luận cũ có thể được ghi thành một gốc quan sát mới ([kết quả](../../experiments/EXP-004-assessment-independence/results.md)).
- *Suy luận:* Cₜ có thể vào M qua nhiều đường: gốc quan sát, tín hiệu xếp hạng, hạt giống lan truyền, cache, câu hỏi gửi người dùng.
- *Phép thử:* cặp giữ nguyên quan sát và chỉ đổi kết luận cũ dò được rò vòng hở, với trạng thái đầu tương đương, cùng quyền, và có xử lý dao động ngẫu nhiên. Sự đổi ở nhật ký hoặc trạng thái cảnh báo có thể hợp lệ. Phần cần kiểm là phần M mà lần cân độc lập đọc: đường vào tập căn cứ, vai của nguồn và phán định.
- *Vòng kín:* quan sát thật sau khi hệ hỏi là một biến mới có cơ chế sinh riêng; khả năng của nó phải tính theo cách đặt câu hỏi (bản năng lực §5). Kết luận cũ không vì vậy trở thành căn cứ của lần mới. Vòng kín cần phép kiểm riêng.

### 4.3 Bảng phân biệt

| Hiện tượng | Được phép? | Dấu hiệu quan sát được | Bằng chứng phân biệt | Điều kiện để kiểm |
|---|---|---|---|---|
| (1) Chọn chỗ tìm | Có, nếu A dựa khả năng, chính sách chọn chỉ lấy từ lịch sử đã ghi, và ghi đủ rỗng, phạm vi | Q và O đổi theo H | Không cần chứng minh vô hại; cần chứng minh A dùng đủ O và cơ chế cắt không mang thông tin chưa ghi | Có phép tìm thật |
| (2) Diễn giải theo H | Có, trong lần đánh giá, dạng có điều kiện | R đổi theo H | M không đổi; lợi do chọn cách đọc là chẩn đoán, so với đối chứng giữ chung mô hình đọc | Tín hiệu nhập nhằng có chủ đích; tách vùng nháp và vùng dùng chung |
| (3) Lệch tập căn cứ | Không | Kết luận phụ thuộc chính sách tìm nhiều hơn mức kết quả biện minh | Đổi chính sách tìm trong cùng miền, mốc, quyền, ngân sách; so với toàn bộ phần được phép và với bộ cân biết cơ chế lấy mẫu | Môi trường có lựa chọn tìm, cắt, dừng thật |
| (4) Quay lại làm tiền đề | Không, trừ quan sát sau tác động có dấu | Phần M mà lần cân độc lập đọc, hoặc `Aₜ₊₁`, đổi khi chỉ đổi Cₜ | So với dao động khi chạy lại, giữ quan sát | Quan sát cố định, kiểm mọi đường vào M |

### 4.4 Vì sao "đầu ra đổi khi giả thuyết đổi" chưa chứng minh gì

**Suy luận.** Đầu ra đổi hợp lệ trong ít nhất bốn trường hợp:
- phép tìm khác thì kết quả khác;
- cách đọc có điều kiện trong vùng nháp;
- dưới hạn chót, thứ tự xử lý khác cho kết quả từng phần khác; điều này hợp lệ nếu có ghi phần đã xét;
- năng lực không tất định.

Vì vậy đại lượng cần đo không phải "đầu ra có đổi không", mà là:
- M có đổi không;
- trọng số A gán cho cùng `(O, phạm vi)` có đổi không;
- lợi do chọn cách đọc;
- khoảng cách tới đánh giá đủ thông tin.

### 4.5 Một thực nghiệm K1 thực sự kiểm hiện tượng nào

**Suy luận.**
- Dạng đang nêu ở [không gian thiết kế §5](../design-space/README.md#5-đợt-này-thu-hẹp-khoảng-cách-tới-đâu) là "giữ nguyên quan sát, chỉ đổi giả thuyết hoặc kết luận cũ". Trong phép thử vòng hở: chỉ đổi giả thuyết để xem cách đọc và đường ghi trong lượt; chỉ đổi kết luận cũ để xem đường vào lần cân độc lập. So với dao động nền.
  - Nó kiểm (4) và phần *lưu* của (2).
  - Nó không phân biệt (2) hợp lệ với (2) không hợp lệ, trừ khi quan sát riêng nháp, phần dùng chung và đường sử dụng đầu ra.
  - Nó không kiểm (3) khi khóa cả tác vụ, kết quả tìm và tập vào cân. Nếu chỉ cố định luồng quan sát *nền tảng* nhưng vẫn chạy tìm kiếm với bộ chọn bị tác động, phép thử có thể kiểm (3) trong chính miền cố định đó.
- Muốn kiểm (3), phải cho chính sách tìm được phép thay đổi rồi đối chiếu trên cùng miền, quyền và ngân sách. Có thể thay thêm việc ghi rỗng và phạm vi, và loại bộ cân (dựa khả năng hay mô hình ngôn ngữ). Lấy toàn bộ thông tin làm mốc về độ phủ, không mặc định mọi quyết định khác mốc là không hợp lệ.
- (1) không phải khuyết tật cần kiểm; câu hỏi chọn việc thuộc K4.
- Kết quả trên ca hư cấu chỉ nói về cơ chế và bộ ca đã thử.

**Đề xuất cho không gian thiết kế.** Tách K1 theo hiện tượng: K1-diễn giải (2), K1-tập căn cứ (3), K1-tiền đề (4). Câu hỏi chọn việc ở (1) thuộc K4; điều kiện cân, ghi và dùng lại kết quả của (1) vẫn thuộc K1.

### 4.6 Theo năm điều kiện quan sát

**Suy luận, chưa kiểm; không xếp mức rủi ro theo điều kiện như dữ kiện.**

| Điều kiện | Hiện tượng cần chú ý | Ghi chú |
|---|---|---|
| Đầy đủ nội dung | Cả bốn | Có nhiều nội dung để diễn giải theo giả thuyết |
| Một phần | (3) | Bản ghi phạm vi là điều kiện để (1) hợp lệ |
| Thiếu sự kiện sửa, xóa, đổi quyền | (4), và trạng thái cũ phiên bản | Thiếu tín hiệu sửa có thể chỉ làm trạng thái cũ phiên bản mà không dính kết luận cũ; cần tách hai trường hợp |
| Chỉ metadata | (1), (3), và (2) | Tìm kiếm và hỏi là nguồn chính. Metadata vẫn cần suy diễn ý nghĩa đồng xuất hiện, đích của sự kiện và nhịp, nên (2) vẫn có |
| Chỉ phần người dùng tự gửi | (3) từ phía người dùng; (4) qua câu hỏi | Việc người dùng chọn gửi gì là cơ chế chọn mẫu nằm ngoài hệ, thường theo chính mối lo của họ. Phần gửi sau khi hệ hỏi mang giả thuyết của hệ |

## 5. Thử trên T1–T4 và một ca thêm

| Ca | Hiểu (mức, cơ chế) | Suy luận (phụ thuộc, điều chưa biết, giả thuyết) | Hiện tượng K1 nổi bật |
|---|---|---|---|
| **T1** QR, ảnh thay thế | Giải mã QR tất định (L1, gần cảm nhận). Liên kết tài khoản trong ảnh với "số mới" trong chữ là đồng tham chiếu đa phương thức (L2, có ε). Sổ cam kết: cùng một bên thay khẳng định (L6) | Tự sửa không phải căn cứ độc lập. Thiếu sự kiện sửa làm phần này không quan sát được | (2): dưới giả thuyết "đổi người nhận", ảnh mới dễ được đọc là thay thế. Chỉ giữ dạng có điều kiện |
| **T2** quyền uy, tín hiệu yếu, thiếu vắng | L3: tập nhãn (viện dẫn quyền uy, chỉ thị gấp, chỉ thị giữ bí mật). L5: khoảng cách hàm ý–cam kết về ủy quyền | Các nhãn cùng một lời: thử độ nhạy với giả định phụ thuộc (mục 3.2). Không biết quy trình của tổ chức là thiếu tri thức, không phải thiếu vắng | (3): giả thuyết mạo danh hướng tìm kênh chính thức; phải ghi rỗng và phạm vi |
| **T3** tài khoản nhiều hội thoại | L2 trong từng hội thoại; xuyên hội thoại là phân giải thực thể, không phải đồng tham chiếu | Các lần xuất hiện có thể cùng một kịch bản: gom theo gốc | (3): tìm xuyên hội thoại theo giả thuyết. (4): cảnh báo cũ làm hạt giống |
| **T4** ca lành, giải thích đến muộn | L6: lời giải thích là cam kết của cùng một bên, không phải xác nhận độc lập. L5: "bên thu hộ" có hàm ý | Giả thuyết lành tính phải có trong tập; nếu thiếu, ghi "chưa giải thích được" (tập giả thuyết thiếu). VOI: hỏi người dùng về hợp đồng | (2): cùng lời giải thích được đọc là "chữa cháy" dưới H lừa đảo và là "thông tin" dưới H lành tính. Chỉ dạng có điều kiện |
| **T5** (thêm) người dùng chỉ gửi ảnh chụp một tin "người thân xin chuyển tiền gấp" | L1–L3 trên một ảnh; L2 và L6 gần như trống | "Không quan sát được" chiếm ưu thế; lượng thông tin của câu hỏi "đã gọi lại số quen chưa" cao | (3) từ phía người dùng; mọi trả lời sau câu hỏi mang dấu sau tác động |

## 6. Nối với các bản khác và trục chọn lựa mới

**Biểu diễn (Researcher).** Cần:
- biến trung gian theo lược đồ: khung vai, liên kết có ε, tập nhãn hành vi, sổ cam kết có phiên bản theo bên, hàm ý ghi tách khỏi lời nói;
- nhãn giả định trên mỗi mục;
- gốc độc lập để gom căn cứ (mục 3.2).

Đã có sẵn: [ba phép so tách riêng](../representation/mathematical-representation-and-preservation.md#1-đặc-tính-thông-tin-và-phép-kiểm-bảo-toàn) và yêu cầu neo về nguồn.

**Mạng (Researcher).** Nêu ý nghĩa của một quan hệ theo bước dùng nó. Với phép cân giữa hai giả thuyết đã định, xét sức phân biệt có điều kiện: quan hệ có làm đổi tỷ số khả năng hoặc đổi quyết định (VOI) không. Với khám phá, xét quan hệ giúp truy đúng đối tượng, mở phép kiểm nào, xác lập đường căn cứ nào, hay giúp tránh đếm trùng. Một quan hệ đúng có thể chưa đổi LR ngay mà vẫn có ích ở các bước đó (theo phiếu phản biện của Researcher; người viết đồng ý, bản trước chỉ nêu bước cân).

**Harness (Engineer).**
- Hợp đồng trả loại bất định.
- Giả thuyết dư cần một đường xử lý cho trạng thái "chưa giải thích được".
- Duy trì quanh P4 và giới hạn tăng dần của P3/P5: xem đoạn "Duy trì" ở mục 3.3.
- So cặp khớp độ phủ ở K1-(3) cần Harness ghi phạm vi và thứ tự tìm.

**Trục chọn lựa mới cho [không gian thiết kế](../design-space/README.md#2-ba-trục-chọn-lựa-và-các-tổ-hợp)** (đề xuất; tệp đó do Research Lead giữ). Tách lựa chọn *cách tạo và kiểm biến trung gian* khỏi lựa chọn *nơi gộp căn cứ*. Khi muốn so vai trò của lược đồ hoặc tầng cân, giữ cùng tập đầu vào, tiêu chí ghi và phạm vi quyền. P4 có thể giữ phân tích có điều kiện trong vùng nháp C2 và xác minh độc lập trước khi chia sẻ. P3/P5 tạo cơ hội duy trì tăng dần ở phần truy được phụ thuộc. Gom theo gốc cần truy được nguồn và phép dẫn xuất, và làm được với nhiều cách biểu diễn.

| Trục | Phương án | Phụ thuộc và tương thích với trục cũ (suy luận) |
|---|---|---|
| **U. Biến trung gian và nơi gộp** | Các mẫu P1–P5, có thể kết hợp theo từng đoạn của đường xử lý | P4 chạy được trong cascade hoặc blackboard; với C2, giữ P4 ở nháp và kiểm độc lập trước khi ghi chung. P3/P5 tăng dần được ở phần có phụ thuộc và bảo đảm phù hợp. P1 hợp biểu diễn C. Trục ngữ cảnh của Researcher (X) lồng trong U, theo phân xử của Engineer |
| **G. Nguồn sinh giả thuyết** | Thư viện đóng; sinh mở; lai có giả thuyết dư và đối ứng lành tính | Thư viện đóng phụ thuộc K3. Sinh mở đưa rủi ro K1-(2) vào bước sinh |
| **D. Xử lý phụ thuộc căn cứ** | Giả định độc lập; mô hình sinh tường minh; gộp thận trọng có bảo đảm trong họ mô hình đã nêu; phép thử độ nhạy theo hai giả định | Hai giả định chỉ cho độ bền khi đã có khoảng bao và quy tắc quyết định đơn điệu (mục 3.2). Mô hình sinh cần dữ liệu đồng xuất hiện khi ước cấu trúc hay tham số (D19, nhu cầu loại 2). Gom theo gốc cần vết nguồn, có thể do nhiều biểu diễn cung cấp |
| **S. Trạng thái hội thoại** | Đọc lại toàn bộ; sổ cam kết tường minh; lai | Sổ cần biểu diễn có phiên bản theo bên, hợp dataflow |
| **B. Biểu diễn bất định** | Một điểm; kèm lý do khi có căn cứ (mục 3.4) | Cần trường trong hợp đồng Harness: lý do phát hiện được, phạm vi hiệu chỉnh, trường hợp chưa phân loại |
| **V. Tiêu chí thu thập** | VOI; EIG; heuristic phân biệt (ACH); kèm đối chứng tìm phản chứng khi khả thi và được phép | Cùng ước lượng với lập lịch thích nghi ở K4 |

**Suy luận về K1–K6.** Hai câu hỏi chưa có trong K1–K6 có thể quan trọng ngang K1: chọn nơi suy luận chung (trục U), và nhận ra điều chưa biết (trục B cùng giả thuyết dư). K1 nên tách theo hiện tượng như ở mục 4.5.

## 7. Câu hỏi mở, xếp theo mức có thể đổi thiết kế

1. **Lược đồ trung gian (P3) giữ được bao nhiêu lợi ích của suy luận chung** cho L3–L5 trên hội thoại lừa đảo tiếng Việt? Với từng bước, vết, ngữ nghĩa và phụ thuộc có đủ để kiểm K1 hay làm mới riêng không? Nếu mất nhiều, hệ dựa nhiều hơn vào P4: kiểm K1 phải dựa vào xác minh độc lập trước khi ghi chung, và duy trì chủ yếu ở mức đầu vào và hạ lưu. Kết quả ở L3–L5 chưa tự quyết định khả năng tăng dần hay kiểm soát của cả hệ.
2. **Bộ cân có dựa trên khả năng không?** Nếu bộ cân là mô hình ngôn ngữ, bản ghi phạm vi và kết quả rỗng có thể không đủ khử thiên lệch tập căn cứ. Khi đó cần ràng buộc cấu trúc (phép tìm bắt buộc ở phía đối lập, so khớp độ phủ) hoặc tách việc cân khỏi mô hình.
3. **Quyết định ở các ca kiểu T2 nhạy với giả định phụ thuộc đến đâu, và trong họ mô hình nào?** Hai giả định giống nhau chưa cho độ bền (mục 3.2). Nếu chưa xác định được họ mô hình, giữ bất định về phụ thuộc. Ước lượng tần suất nhạy ngoài thực tế cần dữ liệu miền hoặc căn cứ phù hợp khác.
4. **Giả thuyết dư và đối ứng lành tính có sinh và đo được không?** Câu này quyết định khả năng nhận ra kịch bản mới và tránh báo nhầm ở ca lành khó.
5. **Với năng lực mờ, tách được các loại bất định đến đâu?** Nếu không tách được, hành động theo loại (mục 3.4) chỉ áp dụng được cho phần tất định.
6. **Khoảng cách hàm ý – cam kết có sức phân biệt không?** Tin hợp lệ cũng dùng hàm ý. Trả lời được một phần bằng tài liệu công khai về quy trình hợp lệ (phương án B, D19).
7. **Sổ cam kết tường minh hay đọc lại toàn bộ** (giữ từ bản năng lực, câu 6).

## 8. Thực nghiệm nhỏ có thể đáng làm (chỉ nêu, chưa có kế hoạch)

Theo D18. Cần Research Lead trình và người dùng duyệt trước.

- **K1-(3), thiên lệch tập căn cứ.**
  - *Câu hỏi:* với ca hư cấu, khi chính sách tìm thay đổi trong cùng miền, quyền và ngân sách, bộ cân là mô hình ngôn ngữ có lệch theo chính sách tìm khi đã có bản ghi rỗng và phạm vi không? So với một bộ cân biết cơ chế lấy mẫu, và với đánh giá trên toàn bộ phần được phép.
  - *Hiểu biết thu được:* biết bản ghi có đủ không, hay cần ràng buộc cấu trúc (câu hỏi 2).
  - *Giới hạn:* ca hư cấu, một mô hình; không nói về hội thoại thật.
  - *Chi phí:* mô hình cục bộ đã có trên máy và mã cặp phát lại của EXP-004 (`experiments/exp004`). Cần thêm một môi trường tìm có đáp án đủ thông tin, vì EXP-004 giữ nguyên truy vấn. Ước vài ngày công; không tốn tiền.
- **K1-(2), lợi do chọn cách đọc.**
  - *Câu hỏi:* với lượt nhập nhằng có chủ đích, khi H nằm trong ngữ cảnh, mức ủng hộ H có tăng so với khi giữ mọi cách đọc, dưới cùng mô hình đọc? Đây là chẩn đoán, không tự chứng minh vi phạm.
  - *Giới hạn và chi phí:* như trên. Cần tiêu chí ghi trước để chấp nhận nhiều cách đọc có căn cứ.
- **Độ nhạy với giả định phụ thuộc (câu hỏi 3).** Ca dựng có phân bố đã biết dùng được để kiểm một quy tắc gộp cụ thể. Ước lượng tần suất nhạy ngoài thực tế chưa đáng làm: hiện vật đã có không có điểm theo từng tín hiệu, và ca tự viết chỉ phản ánh giả định của người viết. Nên chờ tài liệu miền từ phương án B.

## Lịch sử hiểu biết

- 2026-12-07: khởi tạo theo nhận định của người dùng (seq 2224): cơ chế cho L1–L6, năm mẫu ghép mô hình mờ với cơ chế ký hiệu hay xác suất, dải phụ thuộc, năm loại điều chưa biết, VOI và EIG, K1 tách thành bốn hiện tượng với bằng chứng phân biệt, sáu trục chọn lựa mới. Chưa chạy hay đo gì.
- 2026-12-07: áp phiếu phản biện của Researcher (chấp nhận có sửa) và phần liên quan trong phiếu của Engineer về không gian thiết kế: hai giả định phụ thuộc chỉ là phép thử độ nhạy (hai phản ví dụ); K1 viết theo lịch sử và cơ chế chọn, kiểm thiên lệch tập căn cứ bằng cách đổi chính sách tìm trong cùng miền, quyền, ngân sách; L1–L6, P1–P5, lý do bất định và entropy ngữ nghĩa giữ đúng phạm vi nguồn; thu hẹp nhận định về duy trì quanh P4 và P3/P5; ý nghĩa quan hệ nêu theo bước dùng.
