# Ghi chú nguồn: MIME và định danh URI

Tóm tắt: MIME mô tả cách tách thông điệp thành các phần media. RFC 3986 mô tả cấu trúc và các mức so URI tùy mục đích.

Nguồn đã mở ngày 2026-12-05.

- **Dữ kiện.** RFC 2046 của Freed và Borenstein (RFC Editor, tháng 11/1996), §4–5, quy định các kiểu media cấp cao và kiểu ghép `multipart`. Một nội dung `multipart` có thể chứa nhiều phần, mỗi phần có header và body, và có thể lồng các phần ghép. Chuẩn này mô tả định dạng, chủ yếu trong ngữ cảnh thư Internet. [RFC 2046, §5.1](https://www.rfc-editor.org/rfc/rfc2046.html#section-5.1).
- **Dữ kiện.** RFC 3986 của Berners-Lee, Fielding và Masinter (RFC Editor, tháng 1/2005), §3 và §6, mô tả các thành phần của URI và nhiều mức so sánh, từ so chuỗi tới chuẩn hóa theo cú pháp, theo scheme và theo giao thức. §6.1 ghi nhận rằng so URI có thể xác định hai URI tương đương, khi đó chúng chỉ cùng tài nguyên. Ngược lại, hai URI không tương đương theo phép so vẫn chưa đủ để kết luận chúng chỉ hai tài nguyên khác nhau. §6.2 gọi các mức so là một "ladder": mức rẻ hơn có nguy cơ âm tính giả cao hơn. §1.2 tách định danh và tương tác với tài nguyên. [RFC 3986, §6](https://www.rfc-editor.org/rfc/rfc3986.html#section-6).
