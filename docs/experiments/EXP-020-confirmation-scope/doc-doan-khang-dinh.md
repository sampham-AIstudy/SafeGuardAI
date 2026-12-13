# Tìm đoạn chứa điều người nói nhận đã kiểm

## Quyết định nghiên cứu sau hậu kiểm

Câu hỏi hẹp nhất chưa được phân xử là liệu một bộ đọc có chọn đúng **đoạn mang nội dung được khẳng định** khi người nói cũng nhắc phương án còn lại. Trong lời Hà, cả tên phiếu đúng lẫn sai đều xuất hiện. Danh sách người và tên lấy hoàn hảo từ văn bản vẫn không xác định được Hà kiểm tờ nào. Ngược lại, chọn đúng vế của Hà chưa đủ để nói “cùng đích”: phải tìm được câu Bình nối tên phiếu ấy với vị trí, rồi so với nơi Mai yêu cầu ở phiên bản đang được đọc. Đó là ba phép kiểm khác nhau. Trong cặp đã mở, nhịp 8 chỉ thay yêu cầu và tái dùng lời Hà. Đối với riêng việc chọn vế của Hà chỉ có hai lời khác nhau. [Nguồn gốc, đầu ra và mẫu số](hau-kiem-60b183c.md)

**So các cách giải.** Bổ sung “góc” và tìm ở cả hai phía của động từ có thể sửa lỗi đã thấy nhưng không kiểm được cách xử lý một thứ tự mệnh đề khác. Nếu chỉ cấp hai danh từ rồi hỏi danh từ nào có mặt, cả hai đáp án đều đúng ở cả hai vế. Đọc lại bằng mô hình ngôn ngữ cục bộ có chi phí cao hơn, nhưng có thể kiểm trên lời đổi trật tự mà không thêm mẫu tiếng Việt theo từng câu. Buộc mô hình chọn một đoạn *có sẵn* giúp phân biệt lỗi giải nghĩa với lỗi chép sai trích dẫn từng gặp ở EXP-011. Phương pháp này chỉ đo việc chọn trong các đoạn mà bộ chia văn bản thực sự đưa ra; phải ghi riêng trường hợp chia sai hoặc thiếu đoạn. [Lỗi trích dẫn EXP-011](../EXP-011-source-selection/results.md) · [Lỗi tham chiếu vượt bảng EXP-009](../EXP-009-reference-model/results.md)

## Đề nghị tiền kiểm cho chẩn đoán phát triển

- Tái dùng lời đã mở của Hà và đối chứng ở họ ca cũ khác, có phủ định, tường thuật hoặc phần việc được đặt trước động từ. Ưu tiên một ví dụ cần để ngỏ. Không tạo lời mới chỉ để đủ số lượng. Tránh coi cùng một lời được dùng tại hai mốc là hai quan sát. Cần phiếu cho *đoạn*, không kế thừa nhãn cảnh báo toàn hội thoại.
- Cho cả hai cách đọc cùng toàn văn, cùng câu hỏi trung tính và các đoạn được tách tự động theo dấu câu. Kiểm trước việc dấu phẩy có tách tên phiếu khỏi vị từ hay không. Cho phép chọn một nhóm đoạn liền nhau hoặc để ngỏ. Giữ cả các đoạn gây nhiễu. Không cấp danh sách tên đúng, vai hay nhãn khẳng định. Lưu căn cứ trước khi xem đáp án.
- Đối chứng rẻ dùng vị trí của lời nhận đã kiểm và biên mệnh đề. Xét ứng viên Qwen3-4B Q4_K_M cùng bộ chạy CPU đã có trên máy, một mẫu hỏi cố định, đầu ra ngắn bị giới hạn trong các chỉ số hợp lệ. Chỉ chạy nếu thiết kế còn phân biệt được hai cách đọc sau khi xét các đường tắt về dấu câu và vị trí. Không dùng mô hình để tự chấm.
- Chấm riêng việc tìm đúng nội dung mà người nói nhận, bỏ phần họ chỉ nhắc, và giữ ngỏ khi nguồn không đủ. Không chấm là hiểu cả hội thoại hay tự phát hiện quan hệ: câu hỏi đã được cấp. Ghi riêng CPU lúc tải, lúc đọc, số lần gọi, giờ thực và lỗi định dạng. Nếu luật nhẹ đạt cùng mức trên toàn bộ vật liệu hoặc đáp án do dấu câu quyết định, không có lý do chạy mô hình trên lô này. Nếu phần cần phân biệt nằm ở ánh xạ giữa hai tin, đổi câu hỏi sang phép nối đó trước khi cấp tài nguyên.

Máy có sẵn tệp Qwen3-4B Q4_K_M và chương trình llama-server CPU. Mới kiểm sự hiện diện, chưa nạp mô hình hoặc đo tốc độ. Reviewer cần xác định dữ liệu thực sự có phép đối chứng phân biệt và ngân sách đủ trước mọi lượt chạy. Đây là đề nghị nghiên cứu, chưa phải lựa chọn bộ đọc sản phẩm.

## Kết luận tiền kiểm và phép bỏ một nguồn

Không chạy mô hình chọn đoạn. Ở hai lời Hà, lấy vế ngăn bằng dấu chấm phẩy chứa “tôi đã kiểm tra” giữ được cả phiếu lẫn nội dung đã kiểm. Đây là kết luận khi đọc hai câu đã mở. Nó cũng không đòi hỏi lưu quan hệ từ lượt trước. [Văn bản ở các nhịp 2, 6, 7 và 8](/home/g3m/OpenBot/Shared/EXP-020-D18/lo-60b183c/input.json)

Bình đặt tên hai chỗ cho **tổ mình hôm nay**. Khi dùng quy ước của Bình, phiếu Mảnh-Vàng ứng với góc dưới, Sợi-Non ứng với góc trên. Ở vế Hà kiểm Mảnh-Vàng, địa điểm được kiểm khớp yêu cầu của Mai trước sửa và khác sau sửa. Ở vế Hà kiểm Sợi-Non, thứ tự đảo lại. Hà chỉ nói đã kiểm vị trí ghi ở bảng. Cả hai cách ghép đều để ngỏ việc Hà có duyệt chuyển thẻ Dải-Con hay không.

Nếu bỏ riêng lời Bình, giữ nguyên từng chữ của Mai và Hà, ta có thể hoán đổi hai cách đặt tên vị trí mà không làm sai bất kỳ câu nào còn lại. Phép hoán đổi đảo kết quả so đích tại cả bốn mốc phân biệt. Vì thế mỗi mốc vẫn xác định được phiếu Hà nói đã kiểm và góc Mai yêu cầu, nhưng quan hệ giữa chúng phải để ngỏ. Đây là giới hạn thông tin của người đọc, chưa phải kết quả đo bộ đọc. Với đủ ba tin, một người đọc lại tìm được cả chuỗi. Dữ liệu này chưa phân xử được lợi ích của việc lập quan hệ sớm. Mã khóa chỉ chép lời Bình ở nhịp 2 ra lời giao và kết thúc lời gọi mà không giữ trạng thái. Không thể suy từ câu chép ấy rằng hệ đã tạo hai quan hệ. [Bộ đọc đã khóa](../../../experiments/exp020/read.py)
