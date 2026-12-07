# Năng lực của Safeguard và sự tương tác giữa chúng: cơ chế, giới hạn và ranh giới với tự củng cố

Tóm tắt: **Phân tích tài liệu, đợt nghiên cứu nền tảng 2026-12-07; chưa chạy hay đo gì.** Năm năng lực (cảm nhận, hiểu ngữ nghĩa, truy xuất, thu thập, suy luận) khác nhau chủ yếu ở **địa vị nhận thức của điều chúng khẳng định**: “hiện vật chứa X”, “người nói làm hành vi Y”, “Z có thể là lời giải thích”, “tình huống có nguy cơ”. Từ mức hành vi ngôn ngữ trở lên, “hiểu” đã là suy luận bác bỏ được, phụ thuộc ngữ cảnh và có thể đổi khi có lượt sau. Vì vậy ranh giới chống tự củng cố không thể đặt ở chỗ “trước suy luận / sau suy luận”. **Đề xuất:** đặt ranh giới theo **điều gì được dùng làm điều kiện**: giả thuyết được phép quyết định *làm gì tiếp* (đọc lại, tìm, hỏi), nhưng không được là *tiền đề* hay *tiêu chí chọn* của bất cứ thứ gì được lưu dùng chung. Hai cơ chế dễ bị bỏ sót nhất: thiên lệch do chính việc tìm theo giả thuyết, và căn cứ phụ thuộc bị cân sai khi cộng như độc lập (sai theo cả hai chiều). Ở T2, ngoài mẫu hành vi chung, có thể cần đối chiếu với **quy trình hợp lệ đã xác minh** và xét **sự thiếu vắng** theo độ phủ của phép tìm; chưa có căn cứ xếp dạng nào là mạnh nhất. Cả hai đòi tri thức miền về quy trình hợp lệ, thứ đội chưa có. Cơ chế để đạt từng mức hiểu, cách ghép các cơ chế suy luận và phân tích K1 theo bốn hiện tượng nằm ở [bài con về cơ chế](understanding-and-inference-mechanisms.md).
Bí danh: năng lực, capabilities, intelligence, perception, feature extraction, cảm nhận, trích đặc trưng, semantic understanding, hiểu ngữ nghĩa, speech act, hành vi ngôn ngữ, implicature, hàm ý, pragmatics, ngữ dụng, commitment store, purposeful retrieval, truy xuất có mục đích, value of information, giá trị thông tin, active inference, abduction, suy diễn giả thuyết, competing hypotheses, dependent evidence, đếm trùng, argument from ignorance, suy luận từ thiếu vắng, blackboard, predictive processing, tự củng cố, nang luc, cam nhan, hieu ngu nghia, truy xuat, thu thap, suy luan, tu cung co
Rà soát lần cuối: 2026-12-07

**Cách đọc.** Ba thứ tách riêng: *năng lực* (điều phải làm được), *cơ chế* (cách các họ phương pháp làm, bảo toàn và làm mất gì), *thiết kế ứng viên* (cách tổ chức, chưa chọn). Nhãn: **Dữ kiện** là điều nguồn nói, đã đọc; **Suy luận** là lập luận của người viết, chưa thử; **Đề xuất** là lựa chọn để thảo luận. Bài dùng lại, không nhắc lại chi tiết: [dạng căn cứ F1–F8 và yêu cầu R1–R10](evidence-forms-capabilities-methods.md), [thay đổi thông tin và V1–V8](../warning-lifecycle/information-change.md), [phân tích Q-024](../warning-lifecycle/q024-paper-analysis.md), [ranh giới dữ kiện và diễn giải](../fact-vs-interpretation/README.md), [biểu diễn](../representation/mathematical-representation-and-preservation.md), [mạng thông tin](../information-network/relation-discovery-and-lifecycle.md), [Harness](../harness/README.md). Kết quả thực nghiệm chỉ dùng trong phạm vi đã ghi ở từng `results.md`. Nguồn mới: [ngữ dụng, suy diễn giả thuyết và thu thập](../../sources/pragmatics-abduction-and-information-value.md).

**Điểm hội tụ trong bản giao việc được giữ, sửa hay bác.** Điểm 4 (“giả thuyết được hướng chú ý nhưng không quay lại thành quan sát”) đúng nhưng **chưa đủ**: còn hai đường khác là giả thuyết chọn *cách đọc* và giả thuyết quyết định *tìm ở đâu* rồi để kết quả tìm được (và việc không tìm thấy) được đọc như không thiên lệch (mục 7). Điểm 6 được giữ: có thông tin đúng ở một tầng không bảo đảm căn cứ ở đầu ra.

## 1. Năng lực khác nhau ở địa vị của điều chúng khẳng định

