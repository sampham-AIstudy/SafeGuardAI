# Hai thiết kế đối chứng: đánh giá không trạng thái (E1) và can thiệp bằng câu hỏi lúc hành động (E4)

**Vai trò.** Đây là hai thiết kế **đối chứng** để so với ba ứng viên [tích lũy](accumulated-knowledge.md) (A), [theo thay đổi](incremental-events.md) (E), [theo giả thuyết](hypothesis-led-investigation.md) (H). Chúng không phải đề xuất chọn (D17, D20). Reviewer nêu E1 và E4 ở [gốc giả định và phép thử đối kháng, §3](../assumptions-and-adversary.md). Bài này cụ thể hóa chúng bằng kỹ thuật, dùng mô hình tham số của [phân tích nền chung](../common-base-analysis.md) (ký hiệu N, M, E, A, λq, F, w, m, k, d, H, r, U, b, C, J, I, B giữ nghĩa cũ).

**Nhãn.** *Dữ kiện* là điều tài liệu hay mã đã ghi. *Suy luận* là lập luận của người viết, chưa thử. *Đề xuất* là lựa chọn để thảo luận. Chưa chạy gì, chưa đo gì, không tốn tiền. Không có con số nào ở đây là giá trị đo hay ngưỡng (D15).

**Điều cần thấy trước.** E1 và E4 khác ba ứng viên ở **hai trục khác nhau**, nên chúng đo hai thứ khác nhau.
- **E1 đổi chính sách trạng thái**: có hay không có dẫn xuất dùng chung bền giữa các lần đánh giá. Nó đo giá trị của nền chung.
- **E4 đổi chính sách can thiệp**: đưa ra câu hỏi tại điểm hành động thay vì nhận định về nguy cơ. Nó đo giá trị của việc xác lập căn cứ đủ mạnh để cảnh báo, và đổi cả mốc thời gian, hình thức đầu ra, lẫn yêu cầu về nền tảng.
- *Suy luận:* E4 có thể chồng lên bất kỳ thiết kế nào trong A, E, H, E1 để quyết định *hỏi gì và hỏi khi nào*. Hai ý trong E4 (mốc kích hoạt là điểm hành động; hình thức là câu hỏi) tách được và có thể được các thiết kế khác nhận riêng. Khi so, phải giữ mốc và hình thức đầu ra như nhau, nếu không chênh lệch là chênh lệch của tổ hợp (xem [§1 của phân tích nền chung](../common-base-analysis.md)).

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

## 2. E4: can thiệp bằng câu hỏi lúc hành động

### 2.1 Định nghĩa kỹ thuật

*Đề xuất.* Hệ không phát nhận định "có nguy cơ". Tại một **điểm hành động** quan sát được trên nền tảng, nó đưa người dùng một câu hỏi xác minh hoặc một khoảng chờ có chủ đích, hướng người dùng sang kênh xác minh ngoài tầm kiểm soát của bên gửi. Gồm bốn thành phần:

| Thành phần | Nội dung | Điều kiện |
|---|---|---|
| **Điểm móc hành động** | Nền tảng báo một sự kiện người dùng sắp làm: chạm vào liên kết, mở hay quét mã, bấm thanh toán trong ứng dụng, gửi một tin có dạng mã xác thực, cài gói qua liên kết | **Nền tảng phải cung cấp** móc này và cho phép chèn giao diện hoặc chờ. Chưa biết nền tảng thật có hay không; ở nền tảng mô phỏng (D7) đây là lựa chọn thiết kế của ta |
| **Quyết định hỏi** | Hỏi hay không, hỏi gì | Xem §2.2 |
| **Câu hỏi hoặc độ trễ** | Nội dung gửi cho người dùng | Phụ thuộc quyền hỏi người dùng (§2.4) |
| **Xử lý câu trả lời** | Câu trả lời của người dùng là *lời khai*, vào hệ như quan sát của phía người dùng | Không là căn cứ xác nhận (R4, R8) |

### 2.2 Ba mức nội dung của câu hỏi

*Suy luận.* "Không khẳng định gì" không đúng tuyệt đối. Chọn hỏi gì ngụ ý điều hệ nghi, nên mức khẳng định tăng theo độ cụ thể:

