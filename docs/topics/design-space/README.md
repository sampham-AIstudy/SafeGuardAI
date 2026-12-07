# Không gian thiết kế Safeguard: tổng hợp đợt nghiên cứu nền tảng

**Tóm tắt.** Đợt này ghép bốn vùng nghiên cứu (biểu diễn, mạng thông tin, năng lực, Harness) thành một không gian thiết kế. Ba trục chọn lựa có thể đổi độc lập với nhau. Có một bộ yêu cầu chung để so các thiết kế, và sáu câu hỏi quyết định. Đây là tổng hợp và phân tích trên giấy. Chưa chọn kiến trúc hay công nghệ, chưa đo thiết kế nào.

**Trạng thái.** Bản của Research Lead. Engineer đã phản biện và chấp nhận có sửa; các sửa đã được áp. Bốn tài liệu nguồn đã qua phản biện chéo và được sửa (bản năng lực sửa ở `f36e5ec`). Đây là tri thức dùng tiếp được với mức căn cứ đã ghi, chưa phải nguyên tắc thiết kế được người dùng chấp nhận (D17).

**Nguồn:**
- [Biểu diễn](../representation/mathematical-representation-and-preservation.md) và [mạng thông tin](../information-network/relation-discovery-and-lifecycle.md), Researcher, `d3c072d` (đã sửa ở `bddbfec`);
- [Harness](../harness/README.md), Engineer, `a241dad` (đã sửa ở `53fe7bc`);
- [Năng lực và tương tác](../reasoning/capabilities-and-interaction.md), Reviewer, `0a47ae0` (đã sửa ở `f36e5ec`).

**Phạm vi bằng chứng.** Đợt này phân tích trên giấy và đối chiếu tài liệu. Những kết quả đã đo, như EXP-004 và EXP-006, là bằng chứng từ đợt trước và giữ nguyên phạm vi. Ở EXP-006, con số 6/36 là kiểm cấu trúc của nhánh được cấp sẵn quan hệ chuẩn, chưa chấm nghĩa.

**Rà soát lần cuối.** 2026-12-07.

## 1. Hiểu biết hình thành trong đợt

1. **Hai nghĩa của "thống nhất"** (Researcher).
   - Nghĩa thứ nhất: một miền chung bảo toàn những phép toán đã nêu, từ đo gần cho tới hợp thành nếu cấu trúc cho phép.
   - Nghĩa thứ hai: nhiều biểu diễn phối hợp với nhau qua định danh, mốc thời gian, quyền và vết nguồn.

   Cần chỉ ra phép nào phải chính xác, phép nào được gần đúng, và phần nào phải kiểm lại từ hiện vật gốc. Một không gian vector không tự giữ đúng chữ số, vai hay nguồn gốc.
2. **Diễn giải có thể bị bác bỏ** (Reviewer). Nhiều diễn giải về hành vi, ý định và hàm ý có thể bị bác bỏ khi ngữ cảnh đổi. Mỗi diễn giải cần gắn với phiên bản và đoạn ngữ cảnh đã dùng. Các cách đọc còn tranh chấp phải được giữ lại nếu chúng có thể làm đổi đánh giá. Sáu mức hiểu ngữ nghĩa trong bản năng lực là một khung phân tích.
3. **Giả thuyết và phần dùng chung** (Reviewer; có tiền đề ở Q-015 và EXP-004).
   - Giả thuyết được phép hướng việc tìm và tạo diễn giải có điều kiện trong một lượt.
   - Khi đưa kết quả vào phần dùng chung, căn cứ và tiêu chí chấp nhận phải độc lập với việc kết quả có lợi cho giả thuyết nào.
   - Giữ hai vết: vết căn cứ, và vết lý do đi tìm (gồm phạm vi đã tìm và kết quả rỗng).
   - Quan sát xuất hiện sau một câu hỏi hay một cảnh báo phải mang vết của tác động đó.
   - Các vết này giúp kiểm tra, nhưng chưa tự khử được thiên lệch tìm kiếm. Cổng nâng cấp còn phải kiểm cách chọn tập căn cứ: thứ tự kiểm và điểm dừng.
