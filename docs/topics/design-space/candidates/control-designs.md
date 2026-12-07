# Hai đối chứng: đánh giá không trạng thái (E1) và câu hỏi lúc hành động (E4)

**Vai trò.** Đây là hai thiết kế **đối chứng** để so với ba ứng viên [tích lũy](accumulated-knowledge.md) (A), [theo thay đổi](incremental-events.md) (E), [theo giả thuyết](hypothesis-led-investigation.md) (H). Chúng không phải đề xuất chọn (D17, D20). Reviewer nêu E1 và E4 ở [gốc giả định và phép thử đối kháng, §3](../assumptions-and-adversary.md). Bài này cụ thể hóa chúng bằng kỹ thuật, dùng mô hình tham số của [phân tích nền chung](../common-base-analysis.md) (ký hiệu N, M, E, A, λq, F, w, m, k, d, H, r, U, b, C, J, I, B giữ nghĩa cũ).

**Nhãn.** *Dữ kiện* là điều tài liệu hay mã đã ghi. *Suy luận* là lập luận của người viết, chưa thử. *Đề xuất* là lựa chọn để thảo luận. Chưa chạy gì, chưa đo gì, không tốn tiền. Không có con số nào ở đây là giá trị đo hay ngưỡng (D15).

**Hai đối chứng xét hai lựa chọn.** E1 thay cách giữ và dùng lại dẫn xuất giữa các lượt đánh giá. E4 thay chính sách tương tác tại một mốc: có thể đưa câu hỏi xác minh khi người dùng sắp hành động. A, E, H và E1 có thể cung cấp kết quả phát hiện cho chính sách E4. Tín hiệu hành động bổ sung và quyền giữ hoặc chặn thao tác là hai thay đổi riêng, cần xét riêng khi so sánh.

## 1. E1: đánh giá không trạng thái

### 1.1 Định nghĩa kỹ thuật

*Đề xuất.* Mỗi điểm quyết định đánh giá lại từ hiện vật gốc được phép. Không có dẫn xuất mang nghĩa (bản đọc, quan hệ, giả thuyết, kết luận) được giữ bền để lần đánh giá sau dùng làm đầu vào. Muốn nói cho rõ "không trạng thái" nghĩa là gì, phải tách các lớp thứ vẫn có thể tồn tại:

| Lớp | Nội dung | E1 có giữ? |
|---|---|---|
| S0 | hiện vật gốc kèm phiên bản và quyền (bản của nền tảng hoặc bản sao của hệ) | Có. Đây là đầu vào, không phải dẫn xuất |
| S1 | chỉ mục **cơ học**: khóa đã chuẩn hóa (số tài khoản, mã hồ sơ, tên miền, số điện thoại) trỏ về vị trí xuất hiện. Là hàm của byte hiện vật và quy tắc chuẩn hóa có phiên bản, không chứa diễn giải | Có, là mức tối thiểu để tìm xuyên hội thoại (Reviewer đã ghi E1 cần ít nhất một chỉ mục định danh) |
| S2 | dẫn xuất mang nghĩa dùng làm tiền đề: bản đọc, quan hệ, giả thuyết, kết luận | **Không** giữ bền. Chỉ có nháp trong lượt, hủy khi lượt xong |
| S3 | **bản ghi cảnh báo đã hiển thị**: nội dung, mốc, con trỏ tới căn cứ và các khóa phạm vi | Có, nhưng chỉ để kiểm toán, thu hồi và phục vụ V1, V4, V7, V8. Không đọc làm căn cứ cho lần đánh giá sau |

Biến thể (để so, không chọn):
- **E1a**: không memo.
- **E1b**: thêm memo thuần hàm theo (băm đầu vào, phiên bản bộ đọc, phạm vi quyền). Memo này không chứa diễn giải liên câu hỏi. Đây là điểm E1 gặp A ở mức tái dùng thấp nhất. Chỉ có ích khi cùng đầu vào lặp lại đúng nguyên.
- **S1′ xấp xỉ** (chỉ mục vector trên nội dung gốc): vẫn cơ học nhưng gần đúng, nên kéo theo các điều kiện V3, V6 kiểu xấp xỉ của [đánh đổi chỉ mục dùng chung](../README.md). Nó đưa E1 lại gần A về độ phức tạp.

