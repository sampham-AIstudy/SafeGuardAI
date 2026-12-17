# Cấu trúc nào chứa được quan hệ tường minh, tiềm ẩn và quan hệ phát hiện muộn?

[Bản tổng hợp sau phản biện: hai cơ chế hiểu diễn tiến khi chưa có câu hỏi](hieu-dien-tien-khi-chua-co-cau-hoi.md).

[Hai phương án từ liên tưởng đến lời nhắc có căn cứ, minh họa trên cùng một cuộc trao đổi](tu-lien-tuong-den-loi-nhac.md).

[Đối chiếu đồ thị từng tin với phiên bản, phần đính kèm và khả năng phát lại của Lab](message-graph-engineering.md).

Tóm tắt: Q-003 và Q-004 đã trả lời một phần. **Suy luận, tin cậy cao về khả năng biểu đạt.** Nhiều họ mô hình chứa được một quan hệ có định danh, nhiều vai trò, hai trục thời gian và căn cứ, với mức công sức khác nhau. **Đề xuất, tin cậy trung bình.** Khi thông tin đổi, vừa rà các quan hệ phụ thuộc, vừa tìm lại chi tiết cũ theo khóa và ngữ cảnh bị tác động. Điểm xếp hạng ứng viên, bằng chứng của liên kết và kết luận rủi ro cần có ngữ nghĩa riêng. Chưa đo chi phí hoặc chọn công nghệ.
Bí danh: information network, evolving information space, knowledge graph, temporal graph, temporal property graph, RDF-star, hypergraph, factor graph, bitemporal, provenance, truth maintenance, incremental view maintenance, blocking, entity resolution, ANN, link prediction, không gian thông tin biến đổi, quan hệ nhiều ngôi, quan hệ muộn, xem lại căn cứ, mang thong tin, khong gian thong tin bien doi, do thi, do thi thoi gian, do thi tri thuc, quan he nhieu ngoi, quan he muon, hai truc thoi gian, truyen nguyen can cu, sinh ung vien, du doan lien ket, xem lai can cu
Rà soát lần cuối: 2026-12-09

Mạng từng tin có thể đưa một ảnh cũ trở lại qua câu tham chiếu trung gian. Điểm cạnh chỉ gợi ý đọc lại; sự kiện đến sau còn có thể đổi cách hiểu giữa hai tin cũ. [Cơ chế hình thành, tìm lại và rà liên hệ giữa các tin](message-relations-and-attention.md) · [Phân tích ngày 12/12](../../project/hieu-hoi-thoai-2026-12-12.md).

[Hai vật trong cùng ảnh: ngữ cảnh làm đổi cách hiểu và cách sửa quan hệ ở lượt sau](quy-chieu-theo-ngu-canh.md).

[Căn cứ nhận ra cùng khoản hoặc công việc dù đổi cách gọi, và khi nào cần hỏi lại](obligation-reference.md).

[Giữ nhiều cách hiểu, sửa liên hệ khi có tin mới và chọn điều cần kiểm](incremental-reference.md).

[Đề cử và chấm cạnh ngay khi tin đến, với điểm, căn cứ và bất định có thể cập nhật](arrival-edge-scoring.md).

[Mạng mỗi tin một nút: cập nhật cạnh cũ, lan điểm và đối chiếu với chỉ mục phẳng](dynamic-message-graph.md).

[Từ câu hỏi ngầm đến đầu mối cần tìm, kể cả ở lượt dễ đoán](qud-retrieval-seeds.md).

## Vì sao quan trọng với Safeguard