4. **Vòng đời quan hệ** (Researcher). Với quan hệ do hệ suy ra, phải kiểm các tập hỗ trợ còn hiệu lực và còn quyền trước khi rút quan hệ. ATMS và DRed là hai cơ chế duy trì trong phạm vi giả định hoặc luật đã khai báo. Phản chứng có thể làm đổi sức hỗ trợ ngay cả khi đầu vào vẫn hợp lệ.
5. **Quyền và chọn ứng viên** (Researcher, áp vào chỉ mục ở Harness). Khi chính sách cấm ảnh hưởng của mục ngoài quyền, thì việc chọn ứng viên, xếp hạng và độ phủ được công bố đều phải theo miền được phép. Lọc sau khi đã cắt top-k thì không đủ:
   - nếu điểm tính theo từng cặp, mục mất quyền chỉ chiếm chỗ của mục hợp lệ;
   - nếu điểm phụ thuộc toàn tập, ảnh hưởng còn lan sang cả các mục hợp lệ.
6. **Phân bổ công sức trong Harness** (Engineer; Reviewer bổ sung). Phân ngân sách theo khả năng một phép kiểm, hoặc một nhóm phép kiểm, cải thiện được quyết định trước hạn, có tính đến độ gấp, chi phí và quyền.
   - Kết quả về muộn chỉ dùng được khi phụ thuộc, quyền theo mục đích và mục tiêu vẫn còn hợp lệ.
   - Thay một năng lực phải giữ nguyên các cam kết về ngữ nghĩa và hành vi mà bước sau dựa vào.
7. **Tín hiệu yếu và quy trình hợp lệ** (Reviewer).
   - Nhiều dấu hiệu trong cùng một lời nói phải được xét chung nguồn và phụ thuộc, không đếm như các xác nhận độc lập.
   - Sự thiếu vắng có sức nặng tùy theo điều lẽ ra phải xuất hiện, và tùy khả năng hệ phát hiện được nó.
   - Đối chiếu với quy trình hợp lệ là một hướng có thể phân biệt được, nếu có căn cứ về quy trình, ngoại lệ và phạm vi. Chưa biết hướng này mạnh đến đâu so với mô hình tín hiệu yếu.
8. **Sinh giả thuyết** là một năng lực riêng (Reviewer). Nếu bỏ qua khả năng thu hộ hợp lệ, hệ dễ đọc chênh lệch tên thành dấu hiệu rủi ro (T4).

## 2. Ba trục chọn lựa và các tổ hợp

Khi so thiết kế, tách riêng các trục chọn lựa:
- **nơi biểu diễn và khám phá**;
- **điều kiện để đưa kết quả vào phần dùng chung**;
- **cách chọn tác vụ**;
- **cách duy trì dẫn xuất**.

Cascade và blackboard chủ yếu khác nhau ở cách chọn tác vụ. Dataflow có phiên bản trả lời cách duy trì kết quả và theo dõi tiến độ, nên dùng được dưới cả hai cách chọn tác vụ. Cách lấy luận cứ làm trung tâm (C3) cắt ngang các trục: nó tổ chức việc cân luận cứ và có thể ghép với nhiều phương án.

**Bảng ghép ký hiệu** (theo đề xuất của Reviewer):

| Biểu diễn và mạng | Harness | Phối hợp năng lực |
|---|---|---|
| A. Đại số có kiểu | A. Cascade | C1. Một chiều, phản hồi bằng yêu cầu |
| B. Lõi nguồn gốc, nhiều góc nhìn | B. Dataflow có phiên bản (ghép được với A hoặc C) | — |
| C. Khám phá rồi kiểm | C. Blackboard theo mục tiêu | C2. Hai vùng, có cổng nâng cấp |
| — | — | C3. Luận cứ (cắt ngang) |

**Ba tổ hợp minh họa.** Đây chỉ là ví dụ, chưa khoanh vùng hết các khả năng.
- **Ghép 1: tính lại đầy đủ.** A + cascade + C1. Dùng làm mốc so.
- **Ghép 2: lõi nguồn gốc với khung nhìn duy trì.** B + dataflow + C1. Có thể so riêng với C3.
- **Ghép 3: khám phá và cổng nâng cấp.** C + blackboard + C2. Nếu cổng chưa kiểm được, kết quả vẫn ở vùng tạm, hoặc được tính lại từ đầu vào độc lập trước khi đưa vào dùng chung. Như vậy tổ hợp này không thu về Ghép 1.

**Hai tổ hợp chéo nên phân tích trước** (Engineer đề xuất):

