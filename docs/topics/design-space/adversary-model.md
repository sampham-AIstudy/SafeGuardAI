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

**Suy luận. Cái đối thủ không làm rẻ được:**
- Sửa bản ghi do bên thứ ba độc lập giữ (sổ ngân hàng, đăng ký pháp nhân, danh sách của cơ quan) khi chưa chiếm được bên đó. C7 tức là chiếm bên đó, tốn hơn nhiều so với C2.
- Bỏ **điều kiện cần của chính mục tiêu**: nạn nhân phải làm một việc cụ thể (chuyển tới đích đối thủ nhận được, đưa thông tin xác thực). Đối thủ có thể giấu việc này khỏi tầm nhìn của hệ bằng C4, nhưng không thể bỏ nó.

### 1.2. Bất đối xứng chi phí và vùng mà hệ nhìn thấy

**Suy luận.** Quan sát của hệ chia hai nhóm:
- **Điều cần cho mục tiêu của đối thủ** ($O_G$): yêu cầu hành động, đích nhận, lời giục, đường lấy lại bí mật. Đối thủ không bỏ được, chỉ chuyển nơi xuất hiện.
- **Điều trung tính với mục tiêu** ($O_S$): văn phong, định dạng, số lần "xác nhận", nhịp, độ dài, cách chia. Đối thủ đổi tự do. Công trình phân loại đối nghịch cho thấy đặc trưng thuộc nhóm này bị né nhanh sau khi triển khai (Dalvi, tóm tắt).

Hệ quả có điều kiện: đặc trưng nhóm $O_S$ cho tín hiệu dễ hết hiệu lực, còn $O_G$ chỉ giữ được khi nó nằm trong vùng hệ quan sát. Nếu đối thủ chuyển $O_G$ sang kênh ngoài, giới hạn không còn là chất lượng mô hình mà là **điều kiện quan sát**: hệ không thấy phần then chốt của đường đi của nạn nhân. Đây là lý do R1 của Reviewer xuất hiện ở cả ba thiết kế, và là điểm để trình cho người dùng: "chưa đủ căn cứ" với đối thủ cẩn thận không có nghĩa an toàn (tài liệu [đủ căn cứ để cảnh báo](../warning-lifecycle/alert-sufficiency.md) §1.3 đã tách quyết định khỏi mệnh đề đủ căn cứ).

**Đề xuất.** Chi phí của đối thủ khi né $O_S$ là thấp và độc lập với nạn nhân; chi phí khi giấu $O_G$ là ma sát với nạn nhân (thêm một bước, chuyển kênh). Chưa có nguồn đo ma sát này. Đó là giả thuyết về điểm cân bằng, ghi vào K9, không dùng làm giả định.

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

**(a) Chi phí giả mạo.** Với căn cứ $e$, $\kappa(e)$ là chi phí nhỏ nhất để đối thủ có được $e$ khi $P$ sai; với cặp, $\kappa(e_1,e_2)$ là chi phí chung. Suy ra $\max(\kappa(e_1),\kappa(e_2))\le\kappa(e_1,e_2)\le\kappa(e_1)+\kappa(e_2)$. Chi phí biên $\mu(e_2\mid e_1)=\kappa(e_1,e_2)-\kappa(e_1)$.

**(b) Độc lập theo bên kiểm soát, so với lớp $\mathcal A$ ở ngân sách $b$.** $e_2$ **xác nhận** $e_1$ chống lại $\mathcal A$ khi $\kappa(e_1)\le b<\kappa(e_1,e_2)$: đối thủ làm được $e_1$ nhưng không làm nổi cả hai. Nếu $\mu(e_2\mid e_1)\approx 0$ (cùng tài khoản gốc, cùng đồng phạm, cùng kênh bị chiếm) thì không có xác nhận. Điều kiện **hai căn cứ độc lập theo bên kiểm soát** là $\mu(e_2\mid e_1)\approx\kappa(e_2)$ và $\mu(e_1\mid e_2)\approx\kappa(e_1)$: không có kinh tế theo phạm vi cho đối thủ.

