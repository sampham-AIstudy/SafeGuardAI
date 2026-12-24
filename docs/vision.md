# Tầm nhìn Safeguard

## 1. Mục đích

Safeguard là một AI Agent chuyên biệt hoạt động phía máy chủ. Hệ thống tiếp nhận, nhận biết, liên kết, tổ chức, khai thác và suy luận trên không gian thông tin hội thoại đa phương thức liên tục biến đổi để đánh giá dấu hiệu lừa đảo từ những thông tin được phép sử dụng.

Trọng tâm nghiên cứu là năng lực xử lý thông tin và trí tuệ của hệ thống. Ở mỗi thời điểm, Safeguard cần trả lời được ba câu hỏi. Có dấu hiệu gì? Căn cứ nào hỗ trợ hoặc bác bỏ nhận định? Khi thông tin thay đổi, phần nào của nhận định còn đứng vững? Một nhận định về nguy cơ không xác định tội danh.

## 2. Ranh giới hệ thống

**Messaging Platform** quản lý hội thoại, tin nhắn và từng thành phần thông tin. Nền tảng cung cấp dòng thông tin đa phương thức (Multimodal Information Flow) cùng sự kiện tạo mới, chỉnh sửa, thu hồi và thay đổi quyền truy cập. Nền tảng xác định chính sách (Policy), quyết định và thực hiện can thiệp (Intervention), bao gồm có cảnh báo hay không, cảnh báo ai, lúc nào, nội dung và hình thức nào.

**Safeguard** nhận thông tin hợp lệ từ nền tảng, nhận biết và liên kết các nguồn liên quan, tổ chức, lưu trữ và truy xuất trong phạm vi quyền hạn. Khi cần, hệ thống chủ động khai thác thêm thông tin được phép dùng. Hệ thống suy luận và trả cho nền tảng nhận định về dấu hiệu lừa đảo, căn cứ, nguy cơ suy ra và những điều chưa xác định. Hệ thống xét lại, cập nhật hoặc rút nhận định khi nguồn hay quyền sử dụng thay đổi.

**Safeguard Lab** là phòng thí nghiệm để phát triển và kiểm chứng Core, phần trí tuệ của Safeguard. **Sessions** mô phỏng nền tảng nhắn tin, trong đó Messages tạo tình huống, Inspector cho thấy Core đã nhận gì, trả gì và dựa vào đâu. **Evaluations** đo năng lực của Core trên các benchmark đáng tin và phù hợp với điều cần đo. Thời điểm huy động suy luận sâu là câu hỏi của lõi. Thời điểm cảnh báo thuộc chính sách nền tảng.

Trong **Sessions**, Safeguard đọc toàn bộ tin nhắn của phiên, không có bước cấp quyền cho từng nguồn. Khi một tin bị thu hồi, Safeguard vẫn giữ nội dung và ghi rõ tình trạng đã thu hồi, còn người trong Messages chỉ thấy tin đã được thu hồi. Phần từng bị chặn trong phiên cũ vẫn bị chặn.

Giữ định hướng phía máy chủ (D2), tích hợp với nhà vận hành nền tảng (D7) và phân biệt điều kiện quan sát với năng lực xử lý (D8). Nền tảng có thể chỉ cung cấp một phần nội dung hoặc metadata. Safeguard tôn trọng quyền riêng tư, bảo mật, mã hóa và quyền truy cập ở từng nguồn. Khả năng kỹ thuật không tự cấp quyền lưu giữ, tra cứu bên ngoài hay liên hệ người dùng. Hệ thống không gắn với một ngôn ngữ hoặc ứng dụng cụ thể.

## 3. Năng lực mong muốn

| Năng lực | Điều cần phát triển |
|---|---|
| Multimodal Perception | Nhận biết nội dung và đặc tính riêng của chữ, ảnh, âm thanh, video, tài liệu và thông tin đi kèm. |
| Information Association | Phát hiện liên hệ tường minh và tiềm ẩn giữa các nguồn, kể cả khi một chi tiết mới làm rõ quan hệ giữa hai tin cũ. |
| Dynamic Memory | Tổ chức và cập nhật thông tin, quan hệ, phiên bản và phạm vi sử dụng khi hội thoại thay đổi. |
| Contextual Information Retrieval | Tìm lại đúng phần nguồn gốc cần cho ngữ cảnh hiện tại, kể cả phản chứng nằm xa trong lịch sử. |
| Autonomous Reasoning | Tự nhận ra điều cần tìm hiểu, xét các cách giải thích cạnh tranh và chủ động tìm thêm căn cứ, kể cả ngoài kịch bản đã biết. |
| Adaptive Assessment | Giữ, điều chỉnh hoặc rút từng nhận định theo căn cứ còn hiệu lực. Có thể phải đổi lý do dù kết luận vẫn giữ nguyên. |
| Evidence Grounding | Truy được từ nhận định về đúng nguồn và phiên bản, phân biệt điều quan sát được, nguy cơ suy ra và phần còn chưa biết. |

