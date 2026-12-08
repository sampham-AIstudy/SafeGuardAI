# Không gian thiết kế Safeguard: tổng hợp đợt nghiên cứu nền tảng

[Đánh giá hướng nghiên cứu sau EXP-009](research-direction-after-exp009.md) đối chiếu giá trị quyết định của các thực nghiệm với các thiết kế ứng viên. Xem [phân tích T4 về phối hợp năng lực trước lúc người dùng hành động](action-point-advice.md).

**Tóm tắt.** Đợt này ghép bốn vùng nghiên cứu (biểu diễn, mạng thông tin, năng lực, Harness) thành một không gian thiết kế. Bốn chiều tổ chức ở §2 có những điều kiện tương thích; §2b mở thêm các lựa chọn về cơ chế hình thành và khai thác hiểu biết. Có một bộ yêu cầu chung để so các thiết kế, và sáu câu hỏi quyết định. Đây là tổng hợp và phân tích trên giấy. Chưa chọn kiến trúc hay công nghệ, chưa đo thiết kế nào.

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

## 2. Bốn chiều tổ chức, điều kiện tương thích và các tổ hợp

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

**Sửa 2026-12-07 (người dùng chỉ ra; Engineer phản biện).** Hai tổ hợp chéo trên khác nhau ở **hai** trục cùng lúc (cascade/blackboard và C1/C2), nên so trực tiếp chúng không tách được ảnh hưởng riêng của trục nào. Thay bằng phép so 2×2 có đối chứng.

Giữ biểu diễn B và cùng cơ chế duy trì, cùng năng lực, quyền và mốc quan sát, đầu vào ban đầu, mục tiêu, hạn và ngân sách. Với mỗi điều kiện quan sát, xét bốn ô nếu cùng thực hiện được hợp đồng dưới đây.

| Cách chọn tác vụ | C1: phản hồi bằng yêu cầu | C2: nháp theo lượt và cổng |
|---|---|---|
| Cascade | A | B |
| Blackboard | C | D |

- C−A và D−B là hiệu ứng đổi cách chọn tác vụ tại từng chính sách ghi. B−A và D−C là hiệu ứng đổi chính sách ghi tại từng cách chọn việc. Tương tác là (D−B)−(C−A), trên cùng đại lượng và cùng ca ghép cặp. Hai tổ hợp chéo ở bảng trên là ô A và ô D.
- Thứ tự kiểm, tập căn cứ thu được và điểm dừng có thể đổi theo chính sách; ghi lại để giải thích cơ chế. Khi chỉ muốn kiểm riêng cổng ghi, giữ nháp, phép xác minh và tập đầu vào của cổng như nhau.
- So tính lại với tăng dần là một cặp riêng, cố định bộ chọn tác vụ và chính sách ghi.
- C2 ở cả hai hàng dùng cùng vòng đời nháp, quyền đọc, điều kiện kích hoạt được phép và quy tắc nâng cấp. Cascade có thể dùng vùng nháp theo lượt; blackboard phải tách nháp và căn cứ dùng chung trong quyền truy cập và kích hoạt. Nếu một ô không thực hiện được cùng hợp đồng, báo kết quả theo cấu hình cụ thể và để tương tác chưa xác định.
- Công bố chung một ngân sách tài nguyên, tính cả phí duy trì, xác minh và chuyển việc, khi so tác động trước hạn.