**(c) Nối với tỷ số khả năng.** Đóng góp của $e_2$ khi đã có $e_1$ là

$$
\mathrm{LR}_2=\frac{p(e_2\mid e_1,H_1)}{p(e_2\mid e_1,H_2)} .
$$

Nếu $\kappa(e_1,e_2)\le b$ và việc tạo $e_2$ có lợi cho đối thủ, một chiến lược thuộc $H_2$ luôn tạo ra $e_2$, nên $\sup p(e_2\mid e_1,H_2)\approx 1$ và cận dưới của $\mathrm{LR}_2$ trên cả họ không vượt $p(e_2\mid e_1,H_1)\le 1$. Căn cứ đó **không phân biệt được** $H_1$ với $H_2$, kể cả khi nó rất thật theo nguồn và theo cơ chế. Đây cùng một điều người dùng nêu: xác nhận từ bên mình kiểm soát không có trọng lượng; và đồng thời hệ không thể dùng "không thấy xác nhận" làm bằng chứng nguy hiểm khi đối thủ có thể tạo nó. Cách tính theo họ chiến lược khác một phân bố nhiễu cố định, nên tỷ số khả năng đơn lẻ hiếm khi đủ; cần cận hoặc kịch bản.

**(d) Thẩm quyền là thuộc tính riêng.** Độc lập chưa đủ: $s(e,P)$ cho biết bên giữ $e$ có **vị thế** khẳng định $P$ hay không (ngân hàng với tài khoản của họ, cơ quan với danh sách của họ). Bốn ô:

| | Có thẩm quyền | Không có thẩm quyền |
|---|---|---|
| **Ngoài vùng của đối thủ** | Mạnh nhất: bản ghi hoặc xác nhận có thẩm quyền do bên đối thủ không điều khiển giữ | Độc lập nhưng chưa nói được về $P$ (lời của người lạ) |
| **Trong vùng của đối thủ** | Chỉ khi bên thẩm quyền chính là đối tượng bị hỏi và kênh được xác lập là thật. Câu hỏi thành "kênh này do ai kiểm soát?" | Không có trọng lượng xác nhận |

### 3.3. Trần của xác nhận khi chưa chắc về bên kiểm soát

**Suy luận (trên giấy).** Giả sử hệ không biết chắc $e_1,e_2$ có cùng bên kiểm soát hay không; đặt $\rho$ là xác suất hệ gán cho "cùng bên", $c$ là xác suất đối thủ tạo $e_2$ khi đã điều khiển nó (trường hợp xấu nhất gần 1), $s$ là xác suất bên độc lập vẫn cung cấp $e_2$ dưới thao túng (bị lừa, bị chiếm), $q=p(e_2\mid e_1,H_1)$. Khi đó

$$
p(e_2\mid e_1,H_2)=\rho c+(1-\rho)s,\qquad
\mathrm{LR}_2=\frac{q}{\rho c+(1-\rho)s}\;\approx\;\frac{q}{\rho+s}\quad(c\approx1).
$$

Hai điều rút ra:

1. $\mathrm{LR}_2\le q/\rho$ dù bên xác nhận đáng tin đến đâu: **trần trọng lượng của một xác nhận là nghịch đảo xác suất nó cùng bên kiểm soát với căn cứ bị nghi**. Muốn xác nhận mạnh phải chứng minh $\rho$ rất nhỏ, cỡ $s$ hoặc thấp hơn.
2. Hệ quả cấu trúc: chứng cứ về **cùng bên** (đích nhận tiền trùng nhau, mẫu văn bản giống, nhịp phản hồi đồng bộ, hạ tầng chung) có nghĩa khi có; chứng cứ về **khác bên** do *không thấy liên kết* thì yếu, vì đối thủ đổi $O_S$ tự do (§1.2). $\rho$ thường có sàn dương nếu chỉ dựa vào không thấy liên kết. Trọng lượng mạnh phải đến từ **bên mà cấu trúc đảm bảo nằm ngoài vùng** (bản ghi do tổ chức độc lập giữ, kênh do người dùng tự khởi tạo từ nguồn họ đã có trước), không đến từ thống kê về sự vắng mặt của liên kết.

