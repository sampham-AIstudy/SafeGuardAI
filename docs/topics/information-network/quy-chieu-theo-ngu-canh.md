# Khi một câu có thể chỉ hai vật trong cùng ảnh

**Kết quả phân tích ngày 13/12/2026, trong phạm vi D39.** Một liên hệ giữa hai tin có thể xác định đúng ảnh mà vẫn để ngỏ người nói đang chỉ vật nào. Bài này mô tả một cơ chế ứng viên từ tín hiệu ban đầu tới lúc sửa cách hiểu. Vết dưới đây là suy luận trên giấy, chưa phải kết quả chạy Safeguard.

## Thông tin nào làm thay đổi đáp án?

Trong hai hội thoại hư cấu, giữ nguyên ảnh có hai xe và câu cuối “Chiếc này đắt quá”. Chỉ đổi câu ở giữa từ “Nhìn chiếc đỏ nhé” sang “Nhìn chiếc xanh nhé”. Bộ chấm chỉ thấy ảnh và câu cuối nhận cùng đầu vào ở hai trường hợp, nên không thể dùng màu vừa được nhắc để đổi lựa chọn. Cách chấm từng cặp vẫn dùng được nếu một phía mang ngữ cảnh thích hợp hoặc một bước sau phối hợp được ba lượt. Nếu câu giữa là “Nhìn cả hai chiếc nhé”, cả hai cách quy chiếu vẫn mở. Điều đó khác với lời khẳng định rằng cả hai chiếc đều đắt.

## Một cơ chế đã có và giới hạn của bằng chứng

