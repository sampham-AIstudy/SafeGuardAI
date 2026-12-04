# Safeguard nhận dữ liệu từ nền tảng nhắn tin thế nào, với ràng buộc bảo mật và riêng tư nào?

Tóm tắt: **Quyết định (D2).** Safeguard vận hành phía máy chủ. **Dữ kiện.** API công khai đã khảo sát cung cấp nội dung của các chat có bot, tài khoản doanh nghiệp hoặc ứng dụng được cấp quyền. Phạm vi dữ liệu, sự kiện sửa hoặc xóa và quyền gửi tin thay đổi theo từng luồng. **Suy luận.** Với chat cá nhân có mã hóa đầu cuối (E2EE), hướng phía máy chủ phụ thuộc vào dữ liệu bên tham gia chủ động chia sẻ hoặc tín hiệu nhà vận hành được phép cung cấp. Q-010 đã có câu trả lời một phần dựa trên tài liệu chính thức. Phạm vi triển khai, độ trễ thực tế và khả năng cập nhật cảnh báo còn mở.
Bí danh: integration, platform connector, privacy, encryption, E2EE, mã hóa đầu cuối, server-side, tích hợp, quyền riêng tư, tich hop
Rà soát lần cuối: 2026-12-04

## Vì sao quan trọng với Safeguard

- Phần này đặt ra ngân sách độ trễ, tài nguyên và quyền truy cập cho mọi phần khác.
- Đây là một trong ba vấn đề gốc.

## Phân tích cho D2

- **Lựa chọn:** người dùng chọn mô hình vận hành phía máy chủ.
- **Phương án không nghiên cứu:**
  - Chạy trên thiết bị (on-device).
  - Lai (hybrid).
  Lý do: hai phương án này thêm ràng buộc về tài nguyên và môi trường thực thi mà mục tiêu nghiên cứu hiện tại không cần.
- **Hệ quả:** các câu hỏi về quyền truy cập dữ liệu, mã hóa và riêng tư chuyển thành câu hỏi về điều nền tảng cho phép gửi lên máy chủ và với sự đồng ý nào.
- **Căn cứ:** câu trả lời của người dùng ngày 2026-12-04.

## Phân tích cho D7

- **Bối cảnh.** Kết quả Q-010 dưới đây cho thấy có ba con đường tích hợp phía máy chủ:
  - (a) qua chính nhà vận hành nền tảng;
  - (b) qua bot hoặc tài khoản doanh nghiệp;
  - (c) qua nội dung người dùng tự chuyển tiếp hoặc báo cáo.
  Chỉ (a) có thể chạm tới chat cá nhân. Tuy nhiên chưa có căn cứ công khai rằng nền tảng cấp quyền này cho bên thứ ba.
- **Lựa chọn của người dùng:** hướng tới (a). Trong nghiên cứu, nhóm dùng một nền tảng nhắn tin mô phỏng do nhóm kiểm soát để không phụ thuộc vào quyền của nền tảng thực tế.
- **Hệ quả:**
  - Các giới hạn trong mục "Hiểu biết hiện tại" là **tham khảo về nền tảng thực tế**, không phải ràng buộc mặc định của Safeguard. Ví dụ: chỉ thấy một phần chat, thiếu sự kiện sửa hoặc xóa, cửa sổ gửi giới hạn.
  - Các giới hạn này vẫn có giá trị làm *kịch bản* để cấu hình trong môi trường mô phỏng, xem [nền tảng mô phỏng](../simulated-platform/README.md).

## Hiểu biết hiện tại

> Mục này mô tả các nền tảng thực tế qua API công khai. Theo D7, đây là tham khảo, không phải ràng buộc mặc định.