| Mức | Ví dụ khái quát | Cần gì từ hệ |
|---|---|---|
| Q0 | khoảng chờ hoặc xác nhận chung theo loại hành động ("bạn đã xác minh bên nhận qua kênh khác chưa?") | Chỉ nhận ra loại hành động. Không cần đọc nội dung |
| Q1 | câu hỏi theo bối cảnh cấu trúc ("liên kết này dẫn tới tên miền khác kho ứng dụng chính thức") | Dữ kiện cơ học đọc được từ hiện vật; không cần diễn giải |
| Q2 | câu hỏi mang quan sát có diễn giải ("tên chủ tài khoản trên mã khác người bạn đang trò chuyện") | Phải đọc, định vai, có căn cứ cho quan sát. Là một khẳng định thực tế, nên chịu cùng yêu cầu căn cứ như cảnh báo, chỉ hẹp hơn về nội dung |

Hệ quả: chỉ Q0 và Q1 thật sự có "ngưỡng căn cứ thấp hơn". Q2 cần căn cứ cho quan sát nó mang, dù không cần căn cứ cho kết luận nguy cơ. Phần "ngưỡng thấp hơn" của E4 do đó **là cấu trúc, không phải giá trị**: nó đổi *điều cần được chứng minh* (quan sát, thay vì nguy cơ), không đổi mức chắc chắn cần có.

### 2.3 Đầu–cuối và T1–T5

Dòng chung: sự kiện hành động → xác định loại → (tùy chọn) đọc đồng bộ phần hiện vật liên quan ở phiên bản và quyền *lúc hành động* → chọn mức câu hỏi → hiển thị → ghi lời đáp → cho phép hoặc giữ chờ.

| Tình huống | E4 làm gì | Điều cần có |
|---|---|---|
| **T1** ảnh QR, sửa v1 thành v2 | Tại lúc quét hay trả tiền, đọc ảnh hiện hành, so tên chủ tài khoản với bên đang trò chuyện, hỏi theo Q2. Sửa hay xóa v1 không còn quan trọng, vì kiểm ở lúc hành động trên phiên bản hiện hành. Đây là điểm mạnh theo cấu tạo, và là đề xuất số 5 của Reviewer ở [gốc giả định, §5](../assumptions-and-adversary.md) | Móc ở bước quét/thanh toán *trong nền tảng*; độ trễ đọc ảnh chấp nhận được |
| **T2** mạo danh, tín hiệu yếu | Không cần cân tín hiệu yếu. Tại lúc cài ứng dụng qua liên kết hỏi Q1 (nguồn cài khác kho chính thức) hoặc Q0. Không cần kết luận mạo danh | Móc tại cài đặt hoặc chạm liên kết |
| **T3** khóa liên hội thoại | Chỉ hỏi Q2 về nối chéo nếu được **tiết lộ** thông tin từ hội thoại khác cho người này. Quyền tiết lộ chéo (D8) thường không có; khi đó chỉ còn Q0 hoặc Q1. Không dùng S1 cho người dùng nếu không có quyền | Quyền tiết lộ theo mục đích; nếu thiếu, mất đúng phần giá trị của T3 |
| **T4** bên thu hộ hợp lệ | Hỏi cùng một câu cho cả giao dịch hợp lệ lẫn đáng ngờ. Người dùng thật sự xác minh được thì đi tiếp. Không có cảnh báo sai nên không cần thu hồi khi xác nhận đến muộn. Cái giá là **ma sát trên giao dịch hợp lệ** | Câu hỏi không được ngụ ý lỗi; người dùng còn khả năng bỏ qua |
| **T5** hoàn tiền hay phí | Chuyển phần nhập nhằng về người dùng: hỏi "khoản này để làm gì" và chỉ ra quy tắc thông thường. Người dùng là bộ đọc có ngữ cảnh nhất; đồng thời là chỗ kẻ gian tác động (R8) | Người dùng đọc được tin; lời đáp là lời khai |

### 2.4 Điều kiện: quyền hỏi người dùng

*Dữ kiện.* Quyền chèn câu hỏi hay độ trễ vào hành động của người dùng là quyết định sản phẩm của người dùng, chưa được xác lập. *Đề xuất:* ghi nó là **điều kiện**, không giả định.

