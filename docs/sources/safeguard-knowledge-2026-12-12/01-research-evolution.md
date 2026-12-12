# 01 — Hành trình hình thành hiểu biết

Mốc 11–12/12/2026. Phần đầu là hồi dựng có căn cứ từ phần trao đổi trước được truy xuất dưới dạng tóm tắt; phần cuối đối chiếu với lời người dùng được lưu tại [08](08-discussion-record.md). Các mốc dưới đây là thứ tự phát triển lập luận, không phải các quyết định D mới.

## 1. Từ RAG đến câu hỏi về không gian thông tin

Hình dung khởi đầu: RAG lấy thông tin → LLM suy luận → Warning. Công thức này hữu ích ở mức đường chạy tổng quát nhưng che đi các vấn đề về cái gì cần được nhớ, cái gì liên quan, vì sao một chi tiết trước đó lại trở thành căn cứ khi xuất hiện tin nhắn mới và làm sao tránh bỏ qua điều chưa biết phải tìm.

Điểm xuất phát của ý tưởng ELKG (Evolving Latent Knowledge Graph) là một mạng thông tin được hình thành và biến đổi theo thời gian, có biểu diễn bên trong cho phép tính toán các liên hệ. Ban đầu hình dung node có thể chứa embedding của một đối tượng thông tin, các quan hệ được tính trong không gian tiềm ẩn. Đơn vị thông tin, hàm đánh giá liên hệ và ý nghĩa của vector chưa xác định.

**Phản biện quan trọng:** cosine tính được về mặt số học không đồng nghĩa cosine có ý nghĩa đối với quan hệ cần tìm. Nếu hai biểu diễn không được học hoặc xây dựng để khoảng cách phản ánh điều cần biết, khoảng cách không tự mang ý nghĩa. Đây là vấn đề về cơ chế tạo biểu diễn và mục tiêu học, không phải lỗi công thức cosine.

Ví dụ một ảnh xe máy và câu “Chiếc này đắt lắm” có thể liên hệ rất mạnh trong hội thoại mà không nhất thiết giống nhau về đặc trưng bề mặt. Không thể coi semantic similarity là toàn bộ khái niệm liên quan.

## 2. Obsidian, Second Brain: mạng hỗ trợ hiểu chứ không phải chủ thể hiểu

Người dùng dùng hình ảnh Obsidian để giải thích điều mong muốn (câu “Bạn cứ hiểu như là obsidian ấy” xuất hiện trong phần truy xuất được). Một hệ tri thức được liên kết có thể hỗ trợ suy luận mà không cần bản thân graph phải suy luận. Cách trình bày bằng graph không có nghĩa khoảng cách bố trí node là khoảng cách ngữ nghĩa. Các liên kết trong wiki/Obsidian thường do người viết tạo hoặc dựa trên tham chiếu văn bản; không phải cơ chế tự động hiểu mọi liên hệ.

Karpathy/LLM Wiki cũng được dùng như điểm so sánh: nếu một LLM phải đọc và tạo toàn bộ các liên kết thì phần mạng vẫn phụ thuộc năng lực của LLM đó. Mong muốn là tìm cơ chế nhận biết và liên hệ có thể hoạt động như một năng lực riêng, hiệu quả, không yêu cầu suy luận sâu mỗi lần.

Không phải loại bỏ ML/DL hay LLM. Ngược lại, một cơ chế có khả năng tổng quát hóa từ dữ liệu có thể cần thiết vì quy tắc cứng khó bao phủ các cách giao tiếp đa dạng. Không có quyết định bắt buộc dùng embedding, wiki hay một mô hình cụ thể.

## 3. Quay lại bản chất: Perception, Memory, Attention

Người dùng yêu cầu bỏ bớt thuật ngữ phức tạp, không biến bài toán thành việc chọn framework hay context engineering. Giữ ba vấn đề ở mức chức năng:

- **Perception:** nhận biết thông tin và các liên hệ có thể nhận ra ngay khi thông tin đến.
- **Memory:** giữ thông tin và liên hệ đã nhận biết để không phải hiểu lại từ đầu.
- **Attention:** từ diễn tiến hiện tại, liên tưởng và khai thác những phần trước đó liên quan.

Không coi đây là ba cơ quan tách biệt trong não hoặc ba module kỹ thuật phải chạy tuần tự. Chúng là những vấn đề cần giải quyết trong xử lý hội thoại. Multimodal RAG là hướng tham khảo, không phải kết luận kiến trúc.