- **Dữ kiện.** Phạm vi chat là đơn vị xét đầu tiên: chat có bot, hộp thư doanh nghiệp, nhóm do doanh nghiệp quản lý, tập chat do chủ tài khoản cấp quyền, hoặc một phần nội dung do người dùng gửi. Định danh có thể chỉ có nghĩa trong phạm vi một Page, OA hay tài khoản doanh nghiệp. Webhook có thể mang nội dung trực tiếp hoặc cho mã/URL để lấy đính kèm bằng quyền riêng và trong thời hạn nhất định. [Telegram](../../sources/telegram-bot-api.md), [Messenger Platform](../../sources/meta-messenger-platform.md), [WhatsApp](../../sources/meta-whatsapp-business-platform.md), [Zalo OA](../../sources/zalo-oa-openapi.md).
- **Dữ kiện.** Có ít nhất ba khả năng độc lập: nhận tin mới, nhận bản sửa và nhận thông báo xóa. Telegram công bố xóa tin cho kết nối Business; danh mục Bot API chung có sự kiện sửa nhưng thiếu sự kiện xóa tin thông thường. Messenger Page có sự kiện sửa. **Chưa biết** độ phủ sự kiện thu hồi trên Messenger Page, sửa hoặc thu hồi WhatsApp Cloud API 1:1 và Zalo OA/GMF. [Telegram](../../sources/telegram-bot-api.md), [Messenger Platform](../../sources/meta-messenger-platform.md), [WhatsApp](../../sources/meta-whatsapp-business-platform.md), [Zalo OA](../../sources/zalo-oa-openapi.md).
- **Suy luận.** Cần ghi riêng quyền của ứng dụng và chủ tài khoản, thao tác của người dùng làm mở quyền tương tác, và căn cứ cho việc xử lý hoặc lưu dữ liệu của người tham gia. Ví dụ, Page cấp token và người dùng bắt đầu chat giải quyết hai điều kiện kỹ thuật khác nhau. Phạm vi đồng ý xử lý cho mục đích đánh giá nguy cơ vẫn cần làm rõ ở Q-011. [Messenger Platform](../../sources/meta-messenger-platform.md), [WhatsApp](../../sources/meta-whatsapp-business-platform.md), [Zalo OA](../../sources/zalo-oa-openapi.md).

### So sánh các mô hình tích hợp

Trong bảng, chi tiết API là **Dữ kiện** theo tài liệu công khai đọc ngày 2026-12-04. Cột phản hồi mô tả đường gửi được công bố và điều kiện của nó. Việc dùng đường gửi đó cho vòng đời cảnh báo Safeguard là **Suy luận** cần kiểm tra. Thời hạn nhận hoặc gửi là giới hạn vận hành. Độ trễ từ phát sinh sự kiện tới lúc người nhận thấy cảnh báo chưa được đo.