| Nếu quyết định là | Hệ quả cho E4 |
|---|---|
| Không cho hỏi | E4 không có đầu ra. Chỉ còn nhận định ở A, E, H hoặc im lặng |
| Cho hỏi dạng chung (Q0, Q1) | E4 chạy được ở mức cơ học. Không cần bộ đọc nội dung, nên dùng được cả khi chỉ có metadata |
| Cho hỏi có quan sát diễn giải (Q2) | E4 cần các năng lực đọc và căn cứ như các ứng viên, cho phần quan sát. Cần chính sách tiết lộ chéo cho T3 |
| Cho phép giữ chờ (độ trễ có chủ đích) | Cần móc cho phép giữ hành động; thêm yêu cầu tích hợp và ràng buộc về thời gian |

### 2.5 Năm điều kiện quan sát

| Điều kiện | E4 |
|---|---|
| Nội dung đầy đủ | Đọc đồng bộ vùng liên quan lúc hành động; hoặc dùng kết quả tính trước từ thiết kế khác |
| Một phần nội dung | Q0 và Q1 dùng được. Q2 chỉ nói trên phần thấy, ghi rõ phần chưa thấy |
| Thiếu sự kiện sửa/xóa/đổi quyền | Đọc hiện vật *lúc hành động* nếu nền tảng cho; khi đó không cần sự kiện. Nếu chỉ có bản sao cũ thì Q2 có thể hỏi trên phiên bản đã cũ |
| Chỉ metadata | Q0 và Q1 theo cấu trúc. Hợp lý nhất cho E4 |
| Chỉ phần người dùng gửi | Điểm hành động có thể không có (người dùng chỉ gửi để kiểm). E4 thoái thành phản hồi theo yêu cầu, và không còn là can thiệp lúc hành động |

### 2.6 Đặc tính giữ được và mất

| Đặc tính | Giữ hay mất |
|---|---|
| Căn cứ có vết | Q2 giữ vết cho quan sát. Q0 và Q1 có vết cơ học. Không có vết cho kết luận nguy cơ vì không phát kết luận |
| Quan hệ liên hội thoại | Mất nếu không có quyền tiết lộ. Có thể tồn tại bên trong nếu E4 dùng kết quả của thiết kế khác |
| Quan hệ chưa ai hỏi và phát hiện sớm | **Mất**: E4 chỉ hoạt động tại điểm hành động, không đưa cảnh báo sớm. Hành động gây hại không đi qua móc thì E4 không can thiệp |
| Cập nhật và thu hồi | Gần như không có trạng thái để thu hồi: câu hỏi hiện ra rồi qua. Điều cần thu hồi chỉ là khẳng định Q2 đã hiển thị |
| Độc lập giữa các lần | Mỗi lần hỏi độc lập. Lời đáp của người dùng là lời khai |
| Bền trước R1 (không để lại căn cứ) | Tốt hơn: không cần nội dung để hỏi Q0 |
| Bền trước R8 (nạn nhân bị dặn trước) | **Yếu**: người dùng có thể đã được dặn trả lời "đã xác minh". Câu hỏi không chống được lời dặn |
| Tải người dùng | Phát sinh ma sát trên hành động hợp lệ. Hiệu quả tùy việc người dùng có còn nghiêm túc xét câu hỏi không (xem §3) |

## 3. Chi phí và độ trễ theo mô hình tham số

**Ký hiệu thêm.**
- A₁: tổng lượt đánh giá của E1. A₁ = A_hỏi + A_khóa + A_đổi, gồm lượt do yêu cầu, lượt do khóa cơ học chạm và lượt do thay đổi nguồn.
- d_key: số lần xuất hiện của một khóa. ℓ: độ dài vùng hội thoại cần đọc.
- ρ: phần công đọc trong một lượt mà một kết quả đã giữ **cho đúng cùng đầu vào, quyền và phiên bản bộ đọc** có thể thay thế. ρ = 0 nghĩa là không dùng lại được gì.
- n_act = α·E: số điểm hành động quan sát được; α ∈ [0,1] do nền tảng quyết định.
- T_hand: thời gian từ khi có đủ tín hiệu tới khi hành động gây hại xảy ra. T_hook: thời gian mà nền tảng chịu chờ tại điểm hành động.
- φ: tỷ lệ hỏi trên mỗi điểm hành động. γ(φ): xác suất người dùng thực sự xác minh khi được hỏi.