Đây là suy luận từ mô hình hai tham số; giá trị của $\rho,s,c,q$ chưa đặt, và mô hình bỏ qua nhiều kiểu phụ thuộc (liên minh nhiều bên, phụ thuộc theo thời gian).

### 3.4. Hệ biết hay ước được bên kiểm soát đến đâu

**Suy luận.** Bên kiểm soát là biến ẩn, ước từ hai loại tín hiệu:

- **Tín hiệu cùng bên:** đích nhận tiền trùng; số điện thoại, mẫu văn bản, mẫu tài liệu trùng; đồng bộ thời điểm; văn phong và cấu trúc mạng (tài khoản rối khác người dùng thường về hành vi đăng, ngôn ngữ và cấu trúc xã hội: Kumar 2017, trích đoạn); tín hiệu hạ tầng và đăng ký tài khoản (ví dụ thời điểm tạo, thiết bị). Phần cuối thường chỉ nền tảng giữ; Safeguard có được hay không và có quyền dùng cho mục đích này hay không là điều chưa biết.
- **Tín hiệu khác bên có cấu trúc:** một tổ chức có danh tính xác minh được ngoài nền tảng; một kênh liên hệ do người dùng tự khởi tạo từ nguồn họ đã có trước đó (thẻ, sao kê) thay vì số do bên bị hỏi cấp. Các hướng dẫn xác minh đổi thông tin thanh toán nhấn mạnh đúng điểm này: kênh phải nằm ngoài tầm của kẻ tấn công (IC3 2024, toàn văn; Bitdefender, trích đoạn).

**Dưới năm điều kiện quan sát.** Cột cuối nêu hướng lỗi.

| Điều kiện | Còn dùng được để ước bên kiểm soát | Mất hoặc suy giảm | Hướng lỗi |
|---|---|---|---|
| **Đầy đủ nội dung** | Đích nhận, số liên hệ, mẫu văn bản, văn phong, tham chiếu | Tín hiệu hạ tầng vẫn do nền tảng giữ | Thấp nhất, nhưng không dựa vào *vắng* liên kết |
| **Một phần nội dung** | Phần thấy được | Liên kết đứt ở phần thiếu | **Về phía đối thủ**: thiếu quan sát làm hai thực thể trông tách rời nên $\rho$ bị ước thấp |
| **Thiếu sửa, xóa, đổi quyền** | Không thêm | Không thấy tiếp quản giữa chừng (M1) hay rút tin (R3); căn cứ cũ có thể thuộc bên kiểm soát khác nay | Về phía đối thủ: lịch sử có vẻ ổn định |
| **Chỉ metadata** | Nhịp, đồ thị, thời điểm tạo tài khoản nếu nền tảng cấp | Đích thanh toán, mẫu văn bản, nội dung xác nhận | Hợp với phát hiện cụm đồng bộ, nhưng không dựng được mệnh đề "xác nhận" |
| **Chỉ phần người dùng gửi** | Phần đã chọn | Chọn lọc có thể do đối thủ điều khiển (R8: dặn người dùng gửi gì) | Phần nộp có thể do đối thủ chọn. Không suy cấu trúc kiểm soát từ phần nộp |

**Kết luận về khả năng biết.** Hệ không biết bên kiểm soát một cách chắc chắn trong hầu hết điều kiện. Nó có thể: (i) ghi nhận liên kết cùng bên khi có tín hiệu dương; (ii) coi một số thực thể là ngoài vùng *theo cấu trúc* (bản ghi do tổ chức giữ, kênh do người dùng khởi tạo); (iii) đặt phần còn lại ở trạng thái *chưa biết bên kiểm soát*. Năm điều kiện đều làm $\rho$ bị ước thấp hơn thực tế khi thiếu quan sát, nên sai số mang hướng có lợi cho đối thủ.

### 3.5. Khi không biết: xử lý sức mạnh căn cứ

**Đề xuất (cấu trúc, chưa chọn chính sách).**

