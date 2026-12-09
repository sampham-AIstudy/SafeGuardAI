# E3 và việc chọn diễn tiến để xem xét trước

### Phân tích cho D30

Người dùng duyệt phát triển E3 và đối chiếu trên giấy vì khả năng tự nhận ra diễn tiến đáng chú ý có thể giới hạn hiệu quả toàn hệ thống. Phạm vi là Conceptual System Design. S1, E3, cách ghép và phương án khác đều được xét. Quyết định này duyệt câu hỏi nghiên cứu. Các lựa chọn cụ thể dưới đây là đề xuất của Research Lead.

## Đặt quyết định ở đâu?

Giả sử nền tảng cho đọc các hội thoại trong cùng miền quyền nhưng trước một hành động chỉ còn thời gian đọc sâu một hồ sơ. **Nếu đổi hồ sơ được xem trước, liệu người dùng nào có thể nhận lời khuyên có căn cứ khác đi trước hạn?** Chấm đúng một hồ sơ vốn chắc chắn được xem kịp không làm tăng độ phủ. Đưa một hồ sơ lên trước luôn có thể làm hồ sơ khác đến muộn.

[S1](../designs/S1-skeleton.md) đã có kích hoạt từ sự kiện, khóa và vai, điểm hành động nếu nền tảng báo, yêu cầu của người dùng và lịch rà trung tính. Nó cũng đã chừa chỗ cho tín hiệu ưu tiên học được. [E3 ban đầu](../assumptions-and-adversary.md) đề xuất dùng bộ học phát hiện diễn tiến rồi kiểm căn cứ riêng. Để so hai cách, giữ cùng luồng sự kiện và hồ sơ được phép đọc tại từng mốc, cùng bộ kiểm sâu, cùng quyền và chính sách hiển thị. Tính cả công đọc ban đầu, chấm lại, rà trung tính và duy trì trạng thái vào ngân sách của mỗi bên. Một lượt sâu còn lại ở ví dụ dưới là giả định về tải sau khi trừ các khoản đó, không phải thông số sản phẩm.

## Một E3 tối thiểu đủ để so

| Năng lực | Lựa chọn cho bản E3 trên giấy | Điều có thể sai |
|---|---|---|
| Biểu diễn | Mỗi lần có thay đổi, đọc phần diễn tiến được phép thấy tới mốc đó. Bộ học có thể dùng thứ tự chuyển chủ đề, đổi vai người hướng dẫn và quan hệ giữa lời mới với yêu cầu cũ. | Dữ liệu tương lai, nhãn kết cục hoặc đặc trưng riêng của một nền tảng có thể tạo lợi thế giả. Khi chỉ thấy tin cuối, lợi thế giả định từ thứ tự có thể biến mất. |
| Mạng thông tin | Gửi mã hội thoại, phạm vi thời gian cần xem, phiên bản nguồn và mốc hết hiệu lực sang hàng đợi. Bộ kiểm được đọc lại ngữ cảnh hợp lệ, kể cả vùng có thể bác nghi ngờ. | Nếu chỉ chuyển các câu làm điểm tăng, bộ kiểm dù không thấy điểm vẫn chỉ được đọc chứng cứ một chiều. |
| Intelligence | Bộ phát hiện xếp các tiền tố hội thoại theo thứ tự đáng kiểm. Mục tiêu học giả định là đưa lên trước các diễn tiến mà kiểm kịp có thể giúp người dùng. Điểm xếp hạng không mang nghĩa xác suất lừa đảo đã hiệu chỉnh. Bộ kiểm tự xác lập yêu cầu, cách giải lành tính và căn cứ cho từng điều có thể nói. | Nhãn “từng bị báo cáo” khác với giá trị của việc kiểm ngay. Nếu chỉ có nhãn cho ca từng được chọn, cả huấn luyện lẫn đánh giá đều có thể bỏ qua vùng mù. Chưa xác lập được tập dữ liệu phù hợp. |
| Harness vận hành | Dồn các đề xuất trùng, bỏ việc hết quyền, tính lại khi nguồn đổi, kiểm hạn và công còn lại trước lượt sâu. Khi gửi, kiểm lại căn cứ và quyền. Khi không còn căn cứ, chỉ xét sửa lời cũ trong phạm vi đích cho phép. | Điểm cao kéo dài có thể chiếm nhiều lượt. Dấu thời gian và lý do hoãn phải cho phép phân biệt “chưa được xem”, “đã xem nhưng chưa rõ” và “không còn kịp”. |

Đầu vào của bộ kiểm không có nhãn nghi ngờ hay kết luận do bộ phát hiện sinh. Tách hai bước chỉ ngăn được một đường tự củng cố. Việc chọn ai được xem vẫn làm lệch tập quan sát. Phần rà ngoài thứ tự nghi ngờ có thể giúp lộ điểm mù, đồng thời lấy đi thời gian của việc khác. Không có tỉ lệ rà nào được xác lập. [Điều phối của S1](../designs/S1-harness-and-flows.md) · [Giới hạn của kiểm độc lập khi tập quan sát thay đổi](../../../experiments/EXP-004-assessment-independence/results.md)

