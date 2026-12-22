# Mô phỏng đủ cho kết luận nào?

[Lab](../../project/lab-guide.md) cho phép chuyển vai và quan sát tác động của sửa, thu hồi, chuyển tiếp. Chế độ thường chưa có Core. Không suy từ phiên mẫu sang tần suất lừa đảo hay tác dụng đối với người dùng thật.

## Độ trung thực theo loại kết luận

| Kết luận muốn kiểm | Cần tái hiện và đối chiếu |
|---|---|
| Hiểu đúng nguồn | Đúng byte, liên hệ các phần trong tin, vai, phiên bản, nội dung đến muộn, phần không quan sát được. |
| Xét lại | Thứ tự thực nhận, sửa tin, lời đính chính, thu hồi, bản sao chuyển tiếp và trạng thái còn sau lỗi. |
| Thẻ đã tới | Quyết định của nền tảng, lệnh được nhận hay từ chối, xác nhận hiển thị và thời điểm. Đã vẽ không đồng nghĩa đã đọc. |
| Tốc độ | Đồng hồ thật, kích thước tệp, độ trễ đường truyền, tải dồn và giới hạn tài nguyên. Phát lại logic không đủ. |
| Tác dụng với con người | Phản ứng của người nhận và kết cục có đối chứng độc lập. Mô phỏng hành vi chỉ cho kết luận theo giả định. |

## Kiểm khả năng thay môi trường

Đối chiếu [luồng sự kiện](../../project/lab-messaging-protocol.md) ở đầu vào từng mốc cùng trạng thái thực sự quan sát được, kể cả sau mở lại. Thay bộ chuyển đổi, giữ nguyên nội dung có thể thấy. Ghi riêng khác biệt do nền tảng và do hệ. Nếu có môi trường đích, kiểm từng chiều và thay đổi giả định tới khi kết luận đảo chiều. Chưa xác minh tương đương với ứng dụng thật.

[Điều kiện quan sát](../integration-privacy/README.md) · [Phép đo đề xuất](../evaluation/temporal-evaluation.md) · [Độ tin cậy của mô phỏng](../../sources/simulation-validity-and-transfer.md).