### 1.2 Đầu–cuối

1. **Tiếp nhận.** Ghi sự kiện và hiện vật vào S0 theo quyền. Cập nhật S1 bằng khóa cơ học. Không đọc, không suy luận. Chi phí mỗi sự kiện nhỏ, độc lập với w.
2. **Kích hoạt.** Có ba loại, gom theo khóa và gộp đợt để tránh khuếch đại:
   - **tín hiệu cơ học**: thêm một khóa đã có ở hội thoại khác (nối qua S1), sự kiện sửa/xóa/đổi quyền, đến mốc hạn;
   - **điểm hành động** mà nền tảng báo (dùng chung với E4, nếu có);
   - **yêu cầu của người dùng** ("kiểm giúp").
3. **Đánh giá.** Mỗi lượt tạo vùng đọc từ S0 trong quyền hiện hành (cả vùng hội thoại và các vùng nối qua S1), đọc, cân, kiểm quyền và phiên bản lúc đọc, xuất mệnh đề có vết căn cứ. Với nhiều vòng và đọc chung cục bộ, mọi khả năng của các ứng viên khác vẫn dùng được *trong lượt*; E1 chỉ cấm giữ lại giữa các lượt.
4. **Quyết định, công bố.** Theo [tiêu chí đủ căn cứ](../../warning-lifecycle/alert-sufficiency.md) (E1 không đổi tiêu chí). Ghi S3.
5. **Khi nguồn đổi.** Không có gì để vô hiệu trong S2. Thao tác: lọc S1 theo quyền; tìm các S3 có khóa phạm vi chạm vào mục đổi; chặn hiển thị phần chịu ảnh hưởng ngay; đánh giá lại các hội thoại đó.

*Suy luận.* Phần S3 là chỗ E1 còn **phụ thuộc có ghi**: muốn thu hồi hay sửa một cảnh báo đã phát thì phải biết cảnh báo đó dựa vào mục nào. Nhưng số cảnh báo nhỏ hơn rất nhiều số sự kiện, nên đồ thị phụ thuộc chỉ phủ các cảnh báo đã phát chứ không phủ toàn bộ kho. Hệ quả: E1 trong thực tế là "ít trạng thái", và biên giới giữa S1, S3, và memo E1b là chỗ phải quy định rõ chứ không tự nhiên có.

**Ổn định cảnh báo.** *Suy luận.* Nếu bộ đọc không tất định, hai lượt trên cùng đầu vào có thể ra hai kết quả, và cảnh báo có thể nhấp nháy. Có ba đường: bộ đọc tất định theo phiên bản (khi đó tính tái lặp được, và memo E1b trở thành tối ưu hóa an toàn); đặt độ trễ quyết định bằng cách đọc S3 *ở bước quyết định* như thông tin về đầu ra cũ, không phải căn cứ; hoặc chấp nhận nhấp nháy. Đường thứ hai là một đánh đổi cần ghi: đọc S3 làm yếu tính độc lập cấu tạo, nhưng chỉ ở lớp đầu ra, không ở lớp căn cứ.

### 1.3 T1–T5

