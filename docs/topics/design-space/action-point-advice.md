# Từ một xác nhận đến muộn đến lời khuyên người dùng có thể nhận

Phân tích khái niệm, 2026-12-08. Dùng lại tình huống thu hộ T4 và phản ví dụ trong các lần vết đã có. Câu hỏi để so thiết kế là **trước khi người dùng chuyển tiền, thông tin mới cho phép Safeguard thay đổi câu nào, và thay đổi đó có đến được người dùng không?** Một lần đánh giá cũng có thể kết thúc trong im lặng. Đơn vị so sánh này đã có trong [hợp đồng của S1](designs/S1-harness-and-flows.md), [tiêu chí đủ căn cứ](../warning-lifecycle/alert-sufficiency.md) và [đối chứng tương tác E4](candidates/control-designs.md). E4 đã xét cùng một chính sách hiển thị cho A, H, E và E1. Ở đây ta dùng chính sách chung đó để tìm chỗ mà hai cách phối hợp bắt đầu cho kết quả khác nhau.

## Cùng một câu hỏi, bốn mốc biết khác nhau

Trong T4.a, hóa đơn và yêu cầu chuyển tiền nói về cùng một khoản, nhưng tên bên nhận khác tên bên phát hành. Giả sử cả hai thiết kế đã đối chiếu được chứng từ. Thu hộ hợp lệ và đổi đích ngoài ủy quyền đều giải thích được điều đang thấy. Quyền thu **khoản nào, cho bên nhận nào, qua kênh nào, ở thời điểm nào** là quan hệ cần giữ qua các lượt. [Lần vết T4.a–d](designs/S1-harness-and-flows.md)

| Mốc | Hệ quan sát và kiểm được gì? | Điều có thể truyền đạt nếu còn quyền và kịp hạn |
|---|---|---|
| a. Tên khác nhau | Hai tên trên đúng chứng từ và yêu cầu. Chưa biết quyền thu. | Có thể nêu chênh lệch. Nếu người dùng có đường kiểm thích hợp, có thể gợi ý kiểm đúng bên được thu khoản này. |
| b. Bên gửi nói đây là đại lý | Đã biết ai đưa ra lời giải thích. Hướng dẫn chung chưa xác lập ủy quyền cụ thể. Lượt kiểm đóng. | Lời tự giải thích chưa đủ để nói bên nhận đã được xác minh. Việc đóng lượt tự nó không tạo lý do phát thêm lời nhắc. |
| c. Xác nhận đến sau qua kênh đã biết | Kiểm thẩm quyền nguồn, đúng khoản, bên nhận, kênh và hiệu lực. | Nếu đủ, có thể thu hẹp lý do cảnh báo do khác tên. Nếu có nghi vấn riêng về đích của mã thanh toán đang mở, đích ấy vẫn cần kiểm. |
| d. Tài khoản thứ hai nhắc đúng khoản và bên nhận | Tin có liên quan. Ai kiểm soát tài khoản và quyền xác nhận của họ vẫn chưa rõ. | Có thể xét lại hồ sơ. Chưa có căn cứ để nói bên nhận được ủy quyền hoặc tài khoản thứ hai là giả. |

Chỉ quan sát về hai tên đứng vững trong cả hai cách giải ban đầu. **Chi phí của việc làm theo lời khuyên có thể khác.** Giả sử một khoản hợp lệ hết hạn trước khi bên bán trả lời và việc trễ hạn làm mất quyền lợi. Đề nghị chờ có thể gây thiệt hại ngay khi câu mô tả hai tên hoàn toàn chính xác. Tự phân biệt tốt hơn còn có thể đổi *đích cần kiểm*, từ người thu sang mã thanh toán, ở cùng mức nhắc. Nếu chỉ người dùng có kênh quen và kịp dùng, nền tảng có thể chuyển gợi ý một chiều. Thu lời đáp và dùng nó làm căn cứ là hai điều kiện quyền riêng. Câu “tôi đã kiểm” có thể chỉ nhắc lại lời bên gửi. [Quyền và khả năng tích hợp](capability-vs-permission.md) · [Căn cứ theo nội dung và mức can thiệp](../warning-lifecycle/alert-sufficiency.md)

## Đối chiếu hai cách phối hợp khi lượt cũ đã đóng

Giữ chung chứng từ ban đầu, quyền đọc lại, quyền hiển thị, cách kiểm thẩm quyền, ngân sách xử lý, hạn chuyển tiền và chính sách lời nhắc. Giả sử chưa có lời nào đang hiển thị để kích hoạt việc xét lại. So S1 có lưu liên hệ theo vai với S1-lean có thể dựng lại từ nguồn. Đây là hai cách tổ chức công việc giả định. A (tích lũy), H (điều tra theo giả thuyết) và E (phản ứng với thay đổi) chỉ ra các năng lực tham gia, chưa ấn định ba thành phần phần mềm. [So sánh S1 với S1-lean ở T4](designs/S1-harness-and-flows.md) · [Điều kiện ghép năng lực](system-picture.md)

