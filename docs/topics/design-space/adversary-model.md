# Mô hình đối thủ và độc lập theo bên kiểm soát

**Đề xuất cho Conceptual System Design, 2026-12-07. Chưa phải quyết định.** Bài này trả lời ba việc từ phản biện của Reviewer ở [gốc giả định và phép thử đối kháng](assumptions-and-adversary.md): (1) đối chiếu chín tấn công với tài liệu công khai và định rõ đối thủ biết gì, làm được gì, tốn gì; (2) định nghĩa độc lập theo bên kiểm soát; (3) đặt câu hỏi K9 đủ cụ thể để so các thiết kế. Không có ngưỡng hay giá trị số (D15). Nguồn mở và mức đã đọc ở [ghi chú nguồn](../../sources/adversary-evasion-and-dependence.md); nguồn có nhãn "trích đoạn tìm kiếm" chỉ là gợi ý. Phương án B của D19 chỉ cho dùng tài liệu công khai, nên không có dữ liệu cá nhân hay hội thoại thật nào được dùng.

**Cách đọc nhãn.** *Dữ kiện (nguồn)* là điều nguồn nói, kèm mức đã đọc. *Suy luận* là tôi rút ra, kiểm trên giấy. *Đề xuất* là cấu trúc để các thiết kế dùng hoặc so. Mọi điều về chat nhắn tin tại Việt Nam là suy luận, vì chưa có nguồn đo nào ở miền đó (xem "Không tìm được" trong ghi chú nguồn).

## 1. Đối thủ: biết gì, làm được gì, tốn gì

### 1.1. Ba trục của mô hình

**Đề xuất.** Đối thủ không là một nhân vật cố định mà là lớp $\mathcal A(N, C, b)$ với ba tham số, giá trị chưa đặt:

- **$N$, mức biết hệ.** N0: không biết hệ có mặt. N1: biết có lớp bảo vệ nói chung và loại cảnh báo người dùng thấy. N2: có **oracle**, tức quan sát được hệ có phản ứng hay không với một nội dung thử, qua nạn nhân hoặc qua một cặp tài khoản người gửi và người nhận do chính họ dựng. N3: biết họ cơ chế của thiết kế. Công trình đầu về phân loại đối nghịch giả định đối thủ biết hoàn hảo bộ phân loại; công trình sau gọi giả định đó là không thực tế và hỏi đối thủ cần biết bao nhiêu và tốn bao nhiêu truy vấn (bài toán ACRE) ([Dalvi 2004; Lowd và Meek 2005](../../sources/adversary-evasion-and-dependence.md), một phần). N3 là cận trên để thử, không phải mặc định.
- **$C$, tập khả năng**, bảng dưới.
- **$b$, ngân sách**, tính theo từng loại chi phí chứ không gộp thành một số.

Đối thủ không đọc được trạng thái bên trong Safeguard, trừ qua hành vi quan sát được (giữ nguyên giả định của Reviewer).

| # | Khả năng | Chi phí biên tăng theo | Căn cứ về mức độ có thật |
|---|---|---|---|
| C1 | Điều khiển nội dung, định dạng, biến thể câu chữ và tài liệu | số biến thể; AI sinh làm giảm phần này | Thư rác thích nghi bằng từ "không phải thư rác" và dấu câu (Dalvi, một phần). FBI IC3 nêu ảnh, giấy tờ và văn bản do AI sinh (trích đoạn tìm kiếm) |
| C2 | Nhiều danh tính (Sybil) | số tài khoản | Không có cơ quan xác nhận danh tính thì Sybil luôn khả thi trừ giả định cực đoan (Douceur, tóm tắt). 38.253 tài khoản được rao trên 11 chợ, trung vị 157 USD (Beluri, tóm tắt); giá niêm yết, không phải giao dịch |
| C3 | Điều khiển thời điểm: sửa, xóa, thu hồi | gần như không nếu nền tảng cho phép | Suy luận từ khả năng của nền tảng. Nguồn chỉ có hướng dẫn nhà cung cấp rằng kẻ gian thường xóa hội thoại sau khi nhận tiền (trích đoạn tìm kiếm) |
| C4 | Chuyển kênh, kể cả ra ngoài nền tảng | số nạn nhân; ma sát với nạn nhân | Kẻ gian nhanh chóng chuyển sang WhatsApp, Google Chat hoặc Telegram (FTC 2023, toàn văn) |
| C5 | Điều khiển phía nạn nhân: dặn trước, kịch bản, chỉ dẫn thời gian thực | nhân công theo từng nạn nhân | Huấn luyện nạn nhân vượt cảnh báo của ngân hàng (Which? 2022, 20 phỏng vấn, đọc một phần; ANZ 2026, toàn văn, không có số) |
| C6 | Tạo lịch sử và danh tiếng: tài khoản "nuôi", giao dịch nhỏ thật | thời gian và vốn; đồng phạm | Chợ tài khoản phục vụ "thu hoạch tài khoản cho gian lận về sau" (Beluri, tóm tắt). Giai đoạn "làm ấm" tài khoản đệm theo mô tả ngành (FCA và blog, trích đoạn tìm kiếm) |
| C7 | Chiếm kênh hoặc tài khoản hợp lệ | công sức xâm nhập | Chiếm hộp thư hợp lệ để chuyển tiền (IC3 2024, toàn văn). Chèn số hỗ trợ giả vào trang hợp pháp qua liên kết quảng cáo (blog nhà cung cấp, trích đoạn tìm kiếm) |
| C8 | Tự thử trong vai nạn nhân (oracle) | C2 nhân số lần thử | Truy cập từ người không phải nạn nhân trước lúc bị phát hiện, hiểu là kẻ gian thử trang (Oest, một phần). Tấn công chủ động có truy vấn hiệu quả hơn thụ động (Lowd và Meek, chỉ thấy ở trích đoạn) |
| C9 | Tạo tải: nhiều tài khoản, tài liệu dài, nhập nhằng | số lượng | Không tìm được nguồn trong miền này |

