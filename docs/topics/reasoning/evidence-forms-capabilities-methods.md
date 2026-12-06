# Căn cứ của đánh giá nguy cơ, năng lực cần có và các họ phương pháp

Tóm tắt: **Tổng hợp tài liệu bước 1, 2026-12-07; chưa chạy hay đo gì.** Căn cứ của một đánh giá nguy cơ có ít nhất tám dạng khác nhau. Các thực nghiệm đã làm chỉ chạm hai dạng, và cả hai chỉ ở dạng tường minh trên ca hư cấu. Mười yêu cầu năng lực dưới đây viết không gắn công nghệ. Không họ phương pháp nào đáp ứng đủ: mỗi họ mạnh ở vài yêu cầu và yếu ở vài yêu cầu khác. **Đề xuất:** coi thông tin trong không gian biến đổi là tập căn cứ nhiều dạng, có kiểu và nguồn (một lựa chọn biểu diễn; không phải kết luận về cấu trúc của bài toán), rồi chọn phương pháp theo từng yêu cầu thay vì chọn một cấu trúc chung.
Bí danh: dạng căn cứ, evidence forms, năng lực cần có, họ phương pháp, argumentation, lập luận có phản bác, bằng chứng tích lũy, subjective logic, bất thường theo ngữ cảnh, căn cứ thiếu vắng, dang can cu, nang luc can co, ho phuong phap
Rà soát lần cuối: 2026-12-07

**Cách đọc.** Ba thứ được tách riêng: *năng lực* muốn nghiên cứu (mục 2), *cách biểu diễn* năng lực đó (mục 3), *cách thực nghiệm và đo* (mục 1 cột cuối, mục 4–5). Chỉ dùng kết quả đã qua Reviewer của EXP-001 đến EXP-006 ở đúng phạm vi đã ghi trong từng `results.md`. Với EXP-005 và EXP-006 chỉ đọc kế hoạch và `results.md`, không đọc mã hay đầu ra thô. Nguồn mới và mức đọc ghi ở [thủ pháp và tiến trình lừa đảo](../../sources/scam-persuasion-and-process-models.md), [bất thường](../../sources/anomaly-detection-survey-chandola-2009.md), [lập luận và kiểm chứng tuyên bố](../../sources/argumentation-defeasible-and-claim-verification.md), [tích lũy căn cứ](../../sources/evidence-accumulation-and-uncertainty-formalisms.md). Xử lý khi thông tin bị xóa, sửa, mất hiệu lực hay có phản chứng do Engineer viết riêng; ở đây chỉ tham chiếu chéo (xem [vòng đời cảnh báo](../warning-lifecycle/README.md), ASM-002).

## 1. Các dạng căn cứ

**Suy luận từ tài liệu và từ chính các thực nghiệm; không phải phân loại đầy đủ hay loại trừ nhau.** Một căn cứ có thể thuộc nhiều dạng.

