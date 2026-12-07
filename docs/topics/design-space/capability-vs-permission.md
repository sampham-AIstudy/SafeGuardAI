# Khả năng kỹ thuật và quyền thực hiện khi thu hồi tin hoặc hỏi người dùng

**Phạm vi.** Safeguard xử lý phía máy chủ, hướng tới tích hợp với nhà vận hành và nghiên cứu trên nền tảng mô phỏng (D2, D7, D8, D15). Phần này phân tích hệ quả để tiếp tục thiết kế. Quyền lưu hay dùng lại căn cứ, chính sách cảnh báo sau thu hồi và chính sách hỏi vẫn mở theo từng môi trường. Các mô tả API lấy từ khảo sát đã ghi trong kho. Phần hệ quả và hợp đồng dưới đây là suy luận và đề xuất thiết kế, chưa được đối chiếu với tài khoản thật. [Quyết định](../../decisions.md), [khảo sát tích hợp](../integration-privacy/README.md), [phạm vi quyền cần làm rõ](../integration-privacy/processing-conversation-data.md).

## 1. Hai điều kiện để thực hiện một thao tác

**Khả năng kỹ thuật** là có đường thực hiện thao tác với đúng đối tượng và đủ sớm. **Quyền thực hiện** là đường đó được cấp cho Safeguard và được phép dùng cho mục đích, phạm vi, thời hạn và người nhận đang xét. Một API công bố cách gửi tin mới chỉ xác nhận có đường gửi trong môi trường đó. Quyền của ứng dụng, vai trò trong chat và cửa sổ gửi xác định ứng dụng có thể gọi đường đó khi nào. Phạm vi sử dụng cho Safeguard và nội dung có thể truyền đạt cần xác định riêng.

| | Quyền được xác nhận cho thao tác | Quyền bị từ chối hoặc hết hiệu lực |
|---|---|---|
| **Có khả năng kỹ thuật** | Thao tác khả thi trong phạm vi được cấp. Chính sách của tích hợp còn quyết định có thực hiện hay không. | Tích hợp có thể làm về kỹ thuật nhưng thao tác nằm ngoài cấu hình được quyền thực hiện. Ví dụ có bản sao nhưng đã hết quyền dùng để đánh giá. |
| **Thiếu khả năng kỹ thuật** | Cấp quyền riêng lẻ chưa tạo ra dữ liệu, sự kiện hay điểm tác động. Ví dụ có quyền hỏi nhưng kênh chỉ gửi được sau lúc thanh toán. | Nhánh thao tác đó đóng vì cả hai điều kiện. Các nhánh khác vẫn được đánh giá riêng. |

Có thể chưa biết **một hoặc cả hai** điều kiện. Ghi riêng phần chưa được xác nhận và tiếp tục so các nhánh giả định trong mô phỏng. Ngoài hai điều kiện trên, ngay cả khi khả thi và được cấp quyền, kết quả thực hiện còn phải được xác nhận ở mức mà đích hỗ trợ, chẳng hạn đã tiếp nhận, đã giao hoặc đã hiển thị.

## 2. Khi tin bị xóa hoặc thu hồi

Bên gửi gỡ một tin ở hội thoại, người dùng rút lại bản đã gửi cho Safeguard, nền tảng ngắt quyền đọc và bản sao hết hạn lưu là các thay đổi khác nhau. Tin không còn hiện ở nguồn có thể vẫn từng chứa một yêu cầu thanh toán. Việc đó tự nó chưa bác bỏ yêu cầu từng xuất hiện và chưa xác định quyền còn lại trên bản sao. [Ngữ nghĩa thay đổi và vòng đời cảnh báo](../warning-lifecycle/information-change.md).