**Các trục chưa độc lập hoàn toàn (suy luận, chưa phân tích đủ).** Một số điều kiện tương thích đã thấy:
- Biểu diễn C (khám phá trong không gian chung) cần một điều kiện đưa vào dùng chung chặt, nên phụ thuộc trục điều kiện.
- C2 cần nơi giữ nháp; blackboard có sẵn nơi đó, cascade phải thêm.
- **Duy trì × nội dung được duyệt.** V3 so trên cùng phiên bản đầu vào được phép và cùng quy tắc cho phần tất định. Với đầu ra mờ đã ghi theo phiên bản, có thể duy trì phần hạ lưu tất định trên chính bản đó; tái tạo bằng cách chạy lại bộ sinh mờ là câu hỏi riêng. Xác minh tất định từng mục chưa cho bảo đảm về tập ứng viên. V6 vẫn đòi rà ảnh hưởng của đầu ra mờ, chỉ mục, cache và tác động đã gửi.
- **Biểu diễn C × chính sách ghi.** C1 và C2 đều ghép được với C nếu C1 có phép kiểm từ đầu vào độc lập và C2 chỉ nâng mục thỏa hợp đồng. Đọc chung một không gian truy xuất vẫn có thể đổi ứng viên ngoài phạm vi trả về khi điểm hay độ phủ phụ thuộc toàn tập; quyền và vết phụ thuộc phải bao cả ảnh hưởng đó.
- **Cách chọn việc × trạng thái.** Nếu blackboard coi mọi cập nhật dataflow là tín hiệu kích hoạt lại, tốc độ, điểm dừng và độ phủ đổi theo cách duy trì. Khi so, khai báo tín hiệu nào được kích hoạt, xử lý kết quả lặp hay quá phiên bản thế nào, và đường hậu kiểm khi quyền đổi.
- Các chiều ở §2 chủ yếu là chiều tổ chức và duy trì; các lựa chọn về cơ chế nằm ở §2b.

Mỗi tổ hợp phải được đối chiếu đủ năm điều kiện quan sát. Với điều kiện chỉ có metadata, hoặc chỉ có phần người dùng tự gửi, ghi rõ kết luận nào chỉ dừng ở mức ứng viên hay thiếu căn cứ.

## 2b. Lựa chọn về cơ chế hình thành và khai thác hiểu biết (bổ sung 2026-12-07, đã phản biện chéo)

Bổ sung theo nhận xét của người dùng rằng các trục ở §2 chủ yếu là trục tổ chức và duy trì. Nguồn: [hình thành đặc trưng và quan hệ có nghĩa](../representation/feature-formation-and-meaningful-relations.md) (Researcher, `b0ecdb1`), [cơ chế hiểu và suy luận](../reasoning/understanding-and-inference-mechanisms.md) (Reviewer, `2aec16c`), [tri thức quy trình hợp lệ](../reasoning/legitimate-process-knowledge.md) (Engineer, `07f5514`). Tất cả là đề xuất trên giấy.