| # | Dạng | Điều tài liệu nói (dữ kiện) | Thực nghiệm đã chạm, và phạm vi | Chưa chạm |
|---|---|---|---|---|
| F1 | **Mâu thuẫn hoặc phù hợp giữa các phát biểu và nguồn** | FEVER tách Supported, Refuted, NotEnoughInfo; kappa 0,68 giữa người. ACH đề nghị tìm căn cứ phân biệt giả thuyết. | EXP-005 và EXP-006: mâu thuẫn tường minh giữa yêu cầu và bản ghi qua giá trị, vai, người nhận, bản sửa, tham chiếu gián tiếp, nối nhiều bước; ca hư cấu do đội viết, hai người gán nhãn khớp hoàn toàn. | Mâu thuẫn mơ hồ hoặc nhiều nguồn tranh chấp; nguồn có thẩm quyền khác nhau; mâu thuẫn không nằm trong cùng phạm vi tra. |
| F2 | **Thủ pháp thao túng** (gấp gáp, quyền uy, bí mật, thiện cảm) | Bảy nguyên lý của Stajano và Wilson (Time, Social Compliance, Need and Greed...); [Butavicius](../../sources/persuasion-in-phishing-experiments.md) thấy viện dẫn quyền uy khiến người ta tin liên kết an toàn hơn; Whitty mô tả foot-in-the-door, khủng hoảng, door-in-the-face. Đều mô tả người bị lừa, không đo bộ phát hiện. | Chỉ gián tiếp: nhánh từ khóa K (EXP-005) và đường tắt bề mặt T (EXP-006, AUC 0,553) là đối chứng, không phải căn cứ. Không thực nghiệm nào dùng thủ pháp làm căn cứ. | Toàn bộ. Thủ pháp có ở cả tin hợp lệ (nhắc hạn thật), nên là căn cứ yếu một mình. |
| F3 | **Bất thường so với ngữ cảnh hay lịch sử** | Chandola phân bất thường điểm, theo ngữ cảnh, tập thể; “ngữ cảnh phải được chỉ rõ như một phần của việc đặt bài toán”. | Không. | Toàn bộ; cần đường cơ sở theo người dùng hoặc cuộc trò chuyện, có hệ quả riêng tư. |
| F4 | **Diễn tiến theo thời gian và giai đoạn** | Whitty: grooming rồi mới xin tiền, quay lại grooming nếu chưa sẵn sàng. PreScam: đối chứng chỉ dùng số lượt vượt các LLM zero-shot được thử. | EXP-005 và EXP-006: ba mốc cắt cố định; EXP-001 và EXP-003 đo vòng đời cảnh báo và vòng kín, không phải giai đoạn của lừa đảo. | Giai đoạn như căn cứ; thứ tự và nhịp của yêu cầu; ca nhiều ngày. |
| F5 | **Thiếu vắng điều lẽ ra phải có** | SEP: suy luận từ không thấy là bác bỏ được và phụ thuộc quy ước; FEVER có NotEnoughInfo. Schum xếp chứng cứ vắng mặt thành một loại (qua trang thứ cấp). | Chỉ nhãn `insufficient` ở EXP-005, là nhãn quyết định chứ không phải dạng căn cứ. | Cần kỳ vọng rõ (điều gì lẽ ra có) và phạm vi quan sát (D8: đầy đủ, một phần, chỉ metadata). |
| F6 | **Tích lũy nhiều tín hiệu yếu** | SPRT và CUSUM cộng dồn theo từng quan sát; logic chủ quan cho độ không chắc chắn giảm khi có thêm quan sát (`u = 2/(r+s+2)`); bất thường tập thể. | Không. EXP-005 và EXP-006 lấy điểm lớn nhất qua ba mốc, không phải cộng dồn. | Cộng dồn khi nhiều tín hiệu không độc lập (cùng nguồn) và đánh đổi độ trễ so với báo nhầm. |
| F7 | **Độ tin cậy và độc lập của nguồn** (căn cứ về căn cứ) | Schum tách veracity, objectivity, observational sensitivity (thứ cấp); undercutting trong SEP là nghi ngờ mối nối chứ không phản bác kết luận. | EXP-004: nguyên tắc độc lập giữa các lần đánh giá, chuỗi nguồn gốc, phạm vi hẹp, vòng hở; EXP-006: vai tự khai và đã xác minh. | Nguồn xác minh giả; độ tin cậy thay đổi theo thời gian. |
| F8 | **Căn cứ từ bên ngoài và từ phản ứng của người dùng** | Danh sách chặn có độ trễ chín giờ và kẻ gian thử trước (ghi chú thu thập thông tin). | EXP-003 đo phản ứng trong vòng kín tối thiểu, chưa dùng làm căn cứ. | Tra cứu ngoài; hỏi lại người dùng; kết quả sai hoặc trễ. |

**Suy luận.** Chuỗi yêu cầu, bản ghi, mâu thuẫn là một trường hợp của F1 (kèm một phần F7) trong điều kiện ca tường minh, không phải cấu trúc chung của mọi căn cứ. Hai dạng F2 và F6 thường không có điểm xác định nơi “đã đủ căn cứ”; khác với F1.