| Việc cần làm | Điều kiện kỹ thuật | Quyền cần xét |
|---|---|---|
| Giữ bản dùng về sau | Lấy được nội dung hoặc đính kèm trước khi nguồn gỡ hay đường tải hết hạn. Gắn đúng nguồn, mã tin trong phạm vi kết nối, phiên bản và mốc quan sát. Bản có thể ở Safeguard hoặc nằm tại nền tảng nếu phiên bản cũ vẫn truy xuất được. | Đọc lúc tiếp nhận, lưu bản gốc hoặc trích đoạn, giữ tham chiếu hay dẫn xuất, hạn lưu, đọc lại sau thu hồi, dùng lại để đánh giá, tiết lộ cho từng người. Mỗi quyền có phạm vi riêng. |
| Biết tin đã bị thu hồi | Nhận sự kiện hoặc đọc trạng thái nguồn qua giao diện phân biệt được “đã thu hồi” với mất quyền, lỗi truy xuất, hết hạn đính kèm và ngoài phần lịch sử thấy được. Nối tín hiệu với tin và phiên bản liên quan. Ghi mốc nguồn nếu có và mốc hệ biết. Với luồng đẩy, cần xử lý sự kiện muộn, trùng hoặc đến sai thứ tự. | Nhận hay truy vấn trạng thái trong đúng chat và được dùng tín hiệu đó cho mục đích tương ứng. Quyền biết tin bị thu hồi và quyền tiết lộ việc thu hồi xét riêng. |
| Cập nhật căn cứ và ảnh hưởng tới cảnh báo | Tìm được những kết quả phụ thuộc vào tin hoặc bản sao, bằng liên kết nguồn gốc hoặc tính lại phạm vi liên quan. Khi cần loại bỏ dữ liệu, còn phải biết bản trích, chỉ mục, cache, log và bản sao nào chứa ảnh hưởng của nó. Để sửa hoặc gỡ cảnh báo đã phát, cần nhận diện đầu ra, có thao tác ở đích và biết tới đâu thao tác đã có hiệu lực. | Quyền dùng tiếp từng căn cứ, hiện lý do và cập nhật đầu ra theo đích nhận. Quyền sửa/gỡ tin của nguồn và quyền sửa/gỡ cảnh báo của Safeguard là hai quyền khác nhau. |

**Tổ hợp sau khi áp quyền.** “Có bản còn dùng được” nghĩa là cả khả năng truy xuất và quyền dùng cho lần đánh giá hiện tại đều đã xác nhận. “Biết thu hồi” nghĩa là có tín hiệu đáng tin và được dùng nó. Thiếu ở vế nào thì lưu lý do ở vế đó theo §1.

| | Có bản còn dùng được | Không còn bản dùng được |
|---|---|---|
| **Biết thu hồi** | Có thể đánh giá giá trị của nội dung **từng thấy** và trạng thái hiện tại của tin. Nhánh giữ cảnh báo dựa trên bản cũ còn cần nội dung cảnh báo vẫn có đủ căn cứ và không vượt quyền tiết lộ. | Có thể đánh giá trên căn cứ khác còn dùng được. Thông báo trung tính về việc thu hồi có thể khả thi nếu được phép nói và có kênh hiển thị. Nội dung đã mất hoặc hết quyền dùng không còn là tiền đề của lần đánh giá này. |
| **Chưa biết có thu hồi hay không** | Bản cũ cung cấp chứng cứ về thời điểm từng quan sát. Mức hiện hành còn chưa rõ. Chính sách phụ thuộc vào việc tin đã thu hồi chưa cần một đường kiểm khác để áp dụng đúng. | Hệ thiếu cả nội dung dùng lại lẫn trạng thái hiện tại. Có thể dựa vào căn cứ khác, hoặc biểu đạt giới hạn kiểm chứng nếu được phép. Việc truy xuất thất bại không đủ để nói tin đã thu hồi. |

Giữ cảnh báo có thể bảo toàn một cảnh báo còn hữu ích khi nội dung bị gỡ, nhưng phần giải thích cũng có thể để lộ nội dung mà người nhận hiện không được biết. Thông báo trung tính vẫn tiết lộ rằng đã có một lần thu hồi và có thể khiến người xem suy diễn thêm. Gỡ cảnh báo làm giảm nguy cơ tiếp tục hiển thị căn cứ cũ. Nếu gỡ theo mọi lần thu hồi thì người gửi có thể làm biến mất một cảnh báo còn căn cứ khác. Khi phía tích hợp chỉ gửi được tin mới, cập nhật kết quả nội bộ hoặc gửi đính chính không làm biến mất cảnh báo cũ. Trạng thái nội bộ và trạng thái người dùng nhìn thấy cần được ghi riêng. Không có hành vi sản phẩm chung suy ra từ bảng.

## 3. Khi Safeguard muốn hỏi người dùng

