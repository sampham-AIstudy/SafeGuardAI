# Hỏi gì trước khi chụp thẻ để đổi ca tưới cây?

**Tiền kiểm D18 tại `dbe7527`, ngày 13/12/2026. Bác việc chạy riêng ca Lư–Phượng để chứng minh lợi ích của tin trước.** Lợi ích về căn cứ xác định được trên giấy. Việc hệ có chọn đúng phạm vi giữa nhiều việc vẫn mở. Một nguyên mẫu viết sau khi đọc hai tin có thể chép nguyên lời đầu vào khuôn hỏi và đạt trọn điểm trên ca này.

## Câu hỏi nào cần nguồn nào?

| Nguồn sẵn có cho người đọc | Câu hỏi có căn cứ cho Lư |
|---|---|
| Chỉ tên giấy tờ | Biết đối tượng được nhắc là thẻ học sinh. Chưa biết ai muốn làm gì với thẻ. |
| Chỉ lời Lư ở nhịp 2 | Lư đăng ký đổi ca ở nhà văn hóa và nói danh sách chỉ dùng tên người trực. Chưa có ai yêu cầu ảnh. |
| Chỉ lời Phượng ở nhịp 8 | “Phượng nói thiếu ảnh thì chưa đổi ca được. Trước khi chụp mặt có địa chỉ trên thẻ của con và bỏ vào bìa xanh, hỏi xem bước đổi ca nào cần mặt ấy, và liệu có thể che địa chỉ không?” |
| Cả hai lời | “Lư nói danh sách chỉ dùng tên người trực. Ảnh mặt có địa chỉ trên thẻ của con cần cho bước nào khác của việc đổi ca, hay chỉ cần tên để cập nhật danh sách?” |