Phản chứng và mất hỗ trợ (xem [thay đổi thông tin](../warning-lifecycle/information-change.md)) là quan hệ giữa một căn cứ và một kết luận, không phải dạng căn cứ; mọi dạng F1–F8 đều có thể đóng vai ủng hộ hay phản chứng.

## 2. Năng lực cần có

**Đề xuất.** Viết thành yêu cầu kiểm được, không gắn phương pháp. Mỗi yêu cầu nêu điều một phép thử phải quan sát. Đánh số R1–R10 để so ở mục 3.

- **R1. Phân vai và truy nguồn.** Mỗi mẩu mang vai (quan sát, lời khẳng định của một nguồn, suy diễn, kết luận) cùng nguồn gốc. *Kiểm:* đổi kết luận cũ không đổi biểu diễn dùng chung (đã thử trong phạm vi hẹp, vòng hở: HYP-005, EXP-004).
- **R2. Dùng được mọi dạng căn cứ.** Mỗi dạng F1–F8 có thể là căn cứ của một đánh giá, và truy lại được nội dung, nguồn, thời điểm quan sát và hiệu lực, phạm vi, độ bất định và độ độc lập của nó.
- **R3. Khám phá quan hệ chưa tường minh.** Đưa ra ứng viên liên quan trong ngân sách cố định và nhận ra quan hệ thật. *Kiểm:* độ phủ ứng viên và độ đúng của phán định tách riêng (Q-004).
- **R4. Liên kết muộn hai chiều.** Một căn cứ đến sau làm căn cứ cũ thành ủng hộ hay bị bác bỏ. *Kiểm:* phát lại từng tiền tố ([liên kết muộn](../information-network/late-linking.md)).
- **R5. Phân biệt các loại thay đổi.** Xóa, sửa, hết hiệu lực, mất hỗ trợ, phản chứng, mất quyền đọc là các sự kiện khác nhau với hiệu ứng khai báo được lên biểu diễn, quan hệ, đánh giá và cảnh báo; không mặc định giữ hay thu hồi (ASM-002). *Kiểm:* mỗi loại có hiệu ứng ghi rõ và tái hiện được.
- **R6. Kết hợp căn cứ yếu mà không đếm trùng.** Nhân đôi cùng một nguồn không tăng điểm; hai nguồn độc lập thì tăng. *Kiểm:* thử nhân bản và thử độc lập.
- **R7. Phân biệt chưa biết, không có và không được xem.** *Kiểm:* ba trạng thái cho cùng một khoảng trống cho ba kết quả đánh giá có thể khác nhau (D8).
- **R8. Giải thích và phản biện được.** Mỗi kết luận chỉ ra căn cứ ủng hộ, phản chứng, giải thích lành tính, và cho biết kết luận đổi thế nào nếu một căn cứ bị bỏ. *Kiểm:* người chấm xác nhận căn cứ thật hỗ trợ mệnh đề; bỏ một căn cứ đổi kết luận đúng như khai báo.
- **R9. Điểm có nghĩa xác định.** Phân biệt xác suất đủ căn cứ, xác suất biến cố và mức hỗ trợ của mệnh đề (Q-005). *Kiểm:* hiệu chỉnh theo từng đại lượng.
- **R10. Chi phí, độ trễ và quyền riêng tư giới hạn.** Chi phí mỗi sự kiện không phụ thuộc cả độ dài hội thoại; dữ liệu rời hệ thống tối thiểu; xóa kéo theo dẫn xuất. *Kiểm:* đo theo độ dài và số thay đổi; chi phí không tăng bậc hai theo độ dài.