Lovenia và cộng sự dùng DETR biểu diễn vật trong toàn cảnh, ghép các đầu ra với vật đã chú giải, rồi chấm từng vật theo biểu diễn của ba phát ngôn gần nhất bằng BERT hoặc GPT-2. Điểm học được ứng với nhiệm vụ nhận diện vật được nhắc. Trên phần devtest của SIMMC 2.1, DETR–GPT-2 đạt F1 60,10%, CLIP tinh chỉnh đạt 45,09%. So sánh này thay đổi nhiều yếu tố, nên chưa tách được đóng góp riêng của ngữ cảnh. Tác giả báo lỗi khi người nói đột ngột đổi vật và khi có nhiều vật phù hợp với cùng cách gọi. Khung vật và nhãn chuẩn tham gia bước ghép, nên hiệu quả tìm vật từ ảnh chat tùy ý còn mở. [Phương pháp, Bảng 2 và phân tích lỗi](https://arxiv.org/html/2302.14680v2) · [Mã ghép vật](https://github.com/holylovenia/multimodal-object-identification/blob/3e1b7b0b62bb19c0b51dda8f1d82c6914b9d933e/object_detection_prediction.py#L116-L147)

Lý thuyết Centering giải thích vì sao đối tượng đang là trọng tâm của một đoạn nói thường là ứng viên tự nhiên cho biểu thức quy chiếu kế tiếp. Áp dụng ý này sang ảnh là đề xuất của đội. Lỗi đổi vật trong nghiên cứu trên cho thấy cần cho chi tiết mới quyền mở lại tập ứng viên ngay cả khi một vật cũ đang nổi bật. [Grosz, Joshi và Weinstein, 1995](https://aclanthology.org/J95-2003/)

## Thiết kế ứng viên đi qua từng lượt

| Sự kiện nền tảng cho phép thấy | Phép xử lý đề xuất | Điều lưu lại hoặc còn bỏ ngỏ |
|---|---|---|
| Nhận ảnh A có hai xe | System 1 đề cử các vùng có thể được nhắc. | Memory giữ tham chiếu ảnh, phiên bản và các vùng đề cử. Bỏ sót vùng là một lỗi riêng. |
| “Nhìn cả hai chiếc nhé” | Attention đưa cả hai xe vào phạm vi đang xét. | Giữ căn cứ cho việc cả hai đang được bàn. Chưa có nhận định về giá. |
| “Chiếc này đắt quá” | Chấm từng vùng theo lời và ngữ cảnh. Nếu cả hai còn hợp lý, giữ hai cách gán lời nhận xét cho xe. | Lưu một phát ngôn, hai cách đọc và căn cứ của từng cách. Có thể để mở khi việc phân biệt chưa ảnh hưởng đến kết luận nào. |
| Vài lượt sau, cùng người nói viết “Lúc nãy mình nói chiếc đỏ” | Lời đính chính gợi lại nhận xét về giá. System 2 đối chiếu người nói, thời điểm, màu và hai vùng ảnh. Nếu có nhiều nhận xét phù hợp thì yêu cầu Attention tìm lại các lượt trung gian. | Nếu đủ căn cứ, ưu tiên xe đỏ từ lúc có lời đính chính. Giữ khả năng phát lại trạng thái chưa rõ ở lượt trước. |
| Người dùng sửa chú thích hoặc nền tảng thu hồi quyền đọc ảnh | Rà các nhận định dựa vào chính phần nguồn vừa đổi. Xét những đường hỗ trợ độc lập còn được phép dùng. | Lời đính chính có thể còn cho biết người nói dùng từ “đỏ”, dù việc kiểm vùng ảnh tương ứng đã mất căn cứ trực quan. |

Chuỗi liên hệ có ích theo hai chiều. Từ lời đính chính, hệ lần về phát ngôn có cách đọc chưa rõ rồi mở đúng ảnh. Từ ảnh hoặc chú thích vừa đổi, hệ tìm những cách đọc đang phụ thuộc vào phần đó. Hai đường phục vụ hai câu hỏi khác nhau. Một cạnh “liên quan” vô hướng có thể dẫn về tin cần đọc, nhưng tự nó không quyết định nhận định nào cần sửa. Sự kiện trả lời do nền tảng cung cấp cũng chỉ xác định tin đích. [Vòng đời nguồn trong Lab](message-graph-engineering.md) · [Phát hiện liên hệ muộn](late-linking.md)

## Điều có thể đổi lựa chọn

Với hội thoại ngắn, đọc lại phần lịch sử được phép xem rồi dựng quan hệ khi cần là phương án đối chiếu có sức nặng. Nó tránh giữ lâu một diễn giải sai, nhưng phải làm lại việc tìm đối tượng. Lưu các ứng viên và căn cứ có thể giúp khi quay lại chuyện cũ hoặc sửa tin, với chi phí cập nhật và nguy cơ bỏ quên đối tượng nằm ngoài danh sách. Dynamic Graph và Clef-omni đều có thể tham gia nếu cung cấp được dữ kiện cần ở bước tương ứng. Chưa có căn cứ để chọn cách lưu hoặc bộ chấm chính thức.

Nếu cần phân biệt các phương án, trước hết xét ba lỗi riêng: vật đúng có được đề cử không, lời nói có được gắn đúng hoặc để mở khi đủ ứng viên không, và lời đính chính có sửa đúng nhận định không. So cả trường hợp cần giữ trọng tâm cũ lẫn trường hợp cần rời nó. Ở V1, chọn được nguồn và hiểu đúng hành động đã cho kết quả khác nhau; EXP-017 là mốc đối chiếu hiện có, không đo quy chiếu chữ–ảnh. Hiệu quả tiếng Việt, âm thanh, hội thoại dài và chi phí duy trì quan hệ vẫn chưa được đo. [Bằng chứng V1](../../experiments/EXP-017-integrated-v1/results.md)

## Khi việc đang bàn bị ngắt quãng

Ở lượt “Lúc nãy mình nói chiếc đỏ”, ví dụ đã cho sẵn dấu hiệu quay lại. Khó hơn là hiểu một câu trả lời ngắn sau khi hai người vừa xen sang việc khác. Giả sử An hỏi “Có giữ xe đỏ đến mai không?”, rồi hỏi thêm “Mang mũ bảo hiểm được chứ?”. Bình trả lời “Mũ thì được”. Câu kế của Bình quyết định phần nào của lịch sử đáng đọc lại.

| Lời tiếp theo của Bình, mỗi hàng là một diễn tiến riêng | Căn cứ có tại lượt đó | Cách đọc ứng viên |
|---|---|---|
| “Còn chiếc đỏ thì mình giữ đến trưa.” | “Chiếc đỏ”, “giữ” và hạn giờ khớp câu hỏi còn bỏ ngỏ. | Quay về đúng việc giữ xe, cập nhật thời hạn. |
| “Mũ thì mình giữ đến trưa.” | Cùng động từ “giữ”, nhưng “mũ” chỉ đích danh đối tượng mới. | Gắn hạn giờ với mũ. Chuyện giữ xe vẫn mở. |
| “Giữ đến trưa nhé.” | “Giữ” khớp việc giữ xe, còn mũ là vật vừa được nhắc và cũng có thể giữ. | Ưu tiên có điều kiện theo ngữ cảnh. Giữ hai cách đọc nếu hệ quả phụ thuộc vật nào được giữ. |

Đây là phân tích trên giấy. Cấu trúc đoạn hội thoại có thể gợi lại việc bị xen ngang khi đoạn phụ kết thúc. Một cơ chế khác dành chỗ cho ít thông tin đang hoạt động, rồi gọi lại nội dung cũ theo tín hiệu trong câu mới. Walker đưa ra những dự đoán khác nhau về ảnh hưởng của độ dài đoạn xen ngang; Grosz và Gordon phản biện rằng các ví dụ ngôn ngữ còn có cách giải thích theo cấu trúc. Tài liệu chưa phân xử kiến trúc cho Safeguard. [Grosz và Sidner](https://aclanthology.org/J86-3001/) · [Walker](https://aclanthology.org/J96-2005/) · [Phản biện của Grosz và Gordon](https://aclanthology.org/J99-4006/)

**Hệ quả cho ứng viên.** Ngoài vật vừa nhắc, Memory có thể giữ câu hỏi còn mở cùng người hỏi, hành động và căn cứ. Attention dùng cả câu hỏi ấy lẫn vật đang nổi bật để đề cử cách đọc; một danh từ rõ trong tin mới có thể đảo thứ tự. System 2 kiểm điều kiện mà từng cách đọc kéo theo, chẳng hạn chỉ được coi là đã hẹn giữ xe khi đủ căn cứ gắn lời hẹn với xe. Khi phát lại lịch sử, cùng các ứng viên có thể được dựng lại trực tiếp từ tin gốc. Chỉ thấy đúng đáp án ở hàng đầu chưa đủ để quyết định nên duy trì thêm trạng thái. Hai hàng sau cho thấy cái giá của việc luôn ưu tiên chuyện dở dang hoặc luôn chọn vật gần nhất.