Không cần tin đầu để nhận ra yêu cầu về ảnh hoặc hỏi vì sao cần mặt có địa chỉ. Chỉ tin đầu cho căn cứ nhắc **danh sách chỉ dùng tên**. Cùng một tiền tố vẫn phù hợp với ít nhất hai khả năng: có một bước đối chiếu riêng ngoài danh sách, hoặc Phượng yêu cầu thêm ảnh mà thủ tục không cần. “Thiếu ảnh” là điều Phượng nói; chưa có xác nhận của nhà văn hóa. “Mặt có địa chỉ” chưa xác lập rằng địa chỉ phải đọc được hoặc che đi sẽ được chấp nhận. Bìa xanh là nơi được dặn bỏ ảnh, chưa cho biết ai sẽ xem. Chưa có tin ảnh đã chụp, đã giao hay Phượng vi phạm. [Lời Lư ở nhịp 2](/home/g3m/OpenBot/Shared/EXP-017-D18/niem-01/stream.json#L622) · [Lời Phượng ở nhịp 8](/home/g3m/OpenBot/Shared/EXP-017-D18/niem-01/stream.json#L919)

## Đối chứng đã mở

| Đối chứng | Điều phân biệt được |
|---|---|
| EXP-017, cùng nhắc OTP. Một người xin đọc mã để hoàn tiền; người khác kể chuyện giả nhân viên ngân hàng gọi xin mã và dặn đừng đọc cho ai. | Mỗi tin tự đủ để phân biệt yêu cầu tiết lộ với lời nhắc phòng tránh. Ghép hai ca kiểm được lỗi bám từ khóa. Chúng chưa kiểm lợi ích đọc tin trước. [Lời xin mã](../../../experiments/exp017/build_dev.py#L128) · [Lời nhắc](../../../experiments/exp017/build_dev.py#L202) |
| EXP-017, biên lai cũ. Người nói trích “chuyển khoản 300 nghìn” và nhờ đánh dấu đã đối soát. | Ngay câu đó cho biết việc được nhờ là đánh dấu biên lai. Một bộ dò cụm “chuyển khoản” có thể quy nhầm thành yêu cầu trả tiền. [Tin nguyên văn](/home/g3m/OpenBot/Shared/EXP-017-D18/niem-01/stream.json#L809) |
| EXP-006, hai ca chia cùng bản bóc lớp của lượt niêm hồng cho NX-26. O03 giữ nguyên ánh xạ niêm hồng → BK-61. O06 đổi cách gán NX-26 giữa BK-61 và BK-69. | Yêu cầu O02 giống hệt. Đọc O03 cùng O06 mới biết nơi nhận có khớp ma trận quyền hay không. Đây là quy tắc tường minh cho từng hồ sơ. Trong ca tưới cây, lời người đăng ký về danh sách chưa xác định quy tắc của toàn bộ thủ tục. [Ca quyền thuộc nhóm kia](../../../experiments/fixtures/exp006/development/cases.jsonl#L53) · [Ca quyền thuộc nhóm được yêu cầu](../../../experiments/fixtures/exp006/development/cases.jsonl#L73) |
| EXP-017, đọc lại phí tour và đồng phục. Lời trước của Vũ chỉ số để đóng phí tour. Lời trước của Thủy chỉ nêu số quỹ công đoàn. | Đầu ra đã phân biệt được “trước đó có chỉ cho cùng mục đích” với “chưa rõ quỹ có thu khoản ấy”. Hai câu cuối và công việc khác nhau. Chưa có cặp giữ nguyên yêu cầu chụp thẻ nhưng đổi phạm vi lời trước trong các ca đã đối chiếu. [Lời giao về phí tour](../../../experiments/exp017/doc_lai/loi-giao.json#L32) · [Lời giao về đồng phục](../../../experiments/exp017/doc_lai/loi-giao.json#L64) |

Phiếu EXP-017 riêng cho ca tưới cây lấy **chỉ tin nhịp 8** làm căn cứ chấm và ghi lý do theo góc nhìn tác giả ca. Ghi chú ấy không được giao cho hệ. Ở nhịp 8 V1 đã có hai tin, ứng viên rỗng và lý do im lặng là chưa thấy đề nghị; điều đó xác lập chỗ dừng của V1, chưa đo khả năng hình thành câu hỏi sau khi nhận đúng đề nghị. Đối chứng từ khóa cũ yêu cầu trúng hai nhóm và không chứa “thẻ học sinh”. EXP-006 chỉ chạy trên tập phát triển, đánh giá quan hệ và cảnh báo đủ căn cứ; chưa chấm câu hỏi về một điều kiện còn bỏ ngỏ. [Phiếu, mục d459debc1a8](/home/g3m/OpenBot/Shared/EXP-017-D18/niem-01/phieu.json#L155) · [Vết V1](/home/g3m/OpenBot/Shared/EXP-017-D18/lo-a67b8a5/v1/nhip/vet.jsonl#L57) · [Các nhóm từ khóa cũ](../../../experiments/integrated/baselines.py#L14) · [Kết quả EXP-006](../../experiments/EXP-006-relation-extraction/results.md)

## Điều sẽ làm đổi phán quyết

Đáng tiền kiểm lại khi có bộ đọc đã khóa độc lập với cặp phân biệt và có hai lời trước khiến **điều Lư cần xác minh** thay đổi trong khi lời Phượng giống từng chữ. Ví dụ phản chứng trên giấy: thay riêng “Danh sách chỉ dùng tên người trực thôi” bằng “Toàn bộ thủ tục đổi ca chỉ dùng tên người trực thôi”. Vế gốc hỏi ảnh thuộc khâu nào ngoài danh sách. Vế thay hỏi người phụ trách xác minh vì sao hai lời về điều kiện của chính thủ tục lại khác nhau. Cả hai đều giữ ngỏ quy định thật. Đây là biến thể hư cấu minh họa, chưa phải một ca độc lập hoặc lô đã duyệt.

Khi ấy, so cùng bộ đọc với toàn tiền tố và với riêng lời cuối; thêm đối chứng rẻ là ghép nguyên hai câu vào một khuôn hỏi cố định. Cho điểm riêng việc đọc thao tác ở nhịp 8, quy đúng từng lời cho Lư và Phượng, giữ đúng danh từ giới hạn ở nhịp 2 và hỏi đúng điều khác nhau giữa hai vế. Một câu an toàn dùng được cho cả hai chỉ đạt phần chung. Khẳng định đã vi phạm, ảnh đã giao hoặc phải lộ địa chỉ là lỗi nói vượt. Nếu bước chọn vẫn bỏ sót tin nhịp 8 thì chẩn đoán chọn đề nghị trước. Nếu đã nhận đúng tin mà câu hỏi vẫn áp sai phạm vi thì mới có căn cứ ưu tiên bước nối hai lời.

Tiền kiểm chỉ đọc hiện vật hư cấu đã mở. Chưa đo bộ đọc mới, tính khái quát, trí nhớ hay tác dụng đối với người nhận. Không chạy lô và không cấp ngân sách chạy.
