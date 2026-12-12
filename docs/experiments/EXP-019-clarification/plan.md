# Khi câu trả lời gọi tên một người, cần căn cứ nào để sửa cách hiểu trước đó?

Đề nghị D18. EXP-018 đã chỉ ra một khuôn chữ bị bộ cập nhật bỏ sót ở sáu ca có bản đọc đầu đúng. Có thể giải thích lỗi đó từ mã. Giá trị nghiên cứu còn lại là liệu một cách đọc mềm dẻo hơn có phân biệt được việc *nhắc* một cách gọi với việc người kể *xác nhận nó chỉ ai*, đồng thời tôn trọng tin đích và vai đã biết. [Phân tích sáu ca](../../topics/information-network/quy-chieu-theo-ngu-canh.md) · [Các công cụ tiếng Việt và khoảng trống ở bước cập nhật](../../sources/vietnamese-request-roles.md)

## So sánh có thể thay đổi lựa chọn

Giữ nguyên bộ đọc S đã khóa và dùng bản ghi thật của nó. So ba cách đọc Q trên cùng dữ liệu: bộ cập nhật EXP-018; một luật nhẹ nhận câu khẳng định có cụm trích và tên, rồi kiểm đúng một vai cùng đích trả lời; một bộ đọc cục bộ có sẵn chỉ chọn trong danh sách ứng viên hoặc giữ ngỏ. Nhánh thứ ba chỉ tham gia nếu Reviewer xác nhận nó đem lại thông tin vượt hai nhánh đầu và kỹ thuật chạy CPU khả thi trong ngân sách. Có sẵn trọng số gpt-oss-20b và binary llama-server CPU. Việc binary in được phiên bản chưa chứng minh nạp được trọng số hoặc đủ nhanh. EXP-009 từng gặp lỗi tham chiếu khi yêu cầu xuất bản ghi phức tạp; ở đây chỉ cần chọn một phương án định danh. Không dùng cấu hình hoặc quyền GPU của EXP-009. [Kết quả EXP-009](../EXP-009-reference-model/results.md)

Cùng danh sách ứng viên gồm cặp (vai, người trong bảng) và lựa chọn giữ nguyên; nhánh luật có thể trả lựa chọn theo đúng giao diện đó. Mọi nhánh chỉ cập nhật vai chưa biết. Khi Q nhắm tin khác, cả ba giữ nguyên theo cùng điều kiện của nền tảng. Nguồn cho cập nhật mới là S và Q; đây là ràng buộc chung khi đánh giá người kể chỉ ai. Chấm riêng quyết định do ràng buộc ép sẵn, công chọn đúng vai và công hiểu Q. Không lấy điểm đúng nhờ ràng buộc làm bằng chứng hiểu câu. Một nguồn ngoài không được dùng để xác minh danh tính thực tế trong phép so này.

## Tận dụng dữ liệu và điều kiện bỏ phép thử

Dùng lại ví dụ công khai, 20 ca và phiếu đã mở của EXP-018 để phát triển và kiểm đường chạy. Công bố điểm ở đây là chẩn đoán. Sáu câu cùng khuôn không phân xử được độ linh hoạt của một bộ đọc mới. Trước khi viết mã hay chạy model, Reviewer kiểm liệu đã có lời hội thoại hư cấu độc lập, được phép dùng tại máy, có thể đánh giá sự khác biệt giữa câu hỏi, lời thuật, lời khẳng định và cách diễn đạt lại. Kiểm các kho dev hiện có trước. Phải có ca mà luôn ghép một tên với cụm trích sẽ sai và ca mà chỉ khớp một công thức sẽ bỏ sót. Có thể dùng cùng lời mới đổi tin đích làm đối chứng, nhưng phải chấm riêng. Nếu phải tự soạn, giải thích phần thiếu, ưu tiên ít cặp đối nghịch thay đổi được kết luận; nhãn do người khác lập trước khi khóa bộ đọc và không cho người phát triển xem.

Cổng giá trị: nếu chỉ còn so khớp một công thức đã thấy hoặc chỉ kiểm được nhánh hành động do metadata quyết định, không chạy. Khi sáu ca trượt chỉ cùng một khuôn, phép bóc riêng dấu trích và phần chỉ tin có thể giải bằng cách đọc mã. Khi ca diễn đạt lại bị mất cả mệnh đề ở S, không tính nó là bằng chứng cho chất lượng cập nhật Q. Nếu không có đủ ca phân biệt và việc tạo thêm không đáng chi phí, chuyển sang phân tích cách đề cử từng vai khi S mới cung cấp một phần bằng chứng.

## Đầu ra và trần tài nguyên đề nghị

Trên từng cặp, ghi giữ ngỏ dù đủ, gán quá căn cứ, nhầm vai/người và có đủ nguồn. Tách câu khẳng định mới khỏi câu nhắc lại, câu hỏi, lời thuật, hai khả năng và lời về tin khác. Với bộ đọc cục bộ, ghi lỗi giao diện, số lượt, độ trễ và mức bộ nhớ đo được. Trần đề nghị gồm một lượt dev CPU tối đa hai phút sau nạp, tối đa hai phút nạp, nhiều nhất mười hai lượt chính và mười lăm phút tổng kể cả nạp. Nếu kỹ thuật hoặc dữ liệu không đạt cổng, giữ kết quả phần đã kiểm và ưu tiên hướng có giá trị hơn. Chưa chạy. Thông số sinh, thứ tự phương án, khuôn lời hỏi cố định, các chỉ số theo cặp, cách kiểm quota và tiêu chí dừng cần khóa trong đăng ký trước khi thực nghiệm.

[Phán quyết độc lập, giao diện và cổng dev đã đăng ký](dang-ky.md)