| Tổ hợp | Tách được câu hỏi gì | Điểm chịu tải |
|---|---|---|
| B + cascade + dataflow + C1 | Khi thứ tự kiểm giữ nguyên, cập nhật tăng dần cho phần tất định có giúp ở T1 và T3 so với tính lại không | Rút quyền hàng loạt làm tăng cập nhật và chi phí duy trì |
| B + blackboard + dataflow + C2 giữ nháp theo lượt | Cho đổi thứ tự kiểm ở T2 và T4: phép kiểm nào được ưu tiên, phép nào phải đi thành nhóm, kết quả nào được đưa vào dùng chung | Giới hạn kích hoạt lại, rà căn cứ ở cổng, kiểm phiên bản khi tác vụ trả kết quả chậm |

**Sửa 2026-12-07 (người dùng chỉ ra).** Hai tổ hợp chéo trên khác nhau ở **hai** trục cùng lúc (cascade/blackboard và C1/C2), nên so trực tiếp chúng không tách được ảnh hưởng riêng của trục nào. Câu cũ "mỗi lần so chỉ đổi một trục" không đúng với chính hai tổ hợp này. Khi cần tách ảnh hưởng, dùng các phép so có đối chứng sau, cùng giữ B + dataflow:
- **So cách chọn tác vụ:** B + cascade + dataflow + C1 với B + blackboard + dataflow + C1.
- **So điều kiện vào phần dùng chung:** B + blackboard + dataflow + C1 với B + blackboard + dataflow + C2. Với cascade, C2 chỉ còn vùng nháp theo từng lượt; cần ghi rõ nếu dùng cặp cascade + C1/C2.
- **Tương tác giữa hai trục:** chỉ đọc sau khi có hai phép so trên; hai tổ hợp chéo ở bảng là hai góc của phép so 2×2 này.

**Các trục chưa độc lập hoàn toàn (suy luận, chưa phân tích đủ).** Một số điều kiện tương thích đã thấy:
- Biểu diễn C (khám phá trong không gian chung) cần một điều kiện đưa vào dùng chung chặt, nên phụ thuộc trục điều kiện.
- C2 cần nơi giữ nháp; blackboard có sẵn nơi đó, cascade phải thêm.
- Duy trì tăng dần đối chiếu được với tính lại (V3) cho phần tất định; mục được nâng từ đầu ra không tất định không có phép kiểm đó, nên cách duy trì phụ thuộc vào việc phần dùng chung chứa gì.
- Các trục hiện có chủ yếu là trục tổ chức và duy trì thông tin. Chưa có trục tương xứng về cơ chế cảm nhận, hiểu ngữ nghĩa, khám phá quan hệ có ý nghĩa và suy luận; đây là việc của đợt tiếp theo.

Mỗi tổ hợp phải được đối chiếu đủ năm điều kiện quan sát. Với điều kiện chỉ có metadata, hoặc chỉ có phần người dùng tự gửi, ghi rõ kết luận nào chỉ dừng ở mức ứng viên hay thiếu căn cứ.

## 2b. Trục về cơ chế hình thành và khai thác hiểu biết (bổ sung 2026-12-07, chưa phản biện chéo)

Bổ sung theo nhận xét của người dùng rằng các trục ở §2 chủ yếu là trục tổ chức và duy trì. Nguồn: [hình thành đặc trưng và quan hệ có nghĩa](../representation/feature-formation-and-meaningful-relations.md) (Researcher, `b0ecdb1`), [cơ chế hiểu và suy luận](../reasoning/understanding-and-inference-mechanisms.md) (Reviewer, `2aec16c`), [tri thức quy trình hợp lệ](../reasoning/legitimate-process-knowledge.md) (Engineer, `07f5514`). Tất cả là đề xuất trên giấy.

