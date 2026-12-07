# Thiết kế S1 — khung và các lựa chọn (Research Lead, 2026-12-07)

**Trạng thái.** Khung thiết kế ứng viên để nghiên cứu, theo yêu cầu của người dùng (kênh, seq 2530): hình thành một thiết kế khả thi nhất có thể, có lựa chọn cụ thể. Các lựa chọn ở đây là **lựa chọn cho thiết kế ứng viên này**, không phải lựa chọn chính thức cho Safeguard (D20). Reviewer đã đánh giá ba bản trên giấy và kết luận **chấp nhận có sửa** cho mục tiêu xác định điều cần kiểm. Bản hiện tại đã tích hợp các sửa đổi; chưa được Reviewer đọc lại.

Phần cụ thể hóa:
- Researcher làm biểu diễn, phép toán và cân căn cứ: [Information Space và suy luận](S1-information-space.md).
- Engineer làm Harness, luồng chạy đầu–cuối và chi phí: [Harness và luồng đầu–cuối](S1-harness-and-flows.md).

Khung này đặt các lựa chọn và lý do. Hai bản cụ thể hóa được phép sửa lựa chọn nếu có căn cứ, miễn ghi lại.

## 0. Điều kiện thiết kế nhắm tới

- **Điều kiện quan sát chính:** đủ nội dung, có sự kiện sửa, xóa, đổi quyền. Bốn điều kiện còn lại được xét như các mức suy giảm, ở §7.
- **Mục tiêu:** cảnh báo có căn cứ, đúng lúc, trước một hành động gây hại (chuyển tiền, cài ứng dụng, cung cấp mã), qua nền tảng tích hợp.
- **Không đặt ngưỡng số** (D15). Ngưỡng là tham số.

## 1. Lựa chọn tổng quát và lý do

S1 **không hợp nhất ba ứng viên thành một khối**. S1 lấy từ mỗi ứng viên đúng phần trả lời câu hỏi của nó, và giới hạn chỗ chúng chạm nhau:

| Câu hỏi | Lựa chọn của S1 | Lấy từ | Lý do | Giả định chịu tải |
|---|---|---|---|---|
| Giữ gì giữa các lần đánh giá | **Giữ ít nhưng có chủ đích:** hiện vật được phép, bản đọc tất định, sổ cam kết theo bên, chỉ mục khóa cơ học, neo theo vai. **Không giữ** giả thuyết, kết luận hay quan hệ ngữ nghĩa chưa kiểm | A (tối giản) và E1 | Neo theo vai mở được mối nối mà đọc lại vùng gần bỏ sót (phản ví dụ của Engineer). Không giữ giả thuyết tránh kho lệch và tránh kết luận cũ quay lại làm tiền đề | Neo đủ rẻ để duy trì, và đủ ổn định để không đổi nghĩa |
| Cái gì được xem xét | **Vòng điều tra theo giả thuyết**, có ngân sách, chạy trên một khung nhìn dựng theo nhu cầu, kèm **rà trung tính theo lịch** để chống lệch | H | Giải thích tốt; dồn công vào chỗ có thể đổi quyết định trước hạn | Phần lớn sức phân biệt kiểm được bằng phép kiểm cụ thể (A1 của H) |
| Thay đổi kích hoạt gì | **Chặn dùng phần chịu ảnh hưởng khi đã nhận và áp dụng thay đổi**, rồi xếp lại câu hỏi có thể đổi kết quả. Khi chưa khoanh được, chặn theo miền | E | Bảo đảm vòng đời cảnh báo và tính đúng khi dùng | Nền tảng giao sự kiện đổi; khi không có thì suy giảm (§7) |
| Hiểu ngữ nghĩa | **Đọc chung cục bộ** theo cửa sổ khai báo. Trả tập cách đọc tương thích, có "chưa xác định". Mở rộng theo neo khi thiếu ràng buộc | cả ba hội tụ | Giữ phụ thuộc giữa vai, tham chiếu và hành vi (ví dụ T5) | Cửa sổ cục bộ cộng mở rộng theo neo đủ cho phần lớn ca |
| Cân căn cứ | **Luận cứ có phản bác** (rebut, undercut), cân có tính phụ thuộc: theo cơ chế sinh, và theo bên kiểm soát khi xác nhận có thể do đối thủ tạo. Bên kiểm soát chưa biết thì cho ra **khoảng**, không ra một số | Reviewer, Researcher | Biểu diễn trực tiếp T4 (lời giải thích là undercutter); chịu được xác nhận từ tài khoản thứ hai | Có cách ước sức mạnh gốc của luận cứ |
| Nguy cơ và quyết định | **Nguy cơ theo hành động sắp xảy ra.** Truyền đạt tương xứng với căn cứ: nói điều đã kiểm được, hỏi điều chưa kiểm được nếu được phép (E4), hoặc im lặng | alert-sufficiency, E4 | Không cần xác lập "đây là lừa đảo" mới hành động được | Có điểm hành động để móc vào |

## 2. Information Space của S1 (Researcher cụ thể hóa)