| Trục | Phương án | Phụ thuộc đã thấy (suy luận) |
|---|---|---|
| **F. Đặc trưng phải nhạy với khác biệt nào** | Đặc tả trước khác biệt nào cần giữ hay được bỏ qua cho từng phép hỏi: đọc chính xác, giữ ứng viên đủ để kiểm, hoặc hỗ trợ quyết định trước hạn. Đặc trưng quy định, học và lai là cách đạt đích | So cách tạo dưới cùng đích, cùng đầu vào, cùng phép xác minh và ngân sách; một phép rút gọn dùng chung cho cả ba đích có thể xung đột |
| **X. Đưa ngữ cảnh vào bước nào của phép đọc quan hệ** | Dùng đặc trưng đã tính, hoặc đọc lại hai đầu mút và vùng nguồn kèm ngữ cảnh ngay ở bước xác minh | Lồng trong U: giữ cố định tầng cân và ranh giới U. So hai cách đọc trên cùng tập ứng viên và cùng đầu vào được phép; khi đổi cách lấy ứng viên, so riêng độ phủ. Đánh dấu khi phép đọc thấy giả thuyết (K1-diễn giải). Trong P4 kín, X nằm bên trong mô hình và không thay riêng được |
| **U. Các biến được cân chung ở đâu và lộ ra qua ranh giới nào** | Mô tả cho từng đoạn: P1 đề xuất–kiểm; P2 vị từ mờ trong logic xác suất; P3 lược đồ trung gian; P4 bộ cân toàn cục; P5 tầng luận cứ (= C3). Một đường xử lý có thể dùng nhiều mẫu | P4 kín không có biến trung gian để duy trì sai phân bên trong, nhưng Harness vẫn duy trì được đầu vào, truy xuất và bước kiểm hạ lưu, và chạy lại P4 khi đầu vào đổi; P4 dùng được trong cascade hay blackboard và trong vùng nháp của C2. P3, P5 chỉ tăng dần được ở phần có phụ thuộc và bảo đảm phù hợp, vì ô do mô hình điền hay sức nặng gốc chưa tất định |
| **G. Nguồn sinh giả thuyết** | Thư viện đóng; sinh mở; lai | Thư viện nghiệp vụ phụ thuộc tri thức miền; sinh mở cũng có thể dùng tri thức miền và chịu thiên lệch. Ghi phần tập giả thuyết chưa giải thích được và khả năng có đối ứng lành tính |
| **D. Xử lý phụ thuộc giữa căn cứ** | Giả định độc lập có điều kiện; mô hình sinh tường minh; gộp thận trọng trong một họ mô hình đã xác lập; so độ nhạy giữa hai giả định (độc lập và trùng thông tin) | Hai giả định chỉ là phép thử độ nhạy, **không phải khoảng bao**: phân bố hợp lệ khác có thể đảo quyết định dù cả hai cho cùng kết quả (ví dụ dưới bảng). Dữ liệu đồng xuất hiện cần khi ước cấu trúc hay tham số; gom theo gốc cần vết nguồn |
| **S. Trạng thái hội thoại** | Đọc lại toàn bộ; sổ cam kết tường minh theo bên; lai | Sổ cần chủ thể, lượt và phiên bản thay đổi. Phép cập nhật có thể tất định sau khi đã xác lập loại hành vi và chủ thể; các cách đọc sinh đầu vào cho phép cập nhật vẫn có thể bất định |
| **B (§2b). Biểu diễn bất định** | Một điểm; theo loại (nhập nhằng, thiếu tri thức, thiếu giả thuyết, ngoài phân phối, không quan sát được) | Năm loại là phân loại làm việc, có thể cùng xuất hiện. Ghi loại mà phép đo có căn cứ phát hiện, phạm vi hiệu chỉnh của điểm, và khi chưa phân loại được. Ngoài phân phối hay thiếu quan sát có thể làm mất hiệu lực chính các ước lượng; dấu hiệu nhận diện chúng cũng có giới hạn |
| **V (§2b). Tiêu chí thu thập** | VOI (giá trị cho quyết định trước hạn); EIG (lượng tin về giả thuyết); chỉ báo phân biệt | Có thể dùng chung mô hình thời gian, chi phí và kết quả với bộ chọn việc (K4). Phép tìm làm đổi thế giới cần tính quyền, tác động, kết quả rỗng, và cân cả nhóm phép kiểm bổ sung nhau. Khi khả thi và được phép, giữ một phép kiểm có thể làm yếu giả thuyết dẫn đầu |
| **T. Tri thức quy trình** | Dạng: luật có phạm vi và ngoại lệ, khung vai, tiến trình có nhánh, tri thức ẩn. Cách có: biên tập, truy xuất tài liệu có phiên bản, học | Phạm vi, ngoại lệ, mốc hiệu lực, thẩm quyền và mốc hệ biết là một phần của hợp đồng. Mâu thuẫn tư liệu tường minh cần ít tri thức quy trình; suy từ lệch chuẩn cần mốc so đúng miền; suy từ thiếu vắng còn cần biết bước đã đến hạn và khả năng quan sát. Tài liệu chuẩn nêu điều cần kiểm; ủy quyền với khoản cụ thể cần căn cứ của ca. Chưa chọn một thành phần lõi |