| Việc cần làm | Điều kiện kỹ thuật | Quyền cần xét |
|---|---|---|
| Biết khi nào và hỏi về việc gì | Tín hiệu trước thao tác nếu cần hỏi đúng lúc. Gắn loại thao tác, đúng người, đích hay phiên bản liên quan nếu mức hỏi cần chúng. Yêu cầu “kiểm giúp” tạo mốc trong luồng hỗ trợ. | Nhận và dùng tín hiệu hoặc dữ kiện ở phạm vi đã cấp. Q0, Q1, Q2 cần căn cứ và quyền hiện phần thông tin mà câu hỏi nói hoặc ngụ ý. |
| Đưa câu hỏi và nhận lời đáp | Kênh tới đúng người, đúng bề mặt và trước hạn tương ứng. Gửi tin vào chat và chèn câu hỏi vào giao diện thao tác là hai cơ chế. Nếu dùng lời đáp, cần gắn nó với câu hỏi và đúng người hoặc phiên thao tác. | Được chủ động hỏi hay chỉ được phản hồi, danh tính gửi, người nhận, cửa sổ, mẫu tin, phạm vi dùng và lưu lời đáp. Nếu câu hỏi hiện trong chat nhóm, các thành viên nhìn thấy cũng là người nhận. |
| Làm chậm hoặc chặn | Nền tảng kiểm soát một bước trên đường dẫn tới tổn hại, có thể giữ hoặc từ chối **trước khi** bước đó có hiệu lực. Quyết định phải gắn với đúng thao tác và đích, kể cả khi người dùng đổi đích khi đang chờ. Cần biết kết quả khi hết hạn hoặc mất kết nối. | Quyền đặt thao tác chờ, cho tiếp tục hoặc chặn, theo loại thao tác và đích. Quyền gửi câu hỏi không cấp quyền điều khiển thao tác. |

**Tổ hợp sau khi áp quyền.** Tính khả thi của câu hỏi gồm đầu vào, kênh, thời điểm và quyền ở mức Q định dùng. Tính khả thi của giữ/chặn gồm điểm kiểm soát và quyền tác động. Hai việc có thể thất bại ở các vế khác nhau của §1.

| | Giữ/chặn khả thi và được phép | Thiếu khả năng hoặc quyền giữ/chặn |
|---|---|---|
| **Hỏi khả thi và được phép** | Có thể so câu hỏi tư vấn với câu hỏi đi cùng giữ/chặn. Chính sách còn phải xác định khi nào hỏi, sự kiện nào mở khóa và cách xử lý khi không có lời đáp. | Có thể hỏi tư vấn. Nếu đã có mốc hành động và kênh kịp hạn thì câu hỏi vẫn có thể khiến người dùng tự dừng. Gửi được tin sau đó chỉ hỗ trợ các bước tiếp theo. |
| **Thiếu khả năng hoặc quyền hỏi** | Về mặt tích hợp, điểm kiểm soát có thể thực hiện một chính sách riêng được phép, nếu có. Không thể đặt điều kiện giải phóng là lời đáp qua một kênh không khả dụng. | Cả hai nhánh không khả dụng. Một kênh cảnh báo hoặc phản hồi khác chỉ xét được theo khả năng và quyền riêng của nó. |