| Tình huống | E1 làm gì | Khác ba ứng viên |
|---|---|---|
| **T1** sửa ảnh khi đang đọc | Lượt đọc gắn phiên bản ảnh lúc đọc; kết quả về muộn bị loại nếu phiên bản đã đổi. Ảnh v2 được đọc lại ở lượt sau. Không có bản đọc v1 trong kho để vô hiệu | Đơn giản hơn A và E ở cơ chế thu hồi. Mất công đọc ảnh lần nữa nếu không có E1b |
| **T2** mạo danh, tín hiệu yếu | Mỗi lượt xét lại cả lượt thúc giục, cài ứng dụng, giữ bí mật từ gốc. Tri thức quy trình có phiên bản (K3) là *đầu vào cấu hình*, không phải dẫn xuất tích lũy | Không có mốc cơ học nào kích hoạt khi tín hiệu yếu không chạm khóa. Cần kích hoạt theo thời điểm hoặc theo điểm hành động; nếu không, E1 chỉ đánh giá khi có người yêu cầu hay có hành động |
| **T3** khóa liên hội thoại, một nơi mất quyền | S1 trả các vị trí của khóa, E1 lọc theo quyền *hiện tại* rồi đọc lại từng vùng. Mất quyền thì vùng đó không được đọc nữa; không có cạnh hay thống kê cũ chứa ảnh hưởng gián tiếp của nó | Mạnh hơn A và E về ảnh hưởng gián tiếp, vì không có dẫn xuất tồn tại. Chi phí tăng theo số lần xuất hiện của khóa (d_key). Chỉ bắt được nối **theo khóa chính xác** |
| **T4** bên thu hộ hợp lệ, xác nhận đến muộn | Xác nhận đến là sự kiện chạm khóa nghĩa vụ; S1 chỉ ra các hội thoại có khóa đó; S3 chỉ ra cảnh báo nào đang hiển thị trên khóa đó; E1 đánh giá lại và chặn hiển thị phần bị ảnh hưởng. Với hội thoại đã *không* cảnh báo, không có gì để mở lại | Câu hỏi đã đóng *không có điều kiện truy vấn lưu* như E mô tả; E1 thay bằng khóa phạm vi trong S3. Phủ hẹp hơn: chỉ phủ những gì từng được phát hoặc nối qua khóa |
| **T5** hoàn tiền hay phí | Đọc chung đoạn chứng từ và các lượt liên quan, giữ cả hai cách đọc, nối bằng mã hồ sơ nếu có. Không có tiền đề từ trước | Mất lợi thế quan hệ chưa ai hỏi của A: nếu mối nối chưa có trong vùng đọc và không chạm khóa cơ học thì E1 không tìm ra |

### 1.4 Năm điều kiện quan sát

| Điều kiện | E1 |
|---|---|
| Nội dung đầy đủ | Chạy đủ; chi phí đọc là điểm yếu (xem §3) |
| Một phần nội dung | Đọc phần thấy; tham chiếu vào vùng khuất ghi "chưa quan sát". Phần đã đọc ở lần trước không được hợp nhất giữa các lượt, nên khi có thêm phần mới phải đọc lại |
| Thiếu sự kiện sửa/xóa/đổi quyền | **Nếu nền tảng cho đọc theo yêu cầu tại lúc đánh giá**, E1 có lợi thế: mỗi lượt lấy trạng thái nguồn *hiện tại* thay vì dựa vào sự kiện. Nếu hệ chỉ nhận ảnh chụp đẩy sang hoặc giữ bản sao, E1 cũng không xác nhận được hiện hành, như cả ba ứng viên. *Điều kiện này chưa kiểm, phụ thuộc hợp đồng tích hợp* |
| Chỉ metadata | Đánh giá cấu trúc qua S1 và mốc; không cần bộ đọc nội dung. Rẻ, và chỉ nói được điều metadata mang |
| Chỉ phần người dùng gửi | Phù hợp nhất: lượt đánh giá theo yêu cầu, không có luồng liên tục, gần như không cần trạng thái bền. Miền quan sát có chọn lọc vẫn là giới hạn chung |

### 1.5 Đặc tính giữ được và mất

| Đặc tính | Giữ hay mất so với A, E, H |
|---|---|
| Độc lập giữa các lần đánh giá | **Giữ theo cấu tạo** ở lớp căn cứ. Không có đường kết luận cũ thành tiền đề (Vision §4). Cổng trung tính và vết tuyển chọn cấp kho thừa. Vẫn còn thiên lệch chọn *trong* một lượt (chọn vùng nào, d_key nào đọc) |
| Cập nhật và thu hồi (V3, V5, V6) | Dễ hơn: tập nơi lưu cần dò là hữu hạn và liệt kê được (S0, S1, S3, nhật ký, nháp trong lượt). V3 gần như tầm thường vì không có dẫn xuất tăng dần để đối chiếu. Phụ thuộc còn lại là S3 |
| Quan hệ liên hội thoại T3 | Chỉ theo khóa cơ học chính xác. Quan hệ ngữ nghĩa (cùng kịch bản, khác tài khoản) mất, trừ khi thêm S1′ |
| Quan hệ chưa ai hỏi | Mất, trừ khi do khóa kích hoạt. Đây là điểm yếu chính so với A, và là yêu cầu của Vision §3 |
| Chất lượng trong dài hạn, tín hiệu tích lũy qua nhiều tuần | Mất nếu hội thoại dài hơn vùng đọc đủ rẻ |
| Tương thích khi thay năng lực | Dễ: không có kho dẫn xuất phải chuyển phiên bản bộ đọc |

