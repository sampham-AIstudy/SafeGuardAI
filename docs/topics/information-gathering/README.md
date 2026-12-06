# Safeguard được thu thập thêm thông tin gì, từ đâu, với quyền nào?

Tóm tắt: **Khuyến nghị (đề xuất): chưa cần thực nghiệm.** Tài liệu đủ để chọn thứ tự ưu tiên: dùng trước những gì không đưa dữ liệu người dùng ra ngoài (danh sách tải về kiểm cục bộ, đối chiếu giữa các dữ kiện trong hội thoại, hỏi lại người dùng); coi tra cứu ngoài như một hiện vật có nguồn, thời điểm và trạng thái riêng; không để “không có trong danh sách” nghĩa là an toàn. Tra cứu ngoài chỉ phủ phần lừa đảo có đường dẫn hoặc tài khoản đã biết, và danh sách thường đến muộn. Chưa gọi dịch vụ nào, chưa đo gì. Quyền thu thập vẫn theo [ASM-001](#asm-001--không-mặc-định-hệ-thống-có-quyền-làm-mọi-việc-thu-thập-mà-nó-có-khả-năng-làm).
Bí danh: information gathering, active retrieval, external lookup, kiểm tra đường dẫn, link check, tra cứu, Safe Browsing, URLhaus, PhishTank, RDAP, WHOIS, tuổi tên miền, tra cứu tài khoản, thu thap thong tin
Rà soát lần cuối: 2026-12-06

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

## Lịch sử hiểu biết

- 2026-12-04: khởi tạo.
- 2026-12-06: khảo sát nguồn tra cứu đường dẫn, tên miền, tài khoản và độ trễ danh sách; ghi giá trị, rủi ro và khuyến nghị chưa cần thực nghiệm ([nguồn](../../sources/url-and-domain-reputation-sources.md)).