**E1.**
- W_E1 = ΣE (c_ghi + c_khóa) + Σ_{A₁}[ J_key(d_key) + Σ_u C(w_u) + V + c_kiểmquyền ] + Q·B_E1(F) + Σ_{cảnh báo} c_ghi,S3.
- B_E1(F) = công lọc S1 O(F) + quét các S3 liên quan. Không có cache cần vô hiệu, vì kiểm quyền diễn ra lúc đọc.
- Độ trễ L₁ = chờ hàng + Σ_{j≤r}[ max_u C(w_{ju})/song song + chờ ] **không có phần tính trước**. Đường găng bằng toàn bộ chuỗi đọc.

**E4.**
- W_E4 = ΣE c_ghi' + Σ_{n_act}[ c_phânloại + 1_{cần đọc}·(Σ C(w_act) + J) + c_câuhỏi ] + Σ c_lờiđáp.
- Độ trễ L₄ = c_phânloại + r_s·C(w_act)/song song, ràng buộc L₄ ≤ T_hook. Nếu L₄ vượt thì E4 phải lấy kết quả tính trước từ thiết kế khác, hoặc xuống Q0, Q1.
- Phạm vi: κ_móc là phần các tình huống gây hại mà hành động gây hại đi qua móc của nền tảng. *Suy luận:* khả năng can thiệp bị chặn trên bởi κ_móc, bất kể chất lượng đọc.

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

### 3.3 Điều kiện E4 trội hơn, và thất bại

*Trội hơn* khi:
- hành động gây hại hầu như luôn đi qua móc của nền tảng (κ_móc cao);
- tín hiệu nội dung yếu hoặc bị che (R1), nhưng loại hành động đủ để hỏi;
- thời hạn ngắn, T_hand nhỏ, nên không còn thời gian cho nhiều vòng;
- nhiều ca hợp lệ giống ca gian (T4) và chi phí báo nhầm của nhận định cao, trong khi chi phí hỏi thấp.

*Thất bại* khi:
- không có móc hoặc chỉ ở số ít hành động (κ_móc thấp, hành động diễn ra ngoài nền tảng, ví dụ chuyển khoản ở ứng dụng ngân hàng riêng);
- L₄ > T_hook;
- người dùng quen với câu hỏi: γ(φ) giảm khi φ tăng (*giả thuyết, chưa có căn cứ trong dự án*). Hỏi theo loại hành động làm φ cao; hỏi theo bối cảnh cần ước lượng nguy cơ, tức là cần chính các năng lực E4 muốn tránh;
- nạn nhân bị dặn trước (R8) và trả lời "đã xác minh";
- cần tiết lộ chéo cho T3 mà không có quyền;
- quyết định sản phẩm không cho hỏi (§2.4).

*Suy luận.* Việc "hỏi hay không" vẫn là một quyết định có cấu trúc thiệt hại: hỏi khi lợi ích kỳ vọng từ người dùng thực sự xác minh vượt chi phí ma sát. Ước lượng điều này cần xác suất nguy cơ, nên E4 không loại bỏ nhu cầu ước lượng, chỉ chuyển từ "đủ căn cứ để kết luận" sang "đủ lý do để hỏi". Hỏi theo loại hành động không cần ước lượng nhưng đẩy φ lên. Không đặt ngưỡng ở đây (D15; xem [§1.3 của tiêu chí đủ căn cứ](../../warning-lifecycle/alert-sufficiency.md)).

## 4. So với ba ứng viên

| Chiều | A (tích lũy) | E (theo thay đổi) | H (theo giả thuyết) | E1 | E4 |
|---|---|---|---|---|---|
| Trạng thái bền | quan hệ và bản đọc tiền tính | bản đọc, quan hệ, điều kiện truy vấn đăng ký | hồ sơ vụ và nhật ký theo lượt | S0, S1, S3, không S2 | gần như không (lời đáp, bản ghi câu hỏi) |
| Khởi động việc | thông tin đến | thay đổi | kích hoạt rồi giả thuyết | khóa cơ học, hành động, yêu cầu | điểm hành động |
| Quan hệ chưa ai hỏi | mạnh (tiền tính) | theo cạnh và đăng ký | yếu (T5) | chỉ theo khóa cơ học | không |
| Liên hội thoại (T3) | cạnh tiền tính, kèm rủi ro lệch kho | theo cạnh và miền đăng ký | tùy kích hoạt | S1 và đọc lại; hạn ở khóa chính xác | cần quyền tiết lộ; thường chỉ Q0, Q1 |
| Cập nhật, thu hồi | rà phụ thuộc dài hạn | chặn rồi làm mới | hủy lượt, giới hạn nhật ký | lọc S1 và S3; đơn giản | không đáng kể |
| Độc lập các lần | cần cổng, vết tuyển chọn | cần cổng và vết | cần cổng câu hỏi trung tính | theo cấu tạo ở lớp căn cứ | theo cấu tạo |
| Độ trễ đường găng | ngắn nếu đã tiền tính | ngắn với phần tất định | dài (r vòng) | dài nhất (đọc toàn bộ) | bị chặn bởi T_hook |
| Tiêu chí cảnh báo | cần xác lập | cần xác lập | cần xác lập | cần xác lập | đổi thành tiêu chí hỏi; ngưỡng thấp hơn về *nội dung*, không về mức chắc chắn |
| Phụ thuộc nền tảng | sự kiện nguồn | sự kiện nguồn, kiểm tại đích | đọc theo yêu cầu | đọc theo yêu cầu (ưu thế nếu có) | **móc hành động và quyền hỏi** |
| Bền trước R8 (nạn nhân bị dặn) | không có đặc quyền | không | không | không | yếu |