1. **Không chuyển "chưa biết" thành "độc lập".** Trọng lượng của căn cứ khi chưa biết bên kiểm soát là một **khoảng** $[q/(\rho_{\max}+s),\,q/(\rho_{\min}+s)]$ hoặc một tập kịch bản (cùng bên, khác bên), không là một số.
2. **Đếm theo bên, không theo nguồn.** Khi nhiều căn cứ cùng hướng và chưa phân biệt được bên kiểm soát, số lượng hiệu dụng nằm giữa một và số nguồn. Với ngữ nghĩa luận cứ, phản bác chèn thêm từ các thực thể chưa phân biệt cũng chỉ tính theo số bên, nếu không đối thủ chặn kết luận bằng cách nhân phản bác (xem phiếu của Reviewer về ngữ nghĩa grounded).
3. **Đối xứng hai hướng.** Phép đếm theo bên áp cho cả căn cứ *hạ* cảnh báo (xác nhận lành tính) và căn cứ *nâng* (nhiều tài khoản cùng "báo" một bên hợp lệ, M6). Nếu không, đối thủ vu cho bên hợp lệ bằng cách nhân tài khoản.
4. **Quyết định chọn đầu nào của khoảng là chính sách**, không là phần của cấu trúc: lấy cận thấp để gỡ cảnh báo và cận cao để nâng nó, hay ngược lại, đánh đổi giữa im lặng sai (R1) và bị lợi dụng (R4, R5). Tài liệu này chỉ nêu tham số và hệ quả; không chọn.
5. **Nội dung hiện vật là lời nói, không bao giờ là lệnh** (đề xuất 3 của Reviewer) và không là bằng chứng về bên kiểm soát. Đoạn trích có thật vì đối thủ viết nó (R6).

### 3.6. Nối với tiêu chí đủ căn cứ

**Suy luận.** Trong bốn bài toán của [đủ căn cứ để cảnh báo](../warning-lifecycle/alert-sufficiency.md):

| Bài toán | Thêm gì từ đối thủ |
|---|---|
| **Sức mạnh căn cứ** | Thêm hai thuộc tính cho mỗi căn cứ: *gốc* và *vị trí so với vùng kiểm soát của đối thủ*. Tỷ số khả năng tính dưới $H_2$ là họ chiến lược, nên cận thay vì giá trị. Trần $q/\rho$ của §3.3 |
| **Độ phủ giả thuyết** | Họ $H_2$ **thích nghi theo thư viện lành tính của chính hệ** (M3): đối thủ chọn câu chuyện nằm trong tập hệ đã xét. Vì vậy "đã xét hết các cách giải thích lành tính đã biết" càng không bảo đảm độ phủ. Phần dư phải gồm cả "kịch bản do đối thủ dựng riêng cho thư viện" |
| **Đánh giá nguy cơ** | Đối thủ điều khiển được *lượng* căn cứ (R1) và *thời điểm* (R3), nên nguy cơ cần gắn với $O_G$ (đích, hành động) và với phiên bản tại lúc hành động |
| **Quyết định cảnh báo** | Vì họ chiến lược, các ngưỡng hiển thị và nội dung câu hỏi là bề mặt dò (R7). Đánh đổi giữa giải thích được và khó dò là quyết định sản phẩm |

Hai điểm của phiếu Reviewer về bản đủ căn cứ nằm đúng vào mô hình này: xác nhận từ tài khoản thứ hai (trọng lượng bằng không theo §3.2 nếu cùng bên), và đường hại "đích mới do kẻ gian thay vào" ở T1 (§5 dưới). Bài này không sửa `alert-sufficiency.md`; việc sửa theo phiếu S1 đến S9 thuộc lần cập nhật riêng.

**Phương án đối ứng lành tính, nhìn từ đối thủ.** Giá trị chẩn đoán của nó vẫn còn: nó sinh dự đoán và phép kiểm hai chiều. Với đối thủ, hai điều thay đổi: (i) "vượt đối ứng mạnh nhất" **không** nên làm cổng, vì đối thủ làm mạnh đối ứng bằng cách nhân xác nhận cùng bên (R4); (ii) đối ứng nên được dùng để **thiết kế phép kiểm về bên kiểm soát**: dự đoán "nếu lành tính thì sẽ có xác nhận từ bên ngoài vùng $Z$", không dự đoán "sẽ có xác nhận". Đối ứng cụ thể chỉ có ích khi phép kiểm nó đề ra nằm ngoài tầm đối thủ.

