# 03 — Bản chất thông tin đa phương thức

## 1. Hai kênh tiếp nhận, nhiều hình thức nội dung

Trong phạm vi đọc/xem/nghe tin nhắn thông thường, con người chủ yếu dùng mắt và tai. Đây là cách quay lại bản chất để nhìn rõ vấn đề, không phải suy ra hệ AI chỉ cần đúng hai encoder.

| Hình thức | Tín hiệu/đặc điểm có thể chứa |
|---|---|
| Text | Ngôn ngữ, ký hiệu, cách trình bày |
| Image | Hình dạng, màu sắc, bố cục, chữ và chi tiết thị giác |
| Audio | Lời nói, giọng điệu, nhịp, ngắt quãng, âm thanh nền |
| Video | Hình ảnh biến đổi theo thời gian; có thể kèm âm thanh đồng bộ |
| Document | Tập hợp chữ, hình ảnh, bảng, biểu đồ, bố cục, cấu trúc và có thể media khác |
| Link/website | Tham chiếu tới nguồn; nội dung nguồn có thể gồm nhiều dạng trên, động theo thời gian |

Không xếp link, document như các giác quan mới, cũng không đơn giản hóa chúng thành chuỗi URL hoặc text trích xuất. Document là vật chứa/cấu trúc thông tin; link là tham chiếu dẫn tới nội dung. Nhiều dạng thông tin không thuộc cùng một cấp phân loại. Đây là điểm phù hợp với Vision §5.1 và nghiên cứu biểu diễn trước đó.

## 2. Chuyển về text chắc chắn làm mất thông tin theo nghĩa đang xét

Người dùng nhấn mạnh không phải chỉ “có nguy cơ” mất. Nếu lấy lời chép audio hoặc mô tả ảnh/video bằng ngôn ngữ tự nhiên để thay thế tín hiệu gốc, thì nhiều đặc điểm của tín hiệu gốc không được bảo toàn. Không có cách đảm bảo mô tả trước mọi thuộc tính có thể trở nên quan trọng đối với hội thoại về sau. Hai ảnh hay hai giọng nói khác nhau có thể cho ra đúng một bản mô tả hoặc transcript.

Ví dụ “Anh không sao đâu” có thể có cùng transcript nhưng khác giọng điệu. Ví dụ ảnh xe có thể chứa biển số, chữ, đặc điểm hoặc bố cục mà một bản caption “ảnh chiếc xe” không nói tới. Trong video, một sự kiện diễn ra ngắn hoặc sự tương ứng giữa lời nói và hành động có thể không được nêu trong bản tóm tắt.

Phân tích bổ sung để tránh hiểu nhầm: “chuyển về text” ở đây là **mô tả ngữ nghĩa hoặc chép lời**, không phải mã hóa lossless toàn bộ byte thành ký tự (base64 chẳng hạn). Mã hóa lossless không làm model văn bản hiểu được tín hiệu như thị giác/thính giác. Việc mất thông tin không có nghĩa mọi mô tả text đều vô dụng; nó bác bỏ việc xem mô tả là thay thế đầy đủ cho nội dung gốc.

Model đa phương thức cũng dùng biểu diễn nội bộ, có thể giảm độ phân giải, lấy mẫu hoặc giới hạn context. Nhận trực tiếp media loại bỏ nút thắt bắt buộc diễn đạt bằng text, không chứng minh bảo toàn từng bit hay từng chi tiết. Việc lưu hoặc sử dụng bản gốc là một vấn đề khác với phép biểu diễn đầu vào. Không tự biến phân biệt này thành đề xuất thêm tầng model hoặc lưu trữ mới.

## 3. Ví dụ của người dùng: website và tài liệu

### Website

```
A: Ây
A: [link] xem đi.
B: Gì đây?
```

Sau đó B nhấn vào đường liên kết và nó ra một website dọa ma. Cách hiểu cuộc trò chuyện không chỉ nằm trong ba dòng chữ. Nội dung website mới cung cấp thông tin cần thiết để hiểu A có thể đang trêu B. Đây là ví dụ về ngữ nghĩa hội thoại, không phải một ca lừa đảo đã được xác định.

### Tài liệu

```
A: Ây
A: [file doc] đọc đi.
B: Gì đây?
A: Tài liệu báo cáo đấy <icon mặt cười>
```