| Mô hình và điều kiện truy cập | Chat, metadata và đính kèm nhìn thấy | Sửa hoặc xóa | Đường phản hồi và ràng buộc thời gian | Căn cứ |
|---|---|---|---|---|
| **Bot tham gia chat: Telegram Bot API.** Người dùng tương tác với bot hoặc bot được đưa vào nhóm/kênh. Chế độ riêng tư, vai trò bot và loại chat quyết định phạm vi nhận. | Chat riêng với bot, kênh có bot và phần chat nhóm được phép. Có mã chat/tin/người gửi khi có, thời điểm, nội dung và mã tệp. | Có bản sửa cho tin bot đã biết; không thấy sự kiện xóa tin thường trong danh mục Update. | Webhook hoặc long polling; update chưa nhận lưu tối đa 24 giờ. Có thể gửi vào chat được phép với danh tính bot. | [Telegram](../../sources/telegram-bot-api.md) |
| **Bot được chủ tài khoản ủy quyền: Telegram Chat Access Mode.** Chủ tài khoản chọn chat và quyền, có thể tạm dừng hoặc ngắt. | Các chat thuộc kết nối được cấp quyền, với mã kết nối và các trường tin nhắn tương ứng. | Có sự kiện tin đến, bản sửa và mã các tin đã xóa trong kết nối. | Nhận qua Bot API. Với `can_reply`, gửi/sửa tin thay mặt tài khoản trong chat riêng có tin đến trong 24 giờ qua. | [Telegram](../../sources/telegram-bot-api.md) |
| **Hộp thư Facebook Page: Messenger Platform.** Page cài ứng dụng, đăng ký webhook và cấp quyền, có bước duyệt khi dùng công khai. Người dùng khởi tạo luồng chuẩn. | Chat giữa người dùng và Page. Có PSID, mã tin, thời điểm, văn bản, URL đính kèm. Có API đọc chi tiết tin gần đây trong chat Page được cấp quyền. | Có `message_edits` với mã tin và số lần sửa. **Chưa biết** độ phủ thu hồi. | Webhook theo thời gian thực theo mô tả của Meta. Send API gửi với danh tính Page. Cửa sổ chuẩn thường là 24 giờ, ngoại lệ có điều kiện riêng. | [Messenger Platform](../../sources/meta-messenger-platform.md) |
| **Số doanh nghiệp và nhóm riêng: WhatsApp Cloud API.** Ứng dụng được cấp quyền trên tài khoản doanh nghiệp. Groups API dành cho OBA và người dùng vào qua lời mời. | Tin tới số doanh nghiệp hoặc nhóm được hỗ trợ. Có mã tin, BSUID, thời điểm, nội dung, mã media có thể tải bằng token và trạng thái giao tin đi. Có luồng đồng bộ lịch sử riêng nếu doanh nghiệp chấp thuận khi được đối tác đưa từ Business app lên Cloud API. | **Chưa biết** độ phủ sửa/thu hồi 1:1. Groups API ghi sửa và xóa tin là hành động không hỗ trợ. | Webhook có thử giao lại tối đa 7 ngày. Chat 1:1 có cửa sổ phục vụ 24 giờ cho tin tự do, sau đó cần mẫu được duyệt. Gửi tin nhóm qua API nhóm. Tuân thủ opt-in khi doanh nghiệp liên hệ. | [WhatsApp](../../sources/meta-whatsapp-business-platform.md) |
| **Hộp thư chính thức và nhóm quản lý: Zalo OA.** OA liên kết ứng dụng và cấp quyền. Gửi Tin Tư vấn cần tương tác đủ điều kiện, người dùng chưa chặn OA. | Chat với OA và nhóm GMF tương ứng. Webhook có mã người gửi, đích và tin, thời điểm gửi request, văn bản và thông tin tệp theo loại, cùng sự kiện tin OA gửi ra. | **Chưa biết** độ phủ sửa/thu hồi của OA/GMF. GMF có API lấy các tin gần nhất. | Webhook HTTP, OpenAPI gửi Tin Tư vấn trong 7 ngày từ tương tác cuối đủ điều kiện. GMF có đường gửi riêng. API có giới hạn tốc độ theo phút. | [Zalo OA](../../sources/zalo-oa-openapi.md) |
| **Dịch vụ nội bộ của nhà vận hành.** Quyền do nền tảng quyết định theo mục đích và từng luồng. | Ví dụ Messenger xử lý metadata gửi/giao tin. Luồng báo cáo đưa nội dung người nhận cung cấp vào hệ thống kiểm duyệt. **Chưa biết** trường nào một đối tác được cấp và phạm vi dữ liệu cho mục đích Safeguard. | Trường hợp công bố có lịch sử tin đã sửa trong báo cáo Messenger. **Chưa biết** có thể lấy dòng sự kiện sửa, xóa tổng quát theo thỏa thuận hay không. | WhatsApp có thể hiển thị giao diện an toàn trong sản phẩm. **Chưa biết** điểm gắn cảnh báo và ngân sách độ trễ mà nền tảng có thể cấp cho đối tác. | [Nguồn E2EE và an toàn](../../sources/messaging-e2ee-safety.md) |
| **Chuyển tiếp do người dùng chọn.** Người dùng chủ động gửi sang chat hỗ trợ nếu ứng dụng cho phép. Secret Chats trên Telegram chặn chuyển tiếp. | Tin/đính kèm được chọn. Telegram có thể kèm metadata nguồn. WhatsApp có nhãn chuyển tiếp trong giao diện. **Suy luận.** Phạm vi ngữ cảnh và độ tin cậy của dòng thời gian gốc thay đổi theo phần được chuyển. | **Suy luận.** Bên nhận có bản sao; tài liệu chuyển tiếp đã đọc chưa cung cấp kênh đồng bộ các lần sửa hoặc xóa bản gốc. | **Suy luận.** Phản hồi qua chat hỗ trợ đã nhận bản sao, theo quyền của chat đó. Độ trễ có thêm thời gian người dùng nhận ra và tự gửi. | [Telegram](../../sources/telegram-bot-api.md), [WhatsApp và Signal](../../sources/messaging-e2ee-safety.md) |

### Mã hóa đầu cuối đặt ranh giới ở đâu?