## Hai hồ sơ tranh cùng một lượt

Ví dụ hư cấu. Ở thời điểm đầu, X là một hội thoại hỗ trợ: ban đầu hỏi tình trạng hồ sơ, sau đó đổi người hướng dẫn rồi chuyển sang hướng dẫn từng bước. Diễn tiến này cũng phù hợp với hỗ trợ thông thường. Ở Y đã có yêu cầu chuyển tiền với đích mới. Cả hai thiết kế thấy cùng tin. Chưa biết X sẽ đi tới hành động nào. Không thiết kế nào được dùng diễn biến tiếp theo để chọn trước.

Giả sử vì đích mới, S1 xếp Y trước và lịch rà chưa tới X. Xét nhánh mà bộ học xếp X trước do cả chuỗi chuyển tiếp. Đây là **giả định tạo bất đồng**, chưa có quan sát về khả năng học được thứ tự ấy. Đọc sâu X lúc này chỉ có ích về sau nếu nó kịp đối chiếu một hướng dẫn gốc đã có trong hồ sơ và kết quả còn dùng được khi tin cuối tới. Cả hai thiết kế đều có đường nhận tin cuối. Giả sử khoảng còn lại đủ cho đối chiếu ngắn nhưng thiếu cho cả tìm và đọc lại từ đầu.

| Diễn tiến sau khi đã chọn | Phương án xem X trước | Phương án xem Y trước |
|---|---|---|
| X nhận yêu cầu gửi mã cho người hỗ trợ; hướng dẫn gốc dành mã cho việc người dùng tự nhập. Y thực sự hợp lệ. | Nếu đã đối chiếu đúng hướng dẫn, đúng mã và đúng phiên bản, có thể chỉ ra mâu thuẫn trước thao tác. | Có thể nhận ra ngay yêu cầu gửi mã và đưa lời nhắc hẹp nếu đủ căn cứ. Lợi thế của việc xem X sớm chỉ là phần cụ thể đến kịp thêm. Nếu lời hẹp đã đáp ứng cùng nhu cầu, lợi thế có thể mất. |
| X kết thúc bằng hướng dẫn tự nhập đúng quy trình; Y có chứng từ còn hiệu lực chỉ sang đích khác cho đúng khoản. | Phải chấp nhận kết thúc X trong im lặng. Nếu vì thế lỡ lúc kiểm Y, thiệt hại nằm ở người dùng Y dù X chưa hề nhận cảnh báo nhầm. | Có cơ hội đối chiếu hai đích ở Y trước khi người dùng chuyển và gợi ý kiểm lại. |
| Thời gian đủ để cả hai đọc cả X và Y, hoặc hai cách cùng xếp Y trước. | Nếu căn cứ và thời điểm sử dụng tương đương, thứ tự học được chưa tạo thêm lời khuyên. | Cùng kết quả có thể đạt được bằng đường sẵn có; so tiếp chi phí nếu nó có thể đổi lựa chọn. |

Nếu chỉ được thấy một đoạn X quá ngắn để phân biệt hai nhánh thì việc học không tạo ra thông tin còn thiếu. Giá trị khả dĩ là chọn nơi đầu tư công đọc trước. Nếu bộ học cần chính lượt đọc sâu mới nhận ra X, ví dụ mất giả định về lợi thế thời gian. Nếu hướng dẫn được sửa hoặc thu hồi quyền trước lúc gửi, cả hai phải xét lại theo cùng điều kiện. Nếu hai bên chỉ khác nhau do một bên lưu phần đọc trước còn bên kia bị buộc bỏ, đó là so cách duy trì trạng thái. Phép so về chọn việc phải cho cả hai cùng khả năng giữ kết quả.

## Điều chỉnh thiết kế rút ra

Đề xuất **sửa điểm ghép tín hiệu ưu tiên đã có ở S1**. Nếu nó chỉ xếp lại những hồ sơ đã có câu hỏi, E3 không thể giúp X khi X chưa bao giờ vào hàng. Cho phép bộ học đề cử một hội thoại chưa có câu hỏi tường minh để được đọc sâu. Tách việc đề cử khỏi quyết định chi lượt kiểm: Harness xét hạn, chi phí và hồ sơ có thể bị đẩy lùi; phần kiểm căn cứ tự xác định điều có thể truyền đạt. Lý do tách cũng áp dụng khi nguồn đề cử là một liên hệ theo vai hay một lượt rà định kỳ. Đây là yêu cầu để **khảo sát giá trị khám phá**, chưa phải kiến trúc được chọn.