**Suy luận.** Bảng nêu các đầu ra điển hình. Địa vị được ghi cho từng mục: hiện vật đã nhận, mệnh đề do nguồn hoặc phép trích đưa ra, dẫn xuất có căn cứ, hoặc kết luận đánh giá. Hành vi, tham chiếu và hàm ý là những cách đọc theo ngữ cảnh thuộc phần suy diễn của năng lực hiểu. Chúng có thể là ứng viên hoặc dẫn xuất đủ điều kiện dùng chung, với căn cứ, mốc biết và phiên bản riêng. Giữ địa vị riêng cho bản đọc QR, lời nguồn nói về ủy quyền và suy ra rằng ủy quyền áp dụng cho yêu cầu cụ thể.

| Năng lực | Đầu ra điển hình | Khẳng định về cái gì | Có thể sai vì | Đổi khi có thông tin sau? |
|---|---|---|---|---|
| Cảm nhận, trích | “ảnh có chuỗi 0123…”, “QR mã hóa tài khoản A”, “tin gửi lúc 23:05 từ tài khoản mới” | Hiện vật đã tiếp nhận hoặc bản đọc dẫn xuất có độ chắc và phiên bản | Lỗi đọc, thiếu độ phân giải, metadata sai | Hiếm, trừ khi đọc lại |
| Hiểu ngữ nghĩa | “lượt 3 là một yêu cầu chuyển tiền”, “‘tài khoản kia’ trỏ tài khoản B”, “câu này hàm ý đã được ủy quyền” | Lời của nguồn, cách đọc hành vi hoặc tham chiếu, và cách hiểu có điều kiện khi còn nhập nhằng | Nhập nhằng, ngữ cảnh thiếu, hàm ý bị hủy | **Có**: tham chiếu, hành vi, hàm ý phụ thuộc lượt sau |
| Liên kết, truy xuất | “tài khoản B cũng xuất hiện ở hội thoại khác”, “không tìm thấy X trong phạm vi S” | Mục được tìm thấy, ứng viên quan hệ hoặc quan hệ đã qua điều kiện xác minh. Kết quả rỗng mô tả phép tìm đã thực hiện | Đồng nhất nhầm, phạm vi tìm hẹp | Có |
| Thu thập | “người dùng trả lời: chưa gọi số chính thức” | Sự kiện hoặc hiện vật mới đã tiếp nhận, kèm nguồn và hành động của hệ nếu có. Mệnh đề bên trả lời đưa ra có địa vị là lời khẳng định của bên đó | Câu hỏi dẫn dắt, người trả lời bị ảnh hưởng | Có |
| Suy luận | “giả thuyết H giải thích tốt nhất”, “nguy cơ cao vì …” | Tình huống | Thiếu giả thuyết, cân sai căn cứ | Có, và theo vision §4 không được làm tiền đề lần sau |