- **Dữ kiện.** E2EE bảo vệ nội dung tin giữa các đầu được cấp khóa. Meta triển khai E2EE mặc định cho chat riêng và cuộc gọi cá nhân trên Messenger. Phạm vi metadata mà máy chủ thấy phụ thuộc giao thức: Meta công bố xử lý thời điểm gửi/giao tin, còn Sealed Sender của Signal giảm khả năng máy chủ thấy danh tính người gửi. Telegram phân biệt Cloud Chats và Secret Chats. **Suy luận.** Cần xác định đầu giải mã, dữ liệu trên từng chặng và phạm vi từng loại chat trước khi đánh giá mô hình phía máy chủ. [Nguồn E2EE](../../sources/messaging-e2ee-safety.md), [Telegram](../../sources/telegram-bot-api.md).
- **Dữ kiện.** Trong WhatsApp Cloud API, Signal Protocol bảo vệ chặng tới đích doanh nghiệp chọn. Meta lưu trữ Cloud API và ứng dụng doanh nghiệp nhận payload nội dung qua HTTPS. **Suy luận.** Nội dung đọc được ở tích hợp doanh nghiệp đi qua đích được tham gia và quyền cấp cho ứng dụng. Việc có payload bản rõ ở chặng đó chưa cung cấp quyền đọc chat cá nhân giữa hai người dùng. [WhatsApp](../../sources/meta-whatsapp-business-platform.md).
- **Dữ kiện.** Ngoài chuyển tiếp, Messenger và WhatsApp nhận nội dung trong phạm vi báo cáo do người dùng khởi tạo. Meta cũng công bố Advanced Browsing Protection trên Messenger, với truy vấn bảo vệ thông tin của một URL khi người dùng nhấn, phần đối chiếu và giao diện cảnh báo chạy trên máy khách. **Suy luận.** Báo cáo minh họa cơ chế chia sẻ bằng chứng có chủ đích. Advanced Browsing Protection minh họa một phép kiểm hẹp có sự tham gia của nền tảng, ngoài phạm vi triển khai Safeguard phía máy chủ theo D2. Các tài liệu này chưa xác nhận kênh dữ liệu hoặc điểm tích hợp cho bên thứ ba. [Nguồn E2EE và an toàn](../../sources/messaging-e2ee-safety.md).

### Hệ quả cho các chủ đề khác

- **Suy luận — [Biểu diễn](../representation/README.md) và [mạng thông tin](../information-network/README.md).** Cần phân biệt tài liệu gốc với bản chuyển tiếp và ghi phạm vi của mã định danh. Hai bản ghi giống nhau có thể đến từ các luồng khác nhau. Bằng chứng từng quan sát được có thể đã bị sửa hay thu hồi ở nguồn. Trạng thái thiếu sự kiện, tải tệp thất bại, đã nhận sự kiện xóa và bị ngắt quyền có ý nghĩa khác nhau.
- **Suy luận — [Thu thập thông tin](../information-gathering/README.md).** Phạm vi quan sát có thể chỉ đủ để phát hiện thiếu ngữ cảnh. Quyền hỏi thêm phải xét theo nơi định gửi và thời hạn gửi. Quyền lấy media hoặc định danh trong chat chưa xác nhận quyền dùng chúng cho tra cứu ngoài nền tảng.
- **Suy luận — [Vòng đời cảnh báo](../warning-lifecycle/README.md).** Phân biệt việc Safeguard đã tính lại cảnh báo với việc nền tảng đã nhận, giao, sửa hoặc gỡ cảnh báo trước đó. Cửa sổ gửi có thể hết trước khi chứng cứ đổi. Tin nhắn mới và cảnh báo gắn trực tiếp vào hội thoại cũng cần quyền hiển thị khác nhau.
- **Đề xuất — [Đo lường](../evaluation/README.md).** Đo riêng phần trước khi Safeguard nhận tín hiệu, thời gian đến khi chứng cứ đủ dùng, thời gian xử lý và thời gian từ quyết định tới giao hoặc hiển thị. Dùng mốc nền tảng khi có và ghi ý nghĩa từng timestamp. Thử mô phỏng tin đến muộn, trùng, ngoài thứ tự hoặc thiếu, URL media hết hạn và cửa sổ gửi đóng. Tính cả độ phủ quan sát và tỷ lệ cảnh báo không giao được khi so sánh chất lượng và độ trễ.

## Câu hỏi và giả thuyết

