# Năng lực của Safeguard và sự tương tác giữa chúng: cơ chế, giới hạn và ranh giới với tự củng cố

Tóm tắt: **Phân tích tài liệu, đợt nghiên cứu nền tảng 2026-12-07; chưa chạy hay đo gì.** Năm năng lực (cảm nhận, hiểu ngữ nghĩa, truy xuất, thu thập, suy luận) khác nhau chủ yếu ở **địa vị nhận thức của điều chúng khẳng định**: “hiện vật chứa X”, “người nói làm hành vi Y”, “Z có thể là lời giải thích”, “tình huống có nguy cơ”. Từ mức hành vi ngôn ngữ trở lên, “hiểu” đã là suy luận bác bỏ được, phụ thuộc ngữ cảnh và có thể đổi khi có lượt sau. Vì vậy ranh giới chống tự củng cố không thể đặt ở chỗ “trước suy luận / sau suy luận”. **Đề xuất:** đặt ranh giới theo **điều gì được dùng làm điều kiện**: giả thuyết được phép quyết định *làm gì tiếp* (đọc lại, tìm, hỏi), nhưng không được là *tiền đề* hay *tiêu chí chọn* của bất cứ thứ gì được lưu dùng chung. Hai cơ chế dễ bị bỏ sót nhất: thiên lệch do chính việc tìm theo giả thuyết, và căn cứ không độc lập bị đếm nhiều lần. Ở T2, phần căn cứ mạnh nhất có lẽ không phải “cộng nhiều tín hiệu yếu” mà là **lệch so với quy trình hợp lệ đã biết** và **sự thiếu vắng có phạm vi tìm rõ**. Cả hai đòi tri thức miền về quy trình hợp lệ, thứ đội chưa có.
Bí danh: năng lực, capabilities, intelligence, perception, feature extraction, cảm nhận, trích đặc trưng, semantic understanding, hiểu ngữ nghĩa, speech act, hành vi ngôn ngữ, implicature, hàm ý, pragmatics, ngữ dụng, commitment store, purposeful retrieval, truy xuất có mục đích, value of information, giá trị thông tin, active inference, abduction, suy diễn giả thuyết, competing hypotheses, dependent evidence, đếm trùng, argument from ignorance, suy luận từ thiếu vắng, blackboard, predictive processing, tự củng cố, nang luc, cam nhan, hieu ngu nghia, truy xuat, thu thap, suy luan, tu cung co
Rà soát lần cuối: 2026-12-07

**Cách đọc.** Ba thứ tách riêng: *năng lực* (điều phải làm được), *cơ chế* (cách các họ phương pháp làm, bảo toàn và làm mất gì), *thiết kế ứng viên* (cách tổ chức, chưa chọn). Nhãn: **Dữ kiện** là điều nguồn nói, đã đọc; **Suy luận** là lập luận của người viết, chưa thử; **Đề xuất** là lựa chọn để thảo luận. Bài dùng lại, không nhắc lại chi tiết: [dạng căn cứ F1–F8 và yêu cầu R1–R10](evidence-forms-capabilities-methods.md), [thay đổi thông tin và V1–V8](../warning-lifecycle/information-change.md), [phân tích Q-024](../warning-lifecycle/q024-paper-analysis.md), [ranh giới dữ kiện và diễn giải](../fact-vs-interpretation/README.md), [biểu diễn](../representation/mathematical-representation-and-preservation.md), [mạng thông tin](../information-network/relation-discovery-and-lifecycle.md), [Harness](../harness/README.md). Kết quả thực nghiệm chỉ dùng trong phạm vi đã ghi ở từng `results.md`. Nguồn mới: [ngữ dụng, suy diễn giả thuyết và thu thập](../../sources/pragmatics-abduction-and-information-value.md).

**Điểm hội tụ trong bản giao việc được giữ, sửa hay bác.** Điểm 4 (“giả thuyết được hướng chú ý nhưng không quay lại thành quan sát”) đúng nhưng **chưa đủ**: còn hai đường khác là giả thuyết chọn *cách đọc* và giả thuyết quyết định *tìm ở đâu* rồi để kết quả tìm được (và việc không tìm thấy) được đọc như không thiên lệch (mục 7). Điểm 6 được giữ: có thông tin đúng ở một tầng không bảo đảm căn cứ ở đầu ra.

## 1. Năng lực khác nhau ở địa vị của điều chúng khẳng định

**Suy luận.** Đầu ra của mỗi năng lực là một mệnh đề có địa vị khác nhau:

| Năng lực | Đầu ra điển hình | Khẳng định về cái gì | Có thể sai vì | Đổi khi có thông tin sau? |
|---|---|---|---|---|
| Cảm nhận, trích | “ảnh có chuỗi 0123…”, “QR mã hóa tài khoản A”, “tin gửi lúc 23:05 từ tài khoản mới” | Hiện vật và tín hiệu | Lỗi đọc, thiếu độ phân giải, metadata sai | Hiếm, trừ khi đọc lại |
| Hiểu ngữ nghĩa | “lượt 3 là một yêu cầu chuyển tiền”, “‘tài khoản kia’ trỏ tài khoản B”, “câu này hàm ý đã được ủy quyền” | Người nói đã nói và làm gì | Nhập nhằng, ngữ cảnh thiếu, hàm ý bị hủy | **Có**: tham chiếu, hành vi, hàm ý phụ thuộc lượt sau |
| Liên kết, truy xuất | “tài khoản B cũng xuất hiện ở hội thoại khác”, “không tìm thấy X trong phạm vi S” | Quan hệ giữa các mục; kết quả của một phép tìm có phạm vi | Đồng nhất nhầm, phạm vi tìm hẹp | Có |
| Thu thập | “người dùng trả lời: chưa gọi số chính thức” | Một quan sát **mới**, sinh ra sau một hành động của hệ | Câu hỏi dẫn dắt, người trả lời bị ảnh hưởng | Có |
| Suy luận | “giả thuyết H giải thích tốt nhất”, “nguy cơ cao vì …” | Tình huống | Thiếu giả thuyết, cân sai căn cứ | Có, và theo vision §4 không được làm tiền đề lần sau |