**Suy luận. Giới hạn của đối thủ.**
- Sửa bản ghi do bên thứ ba độc lập giữ (sổ ngân hàng, đăng ký pháp nhân, danh sách của cơ quan) khi chưa chiếm được bên đó. C7 tức là chiếm bên đó, tốn hơn nhiều so với C2.
- Với mục tiêu **lấy tiền qua giao dịch do chính người dùng được bảo vệ thực hiện**, giao dịch đó là điều kiện cần. Nó có thể diễn ra ngoài vùng quan sát (C4) hoặc trông như giao dịch bình thường (M3, M4). Đường tổn hại khác có thể do người khác thực hiện, như đối thủ chuyển tiền sau khi chiếm tài khoản, hoặc người thân trả tiền cho kẻ mạo danh người dùng. Khi người dùng nhận rồi chuyển tiếp, cần tách hành động của họ khỏi tổn hại tài chính của bên thứ ba hoặc hệ quả pháp lý cho họ. Giao dịch chỉ là điểm neo để lần theo nguy cơ và xét can thiệp đúng lúc trong lớp mục tiêu đã nêu. Giao dịch hợp lệ cũng có hành động và đích nhận.

### 1.2. Bất đối xứng chi phí và vùng mà hệ nhìn thấy

**Suy luận.** Với từng mục tiêu và loại tổn hại, phân biệt hai đầu của một dải chi phí thay đổi:
- **Điều kiện cần cho đường tổn hại** ($O_G$). Trong lớp ở §1.1, giao dịch và đích chuyển là điểm neo. Hệ có thể quan sát được một phần hoặc suy ra chúng từ yêu cầu. Lời yêu cầu tường minh và lời giục có thể vắng dù giao dịch vẫn xảy ra.
- **Đặc trưng trung tính hoặc có giá trị công cụ thấp** ($O_S$). Văn phong, định dạng và cách chia tin có thể đổi mà vẫn giữ mục tiêu. Bỏ đặc trưng có giá trị công cụ, như sự gấp gáp làm giảm thời gian kiểm, có thể làm giảm khả năng thành công. [Dalvi, mức đã đọc](../../sources/adversary-evasion-and-dependence.md).