| Trục | Phương án | Phụ thuộc đã thấy (suy luận) |
|---|---|---|
| **F. Đặc trưng phải nhạy với khác biệt nào** | Đặc trưng tường minh theo miền; biểu diễn học dùng chung nhiều tác vụ; phối hợp nhãn miền với tự giám sát. Mỗi phép hỏi (đọc chính xác, truy xuất, quyết định trước hạn) có đích riêng | Một phép rút gọn dùng chung cho cả ba đích có thể xung đột; nối với ma trận bảo toàn ở bản biểu diễn |
| **X. Ngữ cảnh tham gia ở đâu khi xác lập quan hệ** | Đặc trưng và ứng viên tái dùng rồi kiểm theo truy vấn; hoặc đọc chung đầu mút, vùng và câu hỏi | Bộ đọc chung chỉ giúp khi tập ứng viên còn chứa đúng mục; câu hỏi đi vào phép trích thì đổi điều kiện ghi dùng chung |
| **U. Nơi suy luận chung diễn ra** | P1 đề xuất–kiểm; P2 vị từ mờ trong logic xác suất; P3 lược đồ trung gian do mô hình mờ lấp; P4 mô hình mờ cân toàn cục; P5 luận cứ (= C3) | P4 khó có cổng kiểm được nên ghép với C1 và tính lại; P3, P5 có biến trung gian nên hợp dataflow; P1 hợp biểu diễn C. **X và U chồng một phần** (cùng hỏi ngữ cảnh và giả thuyết đi vào phép tính mờ đến đâu); cần làm rõ trước khi dùng cả hai |
| **G. Nguồn sinh giả thuyết** | Thư viện đóng; sinh mở; lai có giả thuyết dư và đối ứng lành tính | Thư viện phụ thuộc tri thức miền (K3); sinh mở đưa ảnh hưởng diễn giải vào bước sinh |
| **D. Xử lý phụ thuộc giữa căn cứ** | Giả định độc lập; mô hình sinh tường minh; gộp thận trọng; kiểm quyết định ở hai mốc (độc lập và trùng thông tin) | Mô hình sinh cần dữ liệu đồng xuất hiện; gom theo gốc cần vết nguồn của biểu diễn B |
| **S. Trạng thái hội thoại** | Đọc lại toàn bộ; sổ cam kết tường minh theo bên; lai | Sổ cần biểu diễn có phiên bản theo bên |
| **B. Biểu diễn bất định** | Một điểm; theo loại (nhập nhằng, thiếu tri thức, thiếu giả thuyết, ngoài phân phối, không quan sát được) | Theo loại cần trường trong hợp đồng Harness; ngoài phân phối làm hỏng chính các ước lượng độ tin |
| **V. Tiêu chí thu thập** | VOI; EIG; heuristic phân biệt; kèm một phép tìm có thể làm yếu giả thuyết dẫn đầu | Dùng chung ước lượng với lập lịch thích nghi (K4) |
| **T. Dạng tri thức quy trình** | Luật có phạm vi và ngoại lệ; khung nghiệp vụ theo vai; mẫu tiến trình; truy xuất tài liệu lúc đánh giá; tri thức ẩn trong mô hình học | Đối chiếu mâu thuẫn tường minh cần ít tri thức; lệch chuẩn và suy từ thiếu vắng phụ thuộc nhiều nhất. Chưa có căn cứ coi đây là một thành phần lõi riêng |

**Điểm hội tụ độc lập giữa các bản.** Researcher và Reviewer, viết riêng, cùng định nghĩa một quan hệ hay một căn cứ là *có ý nghĩa cho suy luận* khi nó làm đổi sức phân biệt giữa các giả thuyết cạnh tranh hoặc làm đổi quyết định trước hạn, không phải khi nó đúng hay giống. Engineer đi tới cùng hướng ở K3: tri thức quy trình có giá trị ở chỗ phân biệt được lời giải lành tính với lừa đảo. Researcher còn tách xác suất thành công thành `P(O)·P(C|O)·P(V|C,O)` (quan sát được, ứng viên tới được bước kiểm, kiểm đúng). Điều này khớp mẫu P1 của Reviewer: bước kiểm tốt không bù được ứng viên đã mất, và bộ sinh thấy giả thuyết có thể làm lệch cả tập.

**Điều chỉnh câu hỏi quyết định (đề xuất).**
- **K1 tách theo hiện tượng:** K1-diễn giải (giả thuyết chọn cách đọc; đo bằng lợi do chọn cách đọc), K1-tập căn cứ (thiên lệch do chính sách tìm khi bộ cân không dựa khả năng), K1-tiền đề (kết luận quay lại làm tiền đề). Việc giả thuyết chọn chỗ tìm là hợp lệ khi bộ cân dùng khả năng của mọi kết quả, kể cả kết quả rỗng; phần này chuyển sang K4. Phép thử "giữ quan sát, chỉ đổi giả thuyết" chỉ kiểm K1-diễn giải và K1-tiền đề.
- **K7 (mới): nơi suy luận chung diễn ra (trục U).** Lược đồ trung gian giữ được bao nhiêu lợi ích của suy luận chung cho L3–L5? Câu trả lời quyết định K1 có kiểm được không và dẫn xuất có duy trì tăng dần được không.
- **K8 (mới): nhận ra điều chưa biết.** Tập giả thuyết có đủ không (giả thuyết dư, đối ứng lành tính), và tách được các loại bất định đến đâu với năng lực mờ.
- **K3 đổi cách hỏi:** tri thức quy trình biểu diễn, thu thập, cập nhật theo cách nào, và mỗi cơ chế phụ thuộc vào nó đến đâu.