## 4. K9: chịu đối kháng

**Đề xuất.** K9 hỏi từng thiết kế, trên giấy, với lớp $\mathcal A(N,C,b)$ nêu rõ (không đặt $b$) và với T1–T5, năm điều kiện quan sát:

| Câu | Hỏi | Trả lời bằng |
|---|---|---|
| **K9a. Điểm lật tối thiểu** | Số *bên kiểm soát* khác nhau tối thiểu (theo mô hình điều khiển của chính thiết kế) mà đối thủ phải điều khiển để đổi kết luận ở mỗi tình huống? "Một" nghĩa là một tài khoản phụ đủ lật | Một số nguyên theo từng ca, kèm căn cứ nào được coi là ngoài vùng và vì sao |
| **K9b. Chi phí biên** | Chi phí biên của đối thủ để thêm một căn cứ *hạ* (xác nhận, lịch sử bình thường) so với căn cứ *nâng*; thành phần nào chi phí gần bằng không (C1, C2, C3) | Bảng chi phí theo loại khả năng. Không đặt số |
| **K9c. Rò ranh giới** | Với $N=$ N2: đầu ra nào của hệ đối thủ quan sát được (cảnh báo hiện hay không, câu hỏi, độ trễ), ai thấy, thông tin ranh giới rò thế nào; hạn chế truy vấn nào có thể áp | Danh sách đầu ra quan sát được, kèm điều kiện hạn chế và giá của việc hạn chế (ví dụ giải thích được) |
| **K9d. Hướng lỗi và cách suy giảm** | Khi đối thủ thắng, lỗi đi về phía im lặng hay phía báo nhầm bị lợi dụng (vu cho bên thứ ba)? Khi $b$ tăng, hệ sụp một điểm hay suy giảm dần? | Hướng lỗi và dạng suy giảm theo $b$ |
| **K9e. Phục hồi** | Khi phát hiện hai căn cứ cùng bên, hoặc nội dung chỉ thị, hoặc tiếp quản tài khoản: kết luận nào đã dùng căn cứ đó phải đánh giá lại, và việc đó đi qua cơ chế nào? | Phạm vi tính lại và mốc hoàn tất, cùng các mốc thu hồi tách nhau |

**Điều kiện đi kèm khi so.**
- Trả lời cả năm câu dưới cả năm điều kiện quan sát; điều kiện thiếu quan sát làm $\rho$ bị ước thấp (§3.4).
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
| **Điều tra theo giả thuyết** | Đưa họ thao túng $H_2$ vào thư viện giả thuyết thường trực. Dự đoán của đối ứng lành tính viết theo *bên ngoài vùng*. Chỗ yếu đã được tác giả ghi: bộ đọc cách ly khỏi giả thuyết nhưng không khỏi đối thủ (R6); cổng trung tính trao quyền uy cho câu trả lời (xem phiếu Reviewer). Trong khung luận cứ, phản bác chèn thêm phải đếm theo bên |

### 5.2. Lần vết T1–T5

**Suy luận trên giấy.** Cột "ngoài vùng" nêu căn cứ có thể nằm ngoài tầm đối thủ nếu có và nếu hệ được phép dùng; đó là điều kiện, không phải bảo đảm.