## 2. E4: câu hỏi xác minh lúc hành động

### 2.1 Ba phương diện

*Đề xuất đối chứng.* Tại mốc nền tảng báo một thao tác sắp xảy ra, E4 xét có nên đưa một câu hỏi xác minh, hỏi gì và hỏi qua đâu. Ví dụ, câu hỏi có thể hướng người dùng xác minh bên nhận qua một kênh họ đã biết từ trước. Bản đối chứng dùng câu hỏi tại mốc đó. Một cấu hình có thể đồng thời cảnh báo ở mốc khác nếu chính sách của nó cho phép.

| Phương diện | E4 và điều kiện đi kèm | Đối chứng cùng phương diện |
|---|---|---|
| **Khả năng phát hiện** — biết gì, từ lúc nào | Giữ nguyên bộ phát hiện của A, E, H hoặc E1. Nếu cấp thêm tín hiệu thao tác hay quyền đọc tại mốc đó, hệ có thêm đầu vào và một mốc đánh giá. Thấy người dùng sắp quét QR cho biết họ sắp quét QR. Để nhận định đích nhận đã bị đổi, hệ còn cần căn cứ về đích trước và đích gắn với lần quét này. | Cùng bộ phát hiện và ngân sách, có hoặc thiếu tín hiệu/đọc tại mốc hành động. So dữ kiện hay nguy cơ nhận diện được và mốc hệ biết. |
| **Chính sách tương tác** — hỏi hay cảnh báo, ở mức nào, lúc nào | Đây là phần E4 thay đổi. Chọn mốc và dạng đầu ra riêng. Một câu hỏi có thể chung theo loại thao tác hoặc dựa trên kết quả đánh giá đang được phép dùng và tiết lộ. | Giữ đầu vào, quyền, kênh, mốc và mức kiểm soát thao tác. So không hiện lời nhắc, hỏi Q0–Q2 và cảnh báo có căn cứ cho nội dung phát đi. Muốn so mốc sớm với mốc hành động, giữ dạng đầu ra và ghi rõ thông tin đã có ở mỗi mốc. |
| **Khả năng giảm tổn hại** — thao tác có thể chậm lại hay dừng không | Câu hỏi tư vấn có thể khiến người dùng tự dừng hoặc kiểm tra thêm. Giữ chờ hoặc chặn là khả năng riêng, cần điểm kiểm soát trước khi hành động có hiệu lực và quyền áp dụng nó. | Giữ câu hỏi, mốc và tín hiệu, so chế độ tư vấn với chế độ có kiểm soát thao tác. Xét riêng khả năng kỹ thuật giữ/chặn, việc thao tác thực sự diễn ra và tổn hại sau đó. |

*Suy luận.* E4 làm lộ sự khác nhau giữa nhận diện nguy cơ, căn cứ cho điều được truyền đạt và lựa chọn cách tương tác. So cả một luồng E4 chỉ biết loại thao tác với cảnh báo sớm từ A, E, H hay E1 sẽ đổi đồng thời mức biết, mốc và đầu ra. Kết quả khi đó áp dụng cho hai tổ hợp cụ thể.

### 2.2 Ba mức nội dung của câu hỏi

| Mức | Ví dụ khái quát | Đầu vào và căn cứ cần có |
|---|---|---|
| Q0 | “Bạn đã xác minh bên nhận qua kênh khác chưa?” | Biết loại thao tác. Nếu chọn chỉ hỏi ở một số trường hợp theo nguy cơ, còn cần căn cứ cho điều kiện chọn. |
| Q1 | “Đích đang mở là tên miền X. Bạn đã xác minh đúng địa chỉ chưa?” | Đọc được trường cấu trúc hoặc nội dung tương ứng, biết nó gắn với thao tác này và được phép hiện X. Chỉ metadata thì dùng được nếu metadata mang chính trường đó. |
| Q2 | “Tên bên nhận hiển thị khác tên bên mà bạn vừa được yêu cầu thanh toán. Bạn đã xác minh người nhận chưa?” | Đọc, định vai, đối chiếu và có vết căn cứ cho quan sát diễn giải. Cần quyền tiết lộ các dữ kiện mà câu hỏi dùng hoặc ngụ ý. |

