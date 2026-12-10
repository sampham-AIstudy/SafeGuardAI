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

## Lời nhắc gắn với phiên bản của tin yêu cầu

**Đề xuất thiết kế, sau EXP-010.** Khi trong hội thoại xuất hiện một yêu cầu thanh toán, có hai câu hỏi khác nhau: nguồn nào xác nhận người được thu đúng khoản này, và tin yêu cầu ở bản đang xét ghi đích nào? Có thể trả lời một câu mà câu kia vẫn mở. Năng lực cần tạo là chỉ ra **chi tiết cụ thể cần kiểm ở hành động hiện tại**, rồi thu hẹp hoặc sửa lời nhắc khi chi tiết đó được giải quyết. Trong EXP-010, nhánh F từng tìm đúng lệch màu nhưng bỏ mất nó khi viết lời gửi; nhánh R từng giữ cùng một giá trị sai qua hai lượt. Hai sự kiện ấy gợi ý phải giữ cả căn cứ của nhận định lẫn nội dung mà người dùng cần nhận. Chúng chưa kiểm cơ chế thanh toán dưới đây. [Kết quả EXP-010](../../experiments/EXP-010-scope-link/results.md)

### Từ điều nhìn thấy tới điều có thể nói

Ví dụ hư cấu: một tin yêu cầu chuyển khoản K ghi mã nhận. Chứng từ của bên bán xác nhận B có quyền thu K. Có hai khoản trùng số tiền và một ảnh cũ cũng ghi tên B. Tên, số tiền và ảnh giúp tìm chứng từ. Muốn đối chiếu, cần xác lập chứng từ áp dụng cho K và đích được xác nhận cho khoản ấy. Một khả năng riêng là người dùng đã mở mã từ tin khác. Mô phỏng hiện chỉ cho quan sát sự kiện trong hội thoại; hành động trong EXP-003 được đặt theo mốc trước, không mang đích thanh toán. [Dữ liệu quan sát](../../../simulator/replay.py#L10) · [Mô hình hành động](../../../experiments/exp003/loop.py#L48)

| Phần thiết kế | Phép xử lý và kết quả mà phần sau dùng được |
|---|---|
| Biểu diễn | Tách ba vai: người được thu K, đích được xác nhận cho K và đích đọc được từ một bản cụ thể của tin yêu cầu. Giữ giá trị nguyên gốc cùng vùng ảnh hoặc trường sự kiện đã đọc. Hai cách đọc khác nhau của một ký tự có thể đổi kết quả so đích, nên giữ cả hai cho tới khi phân biệt được. [Bảo toàn thông tin theo phép hỏi](../representation/feature-formation-and-meaningful-relations.md) |
| Mạng thông tin | Nối từng nhận định với đúng khoản, phiên bản yêu cầu và nguồn. Cho phép liên kết ứng viên qua tên hoặc số tiền để tìm lại. Dùng mã khoản hoặc căn cứ nhận dạng độc lập để nhận liên kết đó khi đối chiếu. Ảnh và bản đọc từ chính ảnh có chung nguồn. Một đích mới làm hết giá trị phép so đích cũ, còn xác nhận quyền thu có thể vẫn dùng được. [Cập nhật theo phụ thuộc](../information-network/incremental-review.md) |
| Suy luận và thu thập | Xét đồng thời hai khả năng: đích đã được đổi hợp lệ hoặc người dùng sắp gửi nhầm. Tìm dữ kiện có đáp án khác nhau giữa hai khả năng, chẳng hạn danh sách đích có hiệu lực cho K từ kênh đã xác minh. Nếu chỉ còn bản chép cùng ảnh thì đọc thêm không xác minh được quyền đổi đích. [Tương tác giữa các năng lực](../reasoning/capabilities-and-interaction.md) |
| Harness vận hành | Khi nhận hoặc sửa tin yêu cầu, ưu tiên đọc đích trong bản tin đó vì kết quả có thể đổi ngay câu cần hiển thị. Khi có sửa đổi, chỉ làm lại các phép phụ thuộc nếu vết nguồn còn đủ. Trước khi gửi, đối chiếu bản tin làm căn cứ, hạn và quyền dùng, quyền tiết lộ. Nếu tích hợp không thể gắn lời nhắc với đúng phiên bản lúc hiển thị, bỏ khẳng định về “đích đang mở” hoặc dùng một điểm tích hợp khác. [Điều phối và vòng đời kết quả](../harness/README.md) |

### Lần vết và lời có thể gửi

| Thời điểm | Căn cứ thay đổi | Lời có thể hiển thị nếu kênh cho phép |
|---|---|---|
| Nhận bản đầu của tin yêu cầu | Chứng từ xác nhận B được thu K. Chưa có nguồn xác nhận mã đích. | “B được xác nhận thu khoản K. Trước khi chuyển, hãy đối chiếu mã nhận đang hiển thị với mã của khoản K qua kênh đã biết.” |
| Có trả lời cho K | Nguồn có thẩm quyền nêu duy nhất mã …27 trong thời hạn đang xét. Bản đầu của tin lúc 10:02 ghi …72. Ví dụ rút gọn mã khi trình bày; phép so dùng toàn bộ giá trị. | “Khoản K được xác nhận dùng mã …27. Tin yêu cầu lúc 10:02 ghi …72. Hãy kiểm tra lại đích trước khi chuyển.” |
| Yêu cầu đổi sang v2 trong lúc soạn | Đích v2 khớp mã đã xác nhận. Nếu neo được lời vào v2 và nguồn còn hiệu lực, có thể giải tỏa riêng chênh lệch đã nêu. | Trong hợp đồng hiện có, giữ lại lời giải tỏa. Nếu nơi hiển thị về sau hỗ trợ gắn lời với đúng tin và bản sửa, có thể nêu “Bản sửa của tin lúc 10:02 ghi đúng mã đã xác nhận cho K.” |
| Chỉ có ảnh của một trong hai khoản trùng số tiền | Không phân biệt được ảnh nói về K hay khoản kia. Hai cách gán cho kết luận trái nhau; việc tính lại từ cùng ảnh vẫn vậy. | “Chưa xác định được mã này thuộc khoản nào. Hãy đối chiếu mã khoản trên yêu cầu trước khi dùng ảnh để kiểm tra.” |

Một cách kết xuất cho miền hẹp này là dùng chính kết quả so hai giá trị để điền **khoản, đích đọc từ bản tin, điều khác biệt và việc cần kiểm** vào câu. Ca lệch buộc câu hiển thị mang cả hai vế; ca thiếu chọn câu hỏi về mắt nối còn thiếu. Khi chỗ hiển thị quá ngắn, ưu tiên giữ sự khác biệt và việc cần kiểm, hoặc chuyển sang nơi hiển thị đủ và còn kịp. Việc người dùng có phân biệt được hai mã bị che giống nhau vẫn phải kiểm trên giao diện. Kết xuất có kiểm soát giảm cơ hội làm mất một lệch đã biết, nhưng cũng có thể truyền đạt rất rõ một đối chiếu sai nếu đọc nhầm vai, mã hoặc thẩm quyền nguồn.

Đọc lại trọn bộ bằng một bộ suy luận tổng quát vẫn có ích khi người bán diễn đạt ngoại lệ bằng lời, hoặc hai mã khác nhau thực chất là bí danh hợp lệ. Với trường định danh có nghĩa rõ do nền tảng cung cấp, so giá trị trực tiếp tránh một lượt diễn giải và cho biết chính xác phép nào cần làm lại. Cái giá là phải biết quy tắc định danh, tính đầy đủ của nguồn và nghĩa của từng phiên bản. Nếu nguồn chỉ nêu *một* mã hợp lệ trong số nhiều mã, câu “hai mã khác nhau” vẫn đúng nhưng hàm ý “đích chưa được phép” vượt căn cứ. Khi đó nên tìm xác nhận cho chính đích nêu trong tin nếu còn kịp và đủ quyền; nếu thiếu, chỉ nêu giới hạn kiểm chứng. Đánh giá lợi ích còn phụ thuộc chi phí làm chậm một giao dịch hợp lệ.

### Khi tin đổi trong lúc lời nhắc đang chờ hiển thị

**Kết quả đọc mã.** Ở EXP-003, nếu lời “khớp” đã soạn từ bản ghi …27, rồi tin sửa thành …72 trước mốc hiển thị, vòng xử lý chỉ cập nhật lời đã hiện từ mốc trước. Tại mốc hiển thị, nó lấy lại căn cứ của đề xuất ban đầu. Vì thế cùng một lần so đúng có thể dẫn tới lời giải tỏa lỗi thời. Trường hợp ngược lại có thể khiến người dùng trì hoãn một khoản hợp lệ. Bộ phát lại đơn giản hơn cho thay đổi được chấp nhận hiện ngay; dùng nó để đo khoảng trễ này sẽ chỉ đo lại giả định mô phỏng. Đây là lần vết mã, chưa phải lần chạy đo. [Xử lý sửa và hiển thị](../../../experiments/exp003/loop.py#L210) · [Ngữ nghĩa hiển thị tức thời](../../../simulator/replay.py#L59)

**Hệ quả thiết kế.** Với dữ liệu hiện có, dùng ngữ cảnh nhận biết được của tin gốc, thời điểm và giá trị đã đọc để nói rõ căn cứ. Chỉ nêu lệch khi việc đó còn hữu ích và được phép tiết lộ. Một tin mới có mã khác có thể nói về khoản khác; tìm lại căn cứ cho K trước khi thay kết luận. Việc gắn lời vào bản tin cũng chỉ xác nhận nội dung bản tin, chưa chứng minh người dùng sẽ thanh toán theo bản đó.

Muốn đưa lời giải tỏa ngay cạnh một bản sửa, nơi hiển thị phải có thể nhận diện đúng tin và bản sửa, kiểm chúng lúc hiển thị và gỡ hoặc thay lời khi căn cứ đổi. Muốn **đo** thì cần quan sát thêm bản thực sự được hiển thị và thời điểm hiển thị. Muốn khẳng định về giao dịch người dùng đang mở còn cần một sự kiện riêng gắn hành động với giao dịch đó. Ba điều kiện này có thể kiểm riêng. Phần hiển thị hiện dừng ở hợp đồng khái niệm và ví dụ lời gửi; hiệu quả thực tế, độ trễ và quyền tích hợp trên nền tảng thật còn mở.

## Khi chưa xác định được chứng từ thuộc khoản nào

[Nguyên mẫu EXP-013 và kết quả](../../experiments/EXP-013-certain-claims/results.md) đã kiểm bước suy luận trước khi soạn lời. Với mỗi phiên bản tin, nguyên mẫu xét những cách gán chứng từ còn phù hợp và giữ mệnh đề được tất cả các cách gán đó chứng minh. Khi kết luận phụ thuộc cách gán, nó tìm thông tin có thể phân biệt các kết cục và đã có tại thời điểm hỏi. Trong một ca, xác định khoản của một trong hai chứng từ là đủ. Trong ca khác phải kiểm cả khoản lẫn phiên bản.

Điểm thiết kế cần giữ là phạm vi của lời: kết quả về mã trên một phiên bản, giả định người dùng đang mở bản ấy và độ phủ của tập cách gán là ba việc phải kiểm riêng. Dừng sớm giữ cùng mệnh đề trên 36 truy vấn tổng hợp nhưng đổi điều cần kiểm ở 16 truy vấn. Nếu đầu ra dùng để hướng dẫn người dùng xác minh, cần đánh giá cả phần này.

EXP-014 đã thử tạo tập cách gán từ các trường quan sát có cấu trúc. Trong 7 truy vấn, ghép theo mã xác nhận hoặc loại mã nhận vượt căn cứ, và bổ sung cách gán còn phù hợp làm mất chính lời vượt đó. Khi mọi cách gán đều dẫn tới cùng mã đã xác nhận, nguyên mẫu có thể trả lời ngay. Khi các cách gán làm đổi lời, nó chỉ ra chứng từ cần kiểm. Khả năng giữ đủ các cách gán khi đọc hội thoại và chứng từ thực còn mở. [Kết quả và giới hạn EXP-014](../../experiments/EXP-014-assignment-coverage/results.md)

Khi đầu vào là văn bản hư cấu, cùng bước suy luận trả lời đúng cả lời và mục kiểm ở 3/17 truy vấn xác định qua bộ đọc, so với 17/17 khi có trường chuẩn. Bộ đọc thường không nhận ra vai của loại tin rồi yêu cầu kiểm thêm. Thay riêng phần đọc của một tài liệu đủ khôi phục 6 trong 14 câu sai có đáp án xác định. [Phép so và giới hạn EXP-015](../../experiments/EXP-015-text-reading/results.md)

Một phép thử riêng đã cô lập tác dụng của việc biết đúng loại tin. Trên bộ độc lập mới, 22/23 câu bị bỏ sót có lỗi loại tin. Cấp loại tin đúng khôi phục 0/23 câu. Hai câu qua được bước kiểm loại nhưng vẫn thiếu trường tham chiếu cần để kết luận. Cùng bộ suy luận trả lời đúng 24/24 truy vấn xác định khi nhận đủ các trường chuẩn. [Kết quả EXP-016](../../experiments/EXP-016-role-oracle/results.md)