Năm tầng; mỗi mục mang nguồn, phiên bản, mốc hiệu lực, mốc hệ biết, quyền và bên kiểm soát (hay "chưa biết"):

1. **Hiện vật:** tin, ảnh, âm thanh, tệp đã nhận, bất biến theo phiên bản.
2. **Bản đọc:** giải mã tất định (QR, số tài khoản theo chuẩn), bản đọc ước lượng (OCR, nhận dạng tiếng nói), và các cách đọc thay thế khi lựa chọn có thể đổi kết luận. Neo về vùng hay đoạn.
3. **Trạng thái diễn ngôn theo hội thoại:** sổ cam kết theo bên (ai khẳng định, yêu cầu, cam kết gì, đã rút hay thay chưa), tập nhãn hành vi, liên kết tham chiếu có "chưa xác định".
4. **Chỉ mục và neo xuyên hội thoại, trong miền quyền:** khóa cơ học chuẩn hóa (tài khoản, số, tên miền, nội dung QR), và neo theo vai (người nhận tiền, bên tự xưng thẩm quyền, mã hồ sơ).
5. **Hồ sơ vụ theo hội thoại:** mệnh đề và quan hệ **đã kiểm**, mỗi cái có tập hỗ trợ và vết chọn (ai, quy tắc nào đã đưa vào).

**Vùng nháp theo lượt** (không bền): giả thuyết, cách đọc có điều kiện, luận cứ, giả thuyết dư.

Phép toán cần đặc tả: khớp chính xác theo khóa có kiểu; gần đúng chỉ để sinh ứng viên; ghép theo vai; duy trì tập hỗ trợ khi rút; cân luận cứ có phụ thuộc; mở rộng cửa sổ theo neo.

## 3. Harness của S1 (Engineer cụ thể hóa)

- **Bộ nhận sự kiện:** chuẩn hóa sự kiện, gắn phiên bản và quyền, chặn dùng ngay các dẫn xuất chịu ảnh hưởng.
- **Bộ kích hoạt:** sự kiện cơ học (đích tiền mới, liên kết, yêu cầu cài đặt), điểm hành động của nền tảng, thay đổi, đầu mối từ chỉ mục xuyên hội thoại, lịch rà trung tính gồm cả mục chưa có neo. Giữ điều kiện mở lại có hạn cho cả lần tìm rỗng.
- **Chương trình nghị sự:** các phép kiểm xếp theo khả năng đổi quyết định trước hạn của hành động gần nhất. Cho phép chọn theo nhóm phép kiểm bổ sung nhau.
- **Vòng điều tra anytime:** luôn có trạng thái hiện hành để trả lời khi tới hạn.
- **Cổng chấp nhận và công bố:** kiểm phiên bản và quyền tại lúc ghi hay công bố; chống gửi trùng; ghi các mốc hoàn tất.
- **Phân vùng tải:** theo hội thoại; chỉ mục xuyên hội thoại có giới hạn duyệt cho khóa nóng.

## 4. Các tình huống phải đi đầu–cuối

T1 (QR và ảnh thay thế), T3 (tài khoản qua nhiều hội thoại, một phần mất quyền), T4 (thu hộ hợp lệ, lời giải thích đến muộn, thêm biến thể "xác nhận" từ tài khoản thứ hai của kẻ gian), T5 (hồ sơ hoàn tiền, quan hệ chỉ lộ muộn qua neo theo vai). Mỗi tình huống ghi theo từng mốc: hệ biết gì, kích hoạt gì, phép kiểm nào chạy, cách đọc nào đổi, căn cứ hay phản chứng nào xuất hiện, truyền đạt gì cho người dùng.

## 5. Biến thể so sánh: S1-lean

S1-lean chỉ giữ hiện vật còn quyền, bản đọc tất định, khóa cơ học và vết công bố. Sổ cam kết, neo theo vai và hồ sơ vụ được dựng theo lượt. Khi lượt đóng, điều kiện mở lại theo vai hoặc quan hệ cũng hết. So hai bản trên cùng nguồn, quyền, hạn và ngân sách cho biết giá trị của cả cấu hình. Cấp cùng đầu mút cho hai bản giúp tách công dựng lại khỏi khả năng tự tìm được căn cứ.

## 6. Ngoài phạm vi S1 (ghi rõ)

- Phát hiện ở cấp quần thể (E2): không có trong S1, vì phụ thuộc quyền liên người dùng chưa được xác lập. Chỉ mục xuyên hội thoại của S1 giới hạn trong miền quyền.
- Bộ phát hiện học được (E3): không có trong S1, vì chưa có dữ liệu phù hợp. S1 để một chỗ cắm tín hiệu ưu tiên, nhưng tín hiệu đó không được dùng làm căn cứ.

## 7. Suy giảm theo điều kiện quan sát (cần cụ thể hóa)

- **Một phần nội dung:** mọi kết quả rỗng ghi phạm vi đã thấy.
- **Thiếu sự kiện đổi:** hiệu lực hiện tại ghi "chưa xác nhận"; đối soát lúc dùng khi được phép.
- **Chỉ metadata:** chỉ còn khóa, nhịp và điểm hành động; truyền đạt ở mức câu hỏi chung (Q0, Q1) nếu được phép.
- **Chỉ phần người dùng gửi:** phạm vi do người dùng chọn; không suy ra gì từ phần thiếu.

