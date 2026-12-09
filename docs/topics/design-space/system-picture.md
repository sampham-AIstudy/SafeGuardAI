# Bức tranh hệ thống: các cơ chế phối hợp thế nào trên không gian thông tin biến đổi

**Trạng thái, 2026-12-07.** Tổng hợp của Research Lead theo nhận xét của người dùng (kênh, seq 2465). Engineer đã phản biện độc lập: CHẤP NHẬN CÓ SỬA, tám mục S1–S8 (`/home/g3m/OpenBot/Shared/round7/review/system-picture-db50042.md`). Các sửa đã áp ở bản này.

Đây là phân tích trên giấy, chưa đo. Không có thiết kế, luồng, cơ chế hay tiêu chí nào ở đây được người dùng chấp thuận (D20). Các luồng chỉ là minh họa, không phải yêu cầu chung.

Nguồn:
- [Ba ứng viên](README.md#6-ba-thiết-kế-ứng-viên-tích-hợp-và-so-sánh-2026-12-07)
- [Nền chung](common-base-analysis.md)
- [Giả định và đối thủ, kể cả E2, E3](assumptions-and-adversary.md)
- [Đối chứng E1, E4](candidates/control-designs.md)
- [Giá trị của tích lũy](value-of-accumulation.md)
- [Khả năng và quyền](capability-vs-permission.md)
- [Tiêu chí đủ căn cứ](../warning-lifecycle/alert-sufficiency.md)
- [Mô hình đối thủ](adversary-model.md)

## Phạm vi của mô tả từ hội thoại đến cảnh báo

Mô tả ngày 09/12/2026 là đối tượng phản biện. Nó phù hợp với [Vision](../../vision.md) khi dùng một tin mới để xét lại tình huống và phân biệt ba câu hỏi: căn cứ cho phép hiểu điều gì, hành động nào có thể gây hại, và nói gì với người dùng lúc này. Thứ tự giải thích đó chưa xác lập thứ tự tính toán bắt buộc, cách lưu mạng hay chính sách hiển thị.

- **Biểu diễn và không gian thông tin.** Hai ảnh có cùng chữ nhưng hoán đổi hai ô có thể cho cùng bản chép. Nếu mất cả bố cục lẫn khả năng đọc lại nguồn, không thể xác định “ô bên phải” chỉ từ bản chép. Theo chiều thời gian cũng cần phân biệt lúc thông tin có hiệu lực với lúc hệ biết nó. Một đính chính đến sau có thể giải thích giao dịch trước đó, nhưng không thể làm căn cứ cho lời nhắc đã phát trước khi nhận đính chính. [Điều kiện bảo toàn thông tin](../representation/feature-formation-and-meaningful-relations.md)
- **Mạng và suy luận.** Chỉ lần theo cạnh đã ghi có thể bỏ sót một tham chiếu đến ảnh cũ. Lần theo mọi đường qua nút người gửi có thể kéo cả lịch sử vào một lượt đọc. Xác định liên kết nào có liên quan đôi khi đã cần suy luận; nhiều đường về cùng một nguồn cũng chưa tạo ra xác nhận độc lập. Đây là giới hạn của hai cách hiểu cụm “toàn bộ liên kết”. Chi phí thực tế của từng cách duyệt còn chưa đo. [Liên kết lộ muộn](../information-network/late-linking.md)
- **Thời điểm xét lại và thời gian xử lý.** Tin mới chỉ là một trong các thay đổi có thể làm kết luận cũ mất hiệu lực. Các thay đổi khác gồm sửa, xóa, mất quyền, hết hiệu lực, bản đọc ảnh hoặc âm thanh hoàn tất sau tin chữ, và hạn hành động đến gần khi không có tin nào. Ví dụ: B gửi ảnh có mã rồi gửi “chuyển giúp mình”. Nếu ảnh đọc xong sau tin chữ, lượt xét lại do tin chữ kích hoạt sẽ chạy khi ảnh chưa có trong không gian thông tin. [Năm loại thay đổi](../warning-lifecycle/information-change.md)
  - **Đã đo.** Số liệu trên máy cục bộ, với ca chữ hư cấu và các model từ Qwen3-4B đến gpt-oss-20b. Mỗi lượt gọi model mất bình quân khoảng 4,7 giây ở EXP-005 (900 quyết định trong khoảng 71 phút) và khoảng 10 giây ở EXP-007 (42 lượt trong 424 giây). Một lượt ở EXP-008 mất 22 giây. EXP-009 mất 63 giây cho một lượt, kể cả nạp model. Tìm căn cứ trong 14 đoạn mỗi ca mất khoảng 0,4 ms theo khóa có kiểu và khoảng 215 ms p50 bằng vector. [EXP-005](../../experiments/EXP-005-minimal-reasoner/results.md) · [EXP-007](../../experiments/EXP-007-s1-text-diagnostic/results.md) · [EXP-008](../../experiments/EXP-008-t2/results.md) · [EXP-009](../../experiments/EXP-009-reference-model/results.md) · [EXP-002](../../experiments/EXP-002-hybrid-retrieval/results.md)
  - **Chưa đo.** Thời gian từ sự kiện đến lúc lời nhắc hiển thị, thời gian đọc ảnh, âm thanh và video, và hàng chờ khi tin đến nhanh hơn tốc độ xét lại.
  - **Suy luận chưa kiểm.** Nếu mỗi lượt xét lại cần nhiều lần gọi model, lời nhắc có thể đến sau một hành động xảy ra vài giây sau lời yêu cầu. Cần đo trước khi coi đây là giới hạn của cách xét lại sau mỗi tin.
- **Đánh giá nguy cơ và cảnh báo.** Một nhận định có căn cứ vẫn chưa xác lập lợi ích của việc hiển thị. Ở T4, hai tên khác nhau là quan sát đúng; khuyên chờ xác minh có thể tránh chuyển nhầm hoặc làm lỡ hạn trả hợp lệ. Quyền dùng nguồn để đánh giá và quyền tiết lộ nội dung khi cảnh báo là hai điều kiện riêng. [Phân tích T4](action-point-advice.md)
- **Phạm vi bằng chứng.** Với quan hệ chuẩn trên tập phát triển EXP-006, quy tắc khớp trạng thái ở 252/252 mốc nhưng chỉ 6/36 cảnh báo qua kiểm cấu trúc chuỗi căn cứ. EXP-007 ghi nhận lỗi áp dụng đúng câu trích cho sai đối tượng. EXP-004 cho thấy kết luận cũ có thể làm lệch kết quả mới qua thứ tự ưu tiên nguồn dù luồng quan sát giữ nguyên. Các kết quả ấy giúp phân biệt lỗi ở từng năng lực; chúng chưa so sánh hiệu quả đầu–cuối của các kiến trúc trên hội thoại đa phương thức. [EXP-006](../../experiments/EXP-006-relation-extraction/results.md) · [EXP-007](../../experiments/EXP-007-s1-text-diagnostic/results.md) · [EXP-004](../../experiments/EXP-004-assessment-independence/results.md)

## 1. Ba ứng viên quyết định những câu hỏi khác nhau

**Nhận định của người dùng đứng vững.** Ba ứng viên nhấn ba phương diện. Mỗi phương diện trả lời một câu hỏi thiết kế riêng:

| Ứng viên | Câu hỏi nó trả lời | Lựa chọn nó đưa ra |
|---|---|---|
| Tri thức tích lũy (A) | **Cái gì tồn tại giữa các lần đánh giá, và cấu trúc hình thành lúc nào** | Đọc và nối trước, giữ lại có vết kiểm |
| Điều tra theo giả thuyết (H) | **Cái gì được xem xét, theo thứ tự nào, và cân ra sao** | Giả thuyết cạnh tranh dẫn việc đọc, tìm, hỏi; giả thuyết không vào trạng thái dùng chung |
| Sự kiện tăng dần (E) | **Thay đổi nào kích hoạt tính lại, và kết quả còn hợp lệ không** | Lan thay đổi theo phụ thuộc; chặn dùng khi nguồn hay quyền đổi |

**Ba phương diện không trực giao:**
- **H và tính tăng dần.** Phần đọc hay truy vấn có điều kiện theo giả thuyết vẫn duy trì cục bộ được, nếu điều kiện, miền nguồn, quy tắc và quyền được định phiên bản và có phép cập nhật phù hợp. V3 khi đó so với tính lại trên cùng đầu vào được phép, cùng mốc biết và cùng điều kiện.
  - Với phần không tất định, cần tiêu chí so phân phối khai báo trước.
  - Nếu chỉ cố định bản đọc mờ, phép so chỉ bao quát phần hạ lưu trên bản đó.
  - Việc cho kết quả vào phần dùng chung là câu hỏi riêng, về địa vị và quyền dùng.
- **E và trạng thái.** Tính tăng dần cần một trạng thái trung gian đáng dùng lại. Trạng thái đó có thể là chỉ mục cơ học, tập ứng viên, kết quả trong một lượt, hay dẫn xuất giữ qua nhiều lượt. Có thể làm mới toàn bộ một miền đọc chung mà vẫn cập nhật tăng dần giữa các miền.
- **A và cơ hội xem lại.** Tích lũy chỉ có giá trị khám phá khi có dịp xem lại thứ đã giữ. Điều đó phụ thuộc kích hoạt và lịch.

### Điều kiện tương thích và đánh đổi khi ghép

Sáu điểm dưới đây thuộc các loại khác nhau: lệch tập quan sát, đánh đổi chi phí, điều kiện quyền, điều kiện khởi động, nghĩa ở ranh giới, thứ tự ghi và công bố. **Không có căn cứ để coi chúng là bất tương thích bắt buộc.** Việc có một điều kiện chưa thỏa cũng chưa cho biết cặp ghép nào có lợi ròng.

1. **A × H: tập giữ lại có thể lệch.** Nếu các lượt do nghi ngờ dẫn dắt đóng góp nhiều vào kho dùng chung, tập được giữ có thể lệch dù từng mục đúng. Mức đóng góp đó chưa biết. Có thể giảm lệch bằng cách:
   - giữ lý do chọn;
   - kiểm ứng viên bị bỏ;
   - rà theo lịch;
   - có một đường lấy căn cứ ngoài tập đã tuyển.
2. **E × đọc chung phạm vi rộng.** Lợi ích tăng dần phụ thuộc độ lan của thay đổi và chi phí theo dõi phụ thuộc. Khi nhiều kết quả cùng phụ thuộc phần đổi, hoặc bộ đọc chỉ trả được cả miền, có thể phải tính lại cả miền đó. Phần ngoài miền vẫn dùng lại được theo hợp đồng phiên bản và quyền.
3. **A × xóa và quyền.** Thu hồi tại nguồn, mất quyền dùng, hết hạn lưu và đích đã gỡ hiển thị là bốn trạng thái khác nhau. Nền tảng có thể không báo việc thu hồi.
   - Khi biết nguồn đã thu hồi hay quyền đổi, xác định phần còn được giữ, được dùng và được tiết lộ. Dẫn xuất liên quan có thể phải chặn, tính lại hay xóa.
   - Cảnh báo dựa trên bản cũ còn cần đủ căn cứ cho nội dung phát đi, và cần quyền dùng bản đó.
   - Sửa hay gỡ cảnh báo đã phát phụ thuộc khả năng và quyền của nơi hiển thị.
4. **H × khởi động.** Ca chưa được kích hoạt nằm ngoài đường điều tra. H đã đề xuất một tầng kích hoạt riêng, nhưng độ phủ của tầng đó chưa biết. Có thể so kích hoạt theo sự kiện, theo lịch, theo yêu cầu và theo đầu mối đã giữ.
5. **Nghĩa của kết quả ở ranh giới** (Engineer bổ sung).
   - Một kết quả đúng dưới giả định "Z thu hộ cho khoản này" sẽ sai nghĩa khi ghi thành cạnh dài hạn "Z là bên thu hộ".
   - Lưu riêng từng giá trị vai và tham chiếu mà bỏ các tổ hợp còn tương thích có thể ghép ra cách đọc nguồn chưa từng hỗ trợ.
   - Kết quả qua ranh giới cần giữ điều kiện suy ra, miền quyền, phiên bản, vết nguồn và phần tương quan có thể đổi mệnh đề. Nếu giao diện làm mất các thông tin đó, giữ phép đọc cục bộ hoặc chuyển kết quả có phạm vi hẹp hơn.
6. **Thứ tự cập nhật và công bố khi chạy đồng thời** (Engineer bổ sung). Ví dụ: H vừa đọc xong xác nhận thu hộ, E nhận thu hồi quyền, A còn kết quả cũ trong kho.
   - Cần nêu điều kiện chấp nhận kết quả tại ranh giới ghi hay công bố, và mức xác nhận mà nơi nhận hỗ trợ.
   - Lượt cũ về muộn phải đối chiếu phụ thuộc và quyền còn hiệu lực.
   - Tác vụ gấp có thể bị chậm vì quét nền hay đợt làm mới lớn, dù từng luồng có lợi khi xét riêng.

**Kết luận có điều kiện:** ghép được về khái niệm, nhưng mỗi cặp ghép kèm điều kiện cụ thể. Chưa có căn cứ để hợp nhất. Ghép cái gì nên quyết theo điều kiện vận hành: điều kiện quan sát, quyền giữ, khả năng đọc lại, hạn chót và tải.

## 2. Không gian thông tin và Harness

**Có thể dựng theo nhu cầu một khung nhìn dẫn xuất** của phần thông tin được phép xét.
- E1 giữ nguồn hay đường đọc nguồn, chỉ mục và vết công bố phù hợp với tích hợp, rồi dựng dẫn xuất trong từng lượt.
- Các thiết kế khác có thể giữ lâu dài một phần biểu diễn và dựng phần còn lại khi cần.
- "Giữ hết" và "dựng hết" là hai đầu của một phổ; các tổ hợp trung gian vẫn mở.
- Mức tái dựng được phụ thuộc khả năng đọc lại, quyền, phiên bản và hạn. Thiếu nguồn lịch sử, thiếu sự kiện hay thiếu quyền đọc lại thì khung nhìn chỉ dựng được phần còn quan sát hợp lệ.

### Một tổ hợp minh họa

Luồng dưới đây minh họa một tổ hợp, không phải pipeline bắt buộc.
- Ở mỗi ranh giới, giữ phần nguồn, phiên bản, quyền và mốc mà kết quả cần, **kể cả trạng thái chưa biết** khi môi trường không cung cấp đủ trường.
- Chọn phép nối theo miền và tải.
- Giữ các cách đọc tương quan khi chúng có thể đổi kết luận; một quan sát trực tiếp đã rõ có thể trả một giá trị có vết.
- Đánh giá lại khi có tín hiệu có thể gây ảnh hưởng. Đăng ký mở lại theo phụ thuộc là một cách; E1 đánh giá lại từ nguồn khi có dịp xử lý.

Các bước:
1. **Tiếp nhận sự kiện:** tin mới, sửa, xóa, đổi quyền, kết quả công cụ. Mang nguồn, phiên bản, mốc hiệu lực, mốc hệ biết và quyền khi có, trạng thái chưa biết khi không có.
2. **Cảm nhận và cách đọc:** giải mã giá trị, neo về vùng hay đoạn nguồn, giữ cách đọc thay thế khi lựa chọn có thể đổi kết luận.
3. **Hình thành quan hệ:**
   - phép nối theo khóa chính xác (cùng tài khoản, cùng số) rẻ để lấy ứng viên và là một cách cho T3. Kiểm toàn bộ nhóm của một khóa nóng thì không rẻ;
   - phép rà hay quan hệ có kiểu được kiểm lại cũng tạo được ứng viên;
   - quan hệ ngữ nghĩa (vai, tham chiếu, cam kết) hoặc giữ trước, hoặc dựng khi có câu hỏi. Đây là chỗ các ứng viên khác nhau.
4. **Kích hoạt:** sự kiện cơ học, điểm hành động của nền tảng, thay đổi, yêu cầu người dùng, đầu mối đã giữ, lịch rà.
5. **Hiểu tập trung:** đọc chung trong phạm vi khai báo, mở rộng theo neo quan hệ khi thiếu ràng buộc.
6. **Sinh giả thuyết và cân căn cứ:**
   - giả thuyết cạnh tranh dẫn phép kiểm;
   - cân có tính phụ thuộc giữa căn cứ: theo cơ chế sinh, và khi xác nhận có thể do đối thủ tạo, theo bên kiểm soát (§6);
   - với mệnh đề diễn giải, so với các cách giải thay thế là phần cấu tạo của việc cân căn cứ (Reviewer). Đối ứng lành tính mạnh nhất không phải cổng chung.
7. **Nguy cơ theo hành động:** không đòi xác lập trước một mệnh đề "đây là lừa đảo".
8. **Quyết định và truyền đạt:** đủ căn cứ tương ứng với nội dung truyền đạt và hành động đề xuất (§5).
9. **Công bố và vòng đời:** chặn dùng khi nguồn hay quyền đổi; ghi riêng các mốc hoàn tất.

### Harness

Harness phối hợp ba việc:
- chọn phép kiểm trước hạn;
- kiểm kết quả còn đủ điều kiện sử dụng: phiên bản, quyền, nhất quán tại ranh giới dùng và công bố;
- điều phối tải.

**Phân bổ sự chú ý** định hình độ phủ khám phá và có thể đưa thiên lệch vào tập đã xét. Nhưng không có căn cứ để xếp nó lên trên tính đúng khi dùng kết quả. Phản ví dụ T1: chỉ có một QR cần kiểm, việc chọn đã rõ, nhưng nếu không gắn được kết quả với phiên bản hiện hành, hệ vẫn có thể hiển thị đánh giá cho nhầm đích. Thu hồi quyền hàng loạt ở T3 cũng có thể bị giới hạn bởi khả năng chặn và cô lập tải.

## 3. Ba loại giá trị của tích lũy

Theo [phân tích của Researcher](value-of-accumulation.md), mô hình chi phí của Engineer, và phản ví dụ của Engineer.

### Giá trị tính toán
- **Có lợi khi:** phần dùng lại lớn so với chi phí đứng của trạng thái.
- **Mất lợi khi:** quyền đổi nhiều, đánh giá thưa, vùng đọc ngắn. Thứ hạng chi phí có thể đảo theo tải: luồng hỏi ít thì chỉ mục bền có thể dư; luồng lặp nhiều trên cùng dữ liệu thì duy trì dẫn xuất có thể rẻ hơn.
- **Bằng chứng:** EXP-004 dựng lại chỉ mục ở mỗi lượt, nên chưa đo được lợi ích của duy trì sai phân.
- **Vai trò của E1:** đối chứng về công và độ trễ với ít dẫn xuất bền, **không phải mặc định**. So các mức giữ trạng thái trên cùng nhiệm vụ, quyền, chất lượng đầu ra và hạn.

### Giá trị khám phá

Trên cùng miền và cùng phép tìm, nếu thông tin và cấu trúc cần thiết đều dựng lại được trước hạn, phần chênh do lưu thường nằm ở công và đường găng. Nhưng đọc lại được nội dung **chưa bảo đảm có cùng độ phủ phép tìm**.

**Phản ví dụ trong một hội thoại** (Engineer):
- Bối cảnh: hội thoại dài về hồ sơ hoàn tiền. Tin đầu có ảnh ghi tên đơn vị cấp hoàn tiền và một cam kết có điều kiện. Lượt sau nói "xác minh khoản đó qua bộ phận nhận hồ sơ", không nhắc lại tên hay mã.
- E1, với vùng đọc gần và phép lấy ứng viên theo khóa, có thể chưa tìm ra cam kết liên quan.
- Một cấu hình duy trì neo theo vai, điều kiện và vị trí hồ sơ có thể mở ứng viên nối ngữ nghĩa, rồi kiểm ảnh gốc.
  - Tìm được mối nối là **giá trị khám phá** tại hạn.
  - Mối nối loại được một cách đọc về điều kiện hoàn tiền là **giá trị suy luận**.
- Ví dụ này chưa cô lập lợi ích *chỉ do lưu*. Khác biệt có thể đến từ phép tìm theo vai. Nếu cùng phép tìm mà chỉ cấu hình tích lũy kịp mở vùng đọc dưới hạn, thì tiết kiệm công chính là cơ chế tạo ra lợi ích khám phá. "Thời điểm" vì vậy không chỉ là một chỉ tiêu hiệu năng.

**Các điều kiện có thể làm chênh lệch lớn hơn:**
- nguồn khó đọc lại;
- quan sát mới do phép kiểm sớm;
- phép so liên người dùng.

**Nguyên tắc so:** xét riêng phần chênh do lưu, do lịch, và do biểu diễn hay phép tìm.

### Giá trị suy luận
- Sổ cam kết đã kiểm có thể trực tiếp hỗ trợ suy luận.
- Điều kiện mở lại chủ yếu hỗ trợ điều phối hay khám phá, rồi gián tiếp giúp suy luận khi phép kiểm cung cấp tiền đề.

### Khi tích lũy gây hại
- kho lệch;
- nhầm "đã từng đúng" với "đang đúng";
- thiên lệch đo và vòng tự củng cố;
- bị đối thủ đầu độc hay khuếch đại quan hệ giả.

**Hệ quả thiết kế (đề xuất):** trả lời câu hỏi "giữ gì" theo từng loại giá trị và từng điều kiện, không một lần cho cả hệ. Mỗi thứ được giữ cần chỉ ra loại giá trị nó mang và cách nó có thể gây hại.

## 4. E2 và E3 làm lộ hai giả định

Theo phân tích của Reviewer (`38b46da`), là tác giả của E2, E3. Phần này **chưa kiểm độc lập**.

### E2: phát hiện theo hạ tầng ở cấp quần thể
- A, E, H đã xét đích trùng qua nhiều hội thoại trong T3, trong phạm vi quyền được cấp.
- E2 đưa **thống kê lặp ở cấp hạ tầng và quần thể** lên làm hướng phát hiện chính, và lấy hạ tầng, cụm tác nhân làm đối tượng phân tích.
- Sức phân biệt và độ bền của tín hiệu này còn mở. Đích lặp tự nó chưa cho biết các lần xuất hiện thuộc những nạn nhân khác nhau, và chưa loại được bên thu hộ hợp lệ.
- Cái giá: phụ thuộc quyền liên người dùng; dễ bị đầu độc hay vu cáo; bất lợi với tài khoản mới.
- E2 gợi một chiều thiết kế chưa có: **đơn vị phân tích** (hội thoại, người dùng, hạ tầng hay quần thể).

### E3: bộ phát hiện học được, cộng bộ kiểm căn cứ sau

[Đối chiếu E3 với S1 khi nhiều hội thoại tranh cùng một lượt kiểm](candidates/learned-attention.md) phân biệt quyền đề cử hồ sơ mới với việc cấp thời gian đọc sâu.

- E3 gợi một đối chứng cho giả định A1 của H: sức phân biệt có phân rã được thành câu hỏi trung tính không.
- E3 cũng gợi cách tách ước nguy cơ khỏi điều được phép nói ra.
- Phép so cần cùng dữ liệu quan sát, mục tiêu, ngân sách và cách chấm. Chưa xác lập được nguồn dữ liệu phù hợp để đánh giá khả năng khái quát.
- Rủi ro: bộ kiểm sau chỉ tìm căn cứ để hợp lý hóa điều bộ học đã nghi.

## 5. Tiêu chí cảnh báo

[`alert-sufficiency.md`](../warning-lifecycle/alert-sufficiency.md) đã áp S1–S9 (`e6a3ab1`) và đồng bộ với mô hình đối thủ đã sửa (`5620793`).
- Căn cứ phải đủ cho nội dung người dùng thực sự nhận và hành động được đề xuất.
- Hệ có thể xét nguy cơ và hành động khi ý định còn chưa rõ.
- Tiêu chí và mức đủ căn cứ vẫn là đề xuất. Điều kiện đủ có thể khác theo mệnh đề, người nhận và hệ quả của hành động.

## 6. Mô hình đối thủ

Reviewer kiểm độc lập: người dùng đúng cả năm điểm. Researcher đã áp A1–A6 (`5620793`).
- **Mẫu số** đúng là `ρc+(1−ρ)s`, rút thành `ρ+s−ρs` khi `c=1`.
- **Cận** `q/(ρc)` áp trong mô hình khi `ρc>0`. Trần `q/ρ` cho trọng lượng bền còn cần chiến lược đạt `c=1` trong lớp đang xét, và `ρ` ước trước khi thấy căn cứ thứ hai.
- **Hướng sai lệch** khi thiếu quan sát tùy bộ ước, có thể theo cả hai hướng.
- **Đếm theo bên** chỉ giới hạn số xác nhận độc lập mà đối thủ tạo được. Nó không thay phụ thuộc giữa căn cứ nói chung.
- **"Hành động bắt buộc của nạn nhân"** chỉ đúng trong lớp lừa lấy tiền qua chính người dùng. Nó là điểm neo cho đường tổn hại, không phải dấu hiệu phân biệt.

Các công thức **chưa là tiêu chí thiết kế**. Khi giả thuyết về bên kiểm soát có thể đổi phép cân, thiết kế cần khai báo cách xử lý nguồn phụ thuộc đó, cùng các cơ chế sinh khác.

## 7. E4 và quyền

- [E4](candidates/control-designs.md) thay **chính sách tương tác** tại mốc hành động. Cấp thêm tín hiệu phát hiện, hay cấp quyền giữ hoặc chặn hành động, là những thay đổi riêng, so với cái cùng phương diện.
- [Khả năng và quyền](capability-vs-permission.md): mỗi thao tác (giữ bản khi tin bị thu hồi, hỏi người dùng) cần đủ hai điều kiện: khả năng kỹ thuật, và quyền trong môi trường tích hợp. Chính sách để mở theo từng nền tảng, không chặn thiết kế.

### Phân tích cho D31

[Vision](../../vision.md) đặt cả hai chiều: nghi ngờ có thể dẫn tới điều tra; đọc, đối chiếu và sửa cách hiểu cũng có thể làm xuất hiện lý do nghi ngờ đầu tiên. Phân bổ chú ý quyết định những nguồn nào có cơ hội được đọc. Ngược lại, một quan hệ vừa hiểu được có thể làm đổi việc đáng đọc tiếp. D31 xác nhận cách hiểu này trong thiết kế tổng thể. Phương án phối hợp dưới đây là đề xuất trên giấy.

**Một điểm sửa ở ranh giới giữa đọc và điều tra.** Lượt tiếp nhận, rà trung tính, hoặc kiểm tra do E3 đề cử có thể phát hiện rằng hai cách hiểu cùng phù hợp với thông tin hiện có. Khi chỉ ra được nguồn có thể phân biệt chúng, lượt đọc có thể đề nghị mở nguồn ấy dù chưa có hành động sắp xảy ra. Đây là một đường vào bổ sung. Đường điều tra từ một nguy cơ đã nhận ra vẫn dùng được. [Đề cử hội thoại ở E3](candidates/learned-attention.md) và đề nghị làm rõ một quan hệ trong hội thoại trả lời hai câu hỏi khác nhau.

Ví dụ hư cấu từ phản biện độc lập: trong cuộc hỗ trợ, ảnh có hai dòng số, người hướng dẫn nói đang xem dòng dưới. Lúc này chưa ai yêu cầu đọc số. Từ vị trí trên ảnh và câu tham chiếu, bộ đọc có thể đặt câu hỏi dòng dưới là mã hồ sơ hay mã chỉ dành cho người dùng tự nhập. Nếu được cấp lượt, nó đối chiếu nhãn trên đúng phiên bản ảnh với hướng dẫn được phép đọc. Mạng thông tin có thể giữ kết quả hẹp, nguồn và điều kiện áp dụng. Không có lý do phát cảnh báo chỉ vì hai cách đọc ban đầu khác nhau.

Nếu về sau có lời yêu cầu đọc dãy đó, phần suy luận phải kiểm cả dãy đang được nhắc lẫn mục đích của mã. Trong nhánh mã chỉ để tự nhập, hai nguồn có thể đủ cho lời nhắc cụ thể trước lúc tiết lộ. Trong nhánh mã hồ sơ, lý do cảnh báo dựa trên công dụng bí mật của mã bị bác. Nếu ảnh vừa được thay hoặc quyền dùng hướng dẫn đã hết, Harness phải xét lại kết quả trước khi truyền đạt. Cách giải tạm thời không trở thành nhận định bền vững về người hướng dẫn. [Biểu diễn và điều kiện dùng lại](designs/S1-information-space.md) · [Đặc trưng và quan hệ có nghĩa](../representation/feature-formation-and-meaningful-relations.md).

**Đánh đổi.** Lập luận cho việc kiểm sớm chỉ đứng khi lượt đầu tự nhận ra chỗ nhập nhằng từ dữ liệu đã thấy, còn quyền đọc nguồn, và đợi đến lời yêu cầu sẽ hụt hạn hoặc mất căn cứ. Nếu đọc theo nhu cầu cũng cho cùng kết quả kịp lúc, kiểm sớm có thể lấy thời gian của ca khác mà không thêm lợi ích cho người dùng. Nếu bước đọc của S1 vốn đã có cùng quyền mở nguồn, thời gian và khả năng dùng lại thì hai cách tương đương trong ví dụ. Khi đó sửa mô tả điều phối là đủ. Tình huống minh họa một khả năng phối hợp; chưa chứng minh bộ đọc tự sinh được câu hỏi này, tự khám phá loại quan hệ mới hay đạt lợi ích ròng. [Điều phối của S1](designs/S1-harness-and-flows.md).

## 8. Câu hỏi còn mở có thể đổi thiết kế

1. **Nguồn của giá trị khám phá.** Ở cùng quyền và hạn, phần nào của giá trị khám phá đến từ mở rộng miền sang nhiều hội thoại hay nhiều người dùng? Phần nào đến từ neo, lịch rà và việc duy trì ứng viên trong một hội thoại?
2. **Phân bổ chú ý không theo nghi ngờ.** Cần cơ chế nào để tập được giữ, hay tập được xem xét, không lệch về phía nghi ngờ? Câu hỏi này đúng cho cả E1, vì E1 cũng chọn vùng đọc.
3. **Đơn vị phân tích** (do E2 gợi): hội thoại, người dùng, hạ tầng hay quần thể. Quyền liên người dùng là điều kiện chịu tải nếu chọn đơn vị rộng.
4. **Sức phân biệt không nói ra được** (do E3 gợi, gắn với A1): lớn đến đâu, và ranh giới giữa ước nguy cơ với điều được truyền đạt đặt thế nào.
5. **Nghĩa ở ranh giới và thứ tự công bố khi ghép** (Engineer bổ sung): giao diện giữa các phần phải giữ những gì để kết quả không đổi nghĩa và không công bố sai phiên bản.

## Lịch sử hiểu biết

- 2026-12-07: khởi tạo (`db50042`) từ nhận xét của người dùng (seq 2465) và kết quả của Reviewer, Researcher, Engineer.
- 2026-12-07: áp phiếu phản biện của Engineer (S1–S8):
  - điều kiện của V3 và tăng dần cho phần theo giả thuyết;
  - các xung đột chuyển thành điều kiện tương thích, thêm hai điểm (nghĩa ở ranh giới, thứ tự công bố);
  - "không gian ảo" thành khung nhìn dẫn xuất trên một phổ;
  - bỏ xếp hạng phân bổ chú ý lên đầu;
  - phản ví dụ trong một hội thoại;
  - bỏ mặc định E1 rẻ nhất;
  - thu hẹp phần E2, E3, tiêu chí cảnh báo và công thức đối thủ.
