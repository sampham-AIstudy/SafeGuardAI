# CloudEvents và kiểm hợp đồng giữa hai bên tích hợp

Tóm tắt: CloudEvents minh họa cách mô tả vỏ sự kiện và phiên bản. Pact minh họa cách kiểm các giả định về trao đổi giữa bên sử dụng và bên cung cấp. Đọc ngày 2026-12-05.

- **Dữ kiện.** CloudEvents v1.0.2 bắt buộc mã nguồn và mã sự kiện khi ghép lại phải duy nhất đối với các sự kiện khác nhau, và cho phép cùng mã khi gửi lại bản trùng. Thời điểm xảy ra là thuộc tính tùy chọn. Phiên bản vỏ sự kiện khác với lược đồ dữ liệu. Khi dữ liệu đổi không tương thích, tài liệu khuyến nghị biểu thị qua URI lược đồ khác. [CloudEvents v1.0.2, Context Attributes](https://github.com/cloudevents/spec/blob/v1.0.2/cloudevents/spec.md#context-attributes).
- **Dữ kiện.** Pact kiểm các tương tác bên sử dụng cần và phát lại các kỳ vọng khi xác minh bên cung cấp. Cách kiểm thông điệp bất đồng bộ kiểm được nội dung mà hai bên hiểu, nhưng không thực thi hành vi giao tin của bên trung gian. Hướng dẫn Pact phân biệt kiểm trao đổi với kiểm hiệu ứng thực tế, ví dụ cập nhật trạng thái. [Pact, How Pact works](https://docs.pact.io/getting_started/how_pact_works), [Contract Tests vs Functional Tests](https://docs.pact.io/consumer/contract_tests_not_functional_tests).
- **Giới hạn nguồn.** Định dạng sự kiện và bài kiểm hợp đồng không tự cung cấp thứ tự giao tin, quyền đọc, độ trễ, hoặc bảo đảm hiển thị cụ thể.
