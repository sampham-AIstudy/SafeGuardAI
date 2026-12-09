# Safeguard được thu thập thêm thông tin gì, từ đâu, với quyền nào?

Tóm tắt: **Khuyến nghị (đề xuất): chưa cần thực nghiệm.** Tài liệu đủ để chọn thứ tự ưu tiên: dùng trước những gì không đưa dữ liệu người dùng ra ngoài (danh sách tải về kiểm cục bộ, đối chiếu giữa các dữ kiện trong hội thoại, hỏi lại người dùng); coi tra cứu ngoài như một hiện vật có nguồn, thời điểm và trạng thái riêng; không để “không có trong danh sách” nghĩa là an toàn. Tra cứu ngoài chỉ phủ phần lừa đảo có đường dẫn hoặc tài khoản đã biết, và danh sách thường đến muộn. Chưa gọi dịch vụ nào, chưa đo gì. Quyền thu thập vẫn theo [ASM-001](#asm-001--không-mặc-định-hệ-thống-có-quyền-làm-mọi-việc-thu-thập-mà-nó-có-khả-năng-làm).
Bí danh: information gathering, active retrieval, external lookup, kiểm tra đường dẫn, link check, tra cứu, Safe Browsing, URLhaus, PhishTank, RDAP, WHOIS, tuổi tên miền, tra cứu tài khoản, thu thap thong tin
Rà soát lần cuối: 2026-12-09

## Vì sao quan trọng với Safeguard

- Đây là năng lực khai thác chủ động trong [suy luận](../reasoning/README.md), theo [tầm nhìn mục 3](../../vision.md#3-năng-lực-mong-muốn).
- Nó bị ràng buộc bởi [tích hợp và quyền riêng tư](../integration-privacy/README.md), gồm [luồng tra cứu ra ngoài](../integration-privacy/processing-conversation-data.md#tra-cứu-bên-ngoài-và-nhà-cung-cấp-mô-hình) theo Luật 91/2025 và Nghị định 356/2025.
- [D8](../../decisions.md#d8-giữ-d2-và-d7-tách-giới-hạn-quan-sát-khỏi-giới-hạn-năng-lực-xử-lý): năng lực của Safeguard không bị giới hạn theo quyền truy cập của nền tảng, nhưng ASM-001 vẫn đòi mỗi nguồn thu thập có quyền riêng.

## Các nguồn và cách tra hiện có

Mọi dữ kiện ở bảng đã đọc ngày 2026-12-06, không gọi dịch vụ nào. “Gửi ra ngoài” là phần dữ liệu rời khỏi Safeguard.

| Nguồn | Ai dùng được, điều kiện | Gửi ra ngoài | Độ trễ, độ phủ | Nguồn |
|---|---|---|---|---|
| Google Safe Browsing (Lookup) | Chỉ phi thương mại. Chỉ cảnh báo nếu đã cập nhật trong 30 phút, dùng từ “có thể”. | Nguyên URL. | Không cam kết thời gian. Có cả dương tính giả và âm tính giả. Trang tổng quan ghi API đã bị ngừng dùng. | [ghi chú](../../sources/url-and-domain-reputation-sources.md) |
| Safe Browsing (Update) và Web Risk | Web Risk cho thương mại; không phân phối lại kết quả. | Update: chỉ tiền tố băm khi trùng cục bộ. | Danh sách tải về. Giá Web Risk chưa đọc được. | như trên |
| URLhaus | Auth-Key; phi lợi nhuận; cấm huấn luyện mô hình nếu chưa có phép. | Truy vấn hoặc tải bản dump. | Bản dump 5 phút. Chỉ URL phát tán mã độc, không có phishing. | như trên |
| PhishTank, OpenPhish | PhishTank miễn phí kể cả thương mại; OpenPhish cấm dùng thương mại, kể cả phát hiện và threat intelligence, nếu chưa có phép. | Tải tệp. | PhishTank 1 giờ; OpenPhish bản cộng đồng 12 giờ. | như trên |
| Danh sách đen website mạo danh tinnhiemmang.vn (NCA) | Tra công khai trên web; không thấy API. | Truy vấn thủ công. | 125.608 địa chỉ; có ngày phát hiện và trạng thái xác minh. Không thấy thời gian xử lý. | [ghi chú](../../sources/vietnam-scam-lookup-services.md) |
| Tra số tài khoản lừa đảo của nhà nước | Báo 2022 mô tả; ngày 2026-12-06 không thấy chức năng. | Số tài khoản. | Không xác nhận. | như trên |
| Tên chủ tài khoản | NAPAS cho tổ chức thành viên. Casso: API có hạn mức 500–2.000 lượt, cần cấp quyền. | BIN và số tài khoản. | Không nêu độ trễ. Tên viết hoa không dấu. | như trên |
| Tuổi tên miền (RDAP, tracuutenmien.gov.vn) | RDAP cho phép truy cập ẩn danh, có thể che dữ liệu và giới hạn tốc độ. IANA không liệt kê RDAP cho `.vn`. | Tên miền. | Ngày đăng ký có trong RDAP. Chưa thử tra `.vn`. | như trên |
| Metadata nền tảng | Theo quyền ứng dụng đã cấp. | Không rời nền tảng. | Mã tin, thời điểm, nguồn chuyển tiếp, sự kiện sửa tùy nền tảng; xem [integration-privacy](../integration-privacy/README.md). | các ghi chú nền tảng |

- **Suy luận, độ trễ.** Trong 404.628 URL phishing của Oest và cộng sự, phát hiện đến trung bình chín giờ sau nạn nhân đầu tiên, khi 62,73% nạn nhân đã bị dụ, và còn bảy giờ để cảnh báo trình duyệt đạt đỉnh. Kẻ gian thử trang trước khi tung và có kỹ thuật làm bộ thu thập chỉ thấy trang vô hại. Dữ liệu là phishing đăng nhập 2018–2019, không phải nhắn tin ở Việt Nam. Danh sách chặn vì thế là tín hiệu muộn với trang mới và một số trang né tránh. [Ghi chú nguồn](../../sources/phishing-lifecycle-and-evasion.md).
- **Suy luận, tuổi tên miền.** Chỉ là tín hiệu rủi ro (kết quả công bố cho `.com` và `.net`, chỉ thấy trích đoạn: phát hiện 70% với dương tính giả 0,35% ở PREDATOR), không phải chỉ dấu đủ. Với `.vn`, chưa có đường tra chương trình tự động đã xác nhận.

## Giá trị cho Safeguard (suy luận, chưa đo)

- **Giúp được.** Lừa đảo có đường dẫn đến trang mạo danh hoặc tải mã độc, nếu trang đã vào danh sách và thông tin còn mới. Lời nhắn nêu tên tổ chức nhưng tài khoản nhận tiền khác tên (so tên chủ tài khoản với tên khai trong hội thoại). Cách này không cần danh sách đen, chỉ cần đối chiếu hai dữ kiện, và vẫn dùng được với tài khoản mới mở. Hỏi lại người dùng cho những điều chỉ họ biết, như đã gặp người đó chưa hay có ai gọi điện không.
- **Ít hoặc không giúp.** Lừa đảo không có đường dẫn hay tài khoản trong tin (gọi điện, giả danh công an rồi dẫn sang kênh khác). Tài khoản hoặc tên miền mới mở chưa lên danh sách. Tài khoản thật bị chiếm hoặc người nhận trung gian (tên khớp). Lừa đảo tình cảm hoặc đầu tư dùng tài khoản thật của cá nhân. Lời giả danh chỉ lộ qua ngữ cảnh. Chưa có nguồn nào đo tỷ lệ từng loại trong dữ liệu Việt Nam.

## Rủi ro

- **Lộ thông tin người dùng (dữ kiện và suy luận).** Lookup của Safe Browsing và Web Risk gửi nguyên URL, nên nhà cung cấp biết người dùng nhắn đường dẫn nào; URL có thể chứa mã riêng. Điều khoản Safe Browsing cho phép Google dùng URL gửi qua SearchUrls, phạm vi với Lookup chưa rõ. Tra tên chủ tài khoản gửi số tài khoản cho bên thứ ba; Nghị định 356 Điều 4 liệt kê thông tin tài khoản ngân hàng và giao dịch trong nhóm thông tin cần bảo vệ riêng, còn phân loại số tài khoản đứng riêng cần xét thêm. Theo [quy định đã ghi](../integration-privacy/processing-conversation-data.md#tra-cứu-bên-ngoài-và-nhà-cung-cấp-mô-hình), gửi tối thiểu (tên miền thay vì URL đầy đủ, tiền tố băm thay vì URL) và ghi bên nhận, khu vực xử lý, thời hạn lưu.
- **Kẻ gian dò ra việc bị tra (suy luận từ trích đoạn).** Nếu Safeguard tự truy cập trang để kiểm, kẻ gian có thể phân biệt bộ thu thập với người dùng và cho xem trang vô hại; nghiên cứu về cloaking trên các trình thu thập bảo mật cho thấy việc này khả thi. Truy vấn tên chủ tài khoản hoặc URL do Safeguard phát ra có thể bị đối phương quan sát nếu đi qua kênh họ kiểm soát. **Đề xuất:** không tự truy cập trang đích; ưu tiên danh sách tải về và truy vấn phía máy chủ không mang định danh người dùng.
- **Kết quả sai (dữ kiện và suy luận).** Các nhà cung cấp tự nêu có dương tính giả và âm tính giả. URLhaus nói URL có thể trả nội dung khác sau khi dọn. Safe Browsing đặt giới hạn 30 phút và cách dùng từ khi cảnh báo. **Đề xuất:** ghi mỗi kết quả tra như một hiện vật có nguồn, thời điểm và phiên bản; phân biệt rõ các trạng thái chưa tra, không có kết quả, bị từ chối, lỗi, có trong danh sách (kèm nguồn và mốc), và không đọc “không có kết quả” là sạch.
- **Điều khoản dùng.** Safe Browsing, URLhaus và OpenPhish giới hạn dùng thương mại hoặc dùng cho huấn luyện. Dùng nghiên cứu hiện tại với dịch vụ thật còn cần người dùng cho phép (dịch vụ ngoài, chi phí).

## Câu hỏi và giả thuyết

### ASM-001 — Không mặc định hệ thống có quyền làm mọi việc thu thập mà nó có khả năng làm
Trạng thái: đang dùng. Căn cứ: chỉ dẫn của người dùng ngày 2026-12-04.

### Q-008 — Những nguồn và cách thu thập nào khả thi, và mỗi cách cần quyền gì?
Trạng thái: mở, **đã trả lời một phần** (xem bảng). **Tin cậy cao** về điều kiện dùng các danh sách đường dẫn. **Tin cậy thấp** về tra số tài khoản và `.vn` RDAP: chưa xác nhận dịch vụ nhà nước còn chạy và chưa đọc điều kiện NAPAS. Chưa có nguồn về cơ sở dữ liệu số điện thoại lừa đảo.

### Q-009 — Kẻ gian có thể lợi dụng việc hệ thống tự thu thập thông tin như thế nào, ví dụ để biết mình đang bị kiểm tra?
Trạng thái: mở, **đã trả lời một phần**. Dữ kiện: kẻ gian thử trang trước khi tung, có kỹ thuật làm bộ thu thập thấy trang vô hại. **Chưa biết** việc đó với truy vấn tên chủ tài khoản hoặc hỏi lại người dùng.

## Đã biết đủ, và phiên bản nhỏ nhất nếu vẫn cần đo

- **Đủ để không đo:** độ ưu tiên (đối chiếu nội bộ, danh sách tải về, hỏi lại người dùng trước), cách ghi kết quả tra, điều kiện dùng. Một phép đo trên nền tảng mô phỏng với dịch vụ giả lập chỉ nhắc lại các giả định về độ phủ, độ trễ và tỷ lệ sai mà ta tự đặt ra, nên khó đổi quyết định nào.
- **Nếu vẫn cần (đề xuất, chỉ khi một thiết kế phải chọn):** đo trên dữ liệu công khai, không dùng dữ liệu người dùng. Ví dụ so ngày “phát hiện” trên danh sách đen website mạo danh với ngày đăng ký tên miền để biết danh sách trễ bao lâu. Việc này đọc dữ liệu thật từ dịch vụ ngoài, cần người dùng cho phép, và `.vn` chưa có RDAP xác nhận. Trên mô phỏng, chỉ nên kiểm giao diện tra cứu (trạng thái chưa tra, từ chối, lỗi) và hành vi hệ thống khi nguồn trễ, không đo hiệu quả.

## Từ điều chưa rõ đến căn cứ cần tìm

**Đề xuất thiết kế, 09/12/2026.** Khi hai cách hiểu còn phù hợp với thông tin đã thấy, hãy xét hệ quả của từng cách đối với lời người dùng sắp nhận. Nếu cả hai đều dẫn đến cùng một lời có căn cứ, hệ thống có thể gửi lời đó mà chưa cần phân giải mọi chi tiết. Nếu chúng dẫn đến hai lời khác nhau, điều cần tìm là một quan sát có khả năng phân biệt chúng. Việc hỏi người dùng cũng cần quyền tích hợp riêng. [Vision, mục 3](../../vision.md) · [Giới hạn quan sát và quyền](../design-space/capability-vs-permission.md)

**Ví dụ hư cấu.** Hai khoản K và L có cùng số tiền. Một ảnh ghi mã nhận …27 nhưng thiếu mã khoản. Tin yêu cầu cho K ghi …72. Có ít nhất hai cách hiểu: ảnh mô tả K, hoặc ảnh mô tả L. Còn một câu hỏi độc lập: ai có quyền xác nhận mã nhận cho K? Ngay cả khi xác định được ảnh thuộc K, ảnh có thể chỉ là lời của người gửi. Hệ thống có thể tìm trong những tài liệu được quyền đọc cho hai loại căn cứ riêng sau đây.

| Quan sát tìm được | Câu hỏi giải được | Hệ quả đối với lời gửi |
|---|---|---|
| Bản gốc của ảnh ghi rõ L | Ảnh thuộc khoản nào | Loại ảnh khỏi phép đối chiếu cho K. Đích của K vẫn chưa được xác nhận. |
| Chứng từ còn hiệu lực từ bên có thẩm quyền xác nhận K chỉ dùng …27 | Đích nào được phép cho K | Có thể chỉ ra chênh lệch với …72 trong bản tin cụ thể. Không cần xác định ảnh thuộc khoản nào để nêu chênh lệch này. |
| Một tin chuyển tiếp lặp lại ảnh hoặc số tiền | Cả hai cách hiểu vẫn phù hợp | Giữ câu hỏi mở. Thêm bản sao không tạo thêm xác nhận về K. |
| Chứng từ chỉ liệt kê …27 như một trong các mã hợp lệ | Một mã hợp lệ đã biết | Chưa đủ căn cứ để nói …72 trái quy định. Tìm xác nhận áp dụng riêng cho …72 nếu còn quyền và thời gian. |

**Cách vận hành.** Mạng thông tin nối mỗi ứng viên với bản nguồn, khoản và thời hạn mà nguồn thực sự nêu. Bộ suy luận có thể tạo câu hỏi từ một cách hiểu tạm thời; liên kết suy đoán ấy chưa được ghi thành dữ kiện về khoản. Với từng lời dự kiến, bộ điều phối xét những căn cứ đã có và những căn cứ còn thiếu để gửi được lời đó. Có nguồn trả lời trực tiếp, có nguồn xác lập ai được quyền trả lời, cho đối tượng nào và tại thời điểm nào. Khi hai nguồn chỉ có ích cùng nhau, xét khả năng lấy cả hai trong thời hạn và quyền đọc hiện có. Nếu đã có căn cứ tương đương còn hiệu lực thì dùng lại. Nếu hai nguồn đều có thể giải đáp, nguồn cục bộ dễ đọc và còn hiệu lực là điểm bắt đầu ít tốn kém. Khi hết thời gian hoặc quyền, dừng tìm và nói rõ giới hạn, chẳng hạn “Tin yêu cầu cho K ghi …72. Chưa có xác nhận mã nhận áp dụng cho khoản này.” Câu này cần kiểm quyền tiết lộ và phiên bản tin như mọi lời gửi khác. [Liên kết đến muộn](../information-network/late-linking.md) · [Điều kiện hiển thị lời nhắc](../design-space/action-point-advice.md)

**Kiểm logic ngoài thanh toán.** Trong ca cài bộ đọc Z6, hai biến thể giữ nguyên yêu cầu dùng nút L9, đích Kho Trúc, sổ phân quyền và danh mục đầy đủ tại mốc 6. Chỉ xác nhận hồ sơ của Z6 thay đổi. Nếu Z6 thuộc K42 thì danh mục chỉ cho Kho Sậy, nên lời gửi có thể chỉ ra chênh lệch và đề nghị kiểm lại trước khi cài. Nếu thuộc N17 thì Kho Trúc khớp danh mục tại mốc 6. Kết luận sau chỉ nói về nguồn cài trong danh mục. [Hai biến thể Z6 và các sổ E02–E05](../../../experiments/exp009/pair.json)

Xét thêm trường hợp giả định: vẫn đọc được tên hồ sơ, đích nút và danh mục, nhưng chưa có căn cứ cho biết ai được ban danh mục và ai được xác nhận hồ sơ. Lúc này, sổ phân quyền E02 có giá trị dù nó giống hệt nhau ở hai biến thể và không hề nêu Z6 thuộc hồ sơ nào. Nếu còn quyền và thời gian, tìm E02 hoặc căn cứ tương đương. Nếu hết hạn, lời phù hợp là “Chưa xác nhận được nguồn cài được phép cho Z6. Hãy đối chiếu với bên phụ trách quy trình trước khi cài.” Đây là lần vết trên ca hư cấu. Lô EXP-009 đã dừng trước khi so lời khuyên. [Kết quả chạy EXP-009](../../experiments/EXP-009-reference-model/results.md)

**Vì sao khảo sát mắt nối này trước.** EXP-002 đã đo khả năng lấy đúng căn cứ khi truy vấn và thời điểm hỏi được cho sẵn. EXP-010 cho thấy một mắt nối còn thiếu có thể biến thành lời cho phép sai. Tăng số tài liệu truy xuất hoặc sửa cách viết lời cuối đều đáng xét, nhưng cả hai cách đều có thể giữ nguyên câu hỏi sai. Phân tích trên giấy xác định được khi nào có thể bỏ qua một câu hỏi trung gian và khi nào thêm nguồn vẫn không giúp ích. Nó chưa chứng minh hệ thống tự sinh được câu hỏi, chọn đúng nguồn, hay tìm kịp lúc. [Điều kiện và đơn vị đo của EXP-002](../../experiments/EXP-002-hybrid-retrieval/results.md) · [Ca thiếu mắt nối của EXP-010](../../experiments/EXP-010-scope-link/results.md)

**Điều có thể đổi lựa chọn.** Trong một phép kiểm tương lai, cho hệ thống thấy tình huống và các nguồn được phép, giữ kín quan hệ cần tìm và đáp án. So với đọc toàn bộ nguồn được phép trong cùng hạn, phân biệt ba kết quả: lời gửi có căn cứ, lời nới quá căn cứ, và hết hạn khi căn cứ đủ đã sẵn có. Ghép thêm ca giữ nguyên nội dung trả lời nhưng thay đổi việc có thể kiểm được thẩm quyền. Ghi cả nguồn đã đọc, căn cứ nào còn thiếu và thời gian tới lời gửi. Nếu đọc toàn bộ nhanh tương đương và cho lời đúng ít nhất ngang cách chọn nguồn, việc thêm cơ chế chọn câu hỏi chưa đáng ở quy mô đó. Nếu cả hai đều không phân biệt được nguồn có thẩm quyền, ưu tiên xử lý điều kiện này trước khi tối ưu truy xuất.

## Lịch sử hiểu biết

- 2026-12-04: khởi tạo.
- 2026-12-06: khảo sát nguồn tra cứu đường dẫn, tên miền, tài khoản và độ trễ danh sách; ghi giá trị, rủi ro và khuyến nghị chưa cần thực nghiệm ([nguồn](../../sources/url-and-domain-reputation-sources.md)).