### Q-010 — Nền tảng nhắn tin có thể chia sẻ những dữ liệu nào với một dịch vụ phía máy chủ, theo điều kiện gì? Mã hóa đầu cuối ảnh hưởng ra sao?
Trạng thái: mở, **đã trả lời một phần**.
2026-12-04: phác thảo → mở (đối chiếu API và cơ chế E2EE ở [bảng so sánh](#so-sánh-các-mô-hình-tích-hợp)).

**Mức tin cậy cao** đối với các quyền, trường và sự kiện được hợp đồng API nêu rõ trong những ngữ cảnh trên, trừ các trang kỹ thuật Zalo OA/GMF mới đọc qua bản lập chỉ mục (**mức tin cậy vừa**, xem [ghi chú nguồn Zalo](../../sources/zalo-oa-openapi.md)). **Mức tin cậy vừa** cho hệ quả áp dụng vào Safeguard, vì chưa kiểm tra trên tài khoản được cấp quyền. **Chưa biết** độ phủ và độ trễ thực tế, hành vi thu hồi còn bỏ ngỏ và quyền qua hợp tác với từng nền tảng.

### Q-011 — Những yêu cầu riêng tư và pháp lý nào áp dụng khi xử lý hội thoại của người dùng?
Trạng thái: phác thảo. Liên quan quy định bảo vệ dữ liệu cá nhân của Việt Nam và các thị trường khác.

### Q-014 — Một luồng tích hợp có thể kiểm chứng bằng cách nào rằng thông tin và cảnh báo đã được cập nhật đến người xem?

Trạng thái: phác thảo. Phụ thuộc Q-010 và [vòng đời cảnh báo](../warning-lifecycle/README.md). Xét cả việc không quan sát được thay đổi tại nguồn và việc mất quyền gửi sau khi biết về thay đổi.

### HYP-004 — Thiếu sự kiện sửa hoặc xóa làm cảnh báo dựa trên bằng chứng cũ tồn tại lâu hơn

Trạng thái: phác thảo. **Giả thuyết.** Với cùng một kịch bản tổng hợp, bộ đánh giá và quyền gửi, ẩn một sự kiện sửa hoặc xóa có ảnh hưởng đến căn cứ cảnh báo sẽ kéo dài thời gian người dùng có thể nhìn thấy cảnh báo đã lỗi thời. Có thể thử bằng cách phát lại cùng kịch bản với và không có sự kiện đó, đo từ mốc thay đổi tại nguồn.

## Điều còn thiếu

- **Chưa biết.** Cần xác nhận khả năng nhận sự kiện thu hồi của Messenger Page, sửa/thu hồi của WhatsApp Cloud API 1:1 và Zalo OA/GMF, giới hạn tải media và hành vi phát lại theo từng cấu hình. Cần xác nhận độ phủ lịch sử tin nhắn, phân vùng định danh và ý nghĩa của timestamp từng nguồn.
- **Chưa biết.** Cần làm rõ phạm vi E2EE của từng luồng trên Zalo, kể cả quan hệ với OA/GMF. [Nguồn Zalo OA](../../sources/zalo-oa-openapi.md).
- **Chưa biết.** Thiếu phép đo độ trễ đầu-cuối, tỷ lệ thiếu/trùng sự kiện và mức quan sát việc giao, hiển thị hoặc gỡ cảnh báo dưới hạn mức API. Chưa có căn cứ công khai về quyền đọc dữ liệu nội bộ hay nhúng cảnh báo dành cho Safeguard. Chưa thực nghiệm với tài khoản hay API thật.
- **Ghi chú chính sách.** Meta nêu nghĩa vụ thông báo khi tương tác tự động trong trường hợp pháp luật yêu cầu. Cơ sở xử lý, thông báo, đồng ý và lưu giữ thuộc Q-011. [Messenger Platform](../../sources/meta-messenger-platform.md).

## Lịch sử hiểu biết

- 2026-12-04: khởi tạo.
- 2026-12-04: trả lời một phần Q-010 từ tài liệu chính thức về quyền truy cập, sự kiện biến đổi, ranh giới E2EE và đường gửi phản hồi. Bổ sung Q-014 và HYP-004 để nối với vòng đời cảnh báo và đo lường.
- 2026-12-04: thêm phân tích cho D7; ghi rõ giới hạn của nền tảng thực tế là tham khảo, không phải ràng buộc mặc định.