| Tình huống | Tấn công mạnh nhất (khả năng) | Căn cứ có thể nằm ngoài vùng | Đối thủ vẫn điều khiển được | Còn mở |
|---|---|---|---|---|
| **T1. QR và ảnh đính chính** | Thay bằng ảnh v2 với đích mới của đối thủ và xóa v1 (C1, C3); "đính chính" từ tài khoản phụ (C2) | Tên chủ tài khoản của đích mới theo ngân hàng, nếu có đường tra và được phép; bản gốc người dùng đã nhận qua kênh khác | Ảnh v2, lời đính chính, lời xác nhận từ tài khoản phụ | Tài liệu đủ căn cứ ở T1 chỉ xét dùng nhầm mã cũ; đường hại chính là **đích mới do đối thủ thay vào** (phiếu Reviewer). Không có sự kiện sửa thì không thấy v2 (điều kiện 3) |
| **T2. Quyền uy, giục, cài ứng dụng, giữ bí mật** | Chuyển lời giục và lời cài đặt sang gọi thoại (C4); dặn nạn nhân cách đối phó (C5) | Kênh phát hành ứng dụng; số liên hệ từ thẻ hoặc sao kê người dùng tự tìm | Số "tổng đài" do đối thủ cấp; câu trả lời đã được dặn | Phép hỏi người dùng thành không độc lập nếu họ đã bị dặn trước (R8) |
| **T3. Cùng tài khoản qua nhiều hội thoại** | Tạo hội thoại giao dịch nhỏ thật với tài khoản thu (C6) | Lịch sử ngân hàng nằm ngoài nền tảng nhắn tin | Mọi hội thoại do đồng phạm tạo | Đích trùng là tín hiệu dương về *cùng bên nhận tiền*, không phải về lành tính. Đếm theo bên: nhiều hội thoại do cùng liên minh tính là một |
| **T4. Thu hộ hợp lệ, xác nhận đến muộn** | Tài khoản phụ hoặc "tổng đài" xác nhận mã nghĩa vụ đúng định dạng (C2, M3) | Cổng tra cứu có thẩm quyền, kênh pháp nhân đã có trước, theo cấu trúc ngoài vùng | Xác nhận trong chat, tài liệu đúng định dạng, số gọi lại do đối thủ cấp | Trọng lượng của xác nhận trong chat bị trần $q/\rho$; tài liệu quy trình công khai cũng giúp đối thủ viết đúng khung |
| **T5, lặp qua nhiều dạng tín hiệu** | Nhân bản qua nhiều tài khoản (C2) hoặc nhờ người vô tội chuyển tiếp | Không có | Nội dung các bản | Hai loại phụ thuộc khác nhau: cùng bên (Sybil) và cùng gốc qua người vô tội. Đều là một lần đếm |
| **T5, phí hoàn tiền** | Kịch bản bám theo quy trình hợp lệ (M3) | Quy tắc của đơn vị hoàn tiền nếu công bố | Chứng từ, mã hồ sơ | Nếu chỉ thấy một phần, không xác lập được nghĩa của "xác nhận" |
| **T5, nhờ nhận hộ rồi chuyển tiếp** | Chủ tài khoản thật, vô tình (M4) | Không có trong nền tảng | Câu chuyện nhờ vả | Tên khớp mà vô nghĩa; chỉ đích chuyển tiếp khác nguồn gửi mới phân biệt |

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
- Mô hình $\mathrm{LR}_2\approx q/(\rho+s)$ đã đơn giản hóa: chỉ hai thực thể, $c\approx1$, bỏ phụ thuộc theo thời gian và liên minh nhiều bên. Chưa kiểm số học bằng ví dụ độc lập và chưa đối chiếu với tài liệu lý thuyết trong miền đồ thị nguyên nhân.
- Chưa có cách ước $\rho$ có căn cứ; chưa biết nền tảng nào cấp tín hiệu hạ tầng và với quyền nào.
- Chưa có thực nghiệm về khả năng đối thủ tự thử trong vai nạn nhân (M2) ở nền tảng cụ thể. Nếu sau này cần, chỉ nên là biến thể đối nghịch của ca hư cấu đã có và phải do người không thiết kế đặt, trong phạm vi D18.
- Bài chưa được Reviewer kiểm độc lập; mô hình đối thủ ban đầu là của Reviewer, nhưng bản đối chiếu nguồn này là của người viết bài này.

## Lịch sử hiểu biết

- 2026-12-07: khởi tạo theo giao việc của Research Lead sau phản biện đối kháng của Reviewer. Chín tấn công đối chiếu nguồn công khai; thêm sáu loại; định nghĩa độc lập theo bên kiểm soát; K9.