Tài liệu có thể gồm chữ, ảnh, bảng, biểu đồ và cách bố trí. Lời A giới thiệu tài liệu không thay thế nội dung của tài liệu. Việc System 1 nhận biết tin nhắn cần xét những gì được cung cấp trong hội thoại, bao gồm cả nội dung ấy.

### Đính chính phạm vi

Assistant từng kéo trọng tâm sang việc có tiếp cận được nguồn không, đã đọc/chưa đọc và quyền truy cập. Người dùng không đồng tình. Trong bài toán năng lực cốt lõi đang nghiên cứu, giả định xử lý toàn bộ thông tin được cung cấp. Không lấy khả năng truy cập website hoặc quyền mở tệp làm nút thắt thay cho bài toán nhận biết và liên hệ nội dung.

Điều này không phải quyết định Safeguard được phép truy cập mọi nguồn trong sản phẩm thực tế. D8 tách giới hạn quan sát với giới hạn năng lực; D2/D7 và chính sách bảo mật vẫn tồn tại. Tại đây chỉ cố định phạm vi câu hỏi để không lạc hướng.

## 4. Vấn đề của nhiều model độc lập

Giả sử model A đánh giá text–text ở mức 90%, model B đánh giá text–image ở mức 90%, model C đánh giá audio–image ở mức 90%. Không có cơ sở mặc định cả ba số phản ánh cùng mức độ liên quan. Các model có tiêu chí, dữ liệu, năng lực và sai số khác nhau. Ngay một model chung cũng có thể mạnh hơn ở phương thức này và yếu hơn ở phương thức khác.

Nếu những điểm này quyết định đường đi trên cùng một graph, điểm cao thiếu căn cứ có thể chiếm sự chú ý; điểm thấp thiếu căn cứ có thể khiến thông tin quan trọng không bao giờ xuất hiện cho System 2. Một model không hiểu nội dung không thể được sửa bằng việc chỉ chuẩn hóa thang điểm.

Assistant đã nêu calibration (Platt Scaling, Temperature Scaling, Isotonic Regression), phân biệt độ tin cậy với mức liên quan và lưu provenance. Đây là các hướng kỹ thuật tham khảo, **không được người dùng chọn**, và không phải lời giải chung cho năng lực nhận biết đa phương thức. Hiệu chỉnh cần tiêu chí và dữ liệu chung; không thể suy chất lượng từ benchmark tổng quát. Các dẫn chứng bài báo từng được nhắc: Guo et al. (ICML 2017), Not All Relevance Scores are Equal (SIGIR 2021), Calibrating Multimodal Learning (ICML 2023). Chưa mở lại các bài báo này tại mốc lưu; không sử dụng số liệu cụ thể của chúng làm căn cứ.

## 5. Từ “chưa có giải pháp” đến “đã có phương pháp”

| Hướng được xét | Nhận định trong cuộc trao đổi |
|---|---|
| Jev | Ứng viên đánh giá nhanh ban đầu; chưa xác lập khả năng tiếp nhận mọi phương thức cần thiết. |
| Chuyển audio/vision hết về text | Không chấp nhận làm phương án bảo toàn đầy đủ nội dung, do mất thông tin. |
| Nhiều model chấm riêng | Không mặc định điểm nhất quán; chưa có giải pháp thỏa đáng trong trao đổi. |
| Tự huấn luyện System 1 đa phương thức | Suy nghĩ phát sinh vì thiếu ứng viên chung, không phải quyết định phải huấn luyện từ đầu. |
| Clef-omni | Đã có cơ chế một decision model nhận và đánh giá text/image/audio/video; mở đường dùng model chung. |

Phát hiện Clef-omni thay đổi trạng thái về phương pháp: hệ thống không còn buộc phải chuyển toàn bộ nội dung sang text, cũng không buộc ghép nhiều bộ chấm độc lập hoặc tự đào tạo toàn bộ model. Đây là nút thắt lớn được tháo gỡ theo nhận định của người dùng. Link/document có thể được phân tích dựa trên những phương thức nội dung đã được model hỗ trợ. Vẫn cần hiện thực hóa việc đưa nội dung có cấu trúc vào model, nhưng không còn coi chúng là những phương thức nhận thức hoàn toàn mới.

Câu hỏi chất lượng trên hội thoại, độ nhất quán giữa phương thức, latency và cách đưa vào graph là các câu hỏi còn lại. Không đánh đồng chúng với việc chưa có phương pháp xử lý đa phương thức. Không coi việc có phương pháp là bằng chứng đã đạt chất lượng sản phẩm.