**Ví dụ cho D (Engineer, trên giấy).** Hai tín hiệu nhị phân, mỗi tín hiệu dương với xác suất 0,6 theo H₁ và 0,3 theo H₀. LR của hai tín hiệu dương là 4 nếu độc lập có điều kiện, 2 nếu trùng hẳn. Một phân bố hợp lệ khác cho xác suất cùng dương 0,21 theo H₁ và 0,28 theo H₀, nên LR thực là 0,75. Với odds ban đầu 1 và ngưỡng 1, hai giả định cùng quyết định nhưng phân bố thật đảo quyết định. Reviewer tự kiểm thêm và đã sửa bản nguồn theo hướng này.

**Điểm hội tụ và chỗ khác nhau.** Researcher và Reviewer, viết riêng, cùng phân biệt quan hệ *đúng* với quan hệ *có sức phân biệt* đối với các giả thuyết đang xét. Sức phân biệt phụ thuộc phần đã biết và giả định xác suất; mức đáng kiểm trước hạn còn phụ thuộc hành động, chi phí và thời gian. K3 của Engineer minh họa điều này bằng xác nhận đúng phạm vi ủy quyền. **Researcher giữ quan điểm riêng:** một quan hệ vẫn có ích khi giúp tìm đúng căn cứ hoặc tránh đếm trùng, dù chưa đổi tỷ số khả năng; Reviewer đã chuyển cách nêu "ý nghĩa của quan hệ" sang theo bước dùng. Với đường chấp nhận đúng cần đủ căn cứ, `P(O)·P(C|O)·P(V|C,O)` là xác suất nối tiếp trên đường đó; nó chưa mô tả đường chấp nhận sai. Cấp sẵn ứng viên chuẩn giúp chẩn đoán khâu xác minh, nhưng đo trên ca được cấp đúng tập, khác với ca tự lấy ứng viên.