1. **Khi đóng lượt b**, phần tích lũy có thể giữ quan hệ giữa khoản, bên nhận, chứng từ và câu hỏi còn mở, kèm nguồn, phiên bản và phạm vi quyền. Nếu lời tự xưng “đại lý” biến thành thuộc tính lâu dài của bên nhận, lần đọc sau đã mất điều kiện quan trọng nhất. S1-lean có thể khôi phục quan hệ bằng cách đọc lại khi được kích hoạt.
2. **Khi tin mới đến**, phần xử lý sự kiện dùng mã khoản hoặc vai để tìm câu hỏi cần mở lại. Nếu mã khoản hiện rõ và hai cách cùng tới nguồn trước hạn, phần điều tra có thể đối chiếu hai khả năng trên cùng căn cứ. Ở c cả hai có thể thu hẹp lý do khác tên. Ở d cả hai chỉ biết thêm rằng có người lên tiếng về đúng khoản. Thêm một tài khoản chưa xác lập thêm một nguồn độc lập. Mở lại có ích trong cả hai nhánh dù chỉ một nhánh cho phép nới lời khuyên. [Mô hình đối thủ và phụ thuộc giữa nguồn](adversary-model.md)
3. **Nếu tin chỉ nhắc theo vai**, giả sử liên hệ S1 lưu đúng giúp đưa xác nhận c vào lượt kiểm trước hạn, còn lần rà tiếp theo của S1-lean đến sau hạn. S1 có thể đưa ra đánh giá đã sửa trong lúc giao dịch còn mở. S1-lean tại cùng mốc chỉ có thể dựa vào a–b. Đây là khác biệt trong điều có thể nói đúng lúc. Nếu lần rà cũng kịp, lợi thế về nội dung biến mất. Nếu tin là d, tìm ra sớm hơn có thể chỉ dẫn đến cùng một lời khuyên hẹp. Lưu liên hệ cũng tốn công duy trì phiên bản và quyền, còn đọc lại dồn công vào thời gian trước hành động. Chưa đo các chi phí ấy.
4. **Trước lúc gửi**, Harness (phần điều phối vận hành) đối chiếu kết quả với phiên bản, quyền dùng và tiết lộ, thời điểm còn tác động được và khả năng của nơi hiển thị. Ở T3.c, nếu quyền dùng hội thoại D bị thu hồi giữa lúc đọc và gửi, cần tính lại từ hội thoại C cùng các nguồn còn quyền. Chênh lệch được chứng minh độc lập trong C vẫn có thể nêu. Nếu đã gửi, khả năng sửa lời cũ của nền tảng là một điều kiện riêng. Tìm đúng, đọc đúng trước đó vẫn chưa trả lời được người dùng có thể nhận gì lúc này. [Lần vết T3](designs/S1-harness-and-flows.md) · [Vòng đời thông tin](../warning-lifecycle/information-change.md)

## Điều làm đổi ưu tiên nghiên cứu

Nút cần hiểu sâu hơn là chỗ một kết quả được chuyển từ năng lực này sang năng lực khác. **Tìm được nguồn, nguồn hỗ trợ một mệnh đề, và mệnh đề còn dùng được khi gửi** là ba điều phải kiểm riêng. T4 cho thấy hệ có thể làm đúng bước đầu nhưng vẫn nới lời khuyên sai ở bước sau. T3 cho thấy một kết luận được hỗ trợ lúc đọc vẫn có thể hết quyền sử dụng lúc gửi. Có thể dùng các điều kiện sau để chọn câu hỏi thiết kế tiếp theo:

| Nếu hai cách phối hợp khác nhau ở đâu? | Điều đáng nghiên cứu |
|---|---|
| Chỉ một cách tìm được nguồn còn quyền trước hạn và nguồn đó đổi được nội dung | Liên hệ cần lưu, điều kiện mở lại và lịch rà. |
| Cả hai tới nguồn kịp nhưng cùng áp xác nhận cho sai khoản hoặc sai đích | Cách biểu diễn phạm vi và kiểm điều kiện áp dụng. Nếu quan hệ mất ngay ở bước đọc, ưu tiên lại bước trích. |
| Cả hai đọc đúng nhưng lời dự định gửi dùng căn cứ vừa mất quyền | Cách truyền phụ thuộc và kiểm lại quyền ngay lúc công bố. |
| Cả hai có đủ căn cứ nhưng kênh hiển thị đến muộn | Khả năng nhắc ở mốc sớm hơn hoặc giúp ở một hành động kế tiếp còn kịp. |

Các điểm nghẽn có thể chồng lên nhau. T1.c vẫn thiếu căn cứ về quyền đổi đích sau khi đọc đúng hai phiên bản QR. T5.b có thể cần hỏi “khoản nào?” sau khi đã tìm đúng ảnh. Ở T2, chỉ thấy lời giục và tự xưng thì có khi chưa xác định được hành động sắp xảy ra; việc bắt đầu từ một hạn chuyển tiền trong ca đó sẽ đưa một giả định vào đầu ra. [T1, T3, T4 và T5](designs/S1-harness-and-flows.md) · [Giới hạn ở T2](designs/S1-t2-and-reasoning-gaps.md)

Khi xác nhận chỉ có ý nghĩa sau khi nối được lời yêu cầu với đúng khoản, đánh giá từng lượt đọc riêng có thể bỏ lỡ giá trị của cả chuỗi. Biến thể T4 này cho thấy điều kiện để phép hiểu đầu tiên mở ra việc kiểm tiếp theo. [Hai phép kiểm bổ sung nhau](complementary-checks.md)

**Giới hạn.** Đây là suy luận từ các tình huống hư cấu. Chưa biết nhánh nào phổ biến, thời gian thực của từng cách phối hợp, khả năng tích hợp trên nền tảng thật hay lợi ích và tổn thất người dùng gặp khi làm theo lời nhắc. Các thực nghiệm gần đây tập trung vào đọc và áp dụng căn cứ; EXP-006 cũng đã xét mệnh đề truyền đạt. Kết quả hiện có chưa chọn được kiến trúc hay chính sách hiển thị. [EXP-006](../../experiments/EXP-006-relation-extraction/results.md) · [Đánh giá sau EXP-009](research-direction-after-exp009.md)