*Suy luận.* Căn cứ phải tương ứng với mệnh đề được nói hoặc ngụ ý và hành động được đề xuất. Q0 có thể đưa ra mà chưa có nhận định nguy cơ cụ thể. Q1 và Q2 phải có căn cứ cho dữ kiện chúng nêu. Cách chọn ai được hỏi và giao diện hiển thị cũng có thể khiến người dùng hiểu rằng hệ đang nghi họ gặp lừa đảo. Không có một mức hạ ngưỡng chung cho Q0–Q2. [Tiêu chí đủ căn cứ](../../warning-lifecycle/alert-sufficiency.md).

### 2.3 Đầu–cuối và T1–T5

Khi có tín hiệu thao tác, hệ gắn nó với đích, phiên bản và thời điểm liên quan. Hệ có thể dùng dữ kiện đã tính trước hoặc đọc thêm nếu kịp, kiểm lại quyền dùng và hiển thị, rồi áp dụng chính sách tương tác. Nếu kênh hỗ trợ nhận lời đáp và được phép dùng, lời đáp là quan sát từ người dùng, ví dụ “tôi đã xác minh”. Nó có thể định hướng lượt kiểm tiếp nhưng tự nó chưa xác nhận đích nhận đúng. Nếu tích hợp có quyền quyết định cho thao tác đi tiếp, quyết định phải áp vào chính thao tác và đích đã kiểm.

| Tình huống | E4 có thể đưa ra gì | Điều kiện và giới hạn |
|---|---|---|
| **T1** ảnh QR đổi từ v1 sang v2 | Hỏi theo đích của lần quét hoặc thanh toán này. Q2 nói về đổi đích cần đủ căn cứ cho cả hai đích. | Móc phải tới trước thao tác định tác động. Đọc v2 lúc hành động có thể cho biết đích hiện tại. So với cam kết hoặc v1 vẫn cần dữ kiện trước đó còn được dùng. |
| **T2** mạo danh, tín hiệu yếu | Q0 lúc mở liên kết hoặc Q1 nếu đã xác định được đích mở. | Móc ở lần nhấn link chỉ tác động tại bước đó. Cài đặt hoặc cấp quyền ở ứng dụng khác cần điểm can thiệp riêng. |
| **T3** khóa liên hội thoại | Q2 về nối chéo chỉ khả thi với phần căn cứ được phép tiết lộ cho đúng người. Q0 hoặc một câu hỏi chỉ dùng dữ kiện tại chỗ có thể vẫn khả thi. | Quyền dùng để suy luận và quyền tiết lộ xét riêng. Điều kiện chọn hỏi cũng có thể làm lộ thông tin từ chat khác. |
| **T4** bên thu hộ hợp lệ | Nếu áp Q0 theo loại thao tác, cùng câu hỏi xuất hiện với trường hợp hợp lệ và trường hợp đáng ngờ. | Có ma sát với giao dịch hợp lệ. Nếu Q2 nêu quan sát đã thay đổi khi xác nhận tới muộn, khả năng sửa đầu ra phụ thuộc kênh. |
| **T5** hoàn tiền hay phí | Hỏi phần còn nhập nhằng, chẳng hạn “Bạn đã xác minh mục đích của khoản này chưa?” | Lời đáp có thể giải thích bối cảnh. Người dùng cũng có thể lặp lại điều bên gửi đã dặn (R8). |

### 2.4 Kênh hỏi và quyền tác động

*Dữ kiện.* Chưa có chính sách chung về hỏi người dùng hoặc giữ chờ. *Suy luận.* Tín hiệu trước thao tác, kênh giao câu hỏi tới đúng người trước hạn, kênh nhận lời đáp và khả năng giữ hoặc chặn là các khả năng riêng. Cửa sổ gửi tin có thể còn mở trong khi thao tác đã hoàn tất. Một điểm kiểm soát thao tác cũng có thể tồn tại mà Safeguard chưa có quyền hỏi hoặc quyền giữ. Phạm vi khả thi và quyền theo từng môi trường nằm ở [phân tích khả năng kỹ thuật và quyền thực hiện](../capability-vs-permission.md).

