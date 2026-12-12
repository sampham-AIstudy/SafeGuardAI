# 07 — Thuật ngữ và cách diễn giải

Nghĩa làm việc trong cuộc trao đổi, không phải một hệ thuật ngữ mới cần bắt buộc áp dụng toàn dự án. Ưu tiên cách diễn đạt đơn giản, đúng bản chất.

| Thuật ngữ | Nghĩa trong hồ sơ | Không đồng nhất với |
|---|---|---|
| Perception (nhận biết) | Nhận biết nội dung và những quan hệ dễ thấy trong bối cảnh hội thoại. | Chỉ OCR, NER, phát hiện vật thể hay chuyển thành text. |
| Memory (ghi nhớ) | Giữ thông tin đã tiếp nhận và mạng liên hệ để dùng về sau. | Bản thân năng lực suy luận; chỉ vector database. |
| Attention (chú ý/liên tưởng) | Khai thác phần thông tin và chuỗi liên hệ hữu ích cho điều đang cần hiểu. | Attention weights của transformer; tên một thuật toán duyệt cố định. |
| System 1 | Vai trò nhận biết nhanh điều “đập ngay vào mắt là thấy”; có thể dùng diễn giải nhẹ. | Thiết kế S1/S1-lean trong repo; chỉ một model cố định; bộ phân loại nguy cơ. |
| System 2 | Vai trò suy luận ý nghĩa sâu hơn trên nội dung và liên hệ đã biết. | Một model cụ thể; chỉ kết luận từ điểm cạnh. |
| Reasoning | Quá trình hiểu, suy luận, xét giả thuyết và căn cứ. | Decision hoặc Policy. |
| Decision | Đánh giá nguy cơ, xem có đủ căn cứ cho quyết định. | Điểm liên quan; riêng output của decision model. |
| Policy | Quy tắc và trạng thái hiển thị, cập nhật, thu hồi cảnh báo. | Bản thân suy luận về tình huống. |
| Information Space | Không gian chứa thông tin và bối cảnh, thay đổi theo thời gian. | Bắt buộc là vector space hay graph duy nhất. |
| Information Network | Mạng lưới liên hệ giữa các thông tin, gồm quan hệ rõ ràng và chưa được khám phá. | Tập quan hệ đều đã xác minh đúng. |
| Dynamic Graph | Đồ thị ứng viên được tích lũy khi có tin nhắn mới, với cạnh có trọng số. | Khẳng định đã giải quyết mọi sửa/xóa/phiên bản. |
| Node | Một tin nhắn thực tế trong đề xuất cụ thể của người dùng; có thể chứa nhiều phương thức. | Từng từ, từng vật thể hoặc embedding bắt buộc. |
| Edge | Liên kết đánh giá giữa tin mới và tin trước trong graph. | Khẳng định sự thật hay bằng chứng lừa đảo. |
| Weight | Điểm mức liên quan trên cạnh; cách xác định còn mở. | Xác suất lừa đảo, confidence, cosine hoặc điểm tương tự mặc định. |
| Relevance (liên quan) | Mối liên hệ hữu ích để hiểu nội dung/tình huống trong hội thoại; nghĩa vận hành còn phải làm rõ. | Chỉ tương đồng nội dung/chủ đề. |
| Similarity (tương đồng) | Độ giống nhau theo một biểu diễn/tiêu chí. | Quan hệ tham chiếu, tiếp nối, nguyên nhân, bổ sung hay đối lập nói chung. |
| Multi-hop | Khai thác qua nhiều cạnh, tìm lại thông tin liên quan gián tiếp. | Bằng chứng tính bắc cầu của quan hệ hoặc nhân xác suất tự động. |
| ELKG | Evolving Latent Knowledge Graph, tên làm việc của ý tưởng mạng thông tin tiềm ẩn trước đó. | Kiến trúc được chốt; tên bắt buộc của graph hiện nay. |
| Embedding | Biểu diễn vector được tạo để phục vụ nhiệm vụ tính toán cụ thể. | Bản sao đầy đủ của nội dung hay bảo đảm mọi khoảng cách có ý nghĩa. |
| Cosine similarity | Độ tương đồng hướng giữa vector; ý nghĩa phụ thuộc biểu diễn. | Mức độ liên quan hội thoại tự nhiên mặc định. |
| RAG | Truy xuất thông tin để hỗ trợ model sinh/suy luận. | Giải pháp tự động cho toàn bộ perception/memory/attention. |
| Multimodal RAG | Khai thác nhiều dạng thông tin cho truy xuất và suy luận; hướng tham chiếu. | Một kiến trúc đã chọn cho Safeguard. |
| Modality (phương thức) | Dạng tín hiệu hoặc biểu diễn mà model xử lý, ví dụ text, image, audio, video. | Đơn vị tin nhắn, tài liệu, đường dẫn hoặc giác quan ở cùng cấp phân loại. |
| Thị giác / thính giác | Hai kênh chính con người dùng để nhận tin qua nền tảng nhắn tin thông thường. | Mệnh đề AI bắt buộc có đúng hai encoder. |
| Document | Vật chứa nội dung và cấu trúc, có thể gồm nhiều dạng media. | Một phương thức giác quan mới; chỉ là text. |
| Link | Tham chiếu tới nguồn nội dung. | Nội dung nguồn đã được hiểu chỉ bằng việc đọc chuỗi URL. |
| Loss of information | Chi tiết tín hiệu không được giữ trong biểu diễn thay thế (như caption, transcript). | Khẳng định mọi chuyển đổi đều lossy; mã hóa byte lossless là trường hợp khác. |
| Decision model | Model trả nhận định/điểm trên các phương án theo schema, ví dụ Jev, Clef-omni. | Decision của Safeguard về cảnh báo nguy cơ. |
| Backbone | Phần model nền mang năng lực biểu diễn/nhận biết đã học. | Cơ chế đánh giá hội thoại đã huấn luyện sẵn hoàn hảo. |
| Joint schema head | Head của Clef-omni đọc hidden states và chấm các phương án của câu hỏi. | Bộ duyệt graph hoặc module cảnh báo. |
| Noul | Dạng hỏi xác suất một nhận định đúng. | Mức độ mạnh của liên hệ. |
| Choice | Dạng hỏi chọn giữa các phương án. | Yêu cầu graph phải lưu loại cạnh. |
| Score | Dạng hỏi thang mức, có điểm kỳ vọng từ phân phối. | Xác suất đúng hay một định nghĩa relevance đã xác lập. |
| Calibration | Hiệu chỉnh sự phù hợp của điểm/xác suất với kết quả tham chiếu. | Nâng khả năng hiểu media một cách tự động. |
| Confidence | Độ tin cậy của một đánh giá theo cơ chế model. | Mức độ liên quan hoặc bằng chứng khách quan. |
| Brier score | Thước đo sai số xác suất; Clef dùng trong post-training. | Bảo đảm mọi xác suất trên dữ liệu mới chính xác. |
| LoRA | Huấn luyện adapter hạng thấp, tận dụng model nền. | Huấn luyện model từ đầu. |
| MoE | Kiến trúc nhiều chuyên gia, chỉ một phần tham số hoạt động với đầu vào. | Bộ nhớ chỉ cần chứa số tham số active. |
| Biết và hiểu | Biết là nêu được bài toán; hiểu đòi nắm được cơ chế/cách giải và giới hạn theo yêu cầu người dùng. | Tìm ra thuật ngữ hoặc liệt kê model là đã hiểu. |

## Các phân biệt cần nhớ khi đọc lại

1. Mức độ liên quan ≠ xác suất có liên hệ ≠ độ tin cậy ≠ nguy cơ.
2. Hình thức mang thông tin ≠ bản chất thông tin ≠ giác quan tiếp nhận.
3. Có phương pháp thực hiện ≠ chứng minh đủ chất lượng trên Safeguard.
4. Mạng lưu và liên tưởng ≠ chủ thể suy luận; kết luận nguy cơ không nên tự củng cố biểu diễn.
5. Hướng ứng viên ≠ phê duyệt kiến trúc; System 1 ≠ S1 trong repo.
