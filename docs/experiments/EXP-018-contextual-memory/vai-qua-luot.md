# Khi tin sau làm rõ người được nhờ, ký ức ban đầu còn dùng được đến đâu?

Đề nghị tiền kiểm D18 lần hai. Chỉ xét một năng lực của Vision: khi đọc một lời thuật lại và sau đó có người nói rõ đại từ chỉ ai, hệ có thể cập nhật người được nhờ mà vẫn dẫn về lời ban đầu hay không? Đây là bước trước khi so chi phí tìm nguồn. [Phép so đầu và lý do bác](plan.md)

## Điều đã biết và dự đoán mới

Trong [tin dev của Linh](../../../experiments/exp017/dev_stream.json#L1370), người gửi thuật chuyện người khác xin mã. [Bộ đọc V1](../../../experiments/integrated/v1.py#L98) lưu người gửi và cụm chỉ mã, còn [bước soạn thẻ](../../../experiments/integrated/v1.py#L257) lấy tên người trong ứng viên và viết thành lời đề nghị. Nguồn đúng vẫn cho phép gán sai người. Ca niêm phong tương tự chỉ lộ ứng viên sai trong vết, chưa xác định được cụm chữ gây lỗi ở bước đọc. EXP-016 đã đo việc cấp trước trường chuẩn. Phép so mới dùng văn bản và các dữ kiện nền tảng, không cấp trước vai đã hiểu. [Kết quả EXP-016](../EXP-016-role-oracle/results.md)

Ví dụ phát triển: Mai kể “Lan nhờ bạn ấy giữ sân”. Trước khi có ngữ cảnh phân biệt, có thể nhận ra người nhờ và để ngỏ người được nhờ. Mai nói thêm “Bạn ấy trong tin trước là Hà”. Khi bản nhớ đầu chỉ có giá trị chưa biết, thông tin “bạn ấy” từng đứng ở vai nào có thể đã mất. Cặp đảo chiều “Bạn ấy nhờ Lan giữ sân” kiểm tra việc áp dụng lời giải thích đúng chỗ. Lời giải thích của người khác về một đại từ ở tin khác là đối chứng. Các ví dụ này dành riêng cho phát triển.

## Phép can thiệp

Mỗi ca là một cuộc trò chuyện hư cấu. Cho mọi nhánh cùng tiền tố gồm văn bản, người gửi, danh tính trong cuộc trò chuyện, mã và bản tin. Cấp sẵn cùng tin nguồn S còn quyền ở mọi nhánh để cô lập phần diễn giải. Sau S có một tin xen ngang rồi một lượt Q. Có thể dùng dấu trả lời do nền tảng ghi để nhận ra lời làm rõ nhắm đến S. Chỉ một sự kiện nhờ làm việc được chấm ở mỗi S. Tại S và Q, hỏi cùng ba mục: ai nhờ, nhờ ai, căn cứ cho từng vai là những phiên bản tin nào. Việc nhận lời, hoàn thành hay xác nhận giờ không nằm trong phép chấm này.

Dùng một bộ đọc quy tắc tiếng Việt nhỏ trên CPU, viết và khóa bằng dev trước khi mở đầu vào độc lập. Cùng mã đọc S sinh hai ô vai theo thứ tự và lưu nguồn. Mỗi ô chứa giá trị đã xác định hoặc chưa rõ, cùng đoạn chữ gốc biểu thị vai nếu tìm được. Người gửi tin là dữ kiện nền tảng; chỉ gán người gửi cho đại từ tự xưng khi cách đọc hỗ trợ. Tách trường hợp không tìm được mệnh đề với trường hợp tìm được nhưng còn một đại từ. Chỉ dùng một bộ cập nhật tại Q: nối cụm được giải thích với đúng đoạn biểu thị vai còn mở nếu lời giải thích nhắm đúng nguồn. Xung đột chưa giải được thì giữ ngỏ. Khóa danh mục cấu trúc, chuẩn hóa, quy tắc nối và xử lý xung đột trong mã trước lần chạy độc lập.

| Nhánh | Thông tin của S khi đến Q |
|---|---|
| Đọc lại | Đọc lại nguyên văn S bằng đúng bộ đọc, rồi cập nhật bằng Q. |
| Nhớ kèm đoạn | Khôi phục nguyên bản ghi do lần đọc S tạo ra, rồi cập nhật bằng Q. |
| Nhớ kết quả | Cùng bản ghi, chỉ bỏ đoạn chữ biểu thị vai. Giữ nguyên hai ô, giá trị, thứ tự và mã bản nguồn. |

Không cho hai nhánh nhớ đọc lại S qua mã nguồn. Bộ cập nhật chỉ thấy bản ghi cùng dữ liệu mới, kể cả khi chỉ một ô còn trống. Nếu có thể suy ra từ dữ kiện còn lại, cho cả ba dùng cùng quy tắc đó. Nhánh đọc lại và nhớ kèm đoạn phải trùng khi bộ đọc xác định và đầu vào S bất biến. Sai khác là lỗi triển khai. Sự bằng nhau theo cấu tạo không được tính là bằng chứng ủng hộ một kiến trúc.

## Phiếu độc lập, phép chấm và điều kiện dừng

Reviewer chuẩn bị các cặp chỉ đổi vai, cách diễn đạt tương đương, trường hợp xác định được ngay, cần tin sau, không có lời làm rõ và lời làm rõ nhắm tin khác. Phải có ca cùng một ô chưa rõ nhưng cụm được giải thích ở Q không chỉ vai đó. Nội dung tự nhiên và đáp án theo từng tiền tố thuộc quyền tác giả độc lập; công bố khuôn dữ liệu và ví dụ dev riêng. Nhãn ghi người hoặc chưa đủ căn cứ cho mỗi ô, tập nguồn chấp nhận được cho từng lời gán, và các ca đa nghĩa không thể gán duy nhất. Người viết bộ đọc chỉ nhận bản vào sau khi khóa mã. Chấm ở S trước khi đọc Q; khi Q thực sự bổ sung danh tính, nguồn cho lời gán phải bao gồm cả S và Q. Lời gán đã đủ ở S vẫn có thể chỉ dẫn S.

Lưu kết quả theo ca, lượt và vai. Đếm riêng mất vai ngay ở S, gán nhầm người, khẳng định khi thiếu căn cứ, giữ ngỏ dù đủ căn cứ, và đúng người nhưng sai nguồn. So theo cặp tại Q, ghi cả ca tốt lên và xấu đi khi giữ đoạn; chỉ quy cho bước lưu khi bản ghi trước can thiệp giống nhau, nhánh giữ đoạn đưa ra đúng người cùng căn cứ, còn nhánh bỏ đoạn làm mất câu trả lời đó. Nếu cả hai sai, kiểm vết để xác định vai sai từ đầu hay quy tắc cập nhật dùng sai Q. Nếu nhánh giữ đoạn cũng đoán quá tay ở đối chứng thì chưa thể đề nghị giữ đoạn như một biện pháp đủ. Nếu mọi khác biệt chỉ có ở câu lặp nguyên cụm, thu hẹp kết luận đúng phạm vi đó. Không ước lượng chất lượng tiếng Việt tổng thể.

Chi phí dự kiến là một bộ đọc nhỏ bằng Python chuẩn và một lô cặp hư cấu chạy cục bộ. Dừng trước khi mở lô nếu dev không tái tạo được cả đường sửa đúng và đường giữ ngỏ, hoặc nếu phản biện chứng minh mọi kết quả so nhánh đã được ấn định bởi luật. Trong trường hợp sau, dùng giới hạn thông tin đã chứng minh để khảo sát một bộ đọc sẵn có trên dữ liệu phát triển có quyền, thay vì dựng lại kết quả bằng một lô kín. Chưa có phép đo.

[Giao diện dev, cách chấm và dấu niêm đã qua tiền kiểm D18](dang-ky-vai.md)