- Mạng thông tin hỗ trợ [suy luận](../reasoning/README.md) trên hội thoại và các thông tin liên quan. Cách biểu diễn phải giữ được ý nghĩa của quan hệ khi có bản sửa, thay thế, xóa hoặc đến muộn. [Vision, câu hỏi mở về biểu diễn](../../vision.md#các-câu-hỏi-mở-về-biểu-diễn).
- **Quyết định (D7).** Xét các tình huống trên [nền tảng nhắn tin mô phỏng](../simulated-platform/README.md). Có thể điều chỉnh những gì Safeguard thấy, quyền, thứ tự và thời gian giao sự kiện. Các giới hạn của API có thật là tình huống tham chiếu.

## Hiểu biết hiện tại

- **Đề xuất, tin cậy trung bình cho Safeguard.** Mô tả mỗi lần quan hệ xuất hiện bằng mã và phiên bản, loại quan hệ, thành phần theo vai trò, phạm vi định danh, khoảng hiệu lực và mốc biết hoặc thay đổi. Ghi từng căn cứ và phản chứng, các gốc chung, quy tắc hoặc phiên bản bộ sinh. Ví dụ, ảnh và OCR của chính ảnh đó chỉ tạo thêm đường dẫn xuất từ cùng gốc. Một bộ ba giống nhau có thể được nhiều nguồn phát biểu ở các mốc khác nhau. [Ranh giới dữ kiện và diễn giải](../fact-vs-interpretation/README.md), [RDF và thông tin nguồn](../../sources/n-ary-and-hyper-relational-graphs.md).
- **Suy luận, tin cậy cao.** Tách lần nguồn cho rằng quan hệ có hiệu lực khỏi thời điểm Safeguard đủ thông tin để dùng quan hệ. Với bản sửa đến muộn, hỏi được cả “lúc đó hệ thống biết gì?” và “giờ hệ thống biết gì về lúc đó?”. Kết quả phụ thuộc phạm vi quan sát và phần lịch sử được phép giữ. [Thời gian hai trục](../../sources/temporal-database-jensen-1992.md), [đồ thị hai trục và truy vấn as-of](../../sources/rost-bitemporal-property-graph.md), [ví dụ tổng hợp](incremental-review.md#ví-dụ-tổng-hợp-với-hai-mốc-thời-gian).
- **Suy luận.** Giữ bốn vai trò lôgic của thông tin khi chúng dùng chung một kho, gồm hiện vật quan sát, mệnh đề trích xuất, quan hệ suy diễn dùng chung và kết luận rủi ro của từng lần đánh giá. Trạng thái chưa kiểm, thiếu căn cứ, có tranh chấp và bị phản bác cần phân biệt. Độ tương đồng, độ tin cậy phép trích xuất và xác suất quan hệ đúng, nếu có, đo các đại lượng khác nhau. [Q-001, Q-015 và HYP-005](../fact-vs-interpretation/README.md), [factor graph](../../sources/kschischang-factor-graphs.md).

### So sánh cấu trúc cho Q-003

Tiêu chí chung gồm giữ vai trò quan hệ nhiều ngôi, truy vấn hai trục thời gian, truy nguyên và diễn đạt độ không chắc chắn, cùng chi phí đọc, ghi và thu hồi. Bảng nêu **Dữ kiện từ nguồn** về từng mô hình và **Suy luận** về đánh đổi khi áp dụng.

| Cấu trúc | Cách giữ quan hệ và thời gian | Độ không chắc chắn và truy nguyên | Đánh đổi cần đo | Căn cứ |
|---|---|---|---|---|
| Đồ thị thuộc tính thời gian | Cạnh nhị phân có mã và hai khoảng thời gian trong TPGM của Gradoop. Với nhiều vai trò, thêm nút cho lần xảy ra quan hệ và các cạnh có nhãn vai trò. | Gắn phạm vi, phiên bản và trạng thái vào nút/cạnh; thêm liên kết từ kết quả đến từng căn cứ. | Đọc lân cận trực tiếp thuận cho liên kết cặp. Quan hệ nhiều ngôi thêm bước duyệt; nút bậc cao có thể khuếch đại chi phí khi thu hồi. | [TPGM](../../sources/rost-bitemporal-property-graph.md) |
| Hypergraph có vai trò hoặc mệnh đề siêu quan hệ | Một hyperedge hoặc mệnh đề có nhiều thành phần. Giữ vai trò bằng nhãn ở từng chỗ gắn hoặc bằng bộ ba chính kèm qualifiers như StarE khi có quan hệ chính tự nhiên. Gắn riêng phiên bản và khoảng thời gian. | Mỗi lần quan hệ có thể gắn thêm metadata và căn cứ. Cần ngữ nghĩa riêng cho quan hệ suy ra, mâu thuẫn và xác suất. | Giữ ngữ cảnh chung của nhóm. Chiếu một quan hệ thành các cặp phải giữ mã quan hệ gốc nếu cần phục hồi nhóm và vai trò. Cần đo chi phí truy theo từng vai trò và sửa từng thành phần. | [W3C n-ngôi và StarE](../../sources/n-ary-and-hyper-relational-graphs.md) |
| Đồ thị tri thức RDF có provenance | Định danh thực thể quan hệ n-ngôi và nối tới các vai trò. Named graph có thể nhóm dữ liệu theo nguồn theo quy ước ứng dụng. RDF 1.2, phát triển từ hướng RDF-star, có triple term và reifier cho phát biểu riêng. | PROV mô tả dẫn xuất. Tham chiếu một phát biểu giúp lưu việc một nguồn đưa ra phát biểu đó. Ngữ nghĩa nguồn, xác suất và hai trục thời gian cần mô tả thêm. | Có lợi khi cần từ vựng trao đổi rõ. Đọc theo thời gian và nguồn có thêm phép nối. RDF 1.2 Concepts đang là bản dự thảo Candidate Recommendation tại ngày đọc. | [RDF 1.1, RDF 1.2 và PROV](../../sources/n-ary-and-hyper-relational-graphs.md) |
| Bản ghi quan hệ và bảng vai trò có phiên bản | Mốc đối chiếu để so sánh: một bản ghi cho lần quan hệ, các bảng vai trò, phiên bản và căn cứ, truy vấn theo hai trục. | Có thể ghi tường minh gốc, trạng thái hoặc điểm của từng lần sinh. | Kiểm hai trục và quyền bằng truy vấn xác định. Duyệt sâu theo liên kết tăng phép nối; so độ phức tạp truy vấn và độ trễ với các biểu diễn đồ thị. | [Quan hệ n-ngôi](../../sources/n-ary-and-hyper-relational-graphs.md), [thời gian hai trục](../../sources/temporal-database-jensen-1992.md) |
| Factor graph | Factor nối một nhóm biến, chẳng hạn các khả năng định danh có chung nguồn. Có thể thêm biến theo thời gian nếu bài toán cần. | Cho phép mô hình hóa phụ thuộc xác suất bằng các factor đã định nghĩa. Cần liên kết ngoài ngữ nghĩa sum-product để truy nguồn, quản lý phiên bản và hiệu lực. | Phù hợp để thử suy luận trên một bài toán con có biến và tham số rõ. Sum-product chính xác trên đồ thị không chu trình theo mô hình, còn có vòng thường là xấp xỉ. | [Factor graph](../../sources/kschischang-factor-graphs.md) |
| Đồ thị tri thức thời gian và mô hình hoàn thiện liên kết | TComplEx là ví dụ xếp hạng liên kết từ bộ bốn chủ thể, quan hệ, đối tượng, thời gian. Kiểu quan hệ và thời gian giúp ưu tiên ứng viên. | Điểm dự đoán chỉ có nghĩa theo mô hình và giao thức đánh giá. Hai trục, quan hệ nhiều vai trò và hỗ trợ khi thu hồi cần được biểu diễn thêm. | Cần có lịch sử phù hợp để huấn luyện, kiểm rò rỉ từ tương lai và đo chi phí cập nhật theo tải. Bài toán nhận ra liên kết quá khứ nhờ dữ kiện đến muộn khác với dự đoán cạnh tương lai. | [TComplEx, EdgeBank và TGB 2.0](../../sources/temporal-knowledge-graph-prediction.md) |

**Đề xuất.** So các cách mã hóa trên cùng tập truy vấn: lấy đủ vai trò và nguồn của một phát biểu, hỏi tại một mốc hiệu lực với hai mốc biết, và thu hồi căn cứ mà vẫn giữ kết quả nếu còn hỗ trợ độc lập. Các hàng trong bảng trả lời những phần khác nhau của bài toán. Giữ được quan hệ nhiều ngôi chưa bảo đảm suy luận xác suất đúng hay cập nhật tăng dần nhanh.

### Sinh ứng viên và xem lại chi tiết cũ cho Q-004

- **Suy luận.** Tin mới là một điểm bắt đầu để xem lại các liên kết đã biết. Duyệt các cạnh hiện có chỉ nhìn thấy những gì đã nối: một lời nhắc về ảnh cũ có thể chưa có cạnh tới ảnh. Duyệt qua nút chung như “người gửi” lại có thể kéo vào gần cả lịch sử. Việc xác định quan hệ nào đáng xét có thể nảy sinh trong lúc suy luận. Tìm được một cạnh thuộc loại đã biết và nhận ra một đặc tính trước đây chưa được coi là có ý nghĩa là hai kết quả khác nhau. [Phân tích D31](../design-space/system-picture.md#phân-tích-cho-d31), [khám phá quan hệ có nghĩa](../representation/feature-formation-and-meaningful-relations.md#3-khi-nào-một-quan-hệ-giúp-hiểu-và-suy-luận).
- **Suy luận.** So mọi cặp không hướng trong một phạm vi có `n(n−1)/2` lần so khi có `n` mẩu tin. Với mỗi thay đổi, có thể tìm theo khóa đã chuẩn hóa, loại quan hệ, vai trò, phạm vi định danh và khoảng hiệu lực. Đây là dạng **blocking**, tức chỉ so các bản ghi chung khối. Khóa phổ biến vẫn có thể tạo khối lớn, còn khóa thiếu hoặc OCR sai làm rơi ứng viên. Dùng nhiều khóa bổ sung và kiểm số ứng viên so với độ thu hồi sau lọc. [Blocking](../../sources/blocking-and-ann.md).
- **Đề xuất.** So thêm truy vấn lân cận có chọn lọc, tìm vector gần đúng (ANN) theo kho dữ liệu đủ quyền và điểm dự đoán liên kết theo thời gian. Dùng để đề cử và xếp hạng trước bước xác minh bằng căn cứ cụ thể. ANN có thể bỏ sót hàng xóm và không biết vai trò. Mô hình học cần vượt baseline khóa, lân cận và nhớ cạnh cũ trong điều kiện mẫu âm khó. [HNSW](../../sources/blocking-and-ann.md), [EdgeBank và TGB 2.0](../../sources/temporal-knowledge-graph-prediction.md).
- **Đề xuất.** Một thay đổi có thể làm kết quả cũ mất hoặc có thêm hỗ trợ. Nó cũng có thể làm chi tiết chưa nối trở nên liên quan. Để rà kết quả cũ, dùng phụ thuộc ngược và tính lại phần bị tác động, theo các ý tưởng từ duy trì khung nhìn và truth maintenance. Để nối chi tiết mới nhận ra, tìm lại trong lịch sử theo dấu hiệu cũ lẫn mới. Giới hạn phạm vi, số bước mở rộng hoặc số ứng viên là đánh đổi phải đo. [DRed và ATMS](../../sources/incremental-maintenance-and-truth-maintenance.md), [các tình huống cập nhật](incremental-review.md#cập-nhật-theo-thông-tin-phát-sinh).

**Liên kết đến muộn.** [Ghi chú liên kết muộn](late-linking.md) đối chiếu các cơ chế cập nhật và truy tìm. EXP-006 đã dừng ở tập phát triển. Độ phủ theo khoảng cách và chi phí xét lại theo độ dài hội thoại vẫn chưa được đo. [Kết quả EXP-006](../../experiments/EXP-006-relation-extraction/results.md#giới-hạn).

## Câu hỏi và giả thuyết

### Q-003 — Cấu trúc nào chứa được quan hệ nhiều chiều, có thời gian và có độ không chắc chắn?

Trạng thái: mở, **đã trả lời một phần**. **Tin cậy cao** về khả năng biểu đạt với định danh lần xuất hiện, vai trò, nguồn và hai mốc thời gian. **Tin cậy trung bình** về cách bố trí các trường cho Safeguard. **Chưa biết** cách nào đạt chất lượng và chi phí phù hợp dưới tải mô phỏng.

2026-12-05: phác thảo → mở (đối chiếu [các cấu trúc](#so-sánh-cấu-trúc-cho-q-003)).

### Q-004 — Sinh ứng viên quan hệ tiềm ẩn thế nào, và khi nào cần xem lại một chi tiết cũ?

Trạng thái: mở, **đã trả lời một phần**. **Tin cậy cao** về khả năng giới hạn số phép so khi dùng phạm vi và ngân sách. **Tin cậy trung bình** về cơ chế phối hợp cập nhật quan hệ và tìm liên kết mới. **Chưa biết** độ thu hồi, chi phí khi khối phình và chất lượng ứng viên trong hội thoại.

2026-12-05: phác thảo → mở (đối chiếu [các cách sinh ứng viên](#sinh-ứng-viên-và-xem-lại-chi-tiết-cũ-cho-q-004) và [phép đo đề xuất](incremental-review.md#đề-xuất-phép-đo-trên-nền-tảng-mô-phỏng)).

### Q-018 — Giới hạn phạm vi xem lại nào giữ được liên kết có căn cứ đến muộn với chi phí phù hợp?

Trạng thái: phác thảo. Xét riêng phạm vi định danh đủ quyền, giới hạn thời gian, số hàng xóm và số lần kiểm mỗi sự kiện. Liên quan Q-004 và các phép đo theo từng mốc biết.

### HYP-006 — Tra lại theo khóa ngoài cửa sổ gần sẽ tìm được thêm liên kết lần đầu khi căn cứ đến muộn

Trạng thái: phác thảo. **Giả thuyết.** Trong luồng mô phỏng có khóa ổn định và căn cứ đến sau cửa sổ gần, bổ sung tra lịch sử theo khóa và phạm vi sẽ tăng tỷ lệ tìm được liên kết lần đầu so với chỉ dùng cửa sổ gần, với cùng ngân sách ứng viên và cách xác minh. Chia kết quả theo độ phổ biến của khóa, mức nhiễu và khoảng cách thời gian.

## Hệ quả cho các chủ đề khác

- **Biểu diễn.** Giữ vai trò của thành phần, phạm vi định danh, phiên bản và gốc của dữ liệu trích xuất. Ứng viên ANN hoặc cặp chung khóa có thể lưu để kiểm tiếp với vai trò và nguồn rõ ràng. [Biểu diễn thông tin](../representation/README.md).
- **Suy luận và vòng đời cảnh báo.** Rà mất căn cứ ở biểu diễn rồi đánh giá mới bằng các căn cứ đang được phép. Liên kết mất hỗ trợ khác với liên kết đã bị phản bác. Sau đánh giá mới mới so với cảnh báo cũ để quyết định thao tác hiển thị. [Suy luận](../reasoning/README.md), [vòng đời cảnh báo](../warning-lifecycle/README.md).
- **Đo lường và mô phỏng.** Giữ riêng thời điểm hiệu lực, thời điểm hệ thống có thể biết và thời điểm sinh ứng viên. Chú giải cả quan hệ có căn cứ ở từng tiền tố. Tách độ phủ sinh ứng viên, chất lượng kiểm chứng, chi phí cập nhật và kết quả cảnh báo. [Đo lường](../evaluation/README.md), [nền tảng mô phỏng](../simulated-platform/README.md).

## Điều còn thiếu

- **Chưa biết.** Mức chi tiết truy nguyên nào đủ, tập luật nào cần chạy tăng dần và khi nào tính lại toàn phần rẻ hơn. Cần kiểm tải có khối lớn, quan hệ đệ quy, nhiều phiên bản đến sai thứ tự và mất quyền.
- **Chưa biết.** Cách tra cơ sở nào đủ cho đa số quan hệ, khi nào tìm vector gần đúng hoặc dự đoán liên kết theo thời gian có ích cho hội thoại. EXP-007 ghi nhận lỗi tạo liên kết và lỗi suy luận khi đã cấp quan hệ chuẩn, trên hai cặp ca chữ phát triển. Chưa đo được độ phủ và chi phí của các cơ chế tìm liên kết đến muộn trong luồng dài hoặc đa phương thức. [Kết quả EXP-007](../../experiments/EXP-007-s1-text-diagnostic/results.md#kết-quả-theo-mốc).

## Lịch sử hiểu biết

- 2026-12-04: khởi tạo. Cùng ngày, theo D5, bổ sung ý không gian thông tin biến đổi.
- 2026-12-04: thêm yêu cầu về căn cứ của quan hệ, gốc chung và thời gian hai trục, từ Q-001.
- 2026-12-05: trả lời một phần Q-003 và Q-004 từ nguồn gốc. Tách cấu trúc lưu, cập nhật căn cứ và tìm ứng viên. Thêm Q-018, HYP-006 và bài con về rà lại quan hệ theo thời gian.
- 2026-12-06: thêm [ghi chú liên kết thông tin đến muộn](late-linking.md): các hướng đã có, phần không cần đo, phiên bản nhỏ nhất nếu cần, và nới lỏng lỗ hổng gốc quan sát của EXP-004 (giả thuyết).
- 2026-12-09: phân biệt duyệt mạng hiện có với khám phá liên kết và cập nhật tình trạng EXP-006.
- 2026-12-12: bổ sung phương án chấm liên hệ theo từng tin, lý do cần đọc qua nhiều cạnh và phép đối chiếu với các cách tìm căn cứ hiện có. [Cơ chế và câu hỏi nghiên cứu](message-relations-and-attention.md).