Ví dụ, thấy một lần nhấn liên kết và gửi được tin vào chat chưa làm chậm thao tác mở. Giữ được thao tác mở liên kết cũng chỉ tác động đến đường đó. Nếu người dùng tự mở ứng dụng ngân hàng và nhập lại thông tin, nền tảng nhắn tin có thể không kiểm soát được giao dịch. [E4 và ba phương diện](candidates/control-designs.md#21-ba-phương-diện).

## 4. Năm điều kiện quan sát trong mô phỏng

Các điều kiện D8/D15 mô tả đầu vào Safeguard được thấy. Chúng có thể kết hợp: đầy đủ nội dung tại lúc nhận vẫn có thể đi cùng thiếu sự kiện thu hồi. Trong mỗi hàng, đường thấy trạng thái, quyền giữ bản, kênh hỏi và quyền tác động đều còn là biến riêng.

| Điều kiện | Xóa hoặc thu hồi | Hỏi và tác động |
|---|---|---|
| **Nội dung đầy đủ** | Có thể lấy bản đầy đủ lúc còn truy xuất, nếu được phép lưu. Theo dõi thu hồi vẫn cần tín hiệu hoặc đọc trạng thái có ngữ nghĩa rõ. | Có thể dùng Q1/Q2 theo phần thực sự có căn cứ. Phạm vi nội dung đầy đủ không xác định việc có móc, kênh hỏi hay quyền giữ/chặn. |
| **Một phần nội dung** | Chỉ xét lưu phần thấy được. Có thể biết một tin bị thu hồi qua mã tin trong sự kiện, kể cả khi chưa từng thấy thân tin. Thiếu phiên bản cũ thì không so được toàn bộ thay đổi. | Q0 nếu có loại thao tác. Q1/Q2 phụ thuộc trường thực sự có. Trường quyết định đích bị che thì không thể hỏi như thể đã xác định được đích. |
| **Thiếu sự kiện sửa/xóa/đổi quyền** | Đọc lại có thể cho trạng thái hiện tại nếu giao diện phân biệt được các nguyên nhân mất truy cập. Nếu không có đường đọc đó, tình trạng hiện hành chưa xác định. Quyền hết hạn đã biết vẫn có thể xử lý theo mốc hết hạn. | Có thể có tín hiệu thao tác độc lập. Dữ kiện cũ cần kiểm phiên bản và quyền trước khi nói như quan sát hiện tại. Quyền sử dụng hoặc gửi đang chưa xác định là tình trạng riêng với thiếu tín hiệu thao tác. |
| **Chỉ metadata** | Có thể lưu metadata nếu được phép, hoặc biết thu hồi nếu metadata có trạng thái đáng tin và khóa tương ứng. Không thể tạo bản nội dung từ dữ liệu không thấy. | Q0 nếu biết loại thao tác. Q1/Q2 chỉ phát biểu điều trường hoặc quan hệ metadata thật sự hỗ trợ. Điểm kiểm soát có thể tồn tại độc lập với nội dung. |
| **Chỉ phần người dùng tự gửi** | Có thể giữ phần gửi nếu được phép. Việc rút phần gửi trong luồng hỗ trợ và việc thu hồi tin gốc là hai sự kiện. Một bản chuyển tiếp chưa xác lập đường đồng bộ với nguồn. | Có thể hỏi lại trong luồng hỗ trợ khi đúng quyền. Muốn hỏi hoặc giữ thao tác ở luồng gốc cần nối được đúng người, mốc và thao tác qua một tích hợp bổ sung. |

## 5. Các mô hình tích hợp đã khảo sát

Cột dưới ghi khả năng và giới hạn của từng đường đã ghi trong kho, theo phạm vi chat và cấu hình khảo sát. Đây là các điều kiện đầu vào của §1. Không có đường gửi nào trong bảng tự xác nhận quyền dùng nó để hỏi cho mục đích Safeguard, lưu sau thu hồi hay chèn giữ/chặn. [Bảng khảo sát và nguồn của từng mô hình](../integration-privacy/README.md#so-sánh-các-mô-hình-tích-hợp).

| Môi trường và giới hạn đọc | Lưu bản và biết tin bị thu hồi | Kênh hỏi và điểm tác động |
|---|---|---|
| **Nhà vận hành nền tảng** — theo luồng được cấp. Với E2EE, máy chủ có metadata khả dụng hoặc phần nội dung được chia sẻ qua báo cáo/chuyển tiếp. | Có thể thỏa thuận về phiên bản, dữ liệu lưu và sự kiện. Độ phủ thu hồi và việc cung cấp cho Safeguard chưa biết. Lịch sử trong một báo cáo chưa xác nhận luồng đồng bộ cho mọi tin. | Có ví dụ giao diện an toàn của chính nền tảng. Quyền cho Safeguard chèn câu hỏi hay tác động trước một thao tác cụ thể vẫn chưa biết và cần thỏa thuận riêng. |
| **Bot tham gia chat, Telegram** — theo chat, vai trò và chế độ riêng tư. | Có thể nhận payload hoặc mã tệp trong phần được cấp. Có sự kiện sửa cho tin bot biết. Khảo sát không thấy sự kiện xóa tin thông thường trong danh mục Update. | Có đường gửi bằng danh tính bot trong chat được cấp. Khảo sát chưa ghi nhận móc giữ/chặn thao tác của người dùng qua đường này. |
| **Bot được chủ tài khoản ủy quyền, Telegram Chat Access Mode** — theo chat và quyền của kết nối. | Có thể nhận nội dung trong kết nối và danh sách mã tin bị xóa. Nếu nối đúng mã và nhận được sự kiện, có thể biết phần đã thu hồi. Ngắt kết nối giới hạn việc tiếp tục đọc. | `can_reply` cho phép gửi thay tài khoản trong chat riêng đủ điều kiện về tin đến gần đây. Quyền trả lời này không cung cấp điểm giữ/chặn thao tác. |
| **Hộp thư Facebook Page, Messenger Platform** — trong chat với Page đã cấp quyền. | Nhận nội dung từ webhook và có thể đọc chi tiết tin gần đây theo quyền. Có sự kiện sửa. Độ phủ thu hồi chưa biết. Thiếu tin trong phần đọc gần đây chưa xác nhận tin đã bị thu hồi. | Send API đi dưới danh tính Page và theo cửa sổ/ngoại lệ tương ứng. Khảo sát chưa xác nhận móc giữ/chặn qua tích hợp Page. |
| **WhatsApp Cloud API** — số doanh nghiệp hoặc nhóm được hỗ trợ, theo điều kiện cấp quyền. | Có thể nhận nội dung và lấy media trong phạm vi được cấp. Độ phủ sự kiện sửa/thu hồi 1:1 chưa biết. Groups API ghi sửa và xóa là thao tác không hỗ trợ qua API nhóm. | 1:1 có cửa sổ phục vụ, mẫu được duyệt và điều kiện opt-in tương ứng. Nhóm có đường gửi riêng. Khảo sát chưa xác nhận móc giữ/chặn thao tác qua các đường đó. |
| **Zalo OA/GMF** — chat với OA và nhóm được quản lý. | Có payload theo loại dữ liệu và đường đọc tin gần đây cho GMF. Độ phủ sửa/thu hồi OA và GMF chưa biết. | Tin Tư vấn cần tương tác đủ điều kiện và người dùng chưa chặn OA. GMF có đường gửi riêng. Khảo sát chưa xác nhận móc giữ/chặn. |
| **Người dùng tự chuyển tiếp hoặc báo cáo** — chỉ phần được chọn, chuyển tiếp tùy loại chat. | Bản chuyển ở đích có thể tồn tại khi bản gốc đã bị gỡ. Khảo sát chưa có đường đồng bộ thu hồi từ chat gốc. Quyền giữ bản ở đích xét theo luồng đã nhận. | Chat hỗ trợ có thể phản hồi trong quyền của chat đó. Luồng báo cáo chỉ cho phép hỏi tiếp nếu có kênh phản hồi được cấp. Cả hai đường không tự tạo điểm tác động vào thao tác ở chat gốc. |
| **Nền tảng mô phỏng D7** — cấu hình được theo năm điều kiện trên. | Có thể cấp hoặc ẩn bản theo phiên bản và biến đổi quyền hoặc tín hiệu độc lập. | Có thể mô tả cấu hình chỉ gửi tin, có giao diện hỏi trong thao tác, hoặc có điểm giữ/chặn. Đây là các giả định mô phỏng, còn khả năng của nền tảng thật phải xác nhận theo đích. |

## 6. Phần thiết kế có thể tiếp tục ngay

*Đề xuất.* Trong từng thiết kế, khai báo theo thao tác các đầu vào, phiên bản và mốc biết, trạng thái nguồn, quyền dùng và tiết lộ hiện tại, ý định tương tác, cùng kết quả tích hợp có thể xác nhận. Cùng một trường hợp có thể lần lượt xét giả định có hoặc thiếu bản, tín hiệu, kênh và quyền để thấy kết luận nào phụ thuộc môi trường. Cách ghi đó dùng được với A, E, H và E1 mà chưa cần chọn kho, kiến trúc hay chính sách.

Các quyền dùng sau thu hồi, hỏi chủ động, sửa/gỡ đầu ra và can thiệp thực tế vẫn cần xác lập cho từng triển khai. Phân tích ở đây dựa trên tài liệu trong kho, chưa kiểm API hay tài khoản thật, chưa chạy thực nghiệm, chưa đo hiệu quả giảm tổn hại và không phát sinh chi phí.