## 3. Yêu cầu chung để so các thiết kế

- Phân biệt quan sát, lời khẳng định, diễn giải và kết luận. Kết quả của một lần đánh giá độc lập phải truy được tới căn cứ hợp lệ, và không dùng kết luận cũ làm tiền đề.
- Phân biệt độ gần, đồng nhất và xác nhận độc lập.
- Chỉ chấp nhận kết quả trong phạm vi quyền, phiên bản và mục đích còn hiệu lực đã được xác nhận.
- Với dẫn xuất tất định được duy trì tăng dần: đối chiếu với tính lại trên cùng đầu vào được phép, cùng mốc biết, mốc hiệu lực và quy tắc (V3), kể cả rà phụ thuộc khi quyền đổi (V6). Với bộ đánh giá không tất định thì cần tiêu chí riêng về phân phối và độ ổn định.

**Cơ chế ứng viên, chưa phải bất biến:**
- hai vết;
- ranh giới tiếp nhận có thể gồm nhiều điểm, nhưng gốc quan sát phải đối chiếu được với sự kiện nguồn;
- cổng nâng cấp;
- kiểm quyền khi chọn và kiểm lại lúc dùng.

Khi nền tảng không báo thay đổi và không có đường đối soát, hiệu lực hiện tại của kết quả được ghi là chưa xác nhận.

**Đánh đổi của chỉ mục dùng chung.** Với điểm tính theo từng mục và đủ ứng viên hợp lệ, lọc ngay trong truy vấn hoặc tìm bù vẫn cho kết quả đúng trên một chỉ mục chung. Ngược lại, truy xuất gần đúng, có giới hạn duyệt, hoặc dùng thống kê, cụm và đường lan truyền toàn mạng thì phải kiểm thêm. Phân vùng chỉ mục làm tăng bộ nhớ và kéo dài việc cập nhật quyền hàng loạt.

**Kiểm quyền và thời điểm hoàn tất là hai việc tách nhau.** Lần kiểm quyền phải gắn với phiên bản ghi, hoặc với điều kiện lúc thực hiện tác động. Các mốc sau đều riêng biệt:
- nội bộ chấp nhận kết quả;
- rà xong các dẫn xuất;
- nền tảng nhận cập nhật;
- người xem thấy cập nhật.

## 4. Các câu hỏi quyết định thiết kế

| Điểm | Câu hỏi | Tài liệu đã đụng tới | Hệ quả |
|---|---|---|---|
| **K1. Đưa vào dùng chung** | Căn cứ và tiêu chí nào đủ để một quan hệ hay diễn giải được dùng chung? Khi chưa chứng minh được sự độc lập với giả thuyết, phần nào chỉ giữ trong lượt và phần nào phải tính lại từ đầu vào độc lập? | Năng lực §7–10, Mạng §2, §7 | Quyết định mức tương tác hai chiều được phép |
| **K2. Độ mịn của phụ thuộc** | Chính sách cấm loại ảnh hưởng nào? Theo dõi ảnh hưởng qua chỉ mục, điểm, cụm và cache theo từng mục hay theo phạm vi? | Mạng §7, Biểu diễn §7, Harness §8 | Ranh giới phân vùng, việc tính lại, phạm vi xóa, cách kiểm độ phủ |
| **K3. Chuẩn và phụ thuộc giữa các tín hiệu** | Quy trình hợp lệ và ngoại lệ nào áp dụng? Tách được tác động của lệch chuẩn, thiếu vắng và tín hiệu cùng kịch bản bằng căn cứ gì? Tri thức đó biểu diễn, thu thập và khai thác được theo những cách nào, và các phương pháp phụ thuộc vào tri thức miền đến mức nào? | Năng lực §6.4, §10, Biểu diễn §7 | Có thể đổi đầu vào và cơ chế suy luận. Chưa kết luận tri thức quy trình phải là một thành phần lõi riêng. Quy trình hợp lệ cần nguồn có thẩm quyền |
| **K4. Giá trị đào sâu và giới hạn hành động** | Phép kiểm hay nhóm phép kiểm nào phân biệt được các giả thuyết trước hạn? Tốn gì? Có được hỏi người dùng hoặc tra cứu ngoài không? | Harness §2, §8, Năng lực §4–5 | Chọn cascade hay lập lịch thích nghi; năng lực thu thập. Quyền hỏi là ràng buộc riêng |
| **K5. Nhất quán khi công bố** | Phiên bản, quyền và tác động ra ngoài đồng bộ tới mốc nào? Khi thiếu tín hiệu thu hồi, xác nhận hay sửa được phần nào? | Harness §3, §8, Biểu diễn §7, Q-024 | Ranh giới kiểm, khả năng hủy, trạng thái "chưa xác nhận" |
| **K6. Chi phí, độ trễ và cô lập tải** | Một khóa phổ biến, hoặc thu hồi quyền liên hội thoại, làm lan công việc tới đâu? Giữ tiến độ cho các hội thoại khác bằng cách nào? | Harness §5, §8, Mạng §7 | Tổ hợp phù hợp. Chưa đặt con số khi chưa có căn cứ |