### 2.5 Năm điều kiện quan sát

| Điều kiện | Phần E4 dùng được nếu có kênh và quyền hỏi |
|---|---|
| Nội dung đầy đủ | Có thể dùng kết quả tính trước hoặc đọc ở mốc hành động. Cần gắn kết quả với đúng thao tác, phiên bản và quyền còn hiệu lực. |
| Một phần nội dung | Q0 nếu biết loại thao tác. Q1 và Q2 giới hạn ở trường và quan sát có căn cứ trong phần thấy được. |
| Thiếu sự kiện sửa/xóa/đổi quyền | Có thể kiểm trạng thái hiện tại ở mốc hành động nếu có đường đọc hay kiểm quyền có ngữ nghĩa đủ rõ. Bản sao cũ chỉ chứng minh trạng thái từng quan sát. |
| Chỉ metadata | Q0 nếu có loại thao tác từ metadata hoặc móc. Q1 nếu có đúng trường cần nói. Mức Q2 chỉ khả thi cho quan sát mà dữ liệu thật sự hỗ trợ, chẳng hạn một quan hệ thời gian xác định được, không suy ra nội dung tin bị ẩn. |
| Chỉ phần người dùng gửi | Có thể hỏi lại trong luồng hỗ trợ nếu kênh cho phép. Để tương tác lúc hành động ở luồng gốc còn cần tín hiệu và điểm hiển thị riêng. |

### 2.6 Hệ quả khi ghép với bộ phát hiện

*Suy luận.* Một cấu hình chỉ hỏi lúc hành động không có đầu ra sớm trên đường câu hỏi đó. A, E, H hoặc E1 vẫn có thể phát hiện sớm hay khai thác quan hệ theo năng lực của chúng. Tương tự, E4 không ấn định cách lưu bản ghi câu hỏi, dẫn xuất hay lời đáp. Nếu lưu hoặc dùng lại, quyền và vòng đời áp dụng cho các dữ liệu này. Khả năng sửa hay gỡ một câu hỏi đã gửi qua chat phụ thuộc vào phía tích hợp, kể cả khi Safeguard đã ngừng dùng căn cứ cũ.

## 3. Chi phí và độ trễ theo mô hình tham số

**Ký hiệu thêm.**
- A₁: tổng lượt đánh giá của E1. A₁ = A_hỏi + A_khóa + A_đổi, gồm lượt do yêu cầu, lượt do khóa cơ học chạm và lượt do thay đổi nguồn.
- d_key: số lần xuất hiện của một khóa. ℓ: độ dài vùng hội thoại cần đọc.
- ρ: phần công đọc trong một lượt mà một kết quả đã giữ **cho đúng cùng đầu vào, quyền và phiên bản bộ đọc** có thể thay thế. ρ = 0 nghĩa là không dùng lại được gì.
- n_act: số lần nhận được tín hiệu về thao tác liên quan.
- T_hand: thời gian từ khi có đủ tín hiệu tới khi hành động gây hại xảy ra. T_hook: thời gian nền tảng cho phép xử lý tại điểm móc.
- φ: tỷ lệ hỏi trên mỗi điểm hành động quan sát được. γ(φ): xác suất người dùng thực sự xác minh khi thấy câu hỏi, với nội dung và nhóm người dùng đã nêu.

**E1.**
- W_E1 = ΣE (c_ghi + c_khóa) + Σ_{A₁}[ J_key(d_key) + Σ_u C(w_u) + V + c_kiểmquyền ] + Q·B_E1(F) + Σ_{cảnh báo} c_ghi,S3.
- B_E1(F) = công lọc S1 O(F) + quét các S3 liên quan. Không có cache cần vô hiệu, vì kiểm quyền diễn ra lúc đọc.
- Độ trễ L₁ = chờ hàng + Σ_{j≤r}[ max_u C(w_{ju})/song song + chờ ] **không có phần tính trước**. Đường găng bằng toàn bộ chuỗi đọc.