**Điều chỉnh câu hỏi quyết định (đề xuất).**
- **K1 tách theo hiện tượng.** K1-diễn giải: khi nào cách đọc theo giả thuyết được giữ như diễn giải có điều kiện, khi nào bị dùng như quan sát. K1-tập căn cứ: thiên lệch do chọn, cắt hoặc dừng tìm, và do cách bộ cân dùng tập đó. K1-tiền đề: kết luận hay giả thuyết cũ quay lại làm căn cứ cho lượt sau. Tìm theo giả thuyết thuộc K4 khi việc tìm được phép và bộ cân tính đến lịch sử đã ghi, chính sách chọn/cắt/dừng và khả năng của kết quả thực thấy dưới từng giả thuyết, kể cả rỗng thực sự; timeout, bị cắt và chưa được phép tìm phải ghi riêng. Giữ quan sát và đổi riêng giả thuyết dò rò từ diễn giải có điều kiện vào phần dùng chung; đổi riêng kết luận cũ dò đường quay lại làm tiền đề. "Lợi do chọn cách đọc" chỉ là tín hiệu chẩn đoán; chỉ thấy điểm đổi hay lợi dương chưa đủ kết luận. Cặp cố định tập căn cứ chỉ dò rò qua lý do truy xuất; kiểm lệch tập căn cứ cần đổi chính sách tìm trong cùng miền, mốc, quyền và ngân sách.
- **K7 (mới): nơi suy luận chung diễn ra (trục U).** Lược đồ tách được giữ bao nhiêu lợi ích của suy luận chung cho L3–L5, và với từng bước có đủ vết, ngữ nghĩa và phụ thuộc để kiểm K1 hay làm mới riêng không. P3, P4 và các phối hợp P1/P2/P5 có thể khác nhau theo tác vụ. Kết quả ở L3–L5 chưa tự quyết định khả năng tăng dần hay kiểm soát của cả hệ.
- **K8 (mới): nhận ra điều chưa biết.** Phát hiện tập giả thuyết thiếu bằng cách nào, và phản ứng theo loại bất định ra sao. Giả thuyết dư là phương tiện biểu đạt phần chưa biết, chưa xác nhận được độ phủ.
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
| **K1. Đưa vào dùng chung** (tách thành K1-diễn giải, K1-tập căn cứ, K1-tiền đề, §2b) | Căn cứ và tiêu chí nào đủ để một quan hệ hay diễn giải được dùng chung? Khi chưa chứng minh được sự độc lập với giả thuyết, phần nào chỉ giữ trong lượt và phần nào phải tính lại từ đầu vào độc lập? | Năng lực §7–10, Mạng §2, §7, [hiểu và suy luận §4](../reasoning/understanding-and-inference-mechanisms.md) | Quyết định mức tương tác hai chiều được phép |
| **K2. Độ mịn của phụ thuộc** | Chính sách cấm loại ảnh hưởng nào? Theo dõi ảnh hưởng qua chỉ mục, điểm, cụm và cache theo từng mục hay theo phạm vi? | Mạng §7, Biểu diễn §7, Harness §8 | Ranh giới phân vùng, việc tính lại, phạm vi xóa, cách kiểm độ phủ |
| **K3. Chuẩn và phụ thuộc giữa các tín hiệu** | Quy trình hợp lệ và ngoại lệ nào áp dụng? Tách được tác động của lệch chuẩn, thiếu vắng và tín hiệu cùng kịch bản bằng căn cứ gì? Tri thức đó biểu diễn, thu thập và khai thác được theo những cách nào, và các phương pháp phụ thuộc vào tri thức miền đến mức nào? | Năng lực §6.4, §10, Biểu diễn §7, [tri thức quy trình hợp lệ](../reasoning/legitimate-process-knowledge.md) | Có thể đổi đầu vào và cơ chế suy luận. Chưa kết luận tri thức quy trình phải là một thành phần lõi riêng. Quy trình hợp lệ cần nguồn có thẩm quyền |
| **K4. Giá trị đào sâu và giới hạn hành động** | Phép kiểm hay nhóm phép kiểm nào phân biệt được các giả thuyết trước hạn? Tốn gì? Có được hỏi người dùng hoặc tra cứu ngoài không? | Harness §2, §8, Năng lực §4–5 | Chọn cascade hay lập lịch thích nghi; năng lực thu thập. Quyền hỏi là ràng buộc riêng |
| **K5. Nhất quán khi công bố** | Phiên bản, quyền và tác động ra ngoài đồng bộ tới mốc nào? Khi thiếu tín hiệu thu hồi, xác nhận hay sửa được phần nào? | Harness §3, §8, Biểu diễn §7, Q-024 | Ranh giới kiểm, khả năng hủy, trạng thái "chưa xác nhận" |
| **K6. Chi phí, độ trễ và cô lập tải** | Một khóa phổ biến, hoặc thu hồi quyền liên hội thoại, làm lan công việc tới đâu? Giữ tiến độ cho các hội thoại khác bằng cách nào? | Harness §5, §8, Mạng §7 | Tổ hợp phù hợp. Chưa đặt con số khi chưa có căn cứ |
| **K7. Nơi suy luận chung** | Xem §2b | [Hiểu và suy luận §3.3, §6](../reasoning/understanding-and-inference-mechanisms.md) | Ranh giới kiểm K1, khả năng duy trì, khả năng thay năng lực |
| **K8. Nhận ra điều chưa biết** | Xem §2b | [Hiểu và suy luận §3.4](../reasoning/understanding-and-inference-mechanisms.md) | Báo nhầm ở ca lành khó, bỏ sót dạng mới, hành động theo loại bất định |