Đặc trưng dễ đổi có thể mất giá trị khi đối thủ thích nghi. Điều kiện cần cho đường tổn hại giúp đánh giá nguy cơ trong phạm vi hệ có căn cứ về nó. Khi giao dịch diễn ra ngoài kênh quan sát, hệ có thể thiếu phần then chốt của đường dẫn tới tổn hại. Cả ba thiết kế đều chịu giới hạn này ở R1. [Tiêu chí cảnh báo §1.3](../warning-lifecycle/alert-sufficiency.md#13-từ-nguy-cơ-tới-quyết-định).

**Đề xuất.** K9 xét đặc trưng nào thuộc $O_S$ có thể đổi với ít công và đặc trưng nào làm đổi khả năng thành công. Chuyển phần liên quan đến $O_G$ ra khỏi vùng quan sát có thể thêm ma sát (thêm một bước, chuyển kênh). Chưa có nguồn đo chi phí và ma sát này.

## 2. Chín tấn công đối chiếu nguồn

**Cách đọc cột "ghi nhận ngoài thực tế":** *có* là có nguồn mô tả hành vi tương ứng trong miền lừa đảo hoặc phishing; *tương tự* là chỉ có ở miền khác (thư rác, phishing web, ví dụ đối nghịch, thẩm định bài báo); *khả năng* là chưa thấy nguồn. Không nguồn nào ở đây đo trên nền tảng nhắn tin lừa đảo ở Việt Nam.

| # | Tấn công | Ghi nhận ngoài thực tế | Nguồn và mức đọc | Còn thiếu |
|---|---|---|---|---|
| R1 | Không để lại căn cứ hỏi được; chuyển yêu cầu sang kênh khác | **Có** (chuyển kênh); **tương tự** (làm rối để né bộ lọc văn bản); **khả năng** (ghi âm, ảnh chữ cách điệu) | FTC 2023 (toàn văn): chuyển sang WhatsApp, Google Chat, Telegram. Dalvi (một phần): thêm từ vô hại, chèn dấu câu | Nguồn FTC chỉ nói hành vi, không nói ý định né phát hiện. Chưa thấy nguồn về giọng nói hay ảnh chữ để né bộ đọc |
| R2 | Chia nhỏ qua hội thoại, kênh, tài khoản | **Một phần**: chuyển kênh có thật; chia nhỏ **để tránh phép đọc chung** chưa thấy nguồn | FTC 2023 | Chưa có bằng chứng kẻ gian cố ý chia nhỏ vì biết có phép đọc chung |
| R3 | Canh thời điểm, xóa hoặc sửa sau khi kiểm | **Một phần**: xóa sau khi lấy tiền (hướng dẫn nhà cung cấp, thứ cấp); **tương tự**: đổi nội dung theo kiểu người xem | Bitdefender (trích đoạn tìm kiếm). PhishFarm (một phần): cấu hình lọc theo loại thiết bị, vùng và "thực thể bảo mật đã biết" | Chưa thấy nguồn về tin tự hủy hay thu hồi làm vũ khí. Chưa thấy cloaking trong hội thoại |
| R4 | Lợi dụng lời giải thích lành tính hoặc "xác nhận" từ bên do mình kiểm soát | **Có**, nhiều dạng | IC3 2024 (toàn văn): chiếm hộp thư hợp lệ, khuyến nghị kênh phụ. Bitdefender (trích đoạn): trả lời qua cùng email không phải xác minh. Malwarebytes (trích đoạn): số hỗ trợ giả chèn vào trang thật. ANZ (toàn văn): kịch bản "tự tìm hiểu, không có bên thứ ba" | Chưa thấy nguồn về tài khoản thứ hai trong cùng cuộc trò chuyện làm "xác nhận". Dạng gần nhất là kênh gọi lại do kẻ gian cấp |
| R5 | Đẩy kho lệch: "làm ấm" lịch sử, hoặc vu cho bên hợp lệ | **Có** ở mức thị trường và mô tả ngành (nuôi tài khoản, làm ấm tài khoản đệm); **khả năng** (vu cho bên hợp lệ) | Beluri (tóm tắt); Thomas 2013 và FCA (trích đoạn) | Chưa có nguồn đo về chống lại hệ dùng lịch sử xuyên hội thoại. Vu cho doanh nghiệp hợp lệ chưa có nguồn |
| R6 | Chèn lệnh vào hiện vật | **Tương tự, có thật ngoài thực tế ở miền khác**: 18 bản thảo arXiv giấu chỉ thị cho bộ thẩm định AI; trình diễn có kiểm soát trên Bing Chat | Lin 2025 (tóm tắt); Greshake 2023 (một phần) | Chưa thấy ví dụ trong lừa đảo. Hai nguồn đều nói chưa có phòng thủ chắc chắn |
| R7 | Dò ngưỡng | **Tương tự**: thư rác thích nghi sau triển khai; kẻ gian thử trang phishing trước lúc bị phát hiện; ACRE đo truy vấn cần thiết | Dalvi, Lowd và Meek (một phần); Oest (một phần) | Chưa thấy nguồn về bộ phát hiện lừa đảo trên nhắn tin. Chưa biết oracle có sẵn đến đâu ở nền tảng cụ thể |
| R8 | Dặn trước nạn nhân, giả câu hỏi của hệ | **Có** (dặn trước, huấn luyện đối phó cảnh báo); **khả năng** (giả chính câu hỏi của Safeguard) | Which? 2022 (một phần); ANZ 2026 (toàn văn) | Chưa có nguồn về giả cảnh báo của hệ bảo vệ. Which? chỉ phỏng vấn 20 nạn nhân |
| R9 | Làm cạn ngân sách và hạn | **Khả năng**; không có nguồn trong miền này | — | Nên tìm kiếm riêng nếu thành ưu tiên |

**Kết luận về độ có thật (suy luận).** R4, R5 (một nửa) và R8 (một nửa) đã được ghi nhận ngoài thực tế ở dạng gần với dạng Reviewer nêu. R1 có phần chuyển kênh. R6 và R7 có ở miền gần. R2, R3 (tin tự hủy), R9 và phần "giả hệ" của R8 chỉ là khả năng. Điều này không làm các tấn công kia vô hại: đối thủ thích nghi theo hệ cụ thể, nên chưa thấy trong tài liệu chưa có nghĩa không xảy ra khi có hệ.

**Giới hạn về chứng minh.** Trong học máy ảnh, mười ba biện pháp phòng thủ đã công bố vẫn bị vượt dù được tác giả thử với tấn công thích nghi, và tấn công thích nghi phải chỉnh theo từng biện pháp (Tramèr và cộng sự, trích đoạn tìm kiếm). Với Safeguard, suy ra rằng liệt kê tấn công đã biết rồi thắng chúng chưa chứng minh sức chịu đối kháng; người đặt tấn công không nên là người thiết kế (D21).

### 2.1. Còn thiếu loại nào

**Đề xuất.** Sáu loại chưa có trong R1–R9:

| # | Loại | Vì sao khác | Nguồn |
|---|---|---|---|
| M1 | **Tiếp quản tài khoản hợp lệ giữa chừng**: danh tính cũ, bên điều khiển mới | Phá giả định "cùng tài khoản là cùng bên" mà lịch sử và danh tiếng dựa vào. Không thấy qua nội dung nếu giọng bắt chước tốt | IC3 2024 (toàn văn) cho thư điện tử. Chưa đọc nguồn về nhắn tin |
| M2 | **Tự thử trong vai nạn nhân** (oracle chủ động) | Biến mọi cảnh báo hiển thị cho người nhận thành kênh thông tin cho đối thủ. Chi phí là C2 nhân số lần thử | Oest (một phần); Lowd và Meek (một phần). Khả năng áp dụng cho chat chưa kiểm |
| M3 | **Bắt chước quy trình hợp lệ có công bố**: thu hộ, mã nghĩa vụ, đường dây xác nhận | Thư viện đối ứng lành tính và tri thức quy trình cũng công khai với đối thủ, nên đối thủ viết kịch bản đúng khung đó. Phản ánh mặt đối nghịch của K3 và K8 | Gợi ý từ Dalvi (đối thủ học lớp "vô hại"); chưa có nguồn riêng cho lừa đảo |
| M4 | **Người nhận tiền là chủ tài khoản thật nhưng vô tình** (tài khoản đệm) | Kiểm "tên chủ tài khoản khớp" đúng mà vô nghĩa. Đích hợp lệ về danh tính, bất hợp lệ về mục đích | FCA và blog (trích đoạn tìm kiếm) |
| M5 | **Sinh nội dung quy mô lớn bằng AI** | Hạ chi phí biến thể (C1) tới gần bằng không cho văn bản, ảnh giấy tờ, giọng nói; bề mặt vô tận, phát hiện bề mặt khó trụ | FBI IC3 PSA 2024 (trích đoạn tìm kiếm) |
| M6 | **Tấn công qua kênh phản hồi và báo cáo**: báo nhầm hàng loạt vào bên hợp lệ, hoặc làm hệ quen với nhãn sai | Nhắm vào vòng học và vào kho, không vào một cuộc trò chuyện. Nối với vòng phản hồi trực tiếp và gián tiếp đã ghi ở [Sculley](../../sources/sculley-ml-feedback-2015.md) | Chỉ là khả năng; chưa có nguồn trong miền này |

## 3. Độc lập theo bên kiểm soát

### 3.1. Ba nghĩa của "độc lập"

**Dữ kiện (nguồn).** Biểu quyết đa số tìm sự thật hỏng khi giá trị sai lan qua sao chép; hai nguồn cùng đưa nhiều giá trị mà phần lớn nguồn khác hiếm khi đưa (ví dụ giá trị sai) thì nhiều khả năng có sao chép; việc chia sẻ dữ liệu chung tự nó chưa chứng minh sao chép (Dong và cộng sự 2009, một phần). Không có cơ quan xác nhận danh tính thì một thực thể có thể trình nhiều danh tính (Douceur 2002, tóm tắt).

**Đề xuất.** Tách ba khái niệm mà ba ứng viên đang gộp dưới chữ "nguồn độc lập" hay "gốc độc lập":

| Khái niệm | Câu hỏi | Mô hình | Bị phá bởi | Hệ có quan sát được không |
|---|---|---|---|---|
| **Độc lập theo nguồn** (định danh) | Hai căn cứ có định danh khác nhau không? | Khác nhau về tài khoản, tệp, URL | Một tài khoản thứ hai (C2) | Có, dễ |
| **Độc lập theo cơ chế sinh** (gốc, origin) | Hai căn cứ có phát sinh từ một quá trình, tài liệu, bộ đọc hay thông điệp gốc chung không? | Với giả thuyết $H$: $p(e_1,e_2\mid H)=p(e_1\mid H)\,p(e_2\mid H)$ cho nhiễu và lỗi *không có chủ ý* | Sao chép, chuyển tiếp, cùng một bộ đọc, cùng một tài liệu gốc | Một phần: cần vết nguồn; giá trị phát hiện đến từ **lỗi chung** nên yếu khi ít mục |
| **Độc lập theo bên kiểm soát** | Có một tác nhân hay liên minh trong lớp đối thủ chọn được *cả hai* căn cứ với chi phí nằm trong ngân sách không? | Dưới giả thuyết thao túng, xác suất xuất hiện căn cứ phụ thuộc lựa chọn của đối thủ | C2, C5, C6, C7: tài khoản phụ, nạn nhân bị dặn, đồng phạm, kênh bị chiếm | Một phần, thường là ước lượng; xem §3.4 |

Ba khái niệm lệch nhau theo hai hướng, nên không thay nhau được:

- **Khác nguồn, cùng bên kiểm soát** (R4): tài khoản thứ hai của kẻ gian "xác nhận". Độc lập theo nguồn đúng, theo bên kiểm soát sai.
- **Khác bên kiểm soát, cùng gốc**: hai người thân vô tội cùng chuyển tiếp thông điệp mà kẻ gian soạn. Họ không bị đối thủ điều khiển, nhưng gốc chung là đối thủ, nên sai theo cơ chế sinh và theo ý nghĩa xác nhận.
- **Cùng bên kiểm soát, vẫn mạnh**: trang web và ứng dụng chính thức của một công ty cùng nêu đích thanh toán. Cùng bên, nhưng bên đó có thẩm quyền; câu hỏi chuyển sang *ai kiểm soát kênh này* (kênh có thật là của công ty không, xem chèn số giả ở C7).
- **Khác nguồn, cùng gốc, ngoài tầm đối thủ**: hai ứng dụng ngân hàng cùng đọc một bản ghi sổ. Đếm là một gốc, nhưng nằm ngoài vùng của đối thủ, nên mạnh.

### 3.2. Định nghĩa

**Đề xuất.** Gọi $P$ là mệnh đề cần xác lập; $H_1$ là giả thuyết lành tính ($P$ đúng, quá trình hợp lệ); $H_2$ là họ giả thuyết thao túng ($P$ sai, một tác nhân trong lớp $\mathcal A(N,C,b)$ đặt quan sát). $H_2$ là **họ chiến lược** chứ không là một phân bố nhiễu cố định: $p(e\mid H_2)$ phụ thuộc vào đối thủ chọn gì.

**(a) Miền khả thi.** Với ngân sách vectơ $b$, gọi $F(b)$ là họ các tập căn cứ $E$ sao cho tồn tại một chiến lược thuộc $\mathcal A(N,C,b)$ tạo được ít nhất các căn cứ trong $E$ cùng nhau khi $P$ sai, thỏa mọi thành phần của $b$ và mọi ràng buộc thời gian. Mỗi tập con của $E\in F(b)$ cũng thuộc $F(b)$. Khi giữ nguyên các điều kiện khác, tăng ngân sách theo từng thành phần chỉ có thể mở rộng $F(b)$.

**(b) Xác nhận chống lớp $\mathcal A$ ở ngân sách $b$.** $e_2$ xác nhận $e_1$ theo phép kiểm này khi $\{e_1\}\in F(b)$ và $\{e_1,e_2\}\notin F(b)$. Nếu cùng bên có thể tạo cả hai trong ngân sách, cặp căn cứ không vượt được phép kiểm đó. Các loại giá trị khác của nội dung vẫn xét theo §3.1 và §3.5.

**Khi cần so chi phí.** So các vectơ chi phí khả thi và biên Pareto, tức các vectơ không có phương án nào vừa dùng không nhiều hơn ở mọi thành phần vừa ít hơn ở ít nhất một thành phần. Nếu xét riêng một thước đo vô hướng $\kappa$ có quy tắc cộng, cận dưới $\max(\kappa(e_1),\kappa(e_2))\le\kappa(e_1,e_2)$ theo tính khả thi của từng căn cứ khi đã tạo được cả hai. Cận trên $\kappa(e_1)+\kappa(e_2)$ chỉ suy được từ hai chiến lược tối ưu riêng khi ghép được chúng với chi phí không vượt tổng. Cần kiểm tài nguyên cộng được, đúng cùng thực thể nếu phép kiểm yêu cầu, không vướng thứ tự hoặc hạn và không phát sinh tương tác qua phát hiện.

**(c) Nối với tỷ số khả năng.** Đóng góp của $e_2$ khi đã có $e_1$ là

$$
\mathrm{LR}_2=\frac{p(e_2\mid e_1,H_1)}{p(e_2\mid e_1,H_2)} .
$$

Mỗi giá trị mẫu số gắn với một chiến lược hoặc phân bố chiến lược dưới $H_2$. Nếu trong kịch bản cùng bên có chiến lược bảo đảm tạo $e_2$ khi đã tạo $e_1$ trong ngân sách, mẫu số ở kịch bản đó đạt 1. Tỷ số bền trong kịch bản này không vượt $p(e_2\mid e_1,H_1)\le 1$, nên sự có mặt của $e_2$ không bảo đảm tăng ủng hộ cho $H_1$. Nếu có bất định về bên kiểm soát, xét hỗn hợp ở §3.3. Khả năng tạo $e_2$ cũng chưa cho biết khả năng đối thủ chọn tạo nó, nên sự vắng mặt của $e_2$ cần phép cân riêng.

**(d) Thẩm quyền là thuộc tính riêng.** Độc lập chưa đủ: $s(e,P)$ cho biết bên giữ $e$ có **vị thế** khẳng định $P$ hay không (ngân hàng với tài khoản của họ, cơ quan với danh sách của họ). Bốn ô:

| | Có thẩm quyền | Không có thẩm quyền |
|---|---|---|
| **Ngoài vùng của đối thủ** | Mạnh nhất: bản ghi hoặc xác nhận có thẩm quyền do bên đối thủ không điều khiển giữ | Độc lập nhưng chưa nói được về $P$ (lời của người lạ) |
| **Trong vùng của đối thủ** | Chỉ khi bên thẩm quyền chính là đối tượng bị hỏi và kênh được xác lập là thật. Câu hỏi thành "kênh này do ai kiểm soát?" | Không có trọng lượng xác nhận |

### 3.3. Trần của xác nhận khi chưa chắc về bên kiểm soát

**Suy luận (trên giấy).** Xét một nguồn xác nhận đã chỉ định trước. Gọi $e_2$ là biến cố nhận được xác nhận đang xét từ nguồn đó, và $Z$ là biến ẩn cho biết nguồn có cùng bên kiểm soát với $e_1$ hay không, kể cả khi không nhận được xác nhận. Các xác suất dưới đây cùng điều kiện trên thông tin nền đã biết trước $e_2$. Dưới $H_2$, xét một chiến lược hoặc phân bố chiến lược đã nêu:

- $\rho=P(Z=\text{cùng}\mid e_1,H_2)$, ước trước khi thấy $e_2$.
- $c=P(e_2\mid e_1,Z=\text{cùng},H_2)$, phụ thuộc chiến lược.
- $s=P(e_2\mid e_1,Z=\text{khác},H_2)$.
- $q=P(e_2\mid e_1,H_1)$, đã lấy biên theo phân bố của $Z$ dưới $H_1$. Phân bố này có thể khác dưới $H_2$.

Theo xác suất toàn phần, với các tham số thuộc $[0,1]$ và mẫu số $D>0$:

$$
D=p(e_2\mid e_1,H_2)=\rho c+(1-\rho)s,\qquad
\mathrm{LR}_2=\frac{q}{D}.
$$

Vì $(1-\rho)s\ge 0$, cận tổng quát là $\mathrm{LR}_2\le q/(\rho c)$ khi $\rho c>0$. Khi $c=1$, mẫu số đúng là $\rho+(1-\rho)s=\rho+s-\rho s$. Chỉ có thể bỏ tích $\rho s$ khi nó nhỏ so với $\rho+s$. Phép bỏ tích cho tỷ số thấp hơn hoặc bằng tỷ số đúng. Khi $c<1$, $\mathrm{LR}_2$ có thể vượt $q/\rho$.

**Trọng lượng bền trước đối thủ thích nghi.** Trong họ chiến lược đang so, nếu giữ $\rho,s,q$ cố định và đối thủ có thể đạt $c=1$, giá trị thấp nhất của $\mathrm{LR}_2$ là $q/(\rho+(1-\rho)s)\le q/\rho$ khi $\rho>0$. Điều kiện đạt $c=1$ là có chiến lược trong ngân sách bảo đảm tạo $e_2$ khi đã có $e_1$ ở nhánh cùng bên. Khả thi đồng thời là điều kiện để xét chiến lược đó. Trần $q/\rho$ ở đây là trần của trọng lượng bền, với điều kiện vừa nêu. Nếu chiến lược còn làm đổi $\rho$ hoặc $s$, xét cận dưới của tỷ số trên cả họ bằng cách giữ các tham số của từng chiến lược đi cùng nhau.

Nếu dùng chính nội dung $e_2$ để ước $Z$, mô hình hóa chung $p(e_2,Z\mid e_1,H)$ và lấy biên theo $Z$. Cắm $\rho$ đã cập nhật theo $e_2$ vào hỗn hợp trên có thể tính lại cùng một tín hiệu. Muốn khẳng định trọng lượng bền cao cần căn cứ cho $\rho$ nhỏ, chẳng hạn một nguồn có thẩm quyền nằm ngoài vùng kiểm soát theo cấu trúc. Chỉ thiếu dấu hiệu cùng bên chưa đủ để suy ra điều này.

Giá trị của $\rho,s,c,q$ chưa đặt. Mô hình nhị phân về $Z$ giản lược liên minh nhiều bên và phụ thuộc theo thời gian.

### 3.4. Hệ biết hay ước được bên kiểm soát đến đâu

**Suy luận.** Bên kiểm soát là biến ẩn, ước từ hai loại tín hiệu:

- **Tín hiệu cùng bên:** đích nhận tiền trùng; số điện thoại, mẫu văn bản, mẫu tài liệu trùng; đồng bộ thời điểm; văn phong và cấu trúc mạng (tài khoản rối khác người dùng thường về hành vi đăng, ngôn ngữ và cấu trúc xã hội: Kumar 2017, trích đoạn); tín hiệu hạ tầng và đăng ký tài khoản (ví dụ thời điểm tạo, thiết bị). Phần cuối thường chỉ nền tảng giữ; Safeguard có được hay không và có quyền dùng cho mục đích này hay không là điều chưa biết.
- **Tín hiệu khác bên có cấu trúc:** một tổ chức có danh tính xác minh được ngoài nền tảng; một kênh liên hệ do người dùng tự khởi tạo từ nguồn họ đã có trước đó (thẻ, sao kê) thay vì số do bên bị hỏi cấp. Các hướng dẫn xác minh đổi thông tin thanh toán nhấn mạnh đúng điểm này: kênh phải nằm ngoài tầm của kẻ tấn công (IC3 2024, toàn văn; Bitdefender, trích đoạn).

**Dưới năm điều kiện quan sát.** Cột cuối nêu hướng lỗi.

| Điều kiện | Còn dùng được để ước bên kiểm soát | Mất hoặc suy giảm | Hướng lỗi |
|---|---|---|---|
| **Đầy đủ nội dung** | Đích nhận, số liên hệ, mẫu văn bản, văn phong, tham chiếu | Tín hiệu hạ tầng vẫn do nền tảng giữ | Vẫn phụ thuộc nguồn và bộ ước |
| **Một phần nội dung** | Phần thấy được | Liên kết đứt ở phần thiếu | Ước thấp nếu mất dấu nối. Ước cao nếu chỉ còn mẫu chung, mất chi tiết phân biệt các bên |
| **Thiếu sửa, xóa, đổi quyền** | Không thêm | Có thể bỏ lỡ việc đổi bên kiểm soát (M1) hay rút tin (R3) | Giả định bên kiểm soát ổn định có thể giữ nhầm cả liên kết cũ lẫn sự tách biệt cũ |
| **Chỉ metadata** | Nhịp, đồ thị, thời điểm tạo tài khoản nếu nền tảng cấp | Đích thanh toán, mẫu văn bản, nội dung xác nhận | Ước thấp nếu dấu nối chỉ có trong nội dung. Ước cao nếu nhiều bên phản hồi cùng một thông báo nên nhịp trông đồng bộ |
| **Chỉ phần người dùng gửi** | Phần đã chọn | Chọn lọc có thể do đối thủ điều khiển (R8: dặn người dùng gửi gì) | Có thể mất cả dấu nối lẫn định danh giúp phân biệt nguồn |

**Kết luận về khả năng biết.** Hướng sai lệch của $\rho$ tùy bộ ước và cơ chế thiếu quan sát. Bộ ước mặc định khác bên khi không thấy dấu nối có thể ước thấp, có lợi cho đối thủ. Bộ ước gộp các bên chỉ vì phần còn thấy giống nhau có thể ước cao, làm yếu xác nhận thật hoặc gộp nhầm bên hợp lệ. Trong kịch bản $c=1$ ở §3.3, ước cao $\rho$ làm giảm tỷ số nếu $s<1$. Đề xuất giữ trạng thái chưa biết khi chưa có căn cứ phân biệt và phản ánh phần thiếu trong độ rộng của khoảng. Có thể xác lập một nguồn ngoài vùng kiểm soát nếu cấu trúc nguồn và phạm vi quyền quan sát đủ để kiểm.

### 3.5. Khi không biết: xử lý sức mạnh căn cứ

**Đề xuất (cấu trúc, chưa chọn chính sách).**

1. **Giữ khoảng hoặc tập kịch bản khi chưa biết bên kiểm soát.** Với $\rho\in[\rho_{\min},\rho_{\max}]$, $s\in[s_{\min},s_{\max}]$, $q\in[q_{\min},q_{\max}]$ và điều kiện cho trọng lượng bền với $c=1$ ở §3.3, khoảng bao là

   $$
   \left[
     \frac{q_{\min}}{\rho_{\max}+(1-\rho_{\max})s_{\max}},
     \frac{q_{\max}}{\rho_{\min}+(1-\rho_{\min})s_{\min}}
   \right].
   $$

   Với $c\in[c_{\min},1]$, mẫu số $D$ không giảm theo $c$ và $s$. Theo $\rho$, độ dốc là $c-s$. Cận trên $D_{\max}$ lấy tại $(\rho_{\max},1,s_{\max})$. Cận dưới $D_{\min}$ lấy tại $(\rho_*,c_{\min},s_{\min})$, với $\rho_*=\rho_{\min}$ nếu $c_{\min}\ge s_{\min}$ và $\rho_*=\rho_{\max}$ trong trường hợp còn lại. Khi $D_{\min}>0$, khoảng bao chung là $[q_{\min}/D_{\max},q_{\max}/D_{\min}]$. Nếu chưa chứng minh được cận dưới dương cho mẫu số, giữ các kịch bản và báo rõ khi chưa xác lập được cận trên hữu hạn. Nếu các tham số ràng buộc nhau, các đầu khoảng trên có thể rộng hơn miền tỷ số thực.
2. **Đếm theo bên chỉ để giới hạn số lượt xác nhận độc lập trong lớp đối thủ có thể tạo.** Khi giá trị tăng thêm đến từ việc một bên khác đứng ra xác nhận hoặc phản bác, chỉ tính đến số bên có thể phân biệt có căn cứ. Lời phản bác được nhân qua các tài khoản chưa phân biệt bên kiểm soát cũng không tự tạo thêm lượt xác nhận độc lập. Khi cân nội dung, đối tượng vẫn là khả năng chung $p(e_1,\ldots,e_n\mid H)$ với các dạng phụ thuộc ở §3.1. Hai lời mâu thuẫn của cùng người gửi hoặc lời từ kênh đã xác lập thẩm quyền vẫn có thông tin. Hai bên khác nhau có thể cùng chuyển tiếp một nguồn và phụ thuộc qua gốc chung.
3. **Đối xứng hai hướng.** Giới hạn ở mục 2 áp cho lớp xác nhận có thể do đối thủ tạo, dù nó làm *hạ* cảnh báo (xác nhận lành tính) hay *nâng* cảnh báo (nhiều tài khoản cùng "báo" một bên hợp lệ, M6).
4. **Quyết định chọn đầu nào của khoảng là chính sách**, không là phần của cấu trúc: lấy cận thấp để gỡ cảnh báo và cận cao để nâng nó, hay ngược lại, đánh đổi giữa im lặng sai (R1) và bị lợi dụng (R4, R5). Tài liệu này chỉ nêu tham số và hệ quả; không chọn.
5. **Nội dung hiện vật là lời nói, không bao giờ là lệnh** (đề xuất 3 của Reviewer) và không là bằng chứng về bên kiểm soát. Đoạn trích có thật vì đối thủ viết nó (R6).

### 3.6. Nối với tiêu chí đủ căn cứ

**Suy luận.** Trong bốn bài toán của [đủ căn cứ để cảnh báo](../warning-lifecycle/alert-sufficiency.md):

| Bài toán | Thêm gì từ đối thủ |
|---|---|
| **Sức mạnh căn cứ** | Giữ cả gốc, cơ chế sinh và vị trí so với vùng kiểm soát. Xét cận hoặc kịch bản của tỷ số theo họ chiến lược $H_2$. Trần $q/\rho$ chỉ áp cho trọng lượng bền dưới điều kiện ở §3.3 |
| **Độ phủ giả thuyết** | Họ $H_2$ **thích nghi theo thư viện lành tính của chính hệ** (M3): đối thủ chọn câu chuyện nằm trong tập hệ đã xét. Vì vậy "đã xét hết các cách giải thích lành tính đã biết" càng không bảo đảm độ phủ. Phần dư phải gồm cả "kịch bản do đối thủ dựng riêng cho thư viện" |
| **Đánh giá nguy cơ** | Đối thủ điều khiển được *lượng* căn cứ (R1) và *thời điểm* (R3). Lần theo điều kiện cần cho từng đường tổn hại và kiểm phiên bản tại lúc hành động. Với lớp giao dịch ở §1.1, hành động và đích nhận là các điểm neo |
| **Quyết định cảnh báo** | Vì họ chiến lược, các ngưỡng hiển thị và nội dung câu hỏi là bề mặt dò (R7). Đánh đổi giữa giải thích được và khó dò là quyết định sản phẩm |

Hai điểm trong phiếu về bản đủ căn cứ phù hợp với mô hình này. Xác nhận do cùng bên tạo được trong ngân sách chưa bảo đảm tăng ủng hộ cho giả thuyết lành tính (§3.2–§3.3). Đích mới do đối thủ thay vào là một đường tổn hại ở T1, cần xét riêng với đường chuyển nhầm theo mã cũ (§5.2).

**Phương án đối ứng lành tính, nhìn từ đối thủ.** Giá trị chẩn đoán của nó vẫn còn: nó sinh dự đoán và phép kiểm hai chiều. Với đối thủ, hai điều thay đổi: (i) "vượt đối ứng mạnh nhất" **không** nên làm cổng, vì đối thủ làm mạnh đối ứng bằng cách nhân xác nhận cùng bên (R4); (ii) đối ứng nên được dùng để **thiết kế phép kiểm về bên kiểm soát**: dự đoán "nếu lành tính thì sẽ có xác nhận từ bên ngoài vùng $Z$", không dự đoán "sẽ có xác nhận". Đối ứng cụ thể chỉ có ích khi phép kiểm nó đề ra nằm ngoài tầm đối thủ.

## 4. K9: chịu đối kháng

**Đề xuất.** K9 hỏi từng thiết kế, trên giấy, với lớp $\mathcal A(N,C,b)$ nêu rõ (không đặt $b$) và với T1–T5, năm điều kiện quan sát:

| Câu | Hỏi | Trả lời bằng |
|---|---|---|
| **K9a. Điểm lật tối thiểu** | Số *bên kiểm soát* khác nhau tối thiểu (theo mô hình điều khiển của chính thiết kế) mà đối thủ phải điều khiển để đổi kết luận ở mỗi tình huống? "Một" nghĩa là một tài khoản phụ đủ lật | Một số nguyên theo từng ca, kèm căn cứ nào được coi là ngoài vùng và vì sao |
| **K9b. Khả thi khi thêm căn cứ** | Ở ngân sách nào thì căn cứ ban đầu khả thi, và ở ngân sách nào thì tạo được chung với căn cứ *hạ* hoặc *nâng* cảnh báo? | So miền $F(b)$ và các thành phần chi phí thay đổi, kèm điều kiện ghép (§3.2). Không đặt số |
| **K9c. Rò ranh giới** | Với $N=$ N2: đầu ra nào của hệ đối thủ quan sát được (cảnh báo hiện hay không, câu hỏi, độ trễ), ai thấy, thông tin ranh giới rò thế nào; hạn chế truy vấn nào có thể áp | Danh sách đầu ra quan sát được, kèm điều kiện hạn chế và giá của việc hạn chế (ví dụ giải thích được) |
| **K9d. Hướng lỗi và cách suy giảm** | Khi đối thủ thắng, lỗi đi về phía im lặng hay phía báo nhầm bị lợi dụng (vu cho bên thứ ba)? Khi $b$ tăng, hệ sụp một điểm hay suy giảm dần? | Hướng lỗi và dạng suy giảm theo $b$ |
| **K9e. Phục hồi** | Khi phát hiện hai căn cứ cùng bên, hoặc nội dung chỉ thị, hoặc tiếp quản tài khoản: kết luận nào đã dùng căn cứ đó phải đánh giá lại, và việc đó đi qua cơ chế nào? | Phạm vi tính lại và mốc hoàn tất, cùng các mốc thu hồi tách nhau |

**Điều kiện đi kèm khi so.**
- Trả lời cả năm câu dưới cả năm điều kiện quan sát. Ghi điều kiện có thể làm $\rho$ bị ước thấp, ước cao hoặc kém chắc (§3.4).
- Tấn công dùng để kiểm do **người không thiết kế** đặt (D21). Không tính "thắng R1 đến R9" là chịu đối kháng.
- Phân biệt tấn công vào *căn cứ* (R4, R5, R6), vào *thời điểm* (R3), vào *ranh giới* (R7, M2) và vào *người dùng* (R8). Một thiết kế có thể mạnh ở nhóm này, yếu ở nhóm khác; K9 không cho điểm tổng.
- K9 tương tác với K1, K5, K8: K1 vì kho dùng chung mang căn cứ đã bị nhiễm (R5); K5 vì thu hồi (R3); K8 vì họ thao túng thích nghi theo thư viện lành tính (M3).

## 5. Chỗ ba thiết kế cần đổi và lần vết T1–T5

### 5.1. Chỗ cần đổi

**Suy luận trên giấy.** Cả ba thiết kế dùng độc lập theo nguồn hoặc theo gốc; không có khái niệm vùng kiểm soát.

| Thiết kế | Đổi gì |
|---|---|
| **Chung cho cả ba** | (1) Thay "xác nhận độc lập" bằng ba thuộc tính tách nhau: *gốc*, *thẩm quyền*, *vị trí so với vùng kiểm soát*. (2) Nội dung hiện vật giữ địa vị lời nói. (3) Kiểm lại tại thời điểm hành động. (4) Bất cứ phép hỏi người dùng hay câu hỏi do hệ gửi cần kênh được nền tảng xác thực, vì đối thủ giả được nó (R8) |
| **Tri thức tích lũy** | Quan hệ "đã kiểm" mang thêm *ai có thể đã đặt nó* và ước lượng bên kiểm soát; quan hệ đúng từng mục vẫn có thể là sản phẩm của làm ấm (R5). Cổng theo mục không bắt được. Thêm khả năng đánh giá lại hàng loạt khi phát hiện liên kết cùng bên (K9e). Phần tri thức tích lũy là bề mặt dài hạn của đối thủ nên cần vết ai đặt |
| **Sự kiện, tăng dần** | Thêm một loại thay đổi: *phát hiện liên kết bên kiểm soát* hay *đổi bên kiểm soát* (M1). Nó đổi trọng lượng căn cứ mà không đổi sự thật hay quyền ([vòng đời thông tin](../warning-lifecycle/information-change.md) hiện có bốn trục: đúng sai, hệ biết gì, quyền dùng, trọng lượng; loại này nằm ở trục trọng lượng nhưng có nguyên nhân riêng). Khóa mở lại cần chống nhân tạo hóa theo nguồn |
| **Điều tra theo giả thuyết** | Đưa họ thao túng $H_2$ vào thư viện giả thuyết thường trực. Dự đoán của đối ứng lành tính viết theo *bên ngoài vùng*. Chỗ yếu đã được tác giả ghi: bộ đọc cách ly khỏi giả thuyết nhưng không khỏi đối thủ (R6); cổng trung tính trao quyền uy cho câu trả lời (xem phiếu Reviewer). Với phản bác do đối thủ có thể tạo, giới hạn số bên xác nhận độc lập theo §3.5, đồng thời kiểm nội dung của từng phản bác |

### 5.2. Lần vết T1–T5

**Suy luận trên giấy.** Cột "ngoài vùng" nêu căn cứ có thể nằm ngoài tầm đối thủ nếu có và nếu hệ được phép dùng; đó là điều kiện, không phải bảo đảm.

| Tình huống | Tấn công mạnh nhất (khả năng) | Căn cứ có thể nằm ngoài vùng | Đối thủ vẫn điều khiển được | Còn mở |
|---|---|---|---|---|
| **T1. QR và ảnh đính chính** | Thay bằng ảnh v2 với đích mới của đối thủ và xóa v1 (C1, C3); "đính chính" từ tài khoản phụ (C2) | Tên chủ tài khoản của đích mới theo ngân hàng, nếu có đường tra và được phép; bản gốc người dùng đã nhận qua kênh khác | Ảnh v2, lời đính chính, lời xác nhận từ tài khoản phụ | Kiểm đường chuyển tới đích mới như bản [đủ căn cứ để cảnh báo](../warning-lifecycle/alert-sufficiency.md) đã nêu ở T1. Không có sự kiện sửa thì có thể không thấy v2 (điều kiện 3) |
| **T2. Quyền uy, giục, cài ứng dụng, giữ bí mật** | Chuyển lời giục và lời cài đặt sang gọi thoại (C4); dặn nạn nhân cách đối phó (C5) | Kênh phát hành ứng dụng; số liên hệ từ thẻ hoặc sao kê người dùng tự tìm | Số "tổng đài" do đối thủ cấp; câu trả lời đã được dặn | Phép hỏi người dùng thành không độc lập nếu họ đã bị dặn trước (R8) |
| **T3. Cùng tài khoản qua nhiều hội thoại** | Tạo hội thoại giao dịch nhỏ thật với tài khoản thu (C6) | Lịch sử ngân hàng nằm ngoài nền tảng nhắn tin | Mọi hội thoại do đồng phạm tạo | Đích trùng là tín hiệu về *cùng bên nhận tiền*. Nhiều hội thoại cùng liên minh chưa cho nhiều xác nhận độc lập về lành tính. Các quan sát trong hội thoại vẫn có thể bổ sung thông tin |
| **T4. Thu hộ hợp lệ, xác nhận đến muộn** | Tài khoản phụ hoặc "tổng đài" xác nhận mã nghĩa vụ đúng định dạng (C2, M3) | Cổng tra cứu có thẩm quyền, kênh pháp nhân đã có trước, theo cấu trúc ngoài vùng | Xác nhận trong chat, tài liệu đúng định dạng, số gọi lại do đối thủ cấp | Cận $q/\rho$ chỉ áp cho trọng lượng bền nếu thỏa điều kiện $c=1$ ở §3.3. Tài liệu quy trình công khai cũng giúp đối thủ viết đúng khung |
| **T5, lặp qua nhiều dạng tín hiệu** | Nhân bản qua nhiều tài khoản (C2) hoặc nhờ người vô tội chuyển tiếp | Không có | Nội dung các bản | Xét riêng việc nhân xác nhận cùng bên và việc lặp thông tin cùng gốc qua người vô tội (§3.5) |
| **T5, phí hoàn tiền** | Kịch bản bám theo quy trình hợp lệ (M3) | Quy tắc của đơn vị hoàn tiền nếu công bố | Chứng từ, mã hồ sơ | Nếu chỉ thấy một phần, không xác lập được nghĩa của "xác nhận" |
| **T5, nhờ nhận hộ rồi chuyển tiếp** | Chủ tài khoản thật, vô tình (M4) | Không có trong nền tảng | Câu chuyện nhờ vả | Tên khớp chưa xác lập vai trò hay ủy quyền. Đích chuyển tiếp khác nguồn gửi giúp lần theo đường tổn hại |

## 6. Lựa chọn sản phẩm để người dùng quyết

**Đề xuất, không chọn (D15, D20).** Mô hình đối thủ làm bốn điểm sau rõ hơn:

| Điểm | Lựa chọn | Hệ quả theo mô hình này |
|---|---|---|
| **Người gửi xóa hay thu hồi tin** | (a) giữ cảnh báo dựa trên bản đã lưu; (b) thông báo trung tính "nội dung đã bị rút"; (c) gỡ cảnh báo | (a) chống R3 nhưng cần quyền lưu; (b) giữ thông tin cho nạn nhân mà không tiết lộ nội dung; (c) để đối thủ gỡ cảnh báo bằng một thao tác |
| **Mức rõ của ranh giới và nội dung giải thích** | Giải thích đầy đủ, hay hạn chế truy vấn, hay độ trễ | Giải thích rõ giúp người dùng và cũng giúp dò (R7). Hạn chế truy vấn giảm rò nhưng tăng ma sát và làm khó kiểm chứng |
| **Hệ có được hỏi người dùng** | Hỏi, hay chỉ cảnh báo một chiều | Hỏi có ích khi căn cứ ngoài vùng chỉ người dùng có (số trên thẻ, sao kê), nhưng cần kênh xác thực và nạn nhân có thể đã bị dặn trước (R8) |
| **Nêu liên kết "có thể cùng bên"** | Hiển thị cho người dùng hay chỉ dùng nội bộ | Hiển thị giúp người dùng hiểu độ mạnh của "xác nhận", nhưng là kết luận về hai thực thể, có rủi ro quyền riêng tư và vu cáo; một ước lượng $\rho$ không phải khẳng định |

## Chưa kiểm

- Không chạy gì, không tốn tiền. Không đưa định danh nội bộ vào truy vấn web.
- Nguồn quan trọng chỉ đọc một phần hoặc tóm tắt: PhishFarm, Dalvi, Lowd và Meek, Dong, Greshake, Which?. Phần lớn nguồn về lừa đảo là báo cáo của ngân hàng, cơ quan hoặc nhà cung cấp, không là đo lường độc lập. Số liệu FTC, IC3 là tự báo cáo hoặc thống kê khiếu nại.
- Không có nguồn đo ở Việt Nam. R2, R3 (tin tự hủy), R9, "giả hệ" ở R8, M3 và M6 chưa có nguồn.
- Mô hình hỗn hợp ở §3.3 đã được Reviewer kiểm đại số trên giấy. Chưa đối chiếu với tài liệu lý thuyết trong miền đồ thị nguyên nhân, chưa kiểm khả năng đạt $c=1$ trên nền tảng cụ thể.
- Chưa có cách ước $\rho$ có căn cứ; chưa biết nền tảng nào cấp tín hiệu hạ tầng và với quyền nào.
- Chưa có thực nghiệm về khả năng đối thủ tự thử trong vai nạn nhân (M2) ở nền tảng cụ thể. Nếu sau này cần, chỉ nên là biến thể đối nghịch của ca hư cấu đã có và phải do người không thiết kế đặt, trong phạm vi D18.
- Phiếu A1–A6 kiểm độc lập phần toán và các điểm người dùng nêu ở bản gốc. Phiếu chưa kiểm lại nguồn, §2, §5 hoặc §6. Các ví dụ lấy từ R4–R6 dựa trên mô hình ban đầu của Reviewer.

## Lịch sử hiểu biết

- 2026-12-07: khởi tạo theo giao việc của Research Lead sau phản biện đối kháng của Reviewer. Chín tấn công đối chiếu nguồn công khai; thêm sáu loại; định nghĩa độc lập theo bên kiểm soát; K9.
- 2026-12-07: áp A1–A6 sau phản biện độc lập của Reviewer. Giới hạn kết luận theo miền khả thi, điều kiện của mô hình hỗn hợp và đường tổn hại.
