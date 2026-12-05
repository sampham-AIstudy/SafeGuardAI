# Tầm nhìn Safeguard

> **Tài liệu tầm nhìn chính thức (D5).**
> - Duyệt tầm nhìn **không** xác nhận rằng các ý tưởng ở đây khả thi, và **không** biến chúng thành yêu cầu kỹ thuật bắt buộc.
> - Mỗi phần dưới đây có mức ràng buộc khác nhau: **mục đích**, **định hướng nền tảng**, **năng lực mong muốn**, **ý tưởng cần nghiên cứu**.
> - Thay đổi về ý nghĩa, mục đích, định hướng hoặc nguyên tắc cần người dùng duyệt và được ghi bằng một quyết định mới.
> - Sửa cách diễn đạt, thuật ngữ hoặc lỗi tài liệu mà không đổi ý nghĩa thì nhóm tự thực hiện, rồi ghi một dòng vào "Lịch sử hiểu biết".

Tóm tắt: Safeguard là hệ thống chuyên biệt, tích hợp vào các nền tảng nhắn tin. Hệ thống phát hiện nguy cơ lừa đảo từ hội thoại và các thông tin liên quan, rồi đưa ra cảnh báo có căn cứ qua chính nền tảng đó. Safeguard không đơn thuần đưa nội dung hội thoại vào một model để phân loại. Hệ thống được hình dung có khả năng tiếp nhận, biểu diễn, liên kết, khai thác và suy luận trên một không gian thông tin liên tục biến đổi theo thời gian.

## 1. Mục đích

- Phát hiện nguy cơ lừa đảo trong hội thoại và các thông tin liên quan.
- Đưa ra cảnh báo có căn cứ cho người dùng, thông qua nền tảng tích hợp.

**Safeguard không phải là:**
- Một ứng dụng nhắn tin độc lập.
- Một agent đa năng.
- Một hệ thống kết luận tội danh.
- Một bộ phân loại chỉ đưa hội thoại vào model.

## 2. Định hướng nền tảng

- **Pluggable Architecture:** các thành phần có thể thay thế, bổ sung và phối hợp với nhau.
- **Comprehensive and High-performance Harness:** đủ toàn diện để khai thác và điều phối hiệu quả các năng lực của hệ thống trong nhiều tình huống khác nhau.
- **Capability-driven and Technology-agnostic:** xuất phát từ những năng lực cần đạt, không mặc định model, thuật toán hay công nghệ nào. Chưa chọn công nghệ không có nghĩa là không nghiên cứu: nhóm vẫn nghiên cứu, phân tích và so sánh các công nghệ cụ thể (D6).
- **Integration-oriented Design:** thiết kế hướng tới việc tích hợp vào các nền tảng nhắn tin.
- **Chất lượng được quan tâm:** chất lượng kỹ thuật, hiệu năng, độ trễ, khả năng mở rộng, tính ổn định, khả năng bảo trì, hiệu quả dùng tài nguyên, bảo mật và quyền riêng tư.

**Ràng buộc đã chốt:**
- **Vận hành phía máy chủ (D2).** Ràng buộc này chỉ xác định môi trường vận hành. Nó không mặc định kiến trúc, hạ tầng, giao thức tích hợp hay công nghệ. Quyền truy cập dữ liệu, mã hóa, bảo mật và quyền riêng tư vẫn cần nghiên cứu.
- **Hướng tích hợp với nhà vận hành nền tảng (D7).** Trong nghiên cứu, Safeguard tích hợp với một nền tảng nhắn tin mô phỏng do nhóm kiểm soát. Môi trường này không thuộc năng lực cốt lõi của Safeguard.
- **Giới hạn quan sát không phải giới hạn năng lực (D8).** Safeguard xử lý thông tin được nền tảng cung cấp hợp lệ. Mức thông tin quan sát được — đầy đủ, một phần, thiếu sự kiện, chỉ metadata, hay chỉ nội dung người dùng cung cấp — là điều kiện nghiên cứu, không phải giới hạn năng lực của Safeguard. Safeguard không có trách nhiệm vượt qua cơ chế mã hóa hay quyền truy cập của nền tảng.
- **Không gắn với một ngôn ngữ hay một ứng dụng nhắn tin.** Có thể ưu tiên tiếng Việt trong nghiên cứu ban đầu. Zalo, Messenger và các nền tảng khác chỉ là đối tượng tích hợp tiềm năng, không phải cơ sở để xác định kiến trúc.

## 3. Năng lực mong muốn

Đây là những gì Safeguard được kỳ vọng làm được. Cách đạt tới và mức có thể đạt tới đều còn phải nghiên cứu. Xem chi tiết ở [system/capabilities.md](system/capabilities.md).

- Tiếp nhận và khai thác nhiều dạng thông tin liên quan tới hội thoại, không chỉ văn bản.
- Liên kết thông tin. Phát hiện cả những quan hệ chưa nhận ra lúc thông tin được tiếp nhận.
- Chủ động khai thác thông tin. Xét các cách diễn giải khác nhau, tìm bằng chứng và phản chứng, và thu thập thêm thông tin khi cần.
- Suy luận không bị giới hạn trong các kịch bản lừa đảo đã biết hay một quy trình định nghĩa cứng.
- Khi thông tin thay đổi, đánh giá lại, rồi tạo, cập nhật hoặc thu hồi cảnh báo dựa trên những căn cứ còn hiệu lực.
- **Thu thập thêm thông tin** không giới hạn trong nội dung hội thoại. Có thể nghiên cứu tra cứu bên ngoài, kiểm tra đường dẫn, kiểm tra số tài khoản và khai thác metadata. Nguồn, quyền truy cập, phương thức thu thập và khả năng tương tác trực tiếp với người dùng còn phải làm rõ. Không mặc định rằng hệ thống có quyền làm mọi việc thu thập mà nó có khả năng làm.

## 4. Nguyên tắc về biểu diễn và đánh giá

- **Giả thuyết và kết luận đánh giá không được chi phối biểu diễn thông tin bền vững theo hướng tự củng cố.**
- **Kết luận của một lần đánh giá trước không được dùng làm tiền đề cho lần đánh giá độc lập tiếp theo.**
- Phân biệt quá trình xây dựng biểu diễn với quá trình đánh giá nguy cơ **không** có nghĩa là bắt buộc triển khai chúng thành các thành phần kiến trúc độc lập. Nó cũng không cấm dùng suy luận khi xây dựng biểu diễn. Cách bảo đảm nguyên tắc này là vấn đề nghiên cứu, xem [ranh giới dữ kiện và diễn giải](topics/fact-vs-interpretation/README.md).

## 5. Ý tưởng cần nghiên cứu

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