K1–K8 là câu hỏi mở, hình thành từ hiểu biết hiện tại nên không bao phủ đủ mọi vấn đề; được thêm, đổi ưu tiên hay bỏ khi hiểu biết thay đổi. Một số khía cạnh của K2, K4, K5 và K6 cũng thử được ở quy mô nhỏ, cục bộ, trên ca hư cấu (Engineer nêu ba phép thử trong phiếu `/home/g3m/OpenBot/Shared/round4/review/design-space-28287e9.md` §5, chưa có kế hoạch).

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
- bằng chứng rằng các cơ chế ứng viên ở §2b và các bài nguồn đạt được từng mức cảm nhận và hiểu ngữ nghĩa ở Safeguard;
- cách kiểm cổng khi năng lực đã thấy giả thuyết;
- cách giữ ổn định khi bộ đánh giá không tất định;
- mức chi phí và độ trễ thực tế: mới xác định được chúng nằm ở đâu.

Nguồn còn giới hạn: Friston và Howard mới đọc tóm tắt, Klayman–Ha chỉ qua phần trích, Russell–Wefald chỉ qua tóm tắt.

**Thu hẹp tiếp:**
- **Trên giấy:** đặt hai tổ hợp chéo vào ca đổi quyền đúng lúc đang tính hoặc đang công bố. Song song, xác định tiêu chí cho K1 và giả định miền cho K3.
- **Thực nghiệm:** cân nhắc khi thông tin thu được đáng công sức, thời gian và tài nguyên, kể cả để khám phá cơ chế hay xác định giới hạn; kế hoạch và đăng ký qua Reviewer trước khi chạy (D18). Với K1, phép "giữ quan sát, chỉ đổi giả thuyết" chỉ kiểm K1-diễn giải và K1-tiền đề; kết quả ổn định trên các ca đã chọn chưa chứng minh tính độc lập nói chung.

## 6. Ba thiết kế ứng viên tích hợp và so sánh (2026-12-07)

Ba thành viên viết độc lập, mỗi người từ một điểm xuất phát; mỗi bản do một người khác phản biện, đều CHẤP NHẬN CÓ SỬA (phiếu ở `/home/g3m/OpenBot/Shared/round5/review/`, ngoài repo; các sửa chưa áp). Phân tích trên giấy, chưa đo gì.
- [Tri thức tích lũy](candidates/accumulated-knowledge.md) (Researcher, `fa47037`): tích lũy bản đọc và quan hệ có vết kiểm; lượt đánh giá dùng phần còn hợp lệ.
- [Điều tra theo giả thuyết](candidates/hypothesis-led-investigation.md) (Reviewer, `f793e17`): giả thuyết cạnh tranh sinh câu hỏi trung tính cho bộ đọc không thấy giả thuyết; hồ sơ vụ không chứa giả thuyết; cảnh báo cần căn cứ phân biệt so với đối ứng lành tính mạnh nhất.
- [Sự kiện và tính toán tăng dần](candidates/incremental-events.md) (Engineer, `54e0167`): mỗi thay đổi mở lại câu hỏi phụ thuộc; đọc và cân chung trong phạm vi câu hỏi; kiểm căn cứ, phiên bản, quyền trước khi công bố.

**Khác nhau thật (theo các phiếu):** cái gì khởi động công việc (thông tin đến, thay đổi, hay kích hoạt rồi giả thuyết); tính trước bao nhiêu khi chưa có câu hỏi; điều kiện dùng lại kết quả; tiêu chí đủ căn cứ để cảnh báo. Bản tích lũy tìm được quan hệ chưa ai hỏi; bản điều tra yếu ở điểm này (T5).

**Chỉ khác tên gọi:** cổng trung tính và hai vết; đọc chung cục bộ có phạm vi khai báo; nhiều vòng; trả tập cách đọc tương thích thay cho một phán quyết. Ba bản độc lập hội tụ ở đây.

**Suy luận của Research Lead (chưa phản biện):** ba bản giống ba chính sách trên một nền chung (lõi nguồn gốc có phiên bản và quyền, duy trì tăng dần phần tất định, áp quyền trước khi chọn, tách nháp và dùng chung, đọc chung cục bộ có phạm vi khai báo) hơn là ba kiến trúc đối lập. Các phiếu cũng thấy hai cặp ghép được. Đây là giả thuyết để xét trong thiết kế, chưa phải kết luận.

