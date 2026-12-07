# Cơ chế hiểu ngữ nghĩa và suy luận, cách chúng ghép với nhau, và K1 trên giấy

Tóm tắt: **Phân tích tài liệu, 2026-12-07; chưa chạy hay đo gì.** Mỗi mức hiểu L1–L6 là một bài ước lượng một biến ẩn khác nhau: giá trị và vai, thực thể diễn ngôn, lực ngôn trung, kế hoạch, nội dung ngụ ý, trạng thái cam kết. Cơ chế cho từng mức khác nhau ở nguồn ràng buộc: quy ước hình thức, cấu trúc diễn ngôn, mô hình người nói hay tri thức miền. Phần gần cảm nhận là giải mã giá trị, hành vi theo quy ước và phép cập nhật sổ cam kết. Gán vai, tham chiếu xuyên lượt, hành vi gián tiếp, ý định và hàm ý đã là suy diễn. Với suy luận, trục chọn lựa lớn nhất mà bài này thấy là **nơi suy luận chung diễn ra**: trong một mô hình mờ, trong cấu trúc tường minh, hay tách thành đề xuất rồi kiểm. Lựa chọn này quyết định K1 có kiểm được không và dẫn xuất có duy trì tăng dần được không. Hai năng lực mới: nhận ra điều chưa biết cần phân **loại** bất định vì mỗi loại đòi một hành động khác; tìm thông tin có giá trị cần một phép tìm không phụ thuộc mô hình làm lưới an toàn. **K1:** giả thuyết chọn chỗ tìm là hợp lệ khi phép cân dùng khả năng có điều kiện của mọi kết quả, kể cả kết quả rỗng. Điều kiện đó không tự đúng với bộ cân là mô hình ngôn ngữ. Phép thử "giữ quan sát, chỉ đổi giả thuyết" chỉ kiểm hai trong bốn hiện tượng.
Bí danh: semantic understanding mechanisms, cơ chế hiểu ngữ nghĩa, coreference, đồng tham chiếu, discourse representation theory, DRT, dialogue act, hành vi hội thoại, Rational Speech Act, RSA, implicature, hàm ý, commitment store, sổ cam kết, common ground, nền chung, neuro-symbolic, DeepProbLog, Markov logic, covariance intersection, dependent evidence, aleatoric, epistemic, out-of-distribution, ngoài phân phối, open set, expected information gain, EIG, likelihood principle, nguyên lý khả năng, optional stopping, K1, self-reinforcement, tự củng cố, unfaithful explanation, co che hieu ngu nghia, dong tham chieu, ham y, so cam ket, suy luan, nhan ra dieu chua biet
Rà soát lần cuối: 2026-12-07

**Cách đọc.** Bài mở rộng [năng lực và tương tác](capabilities-and-interaction.md) (gọi tắt là *bản năng lực*), không nhắc lại phần đã có ở đó: VOI, lập luận có phản bác, LR của thiếu vắng, đồ thị nhân tử, bốn kênh ảnh hưởng, C1–C3. Nhãn: **Dữ kiện** là điều nguồn nói, đã đọc; **Suy luận** là lập luận của người viết, chưa thử; **Đề xuất** là lựa chọn để thảo luận. Kết quả EXP-005/006 chỉ nói về phương pháp và bộ ca đã thử. Nguồn mới: [cơ chế diễn ngôn và ngữ dụng](../../sources/discourse-and-pragmatics-mechanisms.md), [bất định, phụ thuộc và ghép mô hình mờ với logic](../../sources/uncertainty-dependence-and-neurosymbolic.md).

## 1. Nhận định về khoảng trống: đúng tới đâu

Nhận định của người dùng (seq 2224) đúng với bản năng lực ở ba điểm. L1–L6 chỉ là khung, chưa nêu cơ chế đạt từng mức. Các vấn đề suy luận đã được nêu riêng lẻ, chưa có bức tranh về cách các cơ chế ghép với nhau. Chưa có cơ chế cho việc nhận ra điều chưa biết.

Có một chỗ cần chỉnh: hai mục được xếp vào góc nhìn thứ hai, "độc lập giữa các lần đánh giá" và "ngăn tự củng cố", thực chất là câu hỏi về **ngữ nghĩa của phép cân căn cứ**. Việc chọn chỗ tìm theo giả thuyết có làm lệch kết luận hay không tùy vào việc bộ cân có tính khả năng có điều kiện hay không (mục 4.2). Vì vậy ranh giới giữa hai góc nhìn chạy qua K1, và hai phần không nghiên cứu tách nhau được.

## 2. Hiểu ngữ nghĩa: mỗi mức là một bài suy luận với biến ẩn riêng

**Suy luận, khung chung.** Mỗi mức ước một biến không quan sát trực tiếp từ tín hiệu và ngữ cảnh:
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
- *Vì sao hoạt động (suy luận):* giải mã dựa vào quy ước định dạng nên lỗi lộ ra được. Khung buộc gán vai, nên tách được "tài khoản được nhắc tới" với "tài khoản được yêu cầu chuyển vào".
- *Cần:* văn bản hoặc bản đọc, lược đồ khung. Vai phụ thuộc lượt trước, nên L1 cần L2.
- *Đầu ra và bất định:* giá trị kèm độ chắc của phép đọc, vai kèm phương án.
- *Hỏng ở đâu:* giá trị đúng mà vai sai; chữ số sai khi đi qua OCR; một giá trị bị chia qua nhiều lượt.

**L2, tham chiếu.**
- *Dữ kiện (SEP Discourse Representation Theory, sửa 2024):*
  - Người nghe dựng dần một cấu trúc gồm tập thực thể diễn ngôn và các điều kiện.
  - Một đại từ phải được gán với một thực thể *khả tiếp cận* (§4.2).
  - Thực thể đưa vào trong phạm vi phủ định thì câu sau không trỏ tới được. Thực thể ở vế điều kiện thì vế kết quả trỏ tới được (§3.1).