**E4.**
- Công bổ sung trên cùng bộ phát hiện gồm phân loại n_act tín hiệu, đọc thêm khi cần, kiểm căn cứ và quyền, dựng và giao câu hỏi, và tiếp nhận lời đáp nếu được dùng. Tách công đã có trong bộ phát hiện để tránh tính hai lần.
- L₄ là độ trễ từ tín hiệu đến khi câu hỏi hiện ra, gồm chờ giao tín hiệu, xử lý và hiển thị. Để hỏi đúng lúc, L₄ phải nằm trong cửa sổ còn có thể tác động. Nếu nền tảng chờ quyết định đồng bộ, thời gian trả quyết định còn phải nằm trong T_hook. Dùng kết quả tính trước, hỏi ở mức có đủ căn cứ hoặc bỏ lỡ mốc là các kết quả có thể xét. Hết hạn chờ xử lý theo cấu hình của điểm kiểm soát.
- κ_móc là phần tình huống gây hại mà thao tác liên quan nằm trong phạm vi điểm móc trước hạn. *Suy luận.* Độ phủ tác động trực tiếp qua móc bị giới hạn bởi κ_móc. Độ phủ cảnh báo sớm và tác động qua việc người dùng tự dừng cần xét riêng.

**Hòa vốn của E1 so với ứng viên X.** Nếu A₁ ≈ A_X (hai bên đánh giá cùng số lần), vế quyết định là

> ρ · A · C̄(w)  <  E · c_tínhtrước,X + c_duytrì,X + Q · (B_X − B_E1)

Vế trái là công đọc thừa vì không dùng lại. Vế phải là chi phí đứng của trạng thái mà X giữ. E1 rẻ hơn khi dùng lại thấp (ρ nhỏ), đánh giá thưa (A ≪ E), và đổi quyền nặng (B_X lớn). X rẻ hơn khi cùng đầu vào bị đọc lại nhiều lần trong cùng miền quyền. Nếu A₁ > A_X do E1 không biết lượt nào bị ảnh hưởng, vế trái lớn thêm (A₁ − A_X)·C̄.

### 3.1 Điều kiện E1 trội hơn A, E, H

- Tải đánh giá thưa so với tải sự kiện (A ≪ E), hoặc vùng đọc ngắn (ℓ nhỏ), hoặc dùng lại thấp (ρ nhỏ).
- F lớn hay λq cao: ít dẫn xuất phải dọn (chủ yếu S1 và S3).
- Đòi hỏi mạnh về độc lập và xóa sạch (V5, V6): tập nơi lưu nhỏ và liệt kê được.
- Điều kiện quan sát chỉ có phần người dùng gửi, hoặc chỉ metadata.
- Nền tảng cho đọc theo yêu cầu tại lúc đánh giá (thiếu sự kiện sửa/xóa vẫn biết hiện hành).

### 3.2 Điều kiện E1 thất bại

- **Độ trễ:** L₁ > T_hand khi ℓ lớn, bộ đọc nặng, hay nhiều vòng nối tiếp. Tính trước ở A và E giảm đường găng; E1 không có.
- **Khóa nóng:** d_key lớn làm công mỗi lượt tăng theo d_key. Cắt top-k đưa lại thiên lệch chọn, chỉ là trong lượt thay vì trong kho.
- **Quan hệ không theo khóa chính xác** (cùng kịch bản, khác tài khoản) và **quan hệ chưa ai hỏi**: không có chỗ tích lũy. Thêm S1′ thì E1 tiến gần A.
- **Khuếch đại do đối thủ (R9):** gửi nhiều tin hay chạm nhiều khóa để kích nhiều lượt đọc lại toàn vùng. Cần gộp đợt và giới hạn theo khóa, đổi lại chậm cảnh báo.
- **Nguồn không cho đọc theo yêu cầu** mà giữ bản sao: thiếu sự kiện sửa/xóa thì E1 không hơn các ứng viên.
- **Nhấp nháy** nếu bộ đọc không tất định (§1.2).

### 3.3 Đánh đổi của E4

*Suy luận.* Q0 theo loại thao tác có thể đến được một số trường hợp mà bộ phát hiện thiếu tín hiệu nội dung. Nếu hỏi rộng, nhiều thao tác hợp lệ cũng bị gián đoạn chú ý. Hỏi chọn lọc bằng kết quả phát hiện có thể tập trung hơn, tùy chất lượng tín hiệu và điều người dùng hiểu từ việc được hỏi. Giả thuyết rằng hỏi thường xuyên làm giảm γ(φ) còn cần kiểm chứng. R8 cho thấy một câu trả lời “đã xác minh” cũng có thể do bên gửi dặn trước.