**Lỗi và rủi ro mới lộ ra:**
- **Lệch ở cấp kho** (Reviewer, với bản tích lũy): từng quan hệ đều đúng, nhưng quan hệ được nâng lên dùng chung phần lớn đến từ các cuộc tìm do nghi ngờ dẫn dắt, nên kho dần lệch về phía nghi ngờ. Cổng theo từng mục không bắt được.
- **Thiếu tiêu chí đủ căn cứ** ở bản tích lũy, nên luồng chưa khép. Bản điều tra có tiêu chí (căn cứ phân biệt so với đối ứng lành tính mạnh nhất); bản tăng dần có điều kiện cảnh báo ứng viên.
- **Mù với ca không kích hoạt** ở bản điều tra (T5); cần đường kích hoạt không dựa giả thuyết.
- **Cửa sổ dùng kết quả cũ** ở bản tăng dần: phải chặn dùng ngay khi biết nguồn hay quyền đổi, trước khi tính lại xong.

**K7 đặt lại (ba bản hội tụ, đồng ý với người dùng):** lưỡng phân "lược đồ hay bộ cân toàn cục" gộp nhầm biểu diễn được lưu với nơi tính toán. Thay bằng: (a) phạm vi suy luận chung và khi nào mở rộng, có thể qua nhiều vòng; (b) dạng ranh giới trả ra và điều phải giữ khi qua ranh giới; (c) độ khớp có so sánh được giữa các giả thuyết, và bộ đọc có thấy giả thuyết không. Ví dụ T5 (Engineer): trả riêng hai trường khiến bên nhận ghép ra hai cách đọc mà nguồn không hỗ trợ; giữ chung các cặp tương thích thì tránh được.

**Đề xuất sửa khái niệm:** tách trục U thành phạm vi, dạng ranh giới, nơi cân; L4 chuyển sang không gian giả thuyết, L5 tách hai; thêm chiều mở rộng phạm vi câu hỏi; thêm dạng cổng C2 bằng câu hỏi trung tính. Còn bất đồng: Reviewer muốn gộp K1-tập căn cứ với K4; Engineer muốn giữ riêng tiêu chí kiểm thiên lệch với giá trị đúng hạn, và chỉ gộp phần độ phủ giả thuyết của K8 với G.

**Bất định chịu tải (ba bản xếp gần nhau):**
1. Sức phân biệt nằm ở quan sát hỏi được trung tính hay ở cách đọc chung, và phạm vi, ranh giới nào mang được nó (K7).
2. Độ phủ: tìm được căn cứ phân biệt ngoài vùng ban đầu, dưới ngân sách; không gian giả thuyết có đủ đối ứng lành tính.
3. Tìm theo giả thuyết có giữ được đường phản chứng trước hạn, và bộ đọc có thiên về giả thuyết trong ngữ cảnh không.

Cả ba xếp các phép thử K2, K5, K4/K6 sau ba bất định trên, như kiểm trong lúc thiết kế và kiểm chứng. Researcher xếp K2 thứ ba với bản của mình; Reviewer không đồng ý vì K2 đã có đường an toàn trên giấy.

## 7. Vòng thiết kế đầu sau D20 (2026-12-07)