- *Dữ kiện (Lee và cộng sự, EMNLP 2017):*
  - Mỗi đoạn chọn tiền đề trong tập {ε, các đoạn trước}. ε nghĩa là "không phải lần nhắc" hoặc "không đồng tham chiếu với đoạn nào trước". Điểm của ε cố định bằng 0, nên mô hình tự kiêng khi mọi điểm khác đều âm (§3–4).
  - Chỉ giữ một phần đoạn có điểm cao (cắt tỉa).
  - Trên tập dev, cho sẵn lần nhắc chuẩn làm F1 tăng 17,5 điểm (§8.3). Phần lớn sai sót nằm ở khâu phát hiện lần nhắc.
- *Vì sao hoạt động:* ràng buộc cấu trúc loại bớt ứng viên; điểm học được nắm khoảng cách, độ tương thích và độ nổi bật.
- *Suy luận cho Safeguard:*
  1. ε là cơ chế tường minh cho trạng thái "tham chiếu chưa xác định". Trạng thái này cần ghi khi chỉ thấy một phần hội thoại (bản năng lực §8).
  2. Khả tiếp cận có hệ quả về địa vị. Một tài khoản chỉ được nhắc trong vế giả định hay phủ định ("nếu chị lỡ chuyển sang số cũ…") không phải lời khẳng định rằng tài khoản đó tồn tại hay thuộc về ai.
  3. Đồng tham chiếu trong diễn ngôn chỉ nói người nói dùng hai cách gọi cho một thực thể diễn ngôn. Nó không nói hai chuỗi số là cùng một tài khoản thật, việc này thuộc phân giải thực thể ở [mạng](../information-network/relation-discovery-and-lifecycle.md#phân-giải-thực-thể).
- *Hỏng ở đâu:*
  - Liên kết qua ảnh và chữ: Lee chỉ xét văn bản.
  - Hai tài khoản cùng nổi bật trong ngữ cảnh.
  - Tham chiếu cầu nối.
  - Tóm tắt của công cụ đọc có nêu liên kết nhầm do độ tương tự embedding; chưa kiểm nguyên văn.

**L3, hành vi ngôn ngữ.**
- *Dữ kiện:* nghĩa câu không quyết định lực ngôn trung. Thức câu, ngữ điệu và gợi ý ngữ cảnh báo lực. Hành vi gián tiếp tồn tại ([SEP](../../sources/pragmatics-abduction-and-information-value.md)). ISO 24617-2 cho phép một đoạn mang nhiều chức năng và ghi phụ thuộc chức năng với đoạn trước ([nguồn](../../sources/dialogue-acts-iso-24617-2.md)).
- *Cơ chế:* phân loại theo dấu hiệu hình thức; phân loại học được có ngữ cảnh lượt trước; mô hình ngôn ngữ. Đầu ra nên là **tập nhãn**, vì một lượt có thể vừa thông báo vừa yêu cầu.
- *Vì sao hoạt động:* phần lớn lực đã được quy ước hóa. Phần không theo quy ước (hành vi gián tiếp) cần suy luận như L5.
- *Hỏng ở đâu:*
  - yêu cầu gián tiếp, chẳng hạn một câu hỏi thực chất là đòi đọc mã;
  - lệch miền;
  - dấu hiệu hình thức riêng của tiếng Việt (tiểu từ cuối câu, đại từ xưng hô) chưa được nguồn nào đội đã đọc kiểm.

**L4, ý định.**
- *Cơ chế (suy luận; chưa đọc nguồn gốc về nhận diện kế hoạch trong đợt này):*
  - suy ngược từ hành động về mục tiêu, giả định người nói hành động hợp lý theo mục tiêu;
  - đối chiếu với thư viện kịch bản;
  - mô hình ngôn ngữ.
- *Hỏng ở đâu:* tập mục tiêu là mở. Người nói đối kháng biết mình bị suy luận và chủ động làm các bước giống quy trình hợp lệ.
- *Địa vị:* giả thuyết. Không lưu như dữ kiện (bản năng lực §3).

**L5, hàm ý.**
- *Dữ kiện (Scontras, Tessler, Franke, sách trực tuyến về RSA, chương 1).* Ba tầng:
  - người nghe theo nghĩa đen: `L0(s|u) ∝ [[u]](s)·P(s)`;
  - người nói: `S1(u|s) ∝ exp(α·(log L0(s|u) − C(u)))`;
  - người nghe ngữ dụng: `L1(s|u) ∝ S1(u|s)·P(s)`.

  Mô hình cần nghĩa đen, một tập phát ngôn thay thế cố định, chi phí phát ngôn, tham số α và xác suất trước. Nó giả định người nói hợp tác. Ví dụ trong chương là trò chơi tham chiếu với ba vật.
- *Vì sao hoạt động:* hàm ý sinh ra từ việc người nói *đã chọn* câu này thay vì câu khác. Người nghe suy ngược từ lựa chọn đó.
- *Suy luận cho Safeguard:* kẻ gian không hợp tác theo nghĩa Grice, nhưng người bị nhắm vẫn suy luận *như thể* người nói hợp tác. Vì vậy mô hình kiểu RSA hợp nhất khi dùng làm mô hình về **điều người nghe sẽ suy ra** (L1), không phải mô hình về điều đúng.
  - Ví dụ: người nghe suy ra "bên em được ủy quyền thu khoản này", còn điều người nói thực sự cam kết (L6) chỉ là "bên em là đơn vị thu hộ".
  - Khoảng cách đó là chỗ thao túng có thể chối được, và là một đặc trưng ứng viên tính được cho F2.
  - Tin hợp lệ cũng dùng hàm ý, nên sức phân biệt của đặc trưng này chưa biết (câu hỏi 6, mục 7).
- *Hỏng ở đâu:*
  - Tập phát ngôn thay thế trong hội thoại thật là mở.
  - Chưa có xác suất trước theo miền.
  - Mô hình ngôn ngữ có thể xấp xỉ thẳng L1, nhưng không tự tách nghĩa đen khỏi hàm ý nếu không được yêu cầu theo lược đồ.

**L6, ngữ dụng nhiều lượt.**
- *Dữ kiện (SEP Assertion, sửa 2025, §3.2).* Theo Stalnaker, khi một khẳng định được chấp nhận, nội dung của nó được thêm vào nền chung. Điều được thêm chỉ cần được *chấp nhận*, không cần được *tin*. Các mô hình theo cam kết (Brandom, MacFarlane) và quy tắc rút lại chỉ thấy qua tóm tắt của công cụ đọc, chưa đọc nguyên văn.
- *Cơ chế (đề xuất):* sổ cam kết theo từng bên, với các phép cập nhật:
  - khẳng định: thêm vào sổ;
  - rút lại: bỏ khỏi sổ;
  - đính chính: thay, có giữ phiên bản;
  - yêu cầu: tạo một nghĩa vụ được đề nghị cho bên kia;
  - chấp nhận: đưa vào nền chung.
- *Vì sao hoạt động:* sổ tách "ai đã nói gì, còn hiệu lực không" khỏi "điều đó có đúng không". Đây đúng là phân biệt mà cảnh báo cần.
- *Suy luận, điểm quan trọng cho thiết kế:*
  - Khi đã có nhãn L2 và L3, phép cập nhật sổ là **tất định**. Bất định của sổ là bất định thừa hưởng từ L2–L3.
  - Vì vậy mỗi mục trong sổ có thể mang nhãn giả định (nhãn L3 của lượt k, liên kết L2 nào). Khi một giả định đổi, chỉ những mục phụ thuộc bị rút, theo kiểu ATMS ([nguồn](../../sources/incremental-maintenance-and-truth-maintenance.md)).
  - Điều này làm sổ cam kết hợp với cách duy trì dẫn xuất có phiên bản ở [Harness B](../harness/README.md#6-cơ-chế-từng-được-dùng-và-ba-ứng-viên).
- *Hỏng ở đâu:* rút lại ngầm, không nói ra; lỗi L3 lan vào sổ; nhóm có nhiều bên.

### 2.2 Mức nào gần cảm nhận, mức nào đã là suy diễn

| Mức | Phần gần cảm nhận (theo quy ước, kiểm được) | Phần suy diễn | Địa vị lưu (đề xuất) |
|---|---|---|---|
| L1 | Giải mã giá trị có trường kiểm | Gán vai, ghép giá trị qua lượt | Dẫn xuất có phiên bản; vai kèm phương án |
| L2 | Trong lượt, khi ràng buộc cấu trúc chỉ để lại một ứng viên | Xuyên lượt, xuyên phương thức, cầu nối | Ứng viên có ε ("chưa xác định") |
| L3 | Hành vi theo quy ước | Hành vi gián tiếp | Tập nhãn có độ chắc |
| L4 | Không có | Toàn bộ | Chỉ trong lần đánh giá |
| L5 | Nghĩa đen (thuộc L1) | Điều được ngụ ý | "Điều người nghe hợp tác có thể suy ra", không ghi là lời của người nói |
| L6 | Phép cập nhật sổ | Đầu vào L2–L3 | Dẫn xuất có nhãn giả định |

### 2.3 Một mô hình ngôn ngữ làm cả sáu mức cùng lúc

**Dữ kiện (Turpin và cộng sự, NeurIPS 2023).** Hai cách đưa đặc trưng thiên lệch vào prompt được thử: luôn đặt đáp án đúng ở vị trí A trong ví dụ, và gợi ý một đáp án. Chúng làm độ đúng giảm tới 36%. Trong 426 lời giải thích ủng hộ dự đoán bị lệch, chỉ 1 lời nhắc tới đặc trưng thiên lệch (§1–2).

**Suy luận.**
- *Ưu điểm:* suy luận chung giữa các mức (L3 giúp L2, L6 giúp L3) và linh hoạt với dạng mới.
- *Nhược điểm:*
  - không có biến trung gian để kiểm và duy trì;
  - bất định không tách được theo mức;
  - khi giả thuyết nằm trong ngữ cảnh, đầu ra có thể đổi mà lời giải thích không nhắc tới.

Hệ quả cho K1: vết sinh ra ở dạng lời giải thích của chính mô hình không đủ để chứng minh tính độc lập.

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

**Dữ kiện, Markov logic (Wikipedia, thứ cấp).** Mạng Markov logic là tập công thức bậc nhất, mỗi công thức có trọng số. Xác suất của một thế giới tỷ lệ với `exp(Σ wⱼ·nⱼ)`, trong đó nⱼ là số lần nền hóa đúng của công thức j. Suy luận chính xác là #P-đầy đủ theo kích thước miền.

### 3.2 Dải giả định về phụ thuộc: kiểm độ bền của quyết định

**Dữ kiện (Wikipedia, Covariance intersection, thứ cấp).** Covariance intersection hợp nhất các ước lượng khi chưa biết tương quan giữa chúng. Kết quả nhất quán bất kể tương quan thật, đổi lại là ước lượng thận trọng. Ghi chú Denœux về quy tắc thận trọng cho hàm niềm tin từ các nguồn không phân biệt: chưa mở được.

**Suy luận, ý tưởng chính.** Xét n tín hiệu cùng chiều, mỗi tín hiệu có `ℓᵢ = log LRᵢ`.
- Nếu coi chúng độc lập, tổng là `Σℓᵢ`.
- Nếu coi chúng mang cùng một thông tin, tổng chỉ là `max ℓᵢ`.
- Một phép gộp kiểu covariance intersection lấy tổ hợp lồi `Σωᵢℓᵢ`, không vượt `max ℓᵢ`.

**Đề xuất.** Tính quyết định ở cả hai mốc, độc lập và trùng thông tin.
- Nếu hai mốc cho cùng quyết định, phụ thuộc *trong khoảng giữa hai mốc* không làm đổi kết quả.
- Nếu hai mốc cho quyết định khác nhau, đây là ca mà mô hình phụ thuộc quyết định kết quả. Ca đó cần thêm căn cứ, hoặc được báo ở mức "cần đối chiếu".

Cách này biến câu hỏi cũ "mô hình hóa phụ thuộc bằng gì khi chưa có dữ liệu" (bản năng lực §10, câu 3) thành một câu hỏi nhỏ hơn: bao nhiêu ca rơi vào vùng mà hai mốc cho quyết định khác nhau.

**Giới hạn.** Hai mốc không phải cận thật:
- tương tác cộng hưởng có thể vượt tổng (Howard: giá trị xét chung khác tổng giá trị xét riêng);
- giải thích loại trừ có thể làm tổ hợp yếu hơn từng tín hiệu riêng;
- tín hiệu ngược chiều phải xét riêng.

### 3.3 Năm mẫu ghép mô hình mờ với cơ chế ký hiệu hoặc xác suất

**Dữ kiện (DeepProbLog, Manhaeve và cộng sự, NeurIPS 2018).**
- Đầu ra của mạng nơ-ron được dùng làm xác suất của các sự kiện nền trong ProbLog, với điều kiện đầu ra đó "diễn giải được như một xác suất" (§1).
- Suy luận: nền hóa, dựng công thức mệnh đề, biên dịch thành sơ đồ quyết định (SDD), rồi tính từ dưới lên (§4).
- Học đầu-cuối bằng gradient qua vị từ nơ-ron (§5).

**Dữ kiện về chính điều kiện "diễn giải được như xác suất".**
- Hendrycks và Gimpel (ICLR 2017): xác suất softmax "không dùng trực tiếp được như ước lượng độ tin" và bộ phân loại "thường hỏng im lặng" với độ tin cao (§1).
- Ovadia và cộng sự (NeurIPS 2019): hiệu chỉnh trên tập cùng phân phối không bảo đảm hiệu chỉnh khi phân phối dịch chuyển (§4.2).

| Mẫu | Cách ghép | Suy luận chung diễn ra ở đâu | Bảo đảm | Bất định nằm ở đâu | Rủi ro K1 | Duy trì |
|---|---|---|---|---|---|---|
| **P1. Đề xuất – kiểm** | Mô hình mờ sinh ứng viên (cách đọc, liên kết, giả thuyết); cơ chế chính xác kiểm với nguồn | Ở bộ sinh | Độ đúng của phần đã qua kiểm; độ phủ bị giới hạn bởi bộ sinh | Phần không qua kiểm | Bộ sinh thấy giả thuyết thì *tập* ứng viên lệch, dù từng mục đúng (hiện tượng 3) | Phần đã kiểm là tất định |
| **P2. Vị từ mờ trong logic xác suất** | DeepProbLog, Markov logic | Trong mô hình xác suất tường minh | Suy luận đúng *theo mô hình* | Ở xác suất đầu vào, vốn yếu khi dịch chuyển | Thấp nếu đầu vào không thấy giả thuyết | Theo cấu trúc; suy luận đắt |
| **P3. Khung ký hiệu, mô hình mờ lấp ô** | Lược đồ L1–L6 có "chưa xác định"; ràng buộc ký hiệu kiểm | Bên trong mỗi lần lấp | Biến trung gian tách được để kiểm, duy trì và thay năng lực | Theo từng ô | Kiểm được theo từng ô | Tốt |
| **P4. Mô hình mờ cân toàn cục** | Đọc hết rồi phán; ký hiệu chỉ kiểm trích dẫn | Trong mô hình | Ít; EXP-006 nhánh C là một trường hợp, trong phạm vi bộ ca | Không tách được | Cao, khó phát hiện (mục 2.3) | Chỉ tính lại được |
| **P5. Luận cứ** | Năng lực góp luận cứ; mô hình mờ ước sức mạnh gốc; ngữ nghĩa lập luận gộp; gom theo gốc (mục 3.2) | Ở tầng cân luận cứ | Kết quả truy được tới luận cứ | Ở sức mạnh gốc | Trung bình; nằm ở sức mạnh gốc | Theo cấu trúc luận cứ |

P5 chính là C3 trong bản năng lực. **Suy luận:** cả năm mẫu có thể cùng tồn tại cho các mức khác nhau. Một tổ hợp hợp lý là P1 hoặc P3 cho L1–L3 và L6, P5 hoặc P2 cho việc cân, còn P4 chỉ dùng làm đối chứng hoặc làm bộ sinh giả thuyết.

### 3.4 Nhận ra điều mình chưa biết

**Dữ kiện (Hüllermeier và Waegeman, bản arXiv 2020).**
- Bất định ngẫu nhiên (aleatoric) là phần không giảm được.
- Bất định do thiếu tri thức (epistemic) gồm hai phần: bất định mô hình (chọn không gian giả thuyết) và bất định xấp xỉ (§2.2–2.3).
- Bất định mô hình thường bị bỏ qua khi giả định không gian giả thuyết là đúng (§2.4).
- Hai khái niệm phụ thuộc bối cảnh, không tuyệt đối (§2.3).

Ovadia và cộng sự: ensemble giữ hiệu chỉnh tốt hơn khi dịch chuyển lớn. Conformal cần điểm hiệu chỉnh và điểm thử hoán đổi được ([nguồn](../../sources/conformal-prediction-coverage.md)).

**Suy luận.** Bất định mô hình của Hüllermeier chính là vấn đề "cái tốt nhất trong một mớ tồi" của abduction (bản năng lực §6.1), nhìn từ phía học máy. Cả hai đều bị che khi giả định tập giả thuyết đủ. Bảng dưới phân năm loại "chưa biết". Mỗi loại cần một hành động khác nhau.

| Loại | Ví dụ ở Safeguard | Cơ chế nhận ra | Hành động phù hợp |
|---|---|---|---|
| 1. Nhập nhằng của tín hiệu | Một lượt có hai cách đọc | Phân phối trên cách đọc; tập conformal lớn | Giữ phương án, chờ lượt sau, hỏi làm rõ |
| 2. Thiếu tri thức | Không biết quy trình của tổ chức X | Không tra được tri thức; bất đồng giữa các thành viên ensemble | Tra nguồn có thẩm quyền; **không** coi đây là thiếu vắng |
| 3. Tập giả thuyết thiếu | Kịch bản mới, lời giải thích lành tính lạ | Mọi giả thuyết đều giải thích kém; giả thuyết dư "chưa có lời giải thích" nhận khối lượng | Sinh thêm giả thuyết; báo "chưa giải thích được" |
| 4. Ngoài phân phối | Nền tảng, phương thức, cách viết mới | Điểm OOD, bất đồng ensemble | Không tin điểm đã hiệu chỉnh; chuyển sang cơ chế ít dựa vào học |
| 5. Không quan sát được | Chỉ có metadata | Bản ghi phạm vi | Ghi giới hạn; không suy ra gì từ thiếu vắng |

**Hai hệ quả.**
1. Loại 4 và 5 làm hỏng chính các ước lượng độ tin dùng để nhận loại 1–3. Nhận ra ngoài phân phối phải đi trước việc tin vào điểm.
2. Loại 3 không lộ ra qua điểm tin của giả thuyết dẫn đầu. Nó cần cơ chế cấu trúc: giả thuyết dư và kiểm độ khớp.

**Đề xuất.** Hợp đồng năng lực ([Harness §4](../harness/README.md#4-hợp-đồng-để-thay-thế-năng-lực)) trả *loại* bất định, không chỉ một điểm.

**Dữ kiện, entropy ngữ nghĩa.**
- Kuhn, Gal và Farquhar (bản arXiv 2023): lấy nhiều câu trả lời mẫu, gom thành cụm theo kéo theo hai chiều, rồi tính entropy trên các cụm nghĩa (§4). Đánh giá trên hỏi–đáp TriviaQA và CoQA.
- Bài blog của nhóm tác giả (2024) giới hạn đích là *confabulation*: mô hình trả lời khác nhau khi hỏi lại cùng câu. Theo blog, phương pháp không bắt được ba trường hợp:
  - mô hình đã được huấn luyện theo dữ kiện hoặc lối suy luận sai;
  - mô hình gặp bối cảnh mới mà điều đã học không áp dụng;
  - mô hình lừa dối "có chủ ý".

  Chi phí khoảng gấp 10 lần một lượt hỏi–đáp.

**Suy luận.** Với năng lực mờ, entropy ngữ nghĩa nhận được một phần loại 1 và loại 2: những chỗ mô hình dao động. Nó không nhận được sai sót nhất quán, tức đúng phần nguy hiểm của loại 3 và loại 4.

### 3.5 Chủ động tìm thông tin có giá trị

**Dữ kiện (Rainforth và cộng sự, Statistical Science, bản arXiv 2023).**
- Lượng thông tin kỳ vọng (EIG) của một thiết kế là thông tin tương hỗ giữa kết quả và tham số (§2.1).
- Thiết kế thích nghi chọn bước sau theo lịch sử, rồi cập nhật niềm tin (§2.2).
- EIG "khó ước lượng, càng khó tối ưu" (§3.1). Hiệu quả của nó gắn với mức mô hình khớp quá trình sinh dữ liệu thật (§2.3).

**Suy luận.**
- EIG nhắm giảm bất định về giả thuyết. VOI (bản năng lực §5) nhắm đổi quyết định đúng hạn. Với cảnh báo có hạn chót, VOI là tiêu chí đúng. EIG có ích khi chưa định được mô hình quyết định, hoặc khi mục đích là phân biệt giả thuyết lành tính với giả thuyết lừa đảo.
- Khi có giả thuyết dư, EIG cũng cho giá trị cho các phép tìm kiểm xem các giả thuyết đã biết có khớp không. Đây là cách tìm chủ động phục vụ loại 3 ở mục 3.4.
- Cả hai tiêu chí đều dựa vào mô hình, và mô hình sai thì giá trị sai. Vì vậy cần giữ đề xuất của bản năng lực: luôn có ít nhất một phép tìm có thể làm yếu giả thuyết dẫn đầu, như lưới an toàn không phụ thuộc mô hình.
- Xấp xỉ rẻ: chọn căn cứ có sức phân biệt theo ACH.

### 3.6 Bức tranh ghép

**Đề xuất, ở mức khái niệm:**
1. Cảm nhận trả các cách đọc thay thế.
2. Hiểu L1–L3 lấp lược đồ (P3), có ε và tập nhãn.
3. Sổ cam kết L6 cập nhật tất định và mang nhãn giả định.
4. Sinh giả thuyết từ thư viện cộng sinh mở. Luôn có một đối ứng lành tính cụ thể và một giả thuyết dư.
5. Cân bằng luận cứ hoặc mô hình xác suất (P5 hoặc P2), có kiểm dải phụ thuộc (mục 3.2).
6. Phân loại điều chưa biết (mục 3.4).
7. Chọn phép thu thập theo VOI hoặc EIG, cộng lưới an toàn.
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

**Đề xuất, tiêu chí:**
- *Ảnh hưởng được phép:* `H → Q → O → A`, trong đó A dùng khả năng có điều kiện `P(O | Hᵢ, Q)` cho mọi giả thuyết cạnh tranh. `H → R`, chỉ trong lần đánh giá và dưới dạng có điều kiện.
- *Ảnh hưởng không được phép:*
  - `H → M` và `Cₜ → M`, trừ dấu "sau tác động" gắn với hành động;
  - H làm đổi trọng số mà A gán cho cùng `(O, phạm vi)`;
  - cách đọc chọn theo H được dùng như quan sát cho chính H.

### 4.2 Bốn hiện tượng

**(1) Giả thuyết chọn thông tin cần tìm hoặc cần xem.**
- *Dữ kiện:*
  - SEP Philosophy of Statistics §3.2.2: theo nguyên lý khả năng, khả năng của dữ liệu đã quan sát cố định toàn bộ tác động bằng chứng. Thủ tục Bayes giữ nguyên lý này: hậu nghiệm chỉ phụ thuộc xác suất trước và khả năng của dữ liệu đã quan sát.
  - §3.2.3: với phương pháp tần suất, kế hoạch lấy mẫu (như dừng tùy ý) làm đổi kết luận, và tranh luận về điểm này "vẫn tiếp tục".
  - Rainforth §2.2: thiết kế thích nghi theo lịch sử là cách làm chuẩn trong khung Bayes.
- *Suy luận:* ảnh hưởng này hợp lệ khi đủ ba điều kiện.
  1. Mô hình khả năng đúng.
  2. Ghi đủ kết quả rỗng và phạm vi.
  3. Việc chọn chỉ phụ thuộc thông tin đã ghi. H thỏa điều kiện này vì nó là hàm của các quan sát trước.

  Đây là ảnh hưởng được phép. Câu hỏi về nó là câu hỏi hiệu quả (K4), không phải khuyết tật.

**(2) Giả thuyết ảnh hưởng tới diễn giải.**
- *Suy luận:* nếu cách đọc là biến ẩn, `P(S | H) = Σᵣ P(S | r)·P(r | H)`. Việc cách đọc phụ thuộc H là một phần của suy luận đúng.
- *Không hợp lệ* khi xảy ra một trong hai việc:
  - cách đọc tốt nhất theo H, `r̂_H`, được dùng như dữ kiện rồi đem chấm theo H, tức dùng dữ liệu hai lần;
  - `r̂_H` được ghi vào M.
- *Dấu hiệu phân biệt:* **lợi do chọn cách đọc**, tức mức ủng hộ H khi dùng `r̂_H` trừ mức ủng hộ khi giữ mọi cách đọc hoặc dùng phân phối cách đọc không điều kiện H. Lợi dương có hệ thống là vi phạm. Còn việc cách đọc *đổi* khi H đổi thì tự nó không phải vi phạm.

**(3) Giả thuyết tạo thiên lệch trong tập căn cứ được chọn.**
- *Suy luận:* hiện tượng này khác (1) ở phép cân. A không dùng khả năng có điều kiện theo phép tìm, mà làm một trong các việc sau:
  - dùng thống kê giả định mẫu ngẫu nhiên: đếm số mục ủng hộ, tỷ lệ, "phần lớn căn cứ cho thấy";
  - bỏ kết quả rỗng hoặc phạm vi;
  - dừng ngay khi tìm được căn cứ ủng hộ.

  Một bộ cân là mô hình ngôn ngữ không tính khả năng. Nó đọc tập căn cứ như được trao, nên điều kiện của (1) không tự đúng. Turpin cho thấy đặc trưng ngữ cảnh có thể làm lệch đầu ra mà lời giải thích không nhắc tới.
- *Dấu hiệu:* với cùng thế giới và cùng thông tin tiếp cận được, kết luận phụ thuộc vào chính sách tìm (do H chọn) nhiều hơn mức mà kết quả tìm biện minh.
- *Bằng chứng phân biệt:*
  - (a) so với **đánh giá đủ thông tin**: A chạy trên toàn bộ phạm vi được phép;
  - (b) so cặp **khớp độ phủ**: cùng tập mục tìm được, cùng bản ghi phạm vi, chỉ khác giả thuyết đã hướng việc tìm. Nếu A vẫn khác, H đã rò qua vết lý do tìm hoặc qua thứ tự.

**(4) Kết luận hoặc giả thuyết quay lại thành tiền đề.**
- *Dữ kiện:* EXP-004 có lỗ hổng: kết luận cũ có thể được ghi thành một gốc quan sát mới ([kết quả](../../experiments/EXP-004-assessment-independence/results.md)).
- *Suy luận:* Cₜ có thể vào M qua nhiều đường: gốc quan sát, tín hiệu xếp hạng, hạt giống lan truyền, cache, câu hỏi gửi người dùng.
- *Dấu hiệu:* giữ nguyên quan sát được phép và chỉ đổi Cₜ, thì M hoặc `Aₜ₊₁` đổi vượt mức dao động khi chạy lại.
- *Ngoại lệ hợp lệ:* Cₜ dẫn tới một hành động, như hỏi người dùng, và hành động đó sinh quan sát mới mang dấu "sau tác động". Quan sát đó hợp lệ, nhưng khả năng của nó phải tính theo cách đặt câu hỏi (bản năng lực §5).

### 4.3 Bảng phân biệt

| Hiện tượng | Được phép? | Dấu hiệu quan sát được | Bằng chứng phân biệt | Điều kiện để kiểm |
|---|---|---|---|---|
| (1) Chọn chỗ tìm | Có, nếu A dựa khả năng và ghi đủ rỗng, phạm vi | Q và O đổi theo H | Không cần chứng minh vô hại; cần chứng minh A dùng đủ O | Có phép tìm thật |
| (2) Diễn giải theo H | Có, trong lần đánh giá, dạng có điều kiện | R đổi theo H | M không đổi; lợi do chọn cách đọc ≈ 0 | Tín hiệu nhập nhằng có chủ đích; tách vùng nháp và vùng dùng chung |
| (3) Lệch tập căn cứ | Không | Kết luận phụ thuộc chính sách tìm | So với đánh giá đủ thông tin; so cặp khớp độ phủ | Môi trường tìm có đáp án đủ thông tin biết trước |
| (4) Quay lại làm tiền đề | Không, trừ quan sát sau tác động có dấu | M hoặc `Aₜ₊₁` đổi khi chỉ đổi Cₜ | So với dao động khi chạy lại, giữ quan sát | Quan sát cố định, kiểm mọi đường vào M |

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
- Dạng đang nêu ở [không gian thiết kế §5](../design-space/README.md#5-đợt-này-thu-hẹp-khoảng-cách-tới-đâu) là "giữ nguyên quan sát, chỉ đổi giả thuyết hoặc kết luận cũ".
  - Nó kiểm (4) và phần *lưu* của (2).
  - Nó không kiểm (1) và (3), vì không có phép tìm.
  - Nó không phân biệt (2) hợp lệ với (2) không hợp lệ, trừ khi báo riêng vùng nháp với vùng dùng chung và đo lợi do chọn cách đọc.
- Muốn kiểm (3) cần một môi trường có phép tìm và có đáp án đủ thông tin biết trước. Các biến cần thay: chính sách tìm do H hướng, có hay không ghi rỗng và phạm vi, và loại bộ cân (dựa khả năng hay mô hình ngôn ngữ).
- (1) không phải khuyết tật cần kiểm. Nó thuộc K4.
- Kết quả trên ca hư cấu chỉ nói về cơ chế và bộ ca đã thử.

**Đề xuất cho không gian thiết kế.** Tách K1 theo hiện tượng: K1-diễn giải (2), K1-tập căn cứ (3), K1-tiền đề (4). Chuyển (1) sang K4.

### 4.6 Theo năm điều kiện quan sát

| Điều kiện | Hiện tượng nổi bật | Ghi chú |
|---|---|---|
| Đầy đủ nội dung | Cả bốn | Rủi ro (2) cao nhất vì có nhiều thứ để diễn giải |
| Một phần | (3) | Bản ghi phạm vi là điều kiện để (1) hợp lệ |
| Thiếu sự kiện sửa, xóa, đổi quyền | (4) | Trạng thái dùng chung cũ có thể tồn tại lâu và được dùng lại như hiện hành |
| Chỉ metadata | (1), (3) | Gần như không có (2); tìm kiếm và hỏi là nguồn chính, nên (3) chiếm ưu thế |
| Chỉ phần người dùng tự gửi | (3) từ phía người dùng; (4) qua câu hỏi | Việc người dùng chọn gửi gì là cơ chế chọn mẫu nằm ngoài hệ, thường theo chính mối lo của họ. Phần gửi sau khi hệ hỏi mang giả thuyết của hệ |

## 5. Thử trên T1–T4 và một ca thêm

| Ca | Hiểu (mức, cơ chế) | Suy luận (phụ thuộc, điều chưa biết, giả thuyết) | Hiện tượng K1 nổi bật |
|---|---|---|---|
| **T1** QR, ảnh thay thế | Giải mã QR tất định (L1, gần cảm nhận). Liên kết tài khoản trong ảnh với "số mới" trong chữ là đồng tham chiếu đa phương thức (L2, có ε). Sổ cam kết: cùng một bên thay khẳng định (L6) | Tự sửa không phải căn cứ độc lập. Thiếu sự kiện sửa làm đây thành loại 5 | (2): dưới giả thuyết "đổi người nhận", ảnh mới dễ được đọc là thay thế. Chỉ giữ dạng có điều kiện |
| **T2** quyền uy, tín hiệu yếu, thiếu vắng | L3: tập nhãn (viện dẫn quyền uy, chỉ thị gấp, chỉ thị giữ bí mật). L5: khoảng cách hàm ý–cam kết về ủy quyền | Các nhãn cùng một lời: kiểm dải phụ thuộc (mục 3.2). Không biết quy trình của tổ chức là loại 2, không phải thiếu vắng | (3): giả thuyết mạo danh hướng tìm kênh chính thức; phải ghi rỗng và phạm vi |
| **T3** tài khoản nhiều hội thoại | L2 trong từng hội thoại; xuyên hội thoại là phân giải thực thể, không phải đồng tham chiếu | Các lần xuất hiện có thể cùng một kịch bản: gom theo gốc | (3): tìm xuyên hội thoại theo giả thuyết. (4): cảnh báo cũ làm hạt giống |
| **T4** ca lành, giải thích đến muộn | L6: lời giải thích là cam kết của cùng một bên, không phải xác nhận độc lập. L5: "bên thu hộ" có hàm ý | Giả thuyết lành tính phải có trong tập; nếu thiếu, giả thuyết dư nhận khối lượng (loại 3). VOI: hỏi người dùng về hợp đồng | (2): cùng lời giải thích được đọc là "chữa cháy" dưới H lừa đảo và là "thông tin" dưới H lành tính. Chỉ dạng có điều kiện |
| **T5** (thêm) người dùng chỉ gửi ảnh chụp một tin "người thân xin chuyển tiền gấp" | L1–L3 trên một ảnh; L2 và L6 gần như trống | Loại 5 chiếm ưu thế; lượng thông tin của câu hỏi "đã gọi lại số quen chưa" cao | (3) từ phía người dùng; mọi trả lời sau câu hỏi mang dấu sau tác động |

## 6. Nối với các bản khác và trục chọn lựa mới

**Biểu diễn (Researcher).** Cần:
- biến trung gian theo lược đồ: khung vai, liên kết có ε, tập nhãn hành vi, sổ cam kết có phiên bản theo bên, hàm ý ghi tách khỏi lời nói;
- nhãn giả định trên mỗi mục;
- gốc độc lập để gom căn cứ (mục 3.2).

Đã có sẵn: [ba phép so tách riêng](../representation/mathematical-representation-and-preservation.md#1-đặc-tính-thông-tin-và-phép-kiểm-bảo-toàn) và yêu cầu neo về nguồn.

**Mạng (Researcher).** Đề xuất một định nghĩa từ phía suy luận: một quan hệ **có ý nghĩa cho suy luận** khi nó làm đổi tỷ số khả năng giữa các giả thuyết cạnh tranh, hoặc làm đổi quyết định (VOI). Định nghĩa này tương đối với tập giả thuyết. Một quan hệ đúng nhưng chỉ cho thấy "giống nhau" mà không đổi LR thì không giúp được suy luận. Researcher đang nghiên cứu khám phá quan hệ có ý nghĩa trong cùng đợt; định nghĩa này là đầu vào để đối chiếu, không thay phần đó.

**Harness (Engineer).**
- Hợp đồng trả loại bất định.
- Giả thuyết dư cần một đường xử lý cho trạng thái "chưa giải thích được".
- P4 không duy trì tăng dần được, nên hợp với cascade và tính lại. P3 và P5 có biến trung gian tất định, nên hợp với dataflow.
- So cặp khớp độ phủ ở K1-(3) cần Harness ghi phạm vi và thứ tự tìm.

**Trục chọn lựa mới cho [không gian thiết kế](../design-space/README.md#2-ba-trục-chọn-lựa-và-các-tổ-hợp)** (đề xuất; tệp đó do Research Lead giữ):

| Trục | Phương án | Phụ thuộc và tương thích với trục cũ (suy luận) |
|---|---|---|
| **U. Nơi suy luận chung** | P1 đề xuất – kiểm; P2 vị từ mờ trong logic; P3 lược đồ; P4 mô hình mờ toàn cục; P5 luận cứ | P4 khó có cổng C2 kiểm được, nên ghép với C1 và tính lại. P3 và P5 hợp dataflow. P1 hợp biểu diễn C |
| **G. Nguồn sinh giả thuyết** | Thư viện đóng; sinh mở; lai có giả thuyết dư và đối ứng lành tính | Thư viện đóng phụ thuộc K3. Sinh mở đưa rủi ro K1-(2) vào bước sinh |
| **D. Xử lý phụ thuộc căn cứ** | Giả định độc lập; mô hình sinh tường minh; gộp thận trọng; dải hai mốc | Mô hình sinh cần dữ liệu đồng xuất hiện, tức nhu cầu dữ liệu loại 2 (D19). Gom theo gốc cần biểu diễn B |
| **S. Trạng thái hội thoại** | Đọc lại toàn bộ; sổ cam kết tường minh; lai | Sổ cần biểu diễn có phiên bản theo bên, hợp dataflow |
| **B. Biểu diễn bất định** | Một điểm; theo loại (mục 3.4) | Theo loại cần trường trong hợp đồng Harness |
| **V. Tiêu chí thu thập** | VOI; EIG; heuristic phân biệt (ACH); kèm lưới an toàn | Cùng ước lượng với lập lịch thích nghi ở K4 |

**Suy luận về K1–K6.** Hai câu hỏi chưa có trong K1–K6 có thể quan trọng ngang K1: chọn nơi suy luận chung (trục U), và nhận ra điều chưa biết (trục B cùng giả thuyết dư). K1 nên tách theo hiện tượng như ở mục 4.5.

## 7. Câu hỏi mở, xếp theo mức có thể đổi thiết kế

1. **Lược đồ trung gian (P3) giữ được bao nhiêu lợi ích của suy luận chung** cho L3–L5 trên hội thoại lừa đảo tiếng Việt? Nếu mất nhiều, hệ phải dựa vào P4. Khi đó K1 khó kiểm và duy trì tăng dần không dùng được.
2. **Bộ cân có dựa trên khả năng không?** Nếu bộ cân là mô hình ngôn ngữ, bản ghi phạm vi và kết quả rỗng có thể không đủ khử thiên lệch tập căn cứ. Khi đó cần ràng buộc cấu trúc (phép tìm bắt buộc ở phía đối lập, so khớp độ phủ) hoặc tách việc cân khỏi mô hình.
3. **Bao nhiêu ca kiểu T2 rơi vào vùng mà hai mốc phụ thuộc cho quyết định khác nhau?** Nếu ít, mô hình phụ thuộc không phải điểm chịu tải. Nếu nhiều, cần dữ liệu đồng xuất hiện.
4. **Giả thuyết dư và đối ứng lành tính có sinh và đo được không?** Câu này quyết định khả năng nhận ra kịch bản mới và tránh báo nhầm ở ca lành khó.
5. **Với năng lực mờ, tách được các loại bất định đến đâu?** Nếu không tách được, hành động theo loại (mục 3.4) chỉ áp dụng được cho phần tất định.
6. **Khoảng cách hàm ý – cam kết có sức phân biệt không?** Tin hợp lệ cũng dùng hàm ý. Trả lời được một phần bằng tài liệu công khai về quy trình hợp lệ (phương án B, D19).
7. **Sổ cam kết tường minh hay đọc lại toàn bộ** (giữ từ bản năng lực, câu 6).

## 8. Thực nghiệm nhỏ có thể đáng làm (chỉ nêu, chưa có kế hoạch)

Theo D18. Cần Research Lead trình và người dùng duyệt trước.

- **K1-(3), thiên lệch tập căn cứ.**
  - *Câu hỏi:* với ca hư cấu có đáp án đủ thông tin, bộ cân là mô hình ngôn ngữ có lệch theo chính sách tìm khi đã có bản ghi rỗng và phạm vi không? So với một bộ cân dựa khả năng viết tay.
  - *Hiểu biết thu được:* biết bản ghi có đủ không, hay cần ràng buộc cấu trúc (câu hỏi 2).
  - *Giới hạn:* ca hư cấu, một mô hình; không nói về hội thoại thật.
  - *Chi phí:* mô hình cục bộ đã có trên máy và mã cặp phát lại của EXP-004 (`experiments/exp004`). Cần thêm một môi trường tìm có đáp án đủ thông tin, vì EXP-004 giữ nguyên truy vấn. Ước vài ngày công; không tốn tiền.
- **K1-(2), lợi do chọn cách đọc.**
  - *Câu hỏi:* với lượt nhập nhằng có chủ đích, khi H nằm trong ngữ cảnh, mức ủng hộ H có tăng so với khi giữ mọi cách đọc không?
  - *Giới hạn và chi phí:* như trên. Cần tiêu chí ghi trước để chấp nhận nhiều cách đọc có căn cứ.
- **Dải phụ thuộc (câu hỏi 3).** Chưa đáng làm. Hiện vật đã có không có điểm theo từng tín hiệu, và ca tự viết chỉ phản ánh giả định của người viết. Nên chờ tài liệu miền từ phương án B.

## Lịch sử hiểu biết

- 2026-12-07: khởi tạo theo nhận định của người dùng (seq 2224): cơ chế cho L1–L6, năm mẫu ghép mô hình mờ với cơ chế ký hiệu hay xác suất, dải phụ thuộc, năm loại điều chưa biết, VOI và EIG, K1 tách thành bốn hiện tượng với bằng chứng phân biệt, sáu trục chọn lựa mới. Chưa chạy hay đo gì.