Thiếu quyền hỏi hoặc câu hỏi đến muộn làm mất tác động tại mốc đó. Có câu hỏi đúng lúc vẫn chỉ mang lại khả năng người dùng tự đổi hành vi. Giữ hay chặn được thao tác cần quyền và điểm kiểm soát, và chỉ giảm được tổn hại nếu thao tác đó nằm trên đường dẫn đến tổn hại. So lợi ích và ma sát theo từng mức Q0–Q2, cùng loại thao tác và cùng điều kiện cấp quyền.

## 4. So với ba ứng viên và E1

| Bộ phát hiện hoặc đối chứng | Kết quả có thể đưa vào cùng chính sách E4 tại mốc hành động |
|---|---|
| A — tri thức tích lũy | Bản đọc và quan hệ đã hình thành, nếu còn đúng phiên bản, phạm vi và quyền sử dụng. |
| E — theo thay đổi | Kết quả cập nhật từ sự kiện đã biết. Khi thay đổi chưa xử lý xong, căn cứ bị ảnh hưởng cần kiểm lại. |
| H — điều tra theo giả thuyết | Kết quả điều tra sẵn có hoặc một lượt kiểm tập trung khi còn thời gian, cùng các giả thuyết vẫn mở nếu có. |
| E1 — đánh giá không trạng thái | Kết quả đọc lại từ hiện vật gốc trong lượt, với chi phí đường găng tương ứng. |

*Đề xuất so sánh.* Giữ E4 cố định khi xét A, E, H và E1 biết gì trước hạn và tốn bao nhiêu công. Giữ một bộ phát hiện cố định khi xét tác động của việc hỏi, mức câu hỏi và thời điểm tương tác theo §2.1. Khi xét thêm quyền giữ hoặc chặn, giữ đầu ra tư vấn cố định để thấy phần tác động riêng của điểm kiểm soát. Các phép so này không buộc dùng chung kho hoặc chọn cách phối hợp ba ứng viên.

## 5. Điều chưa biết và nguyên mẫu có điều kiện (D18)

**Chưa biết, ảnh hưởng đến so sánh:** ρ trong từng miền quyền; phân bố d_key và độ dài ℓ; T_hand so với L₁; κ_móc và độ phủ tín hiệu của từng tích hợp; T_hook; γ(φ); quyền hỏi, quyền can thiệp và quyền tiết lộ (§2.4).

**Nguyên mẫu E1, nếu muốn (chưa lập kế hoạch, chưa chạy).**
- *Câu hỏi:* trên tập hư cấu công khai của EXP-004, mỗi thay đổi kích bao nhiêu lượt đánh giá lại và đọc lại bao nhiêu vùng, so với giữ memo theo (băm đầu vào, phiên bản bộ đọc, quyền)?
- *Hiểu biết thu được:* ước ρ và A₁ so với A_X cho cấu hình cụ thể, tức vế trái và vế phải của bất đẳng thức hòa vốn.
- *Giới hạn:* chỉ đếm công, không đo chất lượng bộ đọc, độ trễ thật hay tải thật; chỉ khối lượng khóa chính xác.
- *Chi phí:* vài giờ công, CPU cục bộ, 0 USD, dùng mã scope/BM25 sẵn có của [EXP-004](../../../../experiments/exp004/worker.py).

**E4.** Có thể mô tả trên giấy các cấu hình mô phỏng có hoặc thiếu tín hiệu thao tác, kênh hỏi và quyền tác động. Điều chưa biết là móc nào thực sự khả dụng theo từng tích hợp và người dùng sẽ phản ứng thế nào khi thấy câu hỏi. Chưa có phép đo γ(φ) hay mức giảm tổn hại.

**Giới hạn của bài.** Phân tích có điều kiện trên giấy. Chưa đo tải, bộ đọc, hay tích hợp. Chưa có bằng chứng về hiệu quả của câu hỏi với người dùng. Hai thiết kế này là đối chứng, không phải kiến nghị chọn.