K1–K6 hình thành từ không gian thiết kế hiện tại nên không bao phủ đủ mọi vấn đề; được thêm, đổi ưu tiên hay bỏ khi hiểu biết thay đổi. Một số khía cạnh của K2, K4, K5 và K6 cũng có thể thử ở quy mô nhỏ, cục bộ, trên ca hư cấu, không riêng K1.

Thêm hai điều kiện dùng để đánh giá mọi tổ hợp:
- **Nghĩa hợp đồng khi thay năng lực:** hai năng lực trả cùng một trường vẫn có thể khác nghĩa điểm, khác phạm vi hay khác tác động phụ.
- **Độ ổn định khi chạy lại.**

## 5. Đợt này thu hẹp khoảng cách tới đâu

**Đã thu hẹp,** ở mức hình thành ứng viên và điều kiện để so:
- tách được các nghĩa của biểu diễn thống nhất;
- xác định nơi cần truy nguồn và thu hồi ảnh hưởng;
- nhận ra cách chọn tác vụ có thể thay đổi độc lập với cách giữ dẫn xuất.

Các tình huống T1–T4 làm lộ những lỗi có thể bác bỏ một bảo đảm thiết kế: dùng kết quả của ảnh cũ cho phiên bản mới, mất ứng viên hợp lệ sau khi lọc, hoặc đưa cách đọc có điều kiện vào phần dùng chung.

**Chưa có:**
- bằng chứng về tính khả thi đầu-cuối, hay thứ hạng giữa các tổ hợp;
- cơ chế để đạt từng mức cảm nhận và hiểu ngữ nghĩa;
- cách kiểm cổng khi năng lực đã thấy giả thuyết;
- cách giữ ổn định khi bộ đánh giá không tất định;
- mức chi phí và độ trễ thực tế: mới xác định được chúng nằm ở đâu.

Nguồn còn giới hạn: Friston và Howard mới đọc tóm tắt, Klayman–Ha chỉ qua phần trích, Russell–Wefald chỉ qua tóm tắt.

**Thu hẹp tiếp:**
- **Trên giấy:** đặt hai tổ hợp chéo vào ca đổi quyền đúng lúc đang tính hoặc đang công bố. Song song, xác định tiêu chí cho K1 và giả định miền cho K3.
- **Nếu cần thực nghiệm**, chỉ đề xuất khi xác định rõ quyết định nào có thể thay đổi, và phải được duyệt trước. Với K1, có thể dùng phép thử trên ca hư cấu: giữ nguyên quan sát, chỉ đổi giả thuyết. Phép thử này có thể làm lộ việc diễn giải phụ thuộc giả thuyết bị ghi vào phần dùng chung. Kết quả ổn định trên các ca đã chọn chưa chứng minh tính độc lập trong mọi trường hợp.

## Lịch sử hiểu biết

- 2026-12-07: khởi tạo từ đợt nghiên cứu nền tảng; áp phiếu phản biện của Engineer (`/home/g3m/OpenBot/Shared/round3/review/synthesis-review.md`) và bảng ghép của Reviewer.
- 2026-12-07: sửa theo nhận xét của người dùng: hai tổ hợp chéo khác nhau ở hai trục, thêm phép so có đối chứng; ghi các điều kiện tương thích giữa trục; K3 không mặc định thành phần lõi; K1–K6 không bao phủ đủ và không chỉ K1 thử nhỏ được.
- 2026-12-07: thêm §2b (trục về cơ chế hình thành và khai thác hiểu biết, điều chỉnh K1, thêm K7, K8, đổi cách hỏi K3) từ ba tài liệu mới; chưa phản biện chéo.