Hai hệ quả:
- **Ranh giới “dữ kiện / diễn giải” nằm bên trong năng lực hiểu ngữ nghĩa, không nằm giữa hiểu và suy luận.** Bốn vai lôgic ở [Q-001](../fact-vs-interpretation/README.md#q-001--nên-phân-tầng-thông-tin-từ-bản-gốc-tới-diễn-giải-như-thế-nào) (hiện vật, mệnh đề do nguồn hay bộ chuyển đổi đưa ra, liên kết suy diễn dùng chung, kết luận rủi ro) cần thêm một phân biệt: **diễn giải theo ngữ cảnh hội thoại** (hành vi, tham chiếu, hàm ý) là suy diễn bác bỏ được, có phiên bản theo đoạn ngữ cảnh đã dùng, khác với một bản đọc của hiện vật.
- **“Thu thập” sinh ra quan sát không độc lập với hệ.** Câu trả lời của người dùng là quan sát thật, nhưng điều kiện sinh ra nó gồm cả giả thuyết đã khiến hệ hỏi. Phép thử HYP-005 giữ luồng quan sát cố định nên không kiểm được đường này ([phạm vi HYP-005](../fact-vs-interpretation/README.md#hyp-005--giữ-nguyên-đầu-vào-được-phép-và-thay-kết-luận-cũ-không-làm-đổi-biểu-diễn-dùng-chung-hoặc-tập-căn-cứ-cho-đánh-giá-độc-lập)).

## 2. Cảm nhận và trích đặc trưng

**Cơ chế (suy luận, dựa trên [biểu diễn](../representation/mathematical-representation-and-preservation.md) và [thông tin ngoài văn bản](../representation/non-text-information.md)).** Cảm nhận biến tín hiệu thành mệnh đề về hiện vật. Có hai loại khác bản chất:
- **Đọc nội dung:** giải mã QR là tất định và kiểm được; OCR và nhận dạng tiếng nói là ước lượng có độ chắc theo từng ký tự hay từ. Thứ bị mất khi chuẩn hóa: bố cục, phông, dấu vết chỉnh sửa, ngữ điệu.
- **Đặc trưng hình thức và thời gian:** giờ gửi, nhịp, tài khoản mới hay cũ, kênh, sự kiện sửa/xóa, việc chuyển tiếp. Chúng không cần hiểu nội dung, và là phần còn lại khi chỉ thấy metadata.

**Đặc trưng nào cần cho các dạng căn cứ ngoài mâu thuẫn (suy luận):**

| Dạng | Cần nhận biết gì | Ở mức nào | Ghi chú |
|---|---|---|---|
| F2 thao túng | đòi gấp, viện dẫn quyền uy, đòi giữ bí mật, đe dọa hay hứa hẹn, cô lập khỏi người khác | **Hành vi ngôn ngữ**, không phải từ khóa: “đừng báo ai” là một chỉ thị về bí mật; “chị cứ yên tâm” không phải | Đối chứng từ khóa ở EXP-005 chạm sàn và tín hiệu bề mặt ở EXP-006 có AUC 0,553 trên bộ ca của đội; đây là kết quả trong phạm vi bộ ca tự viết, không chứng minh từ khóa vô dụng nói chung. **Dữ kiện:** viện dẫn quyền uy làm người tham gia dễ tin liên kết an toàn hơn trong thí nghiệm email ([Butavicius](../../sources/persuasion-in-phishing-experiments.md)); thủ pháp cũng có trong tin hợp lệ |
| F3 bất thường | lệch so với đường cơ sở: lần đầu liên hệ, kênh lạ, người nhận tiền mới so với lịch sử | **Theo quan hệ và thời gian**, không theo một tin | **Dữ kiện:** ngữ cảnh phải được chỉ rõ khi đặt bài toán bất thường ([Chandola](../../sources/anomaly-detection-survey-chandola-2009.md)) |
| F4 diễn tiến | chuyển giai đoạn: làm quen → khủng hoảng → yêu cầu; leo thang; nhịp thúc ép | **Chuỗi lượt** | **Dữ kiện:** mô hình giai đoạn của Whitty mô tả grooming rồi sting, quay lại nếu chưa sẵn sàng ([nguồn](../../sources/scam-persuasion-and-process-models.md)) |
| F5 thiếu vắng | **không phải đặc trưng của tín hiệu** | Quan hệ giữa *kỳ vọng* và *phạm vi quan sát* | Cảm nhận chỉ báo được “không thấy X trong phạm vi S, khoảng W”. Kỳ vọng “X lẽ ra phải có” đến từ tri thức về quy trình hợp lệ (mục 6.4) |

**Đề xuất về đầu ra của cảm nhận.** Khi lựa chọn cách đọc có thể đổi kết luận (một chữ số tài khoản, một chữ trong tên), cảm nhận trả **các cách đọc thay thế kèm độ chắc**, không chỉ cách đọc tốt nhất. Lý do: [HYP-001](../fact-vs-interpretation/README.md#hyp-001--nếu-mọi-kết-quả-trích-xuất-có-phiên-bản-và-tạo-lại-được-từ-bản-gốc-thì-kiểm-chứng-được-rằng-giả-thuyết-không-chi-phối-biểu-diễn-bền-vững) đã có phản ví dụ đúng ở chỗ này: chọn cách đọc OCR theo kết luận rủi ro cũ là một đường tự củng cố mà việc tái tạo không bắt được. Nếu cảm nhận giữ các cách đọc, thì việc *chọn* thuộc về suy luận trong một lần đánh giá, không bị ghi đè vào biểu diễn dùng chung.

## 3. Hiểu ngữ nghĩa: sáu mức và cơ chế

**Dữ kiện (SEP, [ghi chú nguồn](../../sources/pragmatics-abduction-and-information-value.md)).** Nghĩa câu không quyết định lực ngôn trung: “locutionary meaning underdetermines illocutionary force” (SEP Speech Acts §2). Một hành vi có thể được thực hiện qua một hành vi khác, như “Can you pass the salt?” là lời yêu cầu (§3.4). Hàm ý hội thoại theo Grice là điều người nói *ngụ ý* khác với điều *nói ra*, tính được từ nguyên tắc cộng tác và các phương châm; hàm ý hội thoại **hủy được**, tường minh hay theo ngữ cảnh (SEP Implicature §1, §2, §6). Chuẩn chú giải hành vi hội thoại ISO 24617-2 ghi phụ thuộc chức năng giữa câu trả lời, đính chính, chấp nhận yêu cầu và đoạn trước đó ([nguồn](../../sources/dialogue-acts-iso-24617-2.md)).

| Mức | Cần gì | Cơ chế hiện có đạt tới đâu (dữ kiện từ nguồn đã có, phạm vi hẹp) | Vai trò cho Safeguard (suy luận) |
|---|---|---|---|
| L1 nghĩa câu: thực thể, giá trị, mệnh đề | văn bản đọc được, chuẩn hóa | Tốt với giá trị tường minh; EXP-006 cho thấy giá trị không theo mã chuẩn cần bộ sinh ứng viên riêng | Nền của F1 |
| L2 tham chiếu: “tài khoản kia”, “bên em”, cùng tài khoản viết khác | mô hình diễn ngôn, tiêu chí đồng nhất | LoCoMo-Plus: các hệ giảm mạnh khi gợi ý và câu sau ít trùng từ ([nguồn](../../sources/conversational-memory-and-multi-turn-benchmarks.md)) | T1 (ảnh thay thế), T3 (cùng tài khoản); phải tách *giống* với *là cùng* |
| L3 hành vi ngôn ngữ: khẳng định, yêu cầu, hứa, đe dọa, đính chính, rút lại | lượt trước, quy ước, ngữ cảnh | Có chuẩn chú giải; chưa có số đo của đội | Nền của F2; xác định ai *yêu cầu* gì và ai *cam kết* gì |
| L4 ý định, mục đích | giả thuyết về kế hoạch của người nói | Đây là suy diễn giả thuyết (mục 6.1), không phải đọc | **Không lưu như dữ kiện.** “Có ý định lừa” là kết luận đánh giá |
| L5 hàm ý | nguyên tắc cộng tác, tri thức chung | Hủy được theo định nghĩa | “Bên em là đơn vị thu hộ chính thức” hàm ý đã được ủy quyền; đó là **lời tự khẳng định**, không phải căn cứ độc lập |
| L6 ngữ dụng nhiều lượt: nền tảng chung, cam kết, đính chính, rút lại | sổ cam kết theo từng bên và theo thời gian | Laban: giảm trung bình 39% khi thông tin đến theo lượt; mô hình đưa đáp án sớm và bám giả định sai cũ ([nguồn](../../sources/conversational-memory-and-multi-turn-benchmarks.md)) | T1 (đính chính), T4 (giải thích đến muộn); phân biệt người nói tự sửa với xác nhận độc lập |

**Suy luận, ba hệ quả.**
1. **Từ L3 trở lên, hiểu là suy luận bác bỏ được.** Một lượt sau có thể đổi hành vi của lượt trước (một “đùa thôi” hủy lời đe dọa), đổi tham chiếu và hủy hàm ý. Diễn giải phải gắn phiên bản theo **đoạn ngữ cảnh đã dùng** và được tính lại, không sửa tại chỗ.
2. **Sổ cam kết (commitment store) theo từng bên** là cấu trúc tự nhiên cho L6: ai khẳng định, yêu cầu hay cam kết điều gì, lúc nào, đã rút lại hay thay thế chưa. Nó biến T1 (“người nhận đã đổi”) thành *cùng một bên thay khẳng định của chính mình*. Đó là sự kiện sửa đổi của nguồn, **không** phải xác nhận độc lập. Đây là một yêu cầu với [biểu diễn](../representation/mathematical-representation-and-preservation.md), chưa có trong bản của Researcher.
3. **Điều kiện được dùng để diễn giải.** Diễn giải được phép dùng mọi quan sát được phép trong hội thoại làm ngữ cảnh. Diễn giải **dùng chung** không được lấy giả thuyết rủi ro hay kết luận cũ làm điều kiện. Ví dụ, không chọn “đây là yêu cầu chuyển tiền” *vì* đang nghi lừa đảo. Trong một lần đánh giá, suy luận được xét diễn giải *có điều kiện* (“nếu H thì lượt này là …”), miễn là nó ở lại trong lần đánh giá đó (mục 7).

## 4. Truy xuất có mục đích

**Suy luận.** Có năm kiểu tìm, mỗi kiểu bảo toàn một thứ khác:
- **Theo khóa** (đúng tài khoản, đúng mã): giữ đồng nhất chính xác, bỏ sót biến thể viết khác.
- **Theo độ tương tự** (vector): bắt biến thể, nhưng có thể xóa khác biệt một chữ số ([biểu diễn, mục 3](../representation/mathematical-representation-and-preservation.md#3-ma-trận-phép-toán--đặc-tính-bảo-toàn)). Điểm tương tự không phải xác suất.
- **Theo đường quan hệ** trong mạng.
- **Theo mốc biết** (“hệ biết gì lúc t”).
- **Theo quyền.** Researcher chỉ ra rằng lọc quyền *sau* khi chọn ứng viên có thể để dữ liệu mất quyền ảnh hưởng thứ hạng ([mạng, T3](../information-network/relation-discovery-and-lifecycle.md#5-ba-cách-tổ-chức-mạng-trên-t1t4)).

“Có mục đích” nghĩa là câu truy vấn được dựng từ nhu cầu của suy luận:
- tìm **căn cứ phân biệt** giữa các giả thuyết cạnh tranh (ACH: chú ý bằng chứng có khả năng phân biệt; [nguồn](../../sources/analysis-of-competing-hypotheses.md));
- tìm **phản chứng** cho giả thuyết đang dẫn đầu;
- tìm **tiền đề của một tham chiếu**;
- **xác minh tập hỗ trợ** của một quan hệ.

**Suy luận, cơ chế dễ bị bỏ sót: thiên lệch do việc tìm.**
- **Cái được tìm thấy phụ thuộc chỗ được tìm.** Nếu hệ chỉ tìm ở chỗ mà căn cứ ủng hộ giả thuyết dẫn đầu sẽ xuất hiện, thì tập căn cứ thu được lệch về giả thuyết đó, dù từng mục đều là quan sát thật. Đây là đường tự củng cố **không cần ghi gì sai**, nên phép thử giữ nguyên quan sát (HYP-005) không bắt được. [Đề xuất cho Q-015](../fact-vs-interpretation/evidence-lineage-and-feedback.md#ngăn-vòng-tự-củng-cố) đã nêu việc ghi lý do tìm; bài này bổ sung hai việc.
- **Dữ kiện (nguồn thứ cấp).** Theo Klayman và Ha (1987), người ta có xu hướng kiểm giả thuyết bằng phép thử nhất quán với giả thuyết đang làm việc (“positive test strategy”). Bản thân điều này không phải thiên lệch: phép thử dương có thể rất giàu thông tin hoặc không, tùy niềm tin trước ([ghi chú](../../sources/pragmatics-abduction-and-information-value.md)). Vậy vấn đề không nằm ở việc tìm theo giả thuyết, mà ở việc chọn phép tìm **ít khả năng phân biệt**.
- **Đề xuất:** (a) chọn phép tìm theo khả năng phân biệt giữa các giả thuyết cạnh tranh, có ít nhất một phép tìm mà kết quả có thể làm yếu giả thuyết dẫn đầu; (b) ghi **phạm vi đã tìm và kết quả rỗng**. Một kết quả rỗng chỉ có nghĩa trong đúng phạm vi đó.
- **Hệ quả cho F5:** sự thiếu vắng chỉ có giá trị khi phạm vi tìm và khả năng phát hiện được ghi lại (mục 6.4).

## 5. Thu thập như một quyết định

**Dữ kiện (nguồn thứ cấp, [ghi chú](../../sources/pragmatics-abduction-and-information-value.md)).** Giá trị thông tin là mức một người ra quyết định sẵn sàng trả cho thông tin trước khi quyết định. Giá trị của thông tin hoàn hảo bằng giá trị tình huống quyết định khi có thông tin, trừ giá trị tình huống hiện tại (trường hợp trung lập với rủi ro). Với một người ra quyết định hợp lý, giá trị này **không âm**, vì người đó luôn có thể bỏ qua thông tin. Chi phí thu thông tin được xét riêng (Howard 1966, qua trang tổng hợp; bài gốc chưa mở được).

**Suy luận, giá trị thông tin trong Safeguard khác bài toán sách giáo khoa ở bốn điểm.** Tính “không âm” giả định một người ra quyết định, thông tin không làm đổi thế giới và chi phí tách riêng. Cả ba giả định đều không giữ được ở đây.
1. **Thông tin không miễn phí và không trung tính.** Hỏi người dùng tốn chú ý, có thể làm họ lo lắng, và lộ rằng hệ đang nghi. Nếu câu hỏi đi tới phía kẻ gian (qua người dùng hay qua kênh), kẻ gian có thể đổi kịch bản. Chi phí gồm cả quyền riêng tư và pháp lý (D8: Safeguard không mặc định có quyền thu thập).
2. **Quan sát sinh ra sau hành động của hệ là quan sát có điều kiện.** Câu trả lời cho một câu hỏi dẫn dắt mang ảnh hưởng của câu hỏi. Phải gắn nó với hành động đã sinh ra nó, để không đếm nó như căn cứ độc lập với giả thuyết đã khiến hệ hỏi.
3. **Giá trị thông tin cận thị đánh giá thấp căn cứ chỉ có giá trị khi đi cùng nhau.** Hai mẩu thông tin có thể mỗi mẩu riêng không đổi quyết định nhưng gộp lại thì đổi. Một bộ lập lịch theo giá trị từng bước sẽ bỏ cả hai. Đây là điểm nối với cách [Harness](../harness/README.md#2-phân-bổ-ngân-sách-và-dừng) phân ngân sách theo khả năng phép kiểm làm đổi quyết định trước hạn.
4. **Có hạn chót:** điểm hành động, như lúc chuyển tiền. Câu hỏi có giá trị nhất là câu trả lời được trước hạn, và câu trả lời phân biệt được các giả thuyết.

**Hỏi gì (đề xuất, ở mức nguyên tắc).** Ưu tiên câu hỏi:
- **biến một thiếu vắng thành quan sát.** T2: “anh/chị đã gọi lại số chính thức của cơ quan chưa?”;
- **người dùng trả lời được, ít gây hại**;
- **có khả năng phân biệt cao.** T4: hỏi người dùng có hợp đồng hay thông báo trước về bên thu hộ không. Câu hỏi này phân biệt “bên thu hộ có thật” với “lời giải thích bịa”.

Chính sách có hỏi hay không, hỏi ai, hiển thị thế nào là quyết định sản phẩm; bài này chỉ nêu cơ chế.

**Về active inference (chưa kiểm nguồn).** Bài gốc của Friston và cộng sự (2015) chưa đọc được: trang tóm tắt đòi cookie, bản PDF không trích được chữ. Bài này chỉ dùng ý chung rằng khung đó gộp việc tìm thông tin và việc theo đuổi mục tiêu vào cùng một mục tiêu tối ưu, trên một mô hình sinh của tình huống. **Suy luận:** điểm hữu ích là tách *giá trị nhận thức* (bớt bất định) khỏi *giá trị theo mục tiêu*. Điểm hạn chế là mọi thứ dựa vào một mô hình sinh của tình huống lừa đảo mà đội chưa có. Mô hình sai thì “thông tin thu được” cũng sai. Không đề xuất lấy khung này làm trung tâm.

## 6. Suy luận: các họ biểu diễn và tính được gì

Bổ sung bảng 8 họ ở [bản dạng căn cứ, mục 3](evidence-forms-capabilities-methods.md#3-các-họ-phương-pháp) bằng cơ chế.

### 6.1 Suy diễn giả thuyết và giả thuyết cạnh tranh

**Dữ kiện (SEP Abduction, Douven).**
- Quy tắc sách giáo khoa: cho căn cứ E và các giả thuyết ứng viên H1…Hn, suy ra Hi giải thích E tốt nhất.
- Nếu không giả định tập ứng viên có chứa lời giải thích đúng, quy tắc có thể dẫn tới “cái tốt nhất trong một mớ tồi” (§2).
- Các tiêu chí “tốt nhất” (đơn giản, tổng quát, khớp lý thuyết đã có) “chưa được hiểu rõ” (§2).
- Xác nhận Bayes tự nó không nhắc tới khái niệm giải thích (§4).

**Suy luận cho Safeguard.**
- **Suy diễn giả thuyết chỉ tốt bằng tập giả thuyết.** Ở T4, nếu tập không có “bên thu hộ hợp pháp” thì mọi chênh lệch tên đều thành căn cứ lừa đảo; đó là báo nhầm do thiếu giả thuyết. Ngược lại, nếu tập chỉ gồm kịch bản đã biết, lừa đảo kiểu mới bị bỏ sót.
- **Việc sinh giả thuyết là một năng lực riêng**, mở và khó kiểm, khác với việc cân giả thuyết. Mô hình ngôn ngữ có thể giúp sinh giả thuyết. Nhưng việc nó đưa đáp án sớm và bám giả định cũ ([Laban](../../sources/conversational-memory-and-multi-turn-benchmarks.md)) là rủi ro đúng ở bước này.
- **Đề xuất:** tập giả thuyết luôn có ít nhất một lời giải thích lành tính cụ thể. Căn cứ được đánh giá theo khả năng phân biệt giữa các giả thuyết, không theo mức phù hợp với một giả thuyết.

### 6.2 Mạng Bayes, đồ thị nhân tử

**Dữ kiện ([nguồn](../../sources/kschischang-factor-graphs.md)).** Factor graph biểu diễn sự phân rã một hàm toàn cục thành tích các hàm cục bộ. Truyền thông điệp trên đồ thị không chu trình cho phân phối biên chính xác theo mô hình; có chu trình thì thường chỉ xấp xỉ.

**Suy luận.**
- **Biểu diễn được phụ thuộc giữa các căn cứ.** Hai báo cáo cùng nguồn có thể nối qua một nút “nguồn” chung, nên không bị nhân như hai căn cứ độc lập.
- **Tính được hiện tượng “giải thích đi”** (explaining away). Ở T4, khi có lời giải thích hợp lệ đã kiểm được, chênh lệch tên không còn nâng xác suất lừa đảo.
- **Giới hạn:** cần cấu trúc và tham số. Với lừa đảo hội thoại, chưa có dữ liệu để ước tham số, nên các con số sẽ là giả định.

### 6.3 Lập luận có phản bác

**Dữ kiện ([nguồn](../../sources/argumentation-defeasible-and-claim-verification.md)).**
- SEP phân biệt *rebutting*, lý do cho phủ định của kết luận, với *undercutting*, lý do nghi mối nối giữa tiền đề và kết luận.
- ArgLLM tính sức mạnh tổng hợp của các luận cứ cùng phía theo DF-QuAD là `1 − ∏(1 − vᵢ)`.

**Suy luận.**
- **Biểu diễn trực tiếp cấu trúc của T4.** Lời giải thích đến muộn là undercutter của luận cứ “khác tên ⇒ đáng ngờ”, chứ không phản bác rằng có khác tên. Cảnh báo có thể hạ mà không phải xóa căn cứ cũ.
- **Giải thích được**, vì kết luận mang theo cây luận cứ ủng hộ và công kích.
- **Giới hạn 1:** sức mạnh gốc phải lấy từ đâu đó (ArgLLM để mô hình ngôn ngữ ước).
- **Giới hạn 2:** phép gộp kiểu `1 − ∏(1 − vᵢ)` có dạng như phép gộp các nguồn độc lập. Nhiều luận cứ cùng gốc (ví dụ ba dấu hiệu thao túng trong cùng một tin của cùng một người) sẽ bị **đếm trùng**, trừ khi cấu trúc luận cứ biết chúng chung gốc.

### 6.4 Cộng dồn căn cứ không độc lập, và suy luận từ thiếu vắng

**Dữ kiện ([nguồn](../../sources/evidence-accumulation-and-uncertainty-formalisms.md)).** Các toán tử hợp nhất của logic chủ quan khác nhau theo tình huống; nhiều toán tử không có tính kết hợp. Các toán tử cần quy ước về độc lập, mà dữ liệu hội thoại thường vi phạm. SEP Defeasible Reasoning mô tả suy luận “thế giới đóng” (không liệt kê thì coi là không có) là bác bỏ được.

**Suy luận về phụ thuộc (đếm trùng).**
- Nếu căn cứ E1, E2 cùng sinh từ một gốc G (cùng hiện vật, cùng người nói, cùng kịch bản), thì `P(E1, E2 | H)` khác `P(E1 | H)·P(E2 | H)`. Cộng tỷ số hợp lý trên thang log như thể độc lập sẽ phóng đại.
- Phụ thuộc có ít nhất **ba mức**:
  - cùng hiện vật hay bản sao (truy được qua nguồn gốc);
  - cùng người nói (truy được qua sổ cam kết);
  - **cùng kịch bản.** Đòi gấp, quyền uy và bí mật đi cùng nhau vì chúng là một kịch bản, ở cả lừa đảo lẫn một số thông báo an ninh hợp lệ. Mức này *không* truy được qua nguồn gốc, mà cần dữ liệu về phân bố đồng xuất hiện.
- **Hệ quả cho T2:** ba dấu hiệu thao túng trong cùng lời của cùng một người không phải ba căn cứ.

**Suy luận về thiếu vắng.** Gọi p là xác suất điều X (ví dụ xác nhận qua kênh chính thức) xuất hiện trong khoảng W nếu tình huống hợp lệ, q là xác suất đó nếu là lừa đảo, và d là xác suất hệ phát hiện được X *nếu* X có trong phạm vi quan sát. Tỷ số hợp lý của việc “không thấy X”, nghiêng về lừa đảo so với hợp lệ, là:

`LR(không thấy) = (1 − d·q) / (1 − d·p)`

- Khi d nhỏ, tức hệ chỉ thấy một phần, chỉ thấy metadata hay chỉ thấy điều người dùng gửi, LR tiến về 1: thiếu vắng gần như không mang thông tin.
- Khi d lớn và p lớn (hợp lệ thì gần như chắc chắn có X), LR lớn: thiếu vắng là căn cứ mạnh.
- Vậy giá trị của F5 phụ thuộc hai đại lượng **không nằm trong tín hiệu**: kỳ vọng p (tri thức miền) và độ phủ d (điều kiện quan sát cộng phạm vi tìm đã ghi, mục 4).

**Suy luận, căn cứ quan trọng nhất của T2 có thể là “lệch chuẩn”.** Ở T2, cái làm tình huống đáng ngờ có lẽ không phải tổng các tín hiệu yếu. Nó là việc **yêu cầu quan sát được trái với quy trình hợp lệ đã biết**: cơ quan chức năng không đòi cài ứng dụng qua tin nhắn và giữ bí mật. Cùng với đó là thiếu vắng kênh chính thức. Về cấu trúc, đây là **mâu thuẫn với một chuẩn**, không phải với một bản ghi. Nó đòi một dạng tri thức mà đội chưa có: mô tả quy trình hợp lệ của các bên hay bị mạo danh. Phương án B (đọc mô tả công khai) có thể cấp một phần tri thức này. Điểm này cần Researcher phản biện, vì nó gợi ý một nguồn tri thức là đầu vào cốt lõi, không phải chi tiết.

### 6.5 Họ còn lại, theo cơ chế

- **Luật và duy trì phụ thuộc (TMS):** tính đúng việc rút kết luận khi tiền đề mất ([nguồn](../../sources/incremental-maintenance-and-truth-maintenance.md)). Không cân được căn cứ, không sinh được giả thuyết.
- **Thống kê bất thường:** tính độ lệch so với đường cơ sở. Không giải thích, và cần đường cơ sở theo người, với hệ quả về quyền riêng tư.
- **Mô hình ngôn ngữ:** làm được L3–L5, sinh giả thuyết, diễn đạt lời giải thích. Kém ổn định qua lượt; độ hiệu chỉnh chưa biết. Ở EXP-006, cảnh báo đủ căn cứ chỉ 3/36 và 4/36. Phạm vi: một mô hình chỉ chọn phương án, khuôn mệnh đề dùng chung, ca hư cấu dễ.

**Suy luận tổng hợp.** Không họ nào làm đủ bốn việc: **sinh tập giả thuyết**, **cân căn cứ có phụ thuộc**, **duy trì khi thông tin đổi** và **giải thích**. Bốn việc tách được theo chức năng, không theo công nghệ. Đó là cơ sở cho các thiết kế ở mục 8.

## 7. Tương tác hai chiều và ranh giới chống tự củng cố

**Dữ kiện.**
- Vision §4: giả thuyết và kết luận không được chi phối biểu diễn bền vững theo hướng tự củng cố; kết luận cũ không làm tiền đề cho lần đánh giá độc lập sau.
- EXP-004 ủng hộ HYP-005 trong phạm vi hẹp, vòng hở. Còn lỗ hổng: kết luận cũ có thể được ghi lại thành một **gốc quan sát mới** và vượt qua cơ chế chặn ([kết quả](../../experiments/EXP-004-assessment-independence/results.md)).
- Hearsay-II đặt giả thuyết nhiều mức lên một bảng chung; thay đổi trên bảng kích hoạt nguồn tri thức, và kết quả từng phần định hướng xử lý ở mức khác ([ghi chú Harness](../../sources/harness-deliberation-and-coordination.md)).

**Suy luận: giả thuyết ảnh hưởng tới năng lực qua bốn kênh, không phải một.**

| Kênh | Ví dụ | Được phép? (đề xuất) | Cách giữ ranh giới |
|---|---|---|---|
| **Chú ý / hành động** | đọc lại vùng ảnh ở độ phân giải cao, tìm tài khoản ở hội thoại khác, hỏi người dùng | **Có** | Ghi lý do (trigger) tách với nguồn kết quả. Ghi phạm vi tìm và kết quả rỗng. Chọn phép tìm theo khả năng phân biệt, có phép tìm có thể làm yếu giả thuyết dẫn đầu |
| **Chọn cách đọc / diễn giải** | chọn cách đọc chữ số, chọn hành vi ngôn ngữ của một lượt | **Chỉ trong một lần đánh giá**, dưới dạng có điều kiện | Cảm nhận và hiểu trả các phương án; việc chọn theo H không được ghi vào biểu diễn dùng chung (bài học HYP-001) |
| **Nâng quan hệ ứng viên lên dùng chung** | “tài khoản B ở hội thoại kia là cùng tài khoản” | Có, **nếu căn cứ cho chính quan hệ đó** đủ | Xét căn cứ của quan hệ (tiêu chí đồng nhất), **không** xét việc nó có ích cho H hay không |
| **Ghi thành quan sát** | ghi “người này là kẻ gian” như một nguồn | **Không** | Chỉ ranh giới tiếp nhận được tạo gốc quan sát, kèm nguồn có thể kiểm (mã sự kiện của nền tảng). Quan sát sinh sau hành động của hệ mang dấu “sau tác động” và liên kết tới hành động đó |

**Đề xuất, quy tắc gộp.** Mỗi mục dùng chung mang hai vết:
- **nguồn**: những gì làm căn cứ cho nó;
- **lý do sinh ra**: vì sao hệ đã làm phép tính hay phép tìm dẫn tới nó.

Lý do sinh ra **được** chứa giả thuyết. Nguồn và tiêu chí chọn **không được** chứa giả thuyết hay kết luận đánh giá. Nhờ vậy, “được tìm thấy vì đã đi tìm” vẫn hiện ra khi đánh giá, và có thể sửa thiên lệch tìm kiếm (mục 4).

**Suy luận, ba ranh giới cần thêm so với EXP-004.**
1. **Thiên lệch chọn quan sát.** Không có mục nào sai, nhưng tập căn cứ lệch vì chỉ tìm ở một phía. Cần ghi phạm vi tìm và tìm cả phía đối lập.
2. **Vòng kín qua người dùng và kẻ gian.** Câu hỏi hay cảnh báo của hệ làm đổi thế giới; quan sát sau đó không độc lập với giả thuyết đã sinh ra hành động. HYP-005 chưa kiểm đường này.
3. **Diễn giải lại thông tin cũ khi có quan hệ mới.** Ở T3, một tài khoản xuất hiện ở nơi khác làm một lần nhắc vô hại trước đây thành căn cứ. Ở T4, lời giải thích đến muộn làm đổi nghĩa của “khác tên”. Diễn giải lại phải là **tính lại** từ quan sát cộng quan hệ mới (V3), không phải sửa diễn giải cũ tại chỗ. Chuỗi nguy hiểm là: giả thuyết → tìm → quan hệ ứng viên do tương tự → diễn giải lại → củng cố giả thuyết. Chuỗi này chỉ bị chặn nếu quan hệ ứng viên không được nâng lên dùng chung vì có ích cho giả thuyết.

**Các cơ chế đã biết, ở mức hữu ích (suy luận).**
- **Blackboard** cho phép tương tác cơ hội giữa nhiều mức. Chính vì bảng chung trộn giả thuyết với dữ liệu, nó cần vai và quyền ghi theo từng mục; nếu không, đó là đường rửa thông tin.
- **Predictive processing và active inference** coi dự đoán từ trên xuống là thứ định hình cảm nhận. Ở não, đó là ưu điểm. Với Safeguard, đó đúng là kênh cần giới hạn: cho phép từ trên xuống ở mức *chú ý và độ chính xác cần đạt* (đọc kỹ chỗ nào), không ở mức *ghi cái được cảm nhận*.
- **Vòng cảm nhận–hành động** nhắc rằng thu thập là hành động trong thế giới, nên có hệ quả (mục 5).

## 8. Ba cách tổ chức sự phối hợp (khái niệm, chưa chọn)

- **C1. Dòng chảy một chiều, phản hồi bằng yêu cầu.** Cảm nhận → hiểu → liên kết → đánh giá. Mọi thứ lưu dùng chung tính từ dưới lên, từ quan sát. Đánh giá chỉ gửi ngược *yêu cầu* (đọc lại, tìm, hỏi), không gửi kết quả. Diễn giải lại là tính lại.
  - Mạnh: ranh giới dễ kiểm nhất, khớp với tương đương tính lại (V3).
  - Yếu: diễn giải L4–L5 bị giới hạn vào ngữ cảnh. Giả thuyết không giúp được việc hiểu, chỉ giúp được việc chọn đọc gì; tính lại tốn kém.
- **C2. Không gian làm việc hai vùng.** Một vùng căn cứ dùng chung (vai, nguồn, quyền) và một vùng nháp theo từng lần đánh giá (diễn giải có điều kiện, quan hệ ứng viên, luận cứ). Chỉ qua một **cổng nâng cấp** — kiểm nguồn không chứa giả thuyết và tiêu chí chọn không phụ thuộc giả thuyết — thì nội dung nháp mới vào vùng dùng chung.
  - Mạnh: tương tác phong phú; diễn giải theo giả thuyết dùng được trong lần đánh giá.
  - Yếu: toàn bộ bảo đảm dồn vào cổng. Với năng lực mờ như mô hình ngôn ngữ, khó chứng minh tiêu chí chọn không phụ thuộc giả thuyết đã nằm trong ngữ cảnh.
- **C3. Lấy luận cứ làm trung tâm.** Các năng lực đóng góp *luận cứ*: mệnh đề, tiền đề là quan sát, mối nối. Một tầng cân luận cứ có mô hình phụ thuộc. Thu thập chọn hành động có khả năng làm đổi nhiều nhất mức chấp nhận của mệnh đề chính trước hạn.
  - Mạnh: giải thích tự nhiên; rebut và undercut biểu diễn trực tiếp T4; vòng đời theo V4 rõ (chưa đủ, bị bác, không còn giải thích được).
  - Yếu: cần sức mạnh gốc; phải thêm mô hình phụ thuộc để tránh đếm trùng; sinh giả thuyết vẫn nằm ngoài.

**Thử trên T1–T4 (suy luận).**

| | C1 | C2 | C3 |
|---|---|---|---|
| **T1** QR, ảnh thay thế | Giải mã QR tất định; sổ cam kết ghi người gửi tự thay khẳng định. Nhận ra được nếu có sự kiện sửa | Như C1; thêm diễn giải có điều kiện “ảnh thay thế là để đổi người nhận” | Luận cứ “người nhận đổi sau yêu cầu” có tiền đề là hai phiên bản; tự sửa không phải căn cứ độc lập |
| **T2** quyền uy, tín hiệu yếu, thiếu vắng | Đặc trưng L3 có từ dưới lên; thiếu vắng cần kỳ vọng từ tri thức miền | Giả thuyết “mạo danh” hướng tìm kênh chính thức; phải ghi phạm vi tìm | Luận cứ lệch chuẩn và thiếu vắng (có LR theo d); đếm trùng là rủi ro chính |
| **T3** tài khoản nhiều hội thoại | Đồng nhất theo khóa và biến thể, lọc quyền trước | Giả thuyết hướng tìm liên hội thoại; nâng quan hệ chỉ theo tiêu chí đồng nhất | Luận cứ “cùng người nhận ở nhiều nạn nhân”; độc lập giữa các hội thoại cần kiểm (cùng kẻ gian thì là căn cứ thật, cùng bản sao thì không) |
| **T4** ca lành, giải thích đến muộn | Tính lại khi có lời giải thích; phụ thuộc vào việc có giả thuyết lành tính | Giả thuyết lành tính phải có trong tập; nếu không thì báo nhầm | Lời giải thích là undercutter; sức nặng theo khả năng kiểm và độc lập của nguồn, vì kẻ gian cũng đưa lời giải thích |

**Theo điều kiện quan sát (suy luận, áp cho cả ba).**

| Điều kiện | Còn gì | Suy giảm chính |
|---|---|---|
| Đầy đủ nội dung | L1–L6, F1–F5 | Chi phí, đếm trùng |
| Một phần | L1–L3 trên phần thấy được | d nhỏ nên thiếu vắng gần như vô nghĩa; L6 đứt |
| Thiếu sự kiện sửa, xóa, đổi quyền | Như trên ở thời điểm đọc | Diễn giải và sổ cam kết có thể cũ; T1 có thể bỏ lỡ việc thay ảnh; phải kiểm lại quyền khi dùng ([Q-024](../warning-lifecycle/q024-paper-analysis.md)) |
| Chỉ metadata | F3, F4 theo thời gian và quan hệ, F8 tra cứu | Không có L1–L6, không có F2. Thu thập (hỏi người dùng) thành nguồn nội dung chính, nên giá trị và chi phí của câu hỏi tăng |
| Chỉ phần người dùng tự gửi | Hiện vật người dùng chọn (ảnh chụp, đoạn chuyển tiếp) | Thiên lệch chọn: người dùng gửi điều làm họ lo; thiếu ngữ cảnh L2 và L6; tỷ lệ nền khác hẳn; phần lớn quan sát là sau tác động |

## 9. Giao diện với ba vùng còn lại

- **Biểu diễn và mạng (Researcher).** Năng lực cần:
  - cách đọc thay thế kèm nghĩa của độ chắc;
  - ba phép so tách riêng (giống, là cùng, xác nhận độc lập);
  - **sổ cam kết theo từng bên**, có phiên bản;
  - bản ghi **phạm vi tìm và kết quả rỗng**;
  - quan hệ ứng viên có cờ “do yêu cầu theo giả thuyết”;
  - lọc quyền trước khi sinh ứng viên.

  Năng lực trả về mạng: mệnh đề kèm vai, nguồn và lý do sinh ra; không trả kết luận đánh giá.
- **Harness (Engineer).** Năng lực khai báo: chi phí dự kiến, khả năng làm đổi quyết định trước hạn, kết quả từng phần, các phương án thay thế, và tính bất định giữa các lần chạy.
  - Harness thực thi quyền ghi theo vai: ai được tạo gốc quan sát, ai được nâng quan hệ.
  - Harness ghi hành động có tác động ra ngoài (hỏi, tra cứu) để quan sát sau đó mang dấu “sau tác động”.
  - Với năng lực không tất định, giữ phán đoán cũ để ổn định là dùng lại diễn giải cũ. Đây là xung đột đã nêu ở [phiếu Q-024](../warning-lifecycle/q024-paper-analysis.md).

## 10. Câu hỏi mở có thể làm đổi thiết kế (xếp theo ảnh hưởng)

1. **Cổng nâng cấp có kiểm được không?** Khi một năng lực mờ (mô hình ngôn ngữ) có giả thuyết trong ngữ cảnh, có cách nào chứng minh lựa chọn của nó không phụ thuộc giả thuyết? Nếu không, C2 thu về C1, tức không cho diễn giải theo giả thuyết vào vùng dùng chung. Câu này quyết định mức tương tác hai chiều được phép.
2. **Bao nhiêu phần căn cứ thực tế là “lệch chuẩn”, cần mô hình quy trình hợp lệ, so với cộng dồn tín hiệu yếu?** Nếu lệch chuẩn chiếm phần lớn, một nguồn tri thức về quy trình hợp lệ là thành phần cốt lõi, và câu hỏi về dữ liệu chuyển thành câu hỏi về tri thức miền. Trả lời được một phần bằng phương án B, không cần thực nghiệm.
3. **Mô hình hóa phụ thuộc giữa các tín hiệu ở mức kịch bản bằng gì,** khi chưa có dữ liệu đồng xuất hiện? Nếu không làm được, mọi phép cộng dồn (T2) chỉ đưa ra thứ hạng, không phải mức tin.
4. **Sinh giả thuyết đủ mở để luôn có lời giải thích lành tính cụ thể (T4) đến mức nào,** và kiểm việc đó ra sao? Câu này quyết định báo nhầm ở các ca lành khó.
5. **Hành động thu thập (hỏi người dùng, tra cứu) có được phép không, và với người dùng nào?** Đây là quyết định sản phẩm và pháp lý; nó quyết định năng lực 4 có tồn tại không. Đặc biệt quan trọng khi chỉ thấy metadata hay phần người dùng gửi.
6. **Diễn giải nhiều lượt có cần sổ cam kết tường minh,** hay một năng lực đọc lại toàn bộ hội thoại là đủ ổn định? Kết quả Laban gợi ý là cần, nhưng chưa đo trên hội thoại lừa đảo.

**Nếu cần thực nghiệm sau này (chỉ nêu, để Research Lead trình người dùng).**
- **Câu 1:** phép thử mở rộng HYP-005 sang *chọn diễn giải* — giữ nguyên quan sát, đổi giả thuyết trong ngữ cảnh, xem diễn giải được lưu có đổi không. Đây là tính chất của hệ, nên ca hư cấu đại diện được.
- **Câu 2 và 3:** cần tri thức hoặc dữ liệu thật; ca tự viết không đại diện được.

## Lịch sử hiểu biết

- 2026-12-07: khởi tạo trong đợt nghiên cứu nền tảng; chưa chạy hay đo gì; chờ Researcher phản biện.