Hệ quả ([Q-001](../fact-vs-interpretation/README.md#q-001--nên-phân-tầng-thông-tin-từ-bản-gốc-tới-diễn-giải-như-thế-nào)):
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

**Đề xuất (khung).** L1–L6 là sáu khía cạnh phân tích đề xuất cho Safeguard. Cơ chế cho từng mức, và mức nào gần cảm nhận hay đã là suy diễn, xem [bài con, mục 2](understanding-and-inference-mechanisms.md#2-hiểu-ngữ-nghĩa-mỗi-mức-là-một-bài-suy-luận-với-biến-ẩn-riêng). Chúng có thể cần đồng thời và hỗ trợ lẫn nhau. Các nguyên tắc về lực ngôn trung và hàm ý hội thoại có căn cứ trong tài liệu ngữ dụng. Các điểm benchmark chỉ minh họa khó khăn của từng nhiệm vụ đã thử.

| Mức | Cần gì | Cơ chế hiện có đạt tới đâu (dữ kiện từ nguồn đã có, phạm vi hẹp) | Vai trò cho Safeguard (suy luận) |
|---|---|---|---|
| L1 nghĩa câu: thực thể, giá trị, mệnh đề | văn bản đọc được, chuẩn hóa | Ca có giá trị tường minh vẫn phụ thuộc việc sinh ứng viên. EXP-006 cho thấy giới hạn cụ thể của bộ sinh đã thử | Nền của F1 |
| L2 tham chiếu: “tài khoản kia”, “bên em”, cùng tài khoản viết khác | mô hình diễn ngôn, tiêu chí đồng nhất | LoCoMo-Plus cho thấy điểm giảm khi phải vận dụng gợi ý qua khoảng cách ngữ nghĩa. Nguồn này minh họa khó khăn truy ngữ cảnh ([nguồn](../../sources/conversational-memory-and-multi-turn-benchmarks.md)) | T1 (ảnh thay thế), T3 (cùng tài khoản); phải tách *giống* với *là cùng* |
| L3 hành vi ngôn ngữ: khẳng định, yêu cầu, hứa, đe dọa, đính chính, rút lại | lượt trước, quy ước, ngữ cảnh | Có chuẩn chú giải; chưa có số đo của đội | Nền của F2; xác định ai *yêu cầu* gì và ai *cam kết* gì |
| L4 ý định, mục đích | giả thuyết về kế hoạch của người nói | Đây là suy diễn giả thuyết (mục 6.1), không phải đọc | **Không lưu như dữ kiện.** “Có ý định lừa” là kết luận đánh giá |
| L5 hàm ý | nguyên tắc cộng tác, tri thức chung | Hủy được theo định nghĩa | “Bên em là đơn vị thu hộ chính thức” ghi nhận lời tự nhận về vai trò. Việc suy ra “bên em được ủy quyền nhận khoản đang yêu cầu” là một cách hiểu cần đối chiếu theo ngữ cảnh. Cả hai cùng quy về lời của người nói khi chưa có nguồn khác xác nhận |
| L6 ngữ dụng nhiều lượt: nền tảng chung, cam kết, đính chính, rút lại | sổ cam kết theo từng bên và theo thời gian | Laban báo điểm tác vụ sinh giảm trung bình 39% khi chia chỉ dẫn thành nhiều lượt so với đưa đủ ngay. Thiết kế sổ cam kết ở đây là đề xuất ([nguồn](../../sources/conversational-memory-and-multi-turn-benchmarks.md)) | T1 (đính chính), T4 (giải thích đến muộn); phân biệt người nói tự sửa với xác nhận độc lập |

**Suy luận, ba hệ quả.**
1. Tham chiếu, lực ngôn trung, ý định và hàm ý có thể cần suy diễn và được đọc lại khi có thêm ngữ cảnh. Hiện vật đã nhận giữ nguyên địa vị của nó. Mỗi cách đọc lưu neo về đoạn, phiên bản và mốc biết đã dùng. Lượt sau có thể sửa cách hiểu hoặc ghi nhận việc người nói rút lại, đính chính. Hai trường hợp có hệ quả khác nhau đối với điều đã quan sát và điều còn hiệu lực.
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
- Theo ghi chú nguồn về Klayman–Ha, phép thử dương chọn trường hợp mà giả thuyết đang xét dự đoán hiện tượng sẽ xảy ra. Kết quả vẫn có thể làm yếu giả thuyết. Khả năng phân biệt tùy cách kết quả dự kiến thay đổi giữa các giả thuyết cạnh tranh và phạm vi được kiểm. Việc đưa nguyên tắc này vào tìm kiếm của Safeguard là đề xuất ([ghi chú](../../sources/pragmatics-abduction-and-information-value.md)).
- **Đề xuất:** (a) chọn phép tìm theo khả năng phân biệt giữa các giả thuyết cạnh tranh, có ít nhất một phép tìm mà kết quả có thể làm yếu giả thuyết dẫn đầu; (b) ghi **phạm vi đã tìm và kết quả rỗng**. Một kết quả rỗng chỉ có nghĩa trong đúng phạm vi đó.
- **Hệ quả cho F5:** sự thiếu vắng chỉ có giá trị khi phạm vi tìm và khả năng phát hiện được ghi lại (mục 6.4).

## 5. Thu thập như một quyết định

Trong mô hình quyết định giữ nguyên mục tiêu và các hành động khả dụng, giá trị kỳ vọng gộp của tín hiệu là mức tăng của tiện ích kỳ vọng khi có thể chọn hành động sau khi thấy tín hiệu. Người ra quyết định luôn có thể giữ nguyên hành động cũ, nên mức tăng này không âm trong mô hình đó. Thông tin hoàn hảo là trường hợp biết trạng thái liên quan trước khi chọn. Ở Safeguard cần tính riêng giá trị ròng sau chi phí, quyền dùng, hạn chót và hệ quả do hành động thu thập gây ra. Howard nêu rằng giá trị của nhiều tín hiệu xét chung có thể khác tổng giá trị xét riêng ([ghi chú](../../sources/pragmatics-abduction-and-information-value.md)).

**Suy luận, bốn điểm cần xét ở Safeguard:**
1. **Thông tin không miễn phí và không trung tính.** Hỏi người dùng tốn chú ý, có thể làm họ lo lắng, và lộ rằng hệ đang nghi. Nếu câu hỏi đi tới phía kẻ gian (qua người dùng hay qua kênh), kẻ gian có thể đổi kịch bản. Chi phí gồm cả quyền riêng tư và pháp lý (D8: Safeguard không mặc định có quyền thu thập).
2. **Quan sát sinh ra sau hành động của hệ là quan sát có điều kiện.** Câu trả lời cho một câu hỏi dẫn dắt mang ảnh hưởng của câu hỏi. Phải gắn nó với hành động đã sinh ra nó, để không đếm nó như căn cứ độc lập với giả thuyết đã khiến hệ hỏi.
3. **Giá trị thông tin cận thị đánh giá thấp căn cứ chỉ có giá trị khi đi cùng nhau.** Hai mẩu thông tin có thể mỗi mẩu riêng không đổi quyết định nhưng gộp lại thì đổi. Một bộ lập lịch theo giá trị từng bước sẽ bỏ cả hai. Đây là điểm nối với cách [Harness](../harness/README.md#2-phân-bổ-ngân-sách-và-dừng) phân ngân sách theo khả năng phép kiểm làm đổi quyết định trước hạn.
4. **Có hạn chót:** điểm hành động, như lúc chuyển tiền. Câu hỏi có giá trị nhất là câu trả lời được trước hạn, và câu trả lời phân biệt được các giả thuyết.

**Hỏi gì (đề xuất, ở mức nguyên tắc).** Ưu tiên câu hỏi:
- **biến một thiếu vắng thành quan sát.** T2: “anh/chị đã gọi lại số chính thức của cơ quan chưa?”;
- **người dùng trả lời được, ít gây hại**;
- **có khả năng phân biệt cao.** T4: hỏi người dùng có hợp đồng hay thông báo trước về bên thu hộ không. Câu hỏi này phân biệt “bên thu hộ có thật” với “lời giải thích bịa”.

Chính sách có hỏi hay không, hỏi ai, hiển thị thế nào là quyết định sản phẩm; bài này chỉ nêu cơ chế.

**Về active inference.** Trong mô hình active inference của Friston và cộng sự, mục tiêu chọn chính sách kết hợp giá trị theo mục tiêu với kỳ vọng thu thông tin về trạng thái ẩn. Đây là cơ chế trong mô hình của tác giả. Với Safeguard, phân biệt hai giá trị giúp thấy vì sao giảm bất định chưa chắc làm đổi một quyết định cảnh báo đúng hạn. Mô hình sinh sai có thể cho ước lượng giá trị thông tin sai.

## 6. Suy luận: các họ biểu diễn và tính được gì

Bổ sung bảng 8 họ ở [bản dạng căn cứ, mục 3](evidence-forms-capabilities-methods.md#3-các-họ-phương-pháp) bằng cơ chế.

### 6.1 Suy diễn giả thuyết và giả thuyết cạnh tranh

**Dữ kiện (SEP Abduction, Douven).**
- Quy tắc sách giáo khoa: cho căn cứ E và các giả thuyết ứng viên H1…Hn, suy ra Hi giải thích E tốt nhất.
- Nếu không giả định tập ứng viên có chứa lời giải thích đúng, quy tắc có thể dẫn tới “cái tốt nhất trong một mớ tồi” (§2).
- Các tiêu chí “tốt nhất” (đơn giản, tổng quát, khớp lý thuyết đã có) “chưa được hiểu rõ” (§2).
- Xác nhận Bayes tự nó không nhắc tới khái niệm giải thích (§4).

**Suy luận cho Safeguard.**
- **Suy diễn giả thuyết chỉ tốt bằng tập giả thuyết.** Ở T4, thiếu giả thuyết thu hộ hợp pháp có thể làm mô hình đánh giá lệch nếu nó buộc chọn trong tập đã có. Cho phép giữ trạng thái chưa đủ căn cứ và sinh lời giải thích lành tính có thể kiểm, khi tư liệu cho phép. Việc một lời giải thích nằm trong tập chỉ cho phép đem nó ra đối chiếu. Ngược lại, nếu tập chỉ gồm kịch bản đã biết, lừa đảo kiểu mới bị bỏ sót.
- **Việc sinh giả thuyết là một năng lực riêng**, mở và khó kiểm, khác với việc cân giả thuyết. Mô hình ngôn ngữ có thể giúp sinh giả thuyết. Nhưng việc nó đưa đáp án sớm và bám giả định cũ ([Laban](../../sources/conversational-memory-and-multi-turn-benchmarks.md)) là rủi ro đúng ở bước này.
- **Đề xuất:** tập giả thuyết luôn có ít nhất một lời giải thích lành tính cụ thể. Căn cứ được đánh giá theo khả năng phân biệt giữa các giả thuyết, không theo mức phù hợp với một giả thuyết.

### 6.2 Mạng Bayes, đồ thị nhân tử

**Dữ kiện ([nguồn](../../sources/kschischang-factor-graphs.md)).** Factor graph biểu diễn sự phân rã một hàm toàn cục thành tích các hàm cục bộ. Truyền thông điệp trên đồ thị không chu trình cho phân phối biên chính xác theo mô hình; có chu trình thì thường chỉ xấp xỉ.

**Suy luận.**
- Đồ thị nhân tử biểu diễn được hai báo cáo có một nguồn chung nếu cấu trúc và các factor phản ánh quá trình sinh báo cáo.
- Ở T4, xác nhận ủy quyền hợp lệ có thể làm yếu sức nặng của chênh lệch tên khi ủy quyền và lừa đảo là hai lời giải thích thay thế trong phạm vi đang xét. Mức thay đổi còn tùy độ tin cậy, phạm vi ủy quyền và các căn cứ khác.
- **Giới hạn:** cần cấu trúc và tham số. Với lừa đảo hội thoại, chưa có dữ liệu để ước tham số, nên các con số sẽ là giả định.

### 6.3 Lập luận có phản bác

**Dữ kiện ([nguồn](../../sources/argumentation-defeasible-and-claim-verification.md)).**
- SEP phân biệt *rebutting*, lý do cho phủ định của kết luận, với *undercutting*, lý do nghi mối nối giữa tiền đề và kết luận.
- ArgLLM tính sức mạnh tổng hợp của các luận cứ cùng phía theo DF-QuAD là `1 − ∏(1 − vᵢ)`.

**Suy luận.**
- **Biểu diễn trực tiếp cấu trúc của T4.** Lời giải thích đến muộn là undercutter của luận cứ “khác tên ⇒ đáng ngờ”, chứ không phản bác rằng có khác tên. Cảnh báo có thể hạ mà không phải xóa căn cứ cũ.
- DF-QuAD cho kiểm được điểm cuối đã tính thế nào từ các luận cứ đã cấp. Muốn nhận diện undercut ở T4, biểu diễn phải chỉ ra mối nối bị yếu đi. Muốn tránh đếm bản sao, cần dùng vết gốc để gộp các bản sao hoặc mô hình hóa phụ thuộc trước khi tính. Điểm được sinh từ luận cứ và độ đúng của các tiền đề cần kiểm riêng.
- **Giới hạn 1:** sức mạnh gốc phải lấy từ đâu đó (ArgLLM để mô hình ngôn ngữ ước).

### 6.4 Cộng dồn căn cứ không độc lập, và suy luận từ thiếu vắng

**Dữ kiện ([nguồn](../../sources/evidence-accumulation-and-uncertainty-formalisms.md)).** Các toán tử hợp nhất của logic chủ quan khác nhau theo tình huống; nhiều toán tử không có tính kết hợp. Các toán tử cần quy ước về độc lập, mà dữ liệu hội thoại thường vi phạm. SEP Defeasible Reasoning mô tả suy luận “thế giới đóng” (không liệt kê thì coi là không có) là bác bỏ được.

**Suy luận về phụ thuộc.** Cùng hiện vật, người nói hoặc kịch bản là ba lý do để kiểm tra phụ thuộc. Ảnh và OCR của chính ảnh đó có chung gốc. Nhiều hành vi khác nhau trong một lời vẫn có thể bổ sung thông tin có điều kiện. Ở T2, cần xét sức phân biệt của mẫu hành vi chung. Nếu cộng các điểm riêng như thể độc lập, có thể cân sai theo cả hai chiều.

**Suy luận về thiếu vắng.** Gọi p và q là xác suất X xuất hiện trong miền và khoảng W ở hai loại tình huống. Gọi d là xác suất phát hiện khi X có mặt trong miền đó, kể cả phần không lọt vào phạm vi quan sát hoặc truy xuất. Khi không phát hiện nhầm và d giống nhau dưới hai giả thuyết, LR của việc không thấy X là `(1 − d·q)/(1 − d·p)`. Khi d tiến về 0, LR tiến về 1 trong mô hình này. Thiếu vắng nghiêng về lừa đảo nếu p lớn hơn q và phép tìm có sức phát hiện đủ mạnh. Nếu độ phát hiện, phát hiện nhầm hoặc cách chọn phạm vi khác giữa hai giả thuyết, phải dùng xác suất quan sát có điều kiện theo từng giả thuyết. Nhãn “một phần”, “metadata” hay “người dùng tự gửi” chưa xác định d cho X đang xét.

**Suy luận về đối chiếu với quy trình.** Ở T2, một quy trình đã xác minh áp dụng cho đúng tổ chức, kênh và thời điểm có thể cung cấp một chuẩn để đối chiếu yêu cầu hoặc đặt kỳ vọng về xác nhận chính thức. Chưa có căn cứ xếp lệch chuẩn là dạng căn cứ mạnh nhất ở T2 hoặc đặc trưng cho các ca thực tế. Nếu tổ chức, phạm vi hoặc ngoại lệ chưa xác định, kết quả giữ ở mức cần đối chiếu.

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

**Đề xuất, quy tắc gộp.** Mỗi mục dùng chung cần cho truy hai vết. Vết căn cứ chỉ ra các nguồn và đầu vào suy diễn, phiên bản, quyền và phương pháp kiểm đã dùng. Vết sinh ra chỉ ra điều gì dẫn đến tác vụ, gồm giả thuyết hướng tìm nếu có, truy vấn, phạm vi, thứ hạng, phần chưa được xét và lý do dừng, theo mức cần cho việc kiểm. Quan sát từ câu hỏi hoặc cảnh báo ghi thêm tác động và nguồn trả lời, phạm vi kết luận cũng phải tính đến tác động đó.

Giả thuyết có thể hướng tác vụ. Khi dùng chung, cần kiểm cả việc chấp nhận từng mục và việc chọn tập mục được đưa vào lần đánh giá độc lập. Cùng nguồn quan sát được phép, chỉ thay kết luận cũ thì việc ưu tiên kiểm hoặc dừng theo kết luận đó không được lặng lẽ đổi tập căn cứ dùng lại. Những phần đã kiểm theo yêu cầu có thể dùng làm đầu mối cho lần đánh giá mới. Nếu chưa tái kiểm theo phạm vi được phép, ghi rõ độ phủ và giới hạn sử dụng. Với năng lực có thể nhận giả thuyết trong ngữ cảnh, vết ghi chỉ hỗ trợ truy đường ảnh hưởng. Bảo đảm của cổng còn tùy việc phép xác minh có xét độc lập trên đầu vào hợp lệ và theo tiêu chí cố định hay không.

Cách đọc sinh với điều kiện H có thể được giữ để so các cách giải thích trong lần đánh giá. Khi cân H, giữ rõ điều kiện đó và đánh giá tín hiệu gốc cùng các cách đọc thay thế. Điểm chọn cách đọc theo H không tạo thêm một căn cứ độc lập cho chính H.

**Suy luận, ba ranh giới cần thêm so với EXP-004.**
1. **Thiên lệch chọn quan sát.** Không có mục nào sai, nhưng tập căn cứ lệch vì chỉ tìm ở một phía. Cần ghi phạm vi tìm và tìm cả phía đối lập.
2. **Vòng kín qua người dùng và kẻ gian.** Câu hỏi hay cảnh báo của hệ làm đổi thế giới; quan sát sau đó không độc lập với giả thuyết đã sinh ra hành động. HYP-005 chưa kiểm đường này.
3. **Diễn giải lại thông tin cũ khi có quan hệ mới.** Ở T3, một tài khoản xuất hiện ở nơi khác làm một lần nhắc vô hại trước đây thành căn cứ. Ở T4, lời giải thích đến muộn làm đổi nghĩa của “khác tên”. Diễn giải lại phải là **tính lại** từ quan sát cộng quan hệ mới (V3), không phải sửa diễn giải cũ tại chỗ. Chuỗi nguy hiểm là: giả thuyết → tìm → quan hệ ứng viên do tương tự → diễn giải lại → củng cố giả thuyết. Chuỗi này chỉ bị chặn nếu quan hệ ứng viên không được nâng lên dùng chung vì có ích cho giả thuyết.

**Các cơ chế đã biết, ở mức hữu ích (suy luận).**
- **Blackboard** cho phép tương tác cơ hội giữa nhiều mức. Chính vì bảng chung trộn giả thuyết với dữ liệu, nó cần vai và quyền ghi theo từng mục; nếu không, đó là đường rửa thông tin.
- **Predictive processing và active inference.** Dự đoán từ trên xuống gợi ý các vùng cần đọc lại và độ chính xác cần đạt. Quy tắc xét việc ghi một cách đọc vào vùng dùng chung là đề xuất riêng cho Safeguard, dựa trên yêu cầu độc lập ở tầm nhìn §4 và HYP-005.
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

C1 và C2 là hai cách kiểm luồng phản hồi và việc ghi dùng chung. C3 là cách tạo và cân luận cứ, có thể ghép với C1 hoặc C2. Các lựa chọn A–C về biểu diễn và mạng xét kiểu tổ chức dữ liệu và nơi khám phá. Vì vậy có nhiều tổ hợp tương thích. Chẳng hạn lõi quan hệ có kiểu A có thể giữ luận cứ C3 với chính sách phản hồi C1. Lõi nhiều góc nhìn B có thể hỗ trợ vùng nháp C2 trong khi vẫn duy trì góc nhìn luận cứ. Cách dò rồi xác minh ở ứng viên biểu diễn C tương thích với cả hai chính sách khi phép kiểm và quyền ghi được xác định rõ.

**Thử trên T1–T4 (suy luận).**

| | C1 | C2 | C3 |
|---|---|---|---|
| **T1** QR, ảnh thay thế | Giải mã QR tất định; sổ cam kết ghi người gửi tự thay khẳng định. Nhận ra được nếu có sự kiện sửa | Như C1; thêm diễn giải có điều kiện “ảnh thay thế là để đổi người nhận” | Luận cứ “người nhận đổi sau yêu cầu” có tiền đề là hai phiên bản; tự sửa không phải căn cứ độc lập |
| **T2** quyền uy, tín hiệu yếu, thiếu vắng | Đặc trưng L3 có từ dưới lên; thiếu vắng cần kỳ vọng từ tri thức miền | Giả thuyết “mạo danh” hướng tìm kênh chính thức; phải ghi phạm vi tìm | Luận cứ lệch chuẩn và thiếu vắng (có LR theo d); đếm trùng là rủi ro chính |
| **T3** tài khoản nhiều hội thoại | Đồng nhất theo khóa và biến thể, lọc quyền trước | Giả thuyết hướng tìm liên hội thoại; nâng quan hệ chỉ theo tiêu chí đồng nhất | Luận cứ có thể nêu “giá trị tài khoản xuất hiện trong nhiều hội thoại đã đối chiếu”, kèm phạm vi quyền và căn cứ nối. Danh tính người nhận, vai người trong hội thoại và tính độc lập của các lần xuất hiện cần kiểm riêng. Các lần xuất hiện có thể cùng quy về một nguồn hoặc một kịch bản |
| **T4** ca lành, giải thích đến muộn | Tính lại khi có lời giải thích; phụ thuộc vào việc có giả thuyết lành tính | Giả thuyết lành tính phải có trong tập; nếu không thì báo nhầm | Lời giải thích là undercutter; sức nặng theo khả năng kiểm và độc lập của nguồn, vì kẻ gian cũng đưa lời giải thích |

**Theo điều kiện quan sát (suy luận, áp cho cả ba).**

| Điều kiện | Còn gì | Suy giảm chính |
|---|---|---|
| Đầy đủ nội dung | L1–L6, F1–F5 | Chi phí, đếm trùng |
| Một phần | Có thể hiểu các khía cạnh còn đủ ngữ cảnh | Khi thiếu đoạn gốc, cần ghi phần tham chiếu hoặc cam kết chưa xác định. Giá trị của phép tìm rỗng tùy độ phủ của dấu hiệu cụ thể |
| Thiếu sự kiện sửa, xóa, đổi quyền | Như trên ở thời điểm đọc | Diễn giải và sổ cam kết có thể cũ; T1 có thể bỏ lỡ việc thay ảnh; phải kiểm lại quyền khi dùng ([Q-024](../warning-lifecycle/q024-paper-analysis.md)) |
| Chỉ metadata | F3, F4 theo thời gian và quan hệ, F8 tra cứu | Không có L1–L6, không có F2. Thu thập (hỏi người dùng) thành nguồn nội dung chính, nên giá trị và chi phí của câu hỏi tăng |
| Chỉ phần người dùng tự gửi | Hiện vật người dùng chọn (ảnh chụp, đoạn chuyển tiếp) | Thiên lệch chọn: người dùng gửi điều làm họ lo; thiếu ngữ cảnh L2 và L6; tỷ lệ nền khác hẳn; có thể có thiên lệch chọn. Ghi riêng phần do người dùng chủ động gửi và phần được cung cấp sau khi hệ hỏi, khi biết được nguồn gốc hành động |

## 9. Giao diện với ba vùng còn lại

- **Biểu diễn và mạng (Researcher).** Năng lực cần:
  - cách đọc thay thế kèm nghĩa của độ chắc;
  - ba phép so tách riêng (giống, là cùng, xác nhận độc lập);
  - **sổ cam kết theo từng bên**, có phiên bản;
  - bản ghi **phạm vi tìm và kết quả rỗng**;
  - quan hệ ứng viên có cờ “do yêu cầu theo giả thuyết”;
  - lọc quyền trước khi sinh ứng viên.

  Năng lực trả về mạng: mệnh đề kèm vai, vết căn cứ và vết sinh ra (gồm ảnh hưởng lên phạm vi và thứ tự chọn, kể cả khi truy xuất không trả mục nào); không trả kết luận đánh giá.
- **Harness (Engineer).** Năng lực khai báo: chi phí dự kiến, khả năng làm đổi quyết định trước hạn, kết quả từng phần, các phương án thay thế, và tính bất định giữa các lần chạy.
  - Harness thực thi quyền ghi theo vai: ai được tạo gốc quan sát, ai được nâng quan hệ.
  - Harness ghi hành động có tác động ra ngoài (hỏi, tra cứu) để quan sát sau đó mang dấu “sau tác động”.
  - Với năng lực không tất định, giữ phán đoán cũ để ổn định là dùng lại diễn giải cũ. Đây là xung đột đã nêu ở [phiếu Q-024](../warning-lifecycle/q024-paper-analysis.md).

## 10. Câu hỏi mở có thể làm đổi thiết kế (xếp theo ảnh hưởng)

Câu 1 và câu 3 được phân tích tiếp ở [bài con](understanding-and-inference-mechanisms.md#7-câu-hỏi-mở-xếp-theo-mức-có-thể-đổi-thiết-kế): K1 tách theo bốn hiện tượng, và phép thử độ nhạy với giả định phụ thuộc.

1. **Cổng nâng cấp có kiểm được không?** Khi một năng lực mờ (mô hình ngôn ngữ) có giả thuyết trong ngữ cảnh, có cách nào chứng minh lựa chọn của nó không phụ thuộc giả thuyết? Nếu chưa kiểm được cổng cho đầu ra sinh với giả thuyết trong ngữ cảnh, C2 vẫn có thể dùng vùng nháp cho phân tích có điều kiện. Việc ghi dùng chung cần một phép xác minh đáp ứng cùng điều kiện độc lập như C1. Tương đương tính lại theo V3 còn phụ thuộc vào đầu vào, mốc biết, quyền và quy tắc so kết quả.
2. **Đối chiếu với quy trình hợp lệ đã xác minh đóng vai trò bao nhiêu trong căn cứ thực tế, so với mẫu hành vi và tín hiệu yếu?** Nếu vai trò đó lớn, một nguồn tri thức về quy trình hợp lệ là thành phần cốt lõi, và câu hỏi về dữ liệu chuyển thành câu hỏi về tri thức miền. Trả lời được một phần bằng phương án B, không cần thực nghiệm.
3. **Mô hình hóa phụ thuộc giữa các tín hiệu ở mức kịch bản bằng gì,** khi chưa có dữ liệu đồng xuất hiện? Nếu không làm được, phép gộp tín hiệu (T2) có thể cân sai theo cả hai chiều và chỉ nên đọc như thứ hạng, không phải mức tin.
4. **Sinh giả thuyết đủ mở để luôn có lời giải thích lành tính cụ thể (T4) đến mức nào,** và kiểm việc đó ra sao? Câu này quyết định báo nhầm ở các ca lành khó.
5. **Hành động thu thập (hỏi người dùng, tra cứu) có được phép không, và với người dùng nào?** Đây là quyết định sản phẩm và pháp lý; nó quyết định năng lực 4 có tồn tại không. Đặc biệt quan trọng khi chỉ thấy metadata hay phần người dùng gửi.
6. **Diễn giải nhiều lượt có cần sổ cam kết tường minh,** hay một năng lực đọc lại toàn bộ hội thoại là đủ ổn định? Kết quả Laban gợi ý là cần, nhưng chưa đo trên hội thoại lừa đảo.

**Nếu cần thực nghiệm sau này (chỉ nêu, để Research Lead trình người dùng).**
- **Câu 1:** Nếu cần một phép thử sau này, giữ nguyên luồng quan sát được phép, mốc biết, cấu hình và trạng thái đầu tương đương rồi chỉ đổi kết luận cũ. So các cách đọc, nguồn và thứ hạng có tác dụng với lựa chọn, mục ghi dùng chung và tập căn cứ mà lượt độc lập thực sự thấy. Có đối chứng cố ý để kết luận cũ lọt vào bước chọn. Có lượt chỉ đổi ngữ cảnh được phép, đủ khả năng làm đổi cách đọc theo dự kiến. Với năng lực không tất định, cần so với dao động khi giữ nguyên điều kiện, theo tiêu chí đã chốt trước. Nếu đổi giả thuyết đang xét, báo riêng kết quả của vùng nháp và kết quả được nâng dùng chung. Ca hư cấu có nhập nhằng chủ đích và cách đọc được ghi nhận trước có thể làm lộ đường ảnh hưởng trong phạm vi đó. Đánh giá chất lượng cách đọc cần tiêu chí riêng chấp nhận nhiều diễn giải có căn cứ và có trường hợp kỳ vọng phải sửa khi quan sát đổi.
- **Câu 2 và 3:** có thể dùng ví dụ tự viết để phản biện một quy tắc gộp cụ thể. Ước lượng tần suất lệch chuẩn hay phân bố đồng xuất hiện ngoài thực tế cần căn cứ miền phù hợp.

## Lịch sử hiểu biết

- 2026-12-07: khởi tạo trong đợt nghiên cứu nền tảng; chưa chạy hay đo gì; chờ Researcher phản biện.
- 2026-12-07: áp phiếu phản biện của Researcher (chấp nhận có sửa): địa vị theo từng đầu ra, L1–L6 là khung đề xuất, điều kiện của công thức thiếu vắng, phụ thuộc xét có điều kiện, cổng nâng cấp kiểm cả cách chọn tập căn cứ, C3 ghép được với C1/C2 và A–C, giới hạn nguồn.
- 2026-12-07: nối với [bài con về cơ chế hiểu ngữ nghĩa và suy luận](understanding-and-inference-mechanisms.md).
