# Nhật ký quyết định

Bản ghi chính thức, chỉ ghi thêm, gồm các quyết định người dùng đã chấp nhận hoặc bác bỏ. Phân tích dẫn tới từng quyết định nằm ở mục "Phân tích cho D…" mà quyết định đó dẫn tới. Cách ghi theo skill `project-state` của Research Lead.

## D1: Giai đoạn hiện tại là hiểu bài toán, chưa xây dựng
Ngày: 2026-12-04 | Trạng thái: accepted
Quyết định: Trước khi chọn công nghệ hoặc xây dựng, nhóm nghiên cứu bản chất của Safeguard, các năng lực cần có, các vấn đề khoa học và kỹ thuật, quan hệ giữa chúng và khả năng hiện thực hóa. Mã nguồn hiện có trên `g3m` chỉ được coi là tài liệu tham khảo.
Phương án đã xét: tiếp tục phát triển mã hiện có. Không chọn vì người dùng đánh giá cách tiếp cận đó là sai hướng: đã xây dựng trước khi xác định nhu cầu.
Lý do: chỉ dẫn của người dùng trong kênh dự án ngày 2026-12-04.
Phân tích: [system/overview.md](system/overview.md#phân-tích-cho-d1)

## D2: Safeguard vận hành phía máy chủ (server-side)
Ngày: 2026-12-04 | Trạng thái: accepted
Quyết định: Safeguard xử lý thông tin, suy luận và đánh giá trên máy chủ. Hệ thống nhận thông tin được phép xử lý từ nền tảng nhắn tin và trả kết quả về nền tảng đó. Quyết định này chỉ xác định môi trường vận hành; kiến trúc, hạ tầng, giao thức tích hợp và công nghệ vẫn chưa được xác định.
Phương án đã xét: chạy trên thiết bị (on-device) và lai (hybrid). Không nghiên cứu lúc này vì chúng thêm các ràng buộc về tài nguyên và môi trường thực thi mà mục tiêu nghiên cứu hiện tại không cần.
Lý do: câu trả lời của người dùng trong kênh dự án ngày 2026-12-04.
Phân tích: [topics/integration-privacy/README.md](topics/integration-privacy/README.md#phân-tích-cho-d2)

## D3: Tài liệu được tổ chức như một nền tảng tri thức xoay quanh chủ đề
Ngày: 2026-12-04 | Trạng thái: accepted
Quyết định: Tài liệu dùng kiến trúc gồm bài chủ đề tổng hợp, căn cứ nguyên tử, nhiều tầng đọc, liên kết có nghĩa và quy ước tối thiểu.
- Các chủ đề chỉ là điểm xuất phát, được thêm, tách, gộp hoặc tổ chức lại khi hiểu biết thay đổi.
- Mức hình thức hóa đi theo mức hiểu biết.
- Việc đánh giá hệ thống tài liệu không chặn nghiên cứu.

Phương án đã xét:
- Bộ sổ ghi chép theo loại nội dung (bản 2). Không chọn vì dễ phân mảnh tri thức và tạo thủ tục thừa.
- Đặt mục tiêu ít tệp. Không chọn vì số lượng tệp không phải tiêu chí.

Lý do: phản hồi của người dùng ngày 2026-12-04; các báo cáo nghiên cứu trong [documentation-system/](documentation-system/README.md).
Phân tích: [documentation-system/README.md](documentation-system/README.md#phân-tích-cho-d3)

## D4: Giữ `state.md` và `decisions.md` theo skill `project-state`, có điều chỉnh
Ngày: 2026-12-04 | Trạng thái: accepted
Quyết định: Giữ vị trí và cách ghi của `docs/state.md` và `docs/decisions.md`, với các điều chỉnh sau:
- Nội dung viết bằng tiếng Việt.
- Mỗi quyết định có thêm dòng "Phương án đã xét" và "Phân tích".
- Dòng "Spec" đổi thành "Căn cứ hiện hành"; chỉ những gì đã có quyết định chấp nhận mới được liệt kê ở đó.
- Thêm dòng "Đọc tiếp".

Chỉ dẫn kênh giữ nguyên, chỉ chứa nội dung ổn định.
Phương án đã xét: chuyển mỗi quyết định thành một tệp trong `docs/decisions/`. Không chọn vì phần phân tích đã nằm trong bài chủ đề, nên một bản ghi ngắn trong một tệp là đủ.
Lý do: người dùng duyệt ngày 2026-12-04; Reviewer kiểm tra hai lần.
Phân tích: [documentation-system/README.md](documentation-system/README.md#phân-tích-cho-d4)

## D5: `docs/vision.md` là tài liệu tầm nhìn chính thức
Ngày: 2026-12-04 | Trạng thái: accepted
Quyết định: Sau khi sửa theo năm góp ý của người dùng, `docs/vision.md` là tài liệu tầm nhìn chính thức. Duyệt tầm nhìn không xác nhận tính khả thi và không biến các ý tưởng thành yêu cầu kỹ thuật bắt buộc. Chỉ thay đổi về ý nghĩa, mục đích, định hướng hoặc nguyên tắc mới cần người dùng duyệt; sửa cách diễn đạt, thuật ngữ hoặc lỗi tài liệu thì nhóm tự làm.
Phương án đã xét: không có phương án khác đáng kể.
Lý do: người dùng duyệt trong kênh dự án ngày 2026-12-04.
Phân tích: [vision.md](vision.md#lịch-sử-hiểu-biết)

## D6: Làm rõ phạm vi giai đoạn hiểu bài toán, và quyền commit `docs/`
Ngày: 2026-12-04 | Trạng thái: accepted
Quyết định:
- Chưa chọn công nghệ không có nghĩa là không nghiên cứu: nhóm được nghiên cứu, phân tích và so sánh các công nghệ cụ thể.
- Các agent được chủ động commit thay đổi trong `docs/` trên nhánh `g3m`, với nội dung commit rõ ràng và truy nguyên được. Quyền này không bao gồm thay đổi mã nguồn, push hay chuyển nhánh.
- Ba vấn đề gốc chỉ là điểm xuất phát, không phải thứ tự nghiên cứu bắt buộc.
- Chỉ trao đổi với người dùng khi cần ý định, quan điểm, thẩm quyền hoặc quyết định của người dùng.

Phương án đã xét: về commit, có hai phương án khác: commit cuối mỗi việc khi được phép, và hỏi riêng trước mỗi lần commit.
Lý do: người dùng chọn phương án (a) trong kênh dự án ngày 2026-12-04. Commit thường xuyên giữ được lịch sử để truy nguyên.
Phân tích: [documentation-system/README.md](documentation-system/README.md#phân-tích-cho-d3)

## D7: Hướng tích hợp với nhà vận hành nền tảng; nghiên cứu trên một nền tảng nhắn tin mô phỏng
Ngày: 2026-12-04 | Trạng thái: accepted
Quyết định:
- Safeguard hướng tới tích hợp với chính nhà vận hành nền tảng nhắn tin.
- Trong nghiên cứu và phát triển hiện tại, nhóm không phụ thuộc vào việc nền tảng thực tế có cấp quyền hay không. Nhóm dùng một nền tảng nhắn tin mô phỏng (Simulated Messaging Platform) do mình kiểm soát, để nghiên cứu, thực nghiệm, đánh giá và trình diễn.
- Môi trường mô phỏng chỉ là đối tượng tích hợp phục vụ nghiên cứu, không thuộc năng lực cốt lõi của Safeguard.
- Kết quả nghiên cứu về giới hạn của nền tảng thực tế được lưu giữ, nhưng không phải ràng buộc mặc định.
- Đây là định hướng, chưa phải yêu cầu xây dựng môi trường mô phỏng ngay.

Phương án đã xét:
- (b) Bot hoặc tài khoản doanh nghiệp được cấp quyền.
- (c) Người dùng chủ động chuyển tiếp hoặc báo cáo nội dung.
Cả hai chỉ thấy một phần hội thoại.

Lý do: người dùng chọn trong kênh dự án ngày 2026-12-04, sau khi xem kết quả Q-010.
Phân tích: [topics/integration-privacy/README.md](topics/integration-privacy/README.md#phân-tích-cho-d7)