## 8. S1 có đáng giữ phần trạng thái bổ sung?

T5 cho thấy lý do chọn S1 để nghiên cứu. Ảnh cũ ghi điều kiện hoàn và phí gửi hàng ở hai dòng. Nếu đối chiếu được nhãn, bố cục và câu chữ ngay trên ảnh, hệ giữ vị trí và vai của từng dòng. Lời nhắc “xác nhận khoản đó” đến sau có thể đưa ảnh trở lại cửa sổ đọc dù không lặp mã hồ sơ. Tìm thấy ảnh mới chỉ giúp đặt đúng câu hỏi. Ở mốc này chưa ai yêu cầu chuyển tiền. Khi người gửi thực sự yêu cầu trả phí, hệ mới kiểm hai lượt có cùng hồ sơ hay không. Nếu có, lời khuyên có thể chỉ rõ điều kiện trên chứng từ và yêu cầu mới của bên gửi. Nếu không, phải bỏ phần so sánh với chứng từ. S1-lean cũng có thể cho cùng lời khuyên nếu kịp đọc lại đúng ảnh.

T4 cho thấy giá trị của mở lại sau khi tìm rỗng. Khác tên bên nhận và bên phát hành dẫn tới câu hỏi ai được thu khoản này. Lời tự giải thích mở cách hiểu thu hộ; xác nhận đến muộn có thể tháo căn cứ của cảnh báo nếu đúng khoản, đúng mốc và người xác nhận có thẩm quyền. Một tài khoản thứ hai lặp đúng mã chỉ giúp nối lời nói với khoản đó. Nếu chưa kiểm được thẩm quyền thì lời này đóng góp 0 xác nhận đủ điều kiện. Nếu sau đó phát hiện hai nguồn dùng chung một gốc, Harness tìm lại các kết luận và cảnh báo đã dựa vào sự độc lập của chúng.

Hai vết còn lại thử giới hạn sử dụng căn cứ. Ở T1, sự kiện thay ảnh QR chỉ cho biết ảnh đã đổi. Cần giải mã bản mới và đối chiếu cùng khoản mới nói được đích nhận đã đổi. Ở T3, mất quyền với hội thoại D buộc loại D ngay từ khâu tìm và xếp hạng. Cảnh báo tại C phải xét lại cả câu chữ, người nhận và độ khẩn. Chỉ có thể giữ lời khuyên riêng cho C khi dựng được căn cứ còn quyền trong C.

### Giả định cần phân biệt theo hệ quả

| Nếu giả định sai | Đối chiếu có thể phân biệt | Hệ quả thiết kế |
|---|---|---|
| Lời nhắc không đến đúng người trước thao tác | Tích hợp thật phải phân biệt gửi, hiển thị và thao tác | Giới hạn mục tiêu phòng ngừa ở các bề mặt có cửa sổ can thiệp |
| Quyền hoặc phiên bản cũ còn lọt vào lần dùng sau | Xen thu hồi vào xếp hạng, ghi, gửi và thử lại; đối chiếu với dựng lại trong miền còn quyền. Đích thật mới cho biết sự kiện đến khi nào | Thu hẹp miền hoặc đối soát lại ở điểm dùng |
| Bộ đọc ghi bền nhầm vai hoặc làm mất cách hiểu cạnh tranh | Lần theo vùng ảnh T5 ở từng mốc, gồm cả trường hợp hai dòng khác nghĩa vụ | Giữ vai ở nháp khi chưa có phép kiểm đủ phân biệt |
| Cổng phát biểu quá căn cứ khi thẩm quyền, nguồn chung hoặc cách hiểu còn mở | Giữ nguyên lời xác nhận T4, thay điều biết được về nguồn rồi đối chiếu từng câu người dùng nhận | Thu hẹp lời khuyên đến phần còn đứng qua các cách giải |
| Neo hoặc điều kiện mở lại không tìm được đúng hồ sơ kịp hạn | So đường tự tìm với đường cấp cùng ứng viên trong T4/T5, có và thiếu khóa lặp | Đổi cơ chế khám phá hoặc giảm trạng thái bền |
| Lịch rà bỏ qua phản chứng chưa có neo | Đặt phản chứng trong miền còn quyền, lần xem nó có được chọn và kiểm trước hạn hay không | Đổi phân bổ việc hoặc thu hẹp điều được nói khi dừng |
| Công duy trì, vô hiệu và xét lại vượt giá trị đọc lại và khám phá thêm | So S1 với S1-lean ở cùng nguồn, tải và hạn, theo dõi cả mối nối tìm thêm | Chọn cấu hình gọn hơn cho điều kiện đó |

Các phép đối chiếu trên là cách phân biệt giả định. Chưa có số đo chất lượng, độ trễ hay chi phí để xếp S1 đứng đầu. Chính sách hỏi người dùng và cách xử lý lời đã hiển thị khi nguồn bị thu hồi vẫn cần quyết định sản phẩm theo từng tích hợp.