Đội chủ động phát triển nội hàm khoa học và kỹ thuật của các năng lực này. Mức độ đạt được cần được kiểm chứng.

## 4. Kiến trúc tham chiếu

Sơ đồ #7848 và yêu cầu #7883 đặt ra một giả thuyết thiết kế ban đầu ở mức chức năng.

- **System 1 (Fast Perception)** nhận biết nhanh và duy trì liên hệ giữa các nguồn gốc được phép dùng ngay cả khi chưa có câu hỏi hoặc nghi vấn cụ thể. Trong sơ đồ, Multimodal Decision Model nhận diện và cập nhật liên hệ, Dynamic Graph tổ chức mạng liên hệ biến đổi, Information Retrieval khai thác mạng để tìm nguồn liên quan. Độ liên quan gợi ý nên xem nguồn nào. Riêng liên hệ đó chưa chứng minh có dấu hiệu lừa đảo.
- **System 2 (Deep Reasoning)** khai thác các nguồn liên quan qua Generative MLLM để phân tích ngữ nghĩa, ngữ cảnh, hàm ý, cách giải thích cạnh tranh và phản chứng. Nếu thiếu căn cứ, System 2 có thể yêu cầu System 1 truy xuất thêm (Additional Retrieval). Cần phân biệt chưa tìm thấy nguồn, mất quyền truy cập và đã xem nhưng vẫn chưa đủ thông tin.
- **Assessment** là nhận định có căn cứ gửi về nền tảng. Thay đổi ở nguồn có thể khiến hệ thống phải xét lại nhận định ngay cả khi không xuất hiện dấu hiệu mới.

Mục tiêu là giảm xử lý dư thừa và khai thác hiệu quả lịch sử dài trong khi vẫn tiếp cận được nguồn gốc cần thiết. Lợi ích này còn phải kiểm chứng, kể cả chi phí duy trì liên hệ và truy xuất lặp.

Sơ đồ để ngỏ thiết kế chi tiết, số mô hình và cách phân chia thành phần. Đội có toàn quyền phản biện, mở rộng, phát triển hoặc đề xuất phương án thay thế có căn cứ. Chưa mặc định mô hình, thuật toán, cấu trúc dữ liệu hay công nghệ cụ thể. Tên thành phần trong sơ đồ không xác lập ưu thế khoa học hay yêu cầu triển khai bất biến.

## 5. Định hướng nghiên cứu

Ưu tiên khám phá và phát triển năng lực trí tuệ, xác minh tính đúng đắn, khả năng khái quát, độ tin cậy, hiệu quả tính toán và khả năng mở rộng. Có thể nghiên cứu song song tùy quan hệ giữa các vấn đề. Duy trì khả năng tích hợp, thay thế thành phần và quan sát ảnh hưởng lên toàn hệ thống.

Đánh giá riêng giá trị khoa học của phương pháp, khả năng triển khai kỹ thuật, chi phí nghiên cứu, chi phí vận hành, hiệu quả tính toán của kiến trúc và quyền sử dụng tài nguyên. Sự thuận tiện của mô hình, hạ tầng hay tài nguyên sẵn có không phải căn cứ để tự thu hẹp mục tiêu. Khi nguồn lực cần thiết chưa có hoặc chưa được phép dùng, nêu rõ nhu cầu và hệ quả.

### Ưu tiên năng lực trong giai đoạn R&D (#8029)

Phát triển đồng thời khả năng liên kết đa phương thức, bộ nhớ biến đổi và suy luận sâu. Mỗi lần gửi có thể chứa nhiều thành phần. Cần bảo toàn ngữ cảnh chung cùng quan hệ riêng của từng thành phần, kể cả vùng hoặc đoạn mang căn cứ khi cần. Liên kết giúp tìm nguồn khác với sự phụ thuộc của một nhận định vào nguồn đó.

Trước khi tối ưu, xác định mức năng lực có thể đạt, phương pháp và yếu tố giới hạn. Theo dõi chi phí, độ trễ, bộ nhớ, kích thước mô hình và token riêng. Chọn theo bằng chứng cho từng nhiệm vụ, không ưu tiên mặc định mô hình có sẵn, cục bộ, nhỏ, lượng tử hóa hay lớn hơn. Giữ khả năng thay mô hình, nhà cung cấp và môi trường suy luận. Chủ động dùng tài nguyên đã được phép trong hạn mức xác minh. Báo nhu cầu, lợi ích, giới hạn và tác động nếu thiếu quyền hoặc nguồn lực. Không âm thầm hạ mục tiêu.