*Suy luận.* Hai đối chứng cho thấy những điều A, E, H phải chứng minh chứ không được giả định:
- A và E chỉ có lý do tồn tại ở chỗ ρ đủ lớn, hay quan hệ chưa ai hỏi và ngữ nghĩa đủ giá trị mà khóa cơ học không bắt được. Đây là khẳng định về tải và dữ liệu, chưa kiểm.
- Cổng trung tính, vết tuyển chọn và duy trì tăng dần thừa dưới E1, nên chúng *không phải* yêu cầu của Vision, mà là hệ quả của lựa chọn có kho dẫn xuất bền. Điều đó khớp với nhận xét của Reviewer. Cái E1 không thay thế được là: tìm sớm theo ngữ nghĩa, và độ trễ ngắn.
- E4 không cạnh tranh với ba ứng viên ở cùng trục; nó là một chính sách *khi nào và hỏi gì*. Nếu quyết định sản phẩm cho phép hỏi, E4 có thể là lớp ngoài của bất kỳ thiết kế nào. Giá trị riêng của nó phụ thuộc κ_móc, γ(φ) và quyền hỏi, ba điều đều chưa biết.

## 5. Điều chưa biết và nguyên mẫu có điều kiện (D18)

**Chưa biết, ảnh hưởng đến so sánh:** ρ trong từng miền quyền; phân bố d_key và độ dài ℓ; T_hand so với L₁; κ_móc và α của nền tảng; T_hook; γ(φ); quyền hỏi (§2.4); quyền tiết lộ chéo.

**Nguyên mẫu E1, nếu muốn (chưa lập kế hoạch, chưa chạy).**
- *Câu hỏi:* trên tập hư cấu công khai của EXP-004, mỗi thay đổi kích bao nhiêu lượt đánh giá lại và đọc lại bao nhiêu vùng, so với giữ memo theo (băm đầu vào, phiên bản bộ đọc, quyền)?
- *Hiểu biết thu được:* ước ρ và A₁ so với A_X cho cấu hình cụ thể, tức vế trái và vế phải của bất đẳng thức hòa vốn.
- *Giới hạn:* chỉ đếm công, không đo chất lượng bộ đọc, độ trễ thật hay tải thật; chỉ khối lượng khóa chính xác.
- *Chi phí:* vài giờ công, CPU cục bộ, 0 USD, dùng mã scope/BM25 sẵn có của [EXP-004](../../../../experiments/exp004/worker.py).

**E4.** Câu hỏi chính là về sản phẩm và tích hợp, không phải tính toán: nền tảng (kể cả nền tảng mô phỏng ở D7) cung cấp móc hành động nào, có cho chèn câu hỏi hay giữ chờ không, và người dùng có cho phép không. Không có nguyên mẫu máy tính nào trả lời được γ(φ) mà không có người dùng thật; việc đó ngoài phạm vi hiện tại và không đề xuất. Việc có thể làm trên giấy: liệt kê hành động trên nền tảng mô phỏng có thể là điểm móc, và loại nào gây hại thực đi qua đó.

**Giới hạn của bài.** Phân tích có điều kiện trên giấy. Chưa đo tải, bộ đọc, hay tích hợp. Chưa có bằng chứng về hiệu quả của câu hỏi với người dùng. Hai thiết kế này là đối chứng, không phải kiến nghị chọn.