R1–R10 là khung năng lực chung và [V1–V8](../warning-lifecycle/information-change.md#4-yêu-cầu-năng-lực-kiểm-được) là phần chi tiết về vòng đời cảnh báo.

| R (khung chung) | V (chi tiết vòng đời) |
|---|---|
| R1 phân vai và truy nguồn | V1 |
| R5 phân biệt loại thay đổi | V2, V4 |
| R8 giải thích và phản biện | V1, V3, V7 |
| R10 chi phí, độ trễ, quyền riêng tư | V5, V6, V8 |

## 3. Các họ phương pháp

**Dữ kiện từ nguồn và suy luận.** Mức đọc nguồn ghi ở ghi chú nguồn; “Y” là đáp ứng được về nguyên tắc, “một phần” là cần thêm thành phần khác. Bảng không xếp hạng và không nói họ nào tốt hơn.

| Họ | Đáp ứng | Không đáp ứng | Đánh đổi chính | Nguồn |
|---|---|---|---|---|
| **A. Biểu diễn có kiểu, đồ thị theo thời gian, phân giải thực thể tăng dần** | R1, R2 (một phần), R4 (gộp và tách lại cụm khi có bằng chứng mới), R10 (một phần) | R6 (không có ngữ nghĩa xác suất), phán định quan hệ có kiểu như bác bỏ; R7 một phần | Gruenheid: thời gian giảm 76,7–95,7% so với chạy lại toàn bộ cho gom cụm tương quan, với kết quả tương tự; hàm tương đồng cặp là đầu vào. Zep cạnh có bốn mốc, cạnh cũ hết hiệu lực khi LLM thấy mâu thuẫn; chi phí nạp tin không được báo. | [mạng thông tin](../information-network/README.md), [Gruenheid](../../sources/gruenheid-incremental-record-linkage-2014.md), [Zep](../../sources/zep-graphiti-temporal-memory-2025.md) |
| **B. Duy trì phụ thuộc và sửa đổi niềm tin** (khung nhìn tăng dần, TMS, AGM) | R5 (mất hỗ trợ), R1, R4 một phần | Tìm quan hệ mới; cộng dồn tín hiệu yếu; R6 | Cần phụ thuộc khai báo sẵn; tập hỗ trợ tối tiểu có thể lớn. Sửa đổi niềm tin cho từ vựng (mở rộng, thu hẹp, sửa đổi), không cho chi phí. | [DRed và ATMS](../../sources/incremental-maintenance-and-truth-maintenance.md), [AGM](../../sources/belief-revision-agm-sep.md) |
| **C. Xác suất, mạng Bayes, logic chủ quan, kiểm định tuần tự** | R6, R7 (độ không chắc chắn tường minh), R9, R10 (rẻ) | Khám phá cấu trúc; chọn toán tử; R4 | Cần tiên nghiệm và độc lập; toán tử hợp nhất không kết hợp. Kết hợp nguồn phụ thuộc làm sai điểm (tài liệu cảnh báo, chưa đo trên hội thoại). | [tích lũy căn cứ](../../sources/evidence-accumulation-and-uncertainty-formalisms.md) |
| **D. Lập luận có phản bác** (khung công kích, rebutting và undercutting, ngữ nghĩa sức mạnh) | R8, R5 (hiệu ứng phản chứng xác định bởi đồ thị), R7 một phần, F1 và F7 | Cộng dồn nhiều tín hiệu yếu độc lập nếu không mô hình thêm; R3 | ArgLLM cho tính đơn điệu có chứng minh và độ chính xác ngang chuỗi suy luận trên ba bộ tuyên bố (qua tóm tắt); sức mạnh gốc do mô hình ngôn ngữ ước lượng; không báo chi phí. Độ phức tạp và động học khi thêm xóa luận cứ: chưa đọc được. | [lập luận](../../sources/argumentation-defeasible-and-claim-verification.md) |
| **E. Thống kê bất thường theo ngữ cảnh** | F3, F6 một phần | R8; căn cứ có nguồn gốc | Mỗi họ có giả định riêng; ngữ cảnh phải được chỉ rõ; cần đường cơ sở theo người, vấn đề riêng tư. | [Chandola](../../sources/anomaly-detection-survey-chandola-2009.md) |
| **F. Vector và truy xuất ngữ nghĩa** | R3 (ứng viên), R10 (chi phí truy vấn) | R1, R6, R8; gắn giá trị vào đúng vai | EXP-002: kết hợp với định tuyến theo khóa chỉ hơn +2,78 điểm (khoảng tin cậy [0; 8]), ca văn bản. LoCoMo-Plus: các hệ truy xuất mất 23–30 điểm khi gợi ý và câu sau ít trùng từ. | [EXP-002](../../experiments/EXP-002-hybrid-retrieval/results.md), [LoCoMo](../../sources/conversational-memory-and-multi-turn-benchmarks.md) |
| **G. Mô hình ngôn ngữ** (đọc, trích, giải thích) | R2 (trích dữ kiện có kiểu), R3 (phán định), R8 (giải thích), F2, F5 | R6, R9 nếu đứng riêng; ổn định khi thông tin đến dần | Laban: giảm trung bình 39% khi thông tin đến theo lượt, đưa đáp án sớm; EXP-005: R với Qwen3 ≤ 8B gần như không có cảnh báo có căn cứ; EXP-006 (điều kiện thử một mô hình chỉ chọn phương án): 3/36 và 4/36 đủ căn cứ. Đọc lại tiền tố tốn `n(n+1)/2` lần đọc. | [bộ nhớ hội thoại](../../sources/conversational-memory-and-multi-turn-benchmarks.md), [EXP-006](../../experiments/EXP-006-relation-extraction/results.md) |
| **H. Kết hợp** (mô hình trích dữ kiện có kiểu rồi lưu và suy luận bằng họ A–E) | Về nguyên tắc cả R1–R10, mỗi yêu cầu giao cho họ phù hợp | Lỗi nhân qua các tầng | EXP-006 nhánh A là một ca hẹp; với quan hệ chuẩn (nhánh O) chỉ 6/36 cảnh báo đủ chuỗi theo kiểm cấu trúc, chưa chấm nghĩa, nên tầng diễn đạt căn cứ là một biến riêng. ArgLLM là ca hẹp khác. Chưa có so sánh các tổ hợp. | EXP-006, ArgLLM |

## 4. Chỗ cần điều chỉnh trong tài liệu hiện có

**Chỉ nêu và đề xuất; chưa sửa.** Các điểm dưới đây là chỗ cấu trúc của bộ ca hay bộ chấm đang được viết như bản chất của bài toán.

| Chỗ | Hiện ghi | Vấn đề | Đề xuất sửa |
|---|---|---|---|
| `topics/reasoning/README.md`, lịch sử 2026-12-07; `EXP-006/results.md` “Hiểu được gì” | “Năng lực ‘cảnh báo có căn cứ’ hụt ở khâu lập chuỗi căn cứ đầy đủ” | “Đủ căn cứ” là kiểm cấu trúc theo khuôn EXP-006 trên ca tra chuỗi tường minh; viết như năng lực chung | Đổi thành “trong bộ ca tra chuỗi tường minh của EXP-006, khâu nối đủ các mắt và nêu căn cứ là chỗ hụt”; ghi rõ F1 là dạng được thử |
| `topics/reasoning/README.md`, ý Q-007 | “Thiếu quan sát là một điều kiện bất định, không phải bằng chứng” | Chặt hơn tài liệu: thiếu vắng của điều lẽ ra phải có có thể là căn cứ nếu có kỳ vọng và phạm vi quan sát | Đổi thành “không mặc định là bằng chứng; có thể là căn cứ khi có kỳ vọng và phạm vi quan sát xác định” |
| EXP-006 plan, “Khuôn quan hệ chung” và [ứng viên EXP-006](exp006-relation-extraction-candidate.md) | Kiểu quan hệ (yêu cầu, xác nhận, vai, tham chiếu, liên kết phản chứng) | Là lược đồ của thực nghiệm; dễ bị đọc như lược đồ của mạng thông tin | Ghi “lược đồ của EXP-006”; Q-003 và Q-004 giữ trung lập |
| `topics/information-network/incremental-review.md`, ví dụ “mã K” | Liên kết duy nhất là trùng định danh | Chỉ một kiểu liên kết (F1, đồng nhất) | Thêm chú thích “một kiểu liên kết”; nêu thêm ví dụ F3, F5 khi có |
| `topics/warning-lifecycle/README.md`, HYP-003 | Theo dõi căn cứ kiểu TMS cho kết luận do mô hình sinh | Đặt họ B ở trung tâm trước khi so với họ D | Phát biểu theo yêu cầu R5 và R8, họ B là một ứng viên |
| `topics/evaluation`, “ca dương có cơ hội”, “cửa sổ đủ căn cứ” | Có một điểm xác định mà căn cứ trở nên đủ | Đúng với F1, không đúng với F2, F4, F6 nơi tín hiệu tích dần | Ghi là giả định của bộ chấm, và nêu cách chấm khác khi căn cứ tích dần |
| `topics/reasoning/held-out-scam-families.md`, “họ” | Họ giữ lại | EXP-006 đã chia theo cơ chế nối (vai, bản sửa, tham chiếu...), không theo loại lừa đảo (đầu tư, giả danh, hẹn hò...) | Ghi rõ hai cách chia là khác nhau; kết luận “họ mới” chưa kiểm cho loại lừa đảo |

## 5. Câu hỏi mở

**Chỉ nêu, không thiết kế.** Cột cuối: dữ liệu và bộ chấm hiện có có đại diện được câu hỏi không.

| Câu hỏi | Tài liệu trả lời được không | Có thể cần thực nghiệm | Dữ liệu và bộ chấm hiện có |
|---|---|---|---|
| Q-A. Dạng căn cứ nào (F2–F8) thực sự xuất hiện và quyết định trong lừa đảo qua tin nhắn tiếng Việt? | Không: chỉ có mô tả nạn nhân và dữ liệu nước ngoài, tổng hợp hoặc hồi cứu | Có thể: khảo sát ca thật hoặc báo cáo công khai (cần quyền) | Không: ca tự viết toàn F1 tường minh |
| Q-B. Căn cứ yếu cộng dồn thế nào khi nhiều tín hiệu không độc lập? | Một phần: hình thức hóa có, không có dữ liệu hội thoại | Có | Không: bộ chấm theo mốc cắt cố định |
| Q-C. Thiếu vắng có phải căn cứ, và khi nào? | Một phần: định nghĩa có, tỷ lệ báo nhầm không | Có thể | Không |
| Q-D. Liên kết muộn hai chiều ở khoảng cách lớn và hội thoại dài | Một phần (đã có ghi chú) | Có thể, rẻ | Một phần: ca EXP-006 có nối nhiều bước; chưa có thẻ khoảng cách |
| Q-E. Tầng diễn đạt căn cứ tự nó giới hạn kết quả bao nhiêu (EXP-006 nhánh O)? | Không | Có: chưa tách trích và khuôn | Đúng phạm vi EXP-006 |
| Q-F. Tổ hợp nào (A đến E) đáp ứng R1–R10 ở chi phí chấp nhận được? | Không: chưa ai so | Cần, nhưng sau khi chốt câu hỏi và dữ liệu đại diện | Không mặc định tái dùng |
| Q-G. Hiệu ứng của từng loại thay đổi (xóa, sửa, mất hiệu lực, mất hỗ trợ, phản chứng) lên đánh giá và cảnh báo | Phần do Engineer làm | — | EXP-001 đo vòng đời với hai nhãn ASM-002 |
| Q-H. Điểm nguy cơ có hiệu chỉnh theo nghĩa nào (Q-005)? | Một phần | Có | Chưa |

**Suy luận về dữ liệu.** Bộ ca EXP-005 và EXP-006 đại diện được F1 tường minh và khâu nối quan hệ, nhưng không đại diện được câu hỏi về F2, F3, F5, F6 hay về loại lừa đảo thật; bộ chấm “đủ chuỗi” sẽ không thấy lợi ích của phương pháp dựa vào các dạng đó.

## Lịch sử hiểu biết

- 2026-12-07: khởi tạo từ tài liệu; chưa chính thức hóa câu hỏi mới. Nhiều PDF không trích được (xem ghi chú nguồn); các ô qua tóm tắt công cụ đã đánh dấu.