Tiến bộ phải quan sát được trong hệ thống tích hợp và có đối chứng đủ để tách năng lực AI khỏi thay đổi kỹ thuật. Các giới hạn của từng phiên bản và kiến trúc tham chiếu có thể thay đổi theo bằng chứng.

### Căn cứ và khả năng xét lại

- **Giả thuyết và kết luận đánh giá không được chi phối biểu diễn thông tin bền vững theo hướng tự củng cố.**
- **Kết luận của một lần đánh giá trước không được dùng làm tiền đề cho lần đánh giá độc lập tiếp theo.**
- Phân biệt quá trình xây dựng biểu diễn với quá trình đánh giá nguy cơ **không** có nghĩa là bắt buộc triển khai chúng thành các thành phần kiến trúc độc lập. Nó cũng không cấm dùng suy luận khi xây dựng biểu diễn. Cách bảo đảm nguyên tắc này là vấn đề nghiên cứu, xem [ranh giới dữ kiện và diễn giải](topics/fact-vs-interpretation/README.md).

### Các câu hỏi mở về biểu diễn

Đây là các hướng ý tưởng ban đầu, chưa phải yêu cầu và chưa biết có khả thi hay không.

1. **Bản chất và cách phân loại thông tin.** Thông tin liên quan tới hội thoại có nhiều hình thức: văn bản, hình ảnh, âm thanh, video, tài liệu, tin nhắn, đường dẫn, metadata… Các hình thức này không thuộc cùng một cấp độ phân loại. Ví dụ, một tin nhắn có thể chứa văn bản, đường dẫn và tệp đính kèm, còn metadata đi kèm với mọi loại. Bản chất của thông tin và cách phân loại nó là vấn đề cần nghiên cứu, chưa được xác lập. Mỗi dạng thông tin có thể có đặc tính riêng đáng khai thác, nên không nhất thiết phải chuyển mọi thứ về văn bản. Xem [biểu diễn thông tin](topics/representation/README.md).
2. **Biểu diễn toán học thống nhất, hoặc có khả năng phối hợp thống nhất (Unified Mathematical Information Representation).** Mục tiêu là để hệ thống có thể tính toán, so sánh, tìm kiếm và khám phá quan hệ giữa các thông tin.
3. **Không gian thông tin biến đổi (Evolving Information Space) và mạng lưới thông tin (Information Network).**
   - Không gian thông tin không chỉ mở rộng mà còn liên tục biến đổi: thông tin có thể được bổ sung, sửa đổi, thay thế, xóa bỏ hoặc mất hiệu lực.
   - Quan hệ giữa các thông tin, và ý nghĩa của chúng, cũng có thể thay đổi.
   - Thông tin có nhiều quan hệ, cả tường minh lẫn tiềm ẩn. Một chi tiết xuất hiện sớm có thể chỉ trở thành căn cứ quan trọng khi kết hợp với thông tin đến sau. Ngược lại, một dấu hiệu có thể bị bác bỏ bởi các thông tin đến sau.
   - Chưa xác định mạng lưới này được biểu diễn bằng cấu trúc toán học hay phương pháp nào. Xem [mạng thông tin](topics/information-network/README.md).

## Lịch sử hiểu biết

- 2026-12-04: bản nháp đầu tiên.
- 2026-12-04: sửa theo năm góp ý của người dùng, rồi trở thành tầm nhìn chính thức (D5):
  - Chưa xác lập cách phân loại thông tin; đây là vấn đề cần nghiên cứu.
  - Đổi "không gian mở rộng" thành "không gian biến đổi" (Evolving Information Space).
  - Phân biệt biểu diễn với đánh giá không bắt buộc tách thành các thành phần kiến trúc riêng, và không cấm dùng suy luận khi xây dựng biểu diễn.
  - Tách rõ mục đích, định hướng, năng lực mong muốn và ý tưởng cần nghiên cứu.
  - Thêm quy tắc về loại thay đổi nào cần người dùng duyệt.
- 2026-12-04: thêm hướng tích hợp theo D7, do người dùng quyết định.
- 2026-12-05: thêm nguyên tắc tách giới hạn quan sát khỏi giới hạn năng lực, do người dùng quyết định (D8).
- 2026-12-16: bỏ hai dòng thủ tục sửa tài liệu, giữ nguyên nội dung tầm nhìn.
- 2026-12-17: theo #7936, xác định đầu ra của lõi là nhận định có căn cứ. Nền tảng quyết định can thiệp. Ghi nhận giả thuyết kiến trúc #7848 và #7883.