- **Giữ S1 hiện tại** nếu các đề cử học được chủ yếu trùng với sự kiện hoặc lịch rà đã tới kịp. Xem riêng trường hợp hoàn toàn thiếu tín hiệu học được hữu ích.
- **Xét E3 làm đường đề cử chính** nếu tín hiệu ở những hồ sơ chưa mở thường đem về căn cứ hữu ích kịp hạn trong khi chi phí chấm và số hồ sơ bị đẩy lùi vẫn chấp nhận được. Dữ liệu hiện có chưa xác lập điều kiện này.
- **Xét cách ghép** nếu mỗi nguồn đề cử tìm được diễn tiến hữu ích mà nguồn kia bỏ sót. Gộp danh sách đơn thuần không giải quyết được quá tải. Một phương án đối chứng rẻ hơn là dùng phần công đó để đưa lịch rà trung tính lên sớm. Nếu cách này thu được cùng căn cứ đúng lúc, chưa có lý do về độ phủ để thêm bộ học.

Điểm dừng của vòng này là xác định được **hai quyết định khác nhau: hồ sơ nào được đưa vào danh sách, và hồ sơ nào thực sự được cấp thời gian**. Một bộ phát hiện mạnh ở quyết định đầu vẫn có thể làm hiệu quả chung giảm ở quyết định sau. Trên giấy đã loại được cách dùng riêng tỷ lệ tìm đúng trong các hồ sơ E3 chọn để suy ra hiệu quả hệ thống. Muốn phân biệt thực tế phải biết cả lời khuyên đến kịp thêm, lời khuyên bị lỡ ở nơi khác và chi phí trên toàn luồng, kể cả các hồ sơ chưa được chọn. Chưa có kết quả về độ phủ, phản ứng người dùng, độ trễ hay khả năng khái quát sang nền tảng khác.

## Khi nào bỏ lỡ một hồ sơ là lỗi có thể tránh?

Giữ nguyên toàn bộ những gì hệ được phép biết về X và Y ở lúc cấp lượt, kể cả lịch sử, thời hạn đã biết và trạng thái hàng đợi. Xét hai diễn tiến tiếp nối trong bảng trên. Giả sử ở diễn tiến thứ nhất chỉ việc đọc X sớm mới giúp đưa lời khuyên cần thiết kịp hạn, còn ở diễn tiến thứ hai chỉ việc đọc Y sớm mới có ích như vậy. Khi chỉ đủ một lượt và phải chọn ngay, một quy tắc dùng thông tin hiện có sẽ nhận cùng đầu vào ở cả hai diễn tiến. Chọn X chắc chắn bỏ lỡ Y ở diễn tiến thứ hai; chọn Y có hệ quả đối xứng. Chọn ngẫu nhiên có thể phân chia cơ hội, nhưng vẫn không bảo đảm phục vụ đúng hồ sơ ở cả hai. Đây là giới hạn trong ví dụ, chưa cho biết hai diễn tiến thường gặp đến đâu hay cách nào có lợi hơn trên toàn luồng.

Điều này phân biệt hai nguyên nhân có cách xử lý khác nhau. Nếu trước hạn đã có một chi tiết được phép đọc có thể đổi lựa chọn, hãy chỉ ra chi tiết đó, lúc nó xuất hiện và công để lấy nó. Nếu chỉ sau hành động mới biết hồ sơ nào đáng ưu tiên, kết cục vẫn cho thấy ai đã lỡ lời khuyên, nhưng riêng kết cục ấy chưa đủ để quy lỗi cho cách xếp hàng. Một quy tắc vẫn có thể chọn tốt hơn *trung bình* nhờ tần suất và hệ quả của các diễn tiến; ví dụ trên không cung cấp hai đại lượng ấy.

Một đối chứng trên giấy là **chờ chi tiết phân biệt rồi mới cấp lượt**. Nó chỉ khả thi khi chi tiết đến trước thời điểm muộn nhất còn đủ để đọc, kiểm căn cứ và đưa lời tới người dùng. Nếu lời nhắc hẹp đã đủ ngay khi xuất hiện yêu cầu, giả định phải đọc sớm cũng mất. Vì vậy, khi đánh giá một ca bỏ lỡ, cần tái dựng điều hệ có thể biết ở thời điểm cuối còn đổi được hành động và xét lời nhắc hẹp lúc đó. Cách đối chiếu này nối [điều kiện của lời khuyên tại mốc hành động](../action-point-advice.md) với [hai chiều giữa hiểu và nghi ngờ](../system-picture.md#phân-tích-cho-d31). Nó chưa đòi hỏi chọn bộ học, cơ chế chờ hay một chính sách cảnh báo.

Điều kiện tài nguyên để giả định “chỉ còn một lượt sâu” thực sự xảy ra, chi phí của chính bộ đề cử và phần Harness đánh giá còn thiếu: [Khi nào việc cấp lượt đọc sâu là ràng buộc](allocation-capacity.md) (Engineer, trên giấy).