Ví dụ những câu “Sớm thế”, “Em cũng thế”, “Thôi để tháng sau”, “Vẫn chưa được à?” chỉ có nghĩa đầy đủ khi liên hệ với bối cảnh đã có. Con người thường nhận biết sự liên hệ này một cách nhanh, không cần diễn giải dài về mọi đối tượng hay quan hệ. Một nội dung đến sau cũng có thể làm thay đổi cách hiểu nội dung đến trước.

Các thảo luận về tâm lý học nhận thức, trí nhớ, quy chiếu và giao tiếp đã giúp nêu hiện tượng, nhưng ở mốc này chưa có lý thuyết hoàn chỉnh về cơ chế tính toán của nó. Không suy từ một phép tương tự với con người ra kiến trúc bắt buộc. Chi tiết các bài báo từng được nhắc cần đọc lại nguồn trước khi dùng làm căn cứ; không sao chép lại số liệu chưa xác minh.

## 4. System 1 và System 2

Người dùng đặt hai vai trò chức năng: System 1 nhận biết những điều “đập ngay vào mắt là thấy”; System 2 suy luận ý nghĩa sâu xa hơn dựa trên thông tin và mối liên hệ System 1 đã nhận ra. Nhận biết nhanh có thể bao gồm diễn giải nhẹ (chẳng hạn biết “chiếc này” đang chỉ ảnh xe vừa gửi), không chỉ nhận dạng pixel, chữ hoặc keyword. Ngược lại, suy ra một ý đồ từ một chuỗi hành vi là việc khác.

Ứng viên công nghệ ở giai đoạn đầu: Jev cho System 1; GPT, Claude, Qwen hoặc model mạnh khác cho System 2. Đây là cách đặt câu hỏi kỹ thuật, không phải lựa chọn chính thức. Mô hình hai hệ thống là phép tương tự chức năng; không tuyên bố mô phỏng đúng cơ chế thần kinh của con người.

## 5. Từ khái niệm mạng thông tin sang graph từng tin nhắn

Đề xuất cụ thể của người dùng (hồi dựng từ phần trước): mỗi node là một tin nhắn thực tế; khi tin mới đến, System 1 đánh giá mức liên quan của nó với **từng tin nhắn trước đó** trong hội thoại; điểm phần trăm trở thành trọng số cạnh. Các liên hệ tích lũy được giữ lại. Khi cần liên tưởng, đi từ tin hiện tại qua mạng, khai thác chuỗi hoặc nhánh liên kết, không chỉ lấy top-k tin có điểm trực tiếp cao với tin mới.

Điểm khác so với đề xuất ELKG ban đầu: đơn vị node đã cụ thể hơn; chưa cần biểu diễn mọi đối tượng thông tin thành một embedding hay ép quan hệ là cosine. Việc hình thành edge là một bài toán học/đánh giá quan hệ. Memory không chỉ lưu từng tin rời rạc; nó lưu dấu vết liên hệ đã hình thành. Các hệ quả toán học và câu hỏi mở nằm ở [02](02-conceptual-mechanism.md).

Đây là cấu trúc ứng viên để tiếp tục hiểu cơ chế. Không đồng nhất với quyết định chính thức về V2, cũng không mặc định bỏ kiến trúc hay dữ liệu thử nghiệm đã có.

## 6. Nút thắt đa phương thức: không thể đánh đồng text với toàn bộ thông tin

Khi xem xét ảnh, âm thanh, video, xuất hiện hai khó khăn:

1. Một model chuyên đánh giá có thể không hỗ trợ hết các phương thức. Chuyển âm thanh, hình ảnh/video thành bản chép lời hoặc mô tả bằng text chắc chắn làm mất những đặc điểm của tín hiệu mà bản mô tả không giữ. Không thể biết trước mọi đặc điểm nào sẽ hữu ích trong hội thoại sau này.
2. Dùng nhiều model khác nhau để đánh giá các tổ hợp phương thức tạo ra các điểm không mặc định so sánh được với nhau. Cùng 90% có thể mang ý nghĩa, năng lực và độ tin cậy khác nhau; không thể tin trọng số chỉ vì chúng có chung miền số.

Assistant từng đề xuất nhiều model, chuẩn hóa, calibration, độ tin cậy riêng và các cách xử lý tổ hợp. Người dùng phản đối vì các phương án chưa đem lại lời giải thỏa đáng và làm cuộc thảo luận phức tạp. Trạng thái tại mốc đó: **chưa có phương pháp đáp ứng yêu cầu System 1 đa phương thức được nhận diện**. Không cần vội thiết kế tầng vá lỗi. Xem [03](03-multimodal-information.md).