Tài liệu mới (phân tích trên giấy, chưa đo; chưa cái nào được người dùng chấp thuận làm nguyên tắc):
- [Phân tích nền chung](common-base-analysis.md) (Engineer, `fce1857`): ba chính sách dùng chung được *hợp đồng* (nguồn, phiên bản, quyền, trạng thái thiếu thông tin, mốc công bố). Chưa yêu cầu nào buộc dùng chung kho, đồ thị phụ thuộc hay bộ điều phối. Duy trì tăng dần, cổng trung tính, hai vết, bộ đọc cách ly và đọc chung cục bộ đều có điều kiện thừa; mô hình chi phí có tham số và hai ngưỡng hòa vốn.
- [Giả định và đối thủ](assumptions-and-adversary.md) (Reviewer, `ba501c1`): phần lớn điểm hội tụ thừa hưởng từ cách đặt bài; chỉ vết căn cứ và việc trả các cách đọc còn tương quan đứng vững độc lập. Chín tấn công; phản ví dụ chính là "xác nhận" từ tài khoản thứ hai của kẻ gian đảo được T4.
- [Thiết kế đối chứng E1, E4](candidates/control-designs.md) (Engineer, `d5bdc49`): E1 (không dẫn xuất bền) đo giá trị của nền chung; E4 (câu hỏi lúc hành động) đo giá trị của tiêu chí đủ căn cứ. E1 vẫn phải giữ hiện vật, chỉ mục khóa cơ học và bản ghi cảnh báo đã phát.
- [Tiêu chí đủ căn cứ](../warning-lifecycle/alert-sufficiency.md) (Researcher, `1adb66f`): tách sức mạnh căn cứ, độ phủ giả thuyết, đánh giá nguy cơ, quyết định cảnh báo; đối ứng lành tính là một cơ chế ứng viên. Reviewer kiểm độc lập: CHẤP NHẬN CÓ SỬA (S1–S9, `/home/g3m/OpenBot/Shared/round6/review/alert-sufficiency-1adb66f.md`, chưa áp). Bốn bài toán tách được về đầu ra, không tách được về tính toán với mệnh đề diễn giải; hợp đồng ngầm chọn chính sách "chỉ quyết định sau khi có mệnh đề đủ căn cứ".
- [Mô hình đối thủ](adversary-model.md) (Researcher, `d06f5b3`): đối thủ không bỏ được việc ép nạn nhân làm một hành động cụ thể; văn phong đổi tự do. Độc lập tách theo nguồn, cơ chế sinh và bên kiểm soát; xác nhận từ bên cùng kiểm soát bị chặn trọng lượng, và thiếu quan sát làm sai về phía kẻ gian. Công thức đã đơn giản hóa, chưa kiểm độc lập.

**Điều chỉnh câu hỏi (đề xuất):** thêm **K9, chịu đối kháng**: số bên tối thiểu để lật kết luận, chi phí biên của đối thủ, rò ranh giới, hướng lỗi và cách suy giảm, khả năng phục hồi; kiểm bằng tấn công do người không thiết kế đặt.

## Lịch sử hiểu biết

- 2026-12-07: khởi tạo từ đợt nghiên cứu nền tảng; áp phiếu phản biện của Engineer (`/home/g3m/OpenBot/Shared/round3/review/synthesis-review.md`) và bảng ghép của Reviewer.
- 2026-12-07: sửa theo nhận xét của người dùng: hai tổ hợp chéo khác nhau ở hai trục, thêm phép so có đối chứng; ghi các điều kiện tương thích giữa trục; K3 không mặc định thành phần lõi; K1–K6 không bao phủ đủ và không chỉ K1 thử nhỏ được.
- 2026-12-07: thêm §2b (trục về cơ chế hình thành và khai thác hiểu biết, điều chỉnh K1, thêm K7, K8, đổi cách hỏi K3) từ ba tài liệu mới; chưa phản biện chéo.

- 2026-12-07: áp phiếu phản biện của Engineer (`/home/g3m/OpenBot/Shared/round4/review/design-space-28287e9.md`): phép so 2×2 có đối chứng, thêm phụ thuộc giữa chiều, thu hẹp nhận định về hai mốc phụ thuộc, P4/P3/P5 và K1; X lồng trong U; K7, K8 vào bảng §4.
- 2026-12-07: thêm §6 so sánh ba thiết kế ứng viên tích hợp và kết quả phản biện chéo.
- 2026-12-07: thêm §7 (nền chung, giả định và đối thủ, E1/E4, tiêu chí đủ căn cứ, mô hình đối thủ, K9).