## 7. Từ giác quan đến các hình thức chứa thông tin

Người dùng quay lại việc con người đọc/xem/nghe tin nhắn bằng mắt và tai. Video là dữ liệu thị giác thay đổi theo thời gian, có thể kèm âm thanh đồng bộ. Text là ngôn ngữ có thể được truyền qua thị giác hoặc thính giác, không nhất thiết là nguồn gốc chung duy nhất của mọi thông tin.

Các ví dụ đường link dẫn đến website dọa ma và file DOC được giới thiệu là báo cáo cho thấy tin nhắn có thể chứa hoặc dẫn đến nội dung đa dạng. Assistant chuyển hướng sang bài toán quyền tiếp cận, người dùng đính chính: đối với nghiên cứu năng lực cốt lõi đang xét, hãy giả định xử lý toàn bộ thông tin được cung cấp trong hội thoại, kể cả nội dung link và tài liệu. Không kéo việc cấp quyền/quan sát thành điều kiện giải bài toán nhận biết. Điều đó không hủy bỏ D8 hoặc quy định an toàn ở cấp sản phẩm (xem [06](06-vision-and-handoff.md)).

Ở thời điểm này, tự huấn luyện một System 1 đa phương thức có vẻ là con đường có thể phải đi. Người dùng nhận xét độ phức tạp đã tăng rất nhiều so với RAG → LLM → Warning. Đây là nhận định định tính về phạm vi/nút thắt, không phải một kết quả đo độ phức tạp theo cấp số nhân.

## 8. Phân biệt biết và hiểu

Người dùng phản biện: “Bạn hiểu bài toán hay chỉ là biết? Hiểu tức là chúng ta sẽ cần hiểu cả cách giải quyết nữa cơ, chứ đây là mức biết thôi.”

Không được coi việc phân rã bài toán, đặt tên khái niệm, tìm thấy thuật ngữ hoặc xác định danh sách yêu cầu là đã hiểu cách giải. Cần chỉ ra cơ chế, vì sao nó có thể làm được việc cần thiết, điều kiện và giới hạn của nó. Đây là chuẩn phương pháp luận cần giữ cho toàn bộ công việc tiếp theo. Tìm phương pháp có căn cứ không đồng nghĩa phải tự chạy lại benchmark đã công bố trong mỗi lượt nghiên cứu.

## 9. Bước ngoặt: tìm thấy Clef-omni

Khi người dùng hỏi đã tìm ra giải pháp nào, assistant đưa ra các hướng decision model đa phương thức, reranker, biểu diễn chung và fine-tuning. Clef-omni của Cloudflare nổi bật vì sử dụng Qwen3-Omni làm backbone, nhận text/image/audio/video trong cùng một cơ chế, trả điểm/phân phối theo câu hỏi mà không sinh lời giải dài. Phương pháp kỹ thuật đã có, không còn buộc phải tự đào tạo một model đa phương thức từ số không hoặc phối hợp nhiều bộ chấm điểm độc lập. Tài liệu gốc đã được mở lại trong khi lập hồ sơ; xem [04](04-clef-omni.md).

Assistant tập trung vào hạn chế và thiếu benchmark chuyên biệt. Người dùng chỉnh lại trọng tâm: không phải đang hỏi model đã đủ tốt chưa; nó đã giải quyết phiền toái lớn nhất — xử lý đa phương thức. Link/tài liệu là những hình thức chứa các phương thức ấy, không cần coi là giác quan mới. Từ đây cần tách câu hỏi về **có phương pháp hiện thực hóa** khỏi câu hỏi về **mức chất lượng của phương pháp trên Safeguard**.

## 10. Mốc cần bảo toàn

Trước khi tiếp tục nghiên cứu, người dùng yêu cầu viết bộ tài liệu bảo toàn tri thức, lý do, quyết định, định hướng, thuật ngữ và nội dung trao đổi vì ảnh hưởng lớn tới Vision. Không chỉ ghi “dùng Clef-omni” mà phải giữ được toàn bộ chuỗi lý do vì sao ứng viên này có giá trị. Người đọc sau phải hiểu những hướng đã được xem xét, vì sao chưa chọn, đâu là kết luận của người dùng và đâu là phân tích của assistant.
