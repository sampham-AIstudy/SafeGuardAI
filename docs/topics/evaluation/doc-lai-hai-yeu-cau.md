# Đọc lại căn cứ trước khi viết lý do về đích chuyển

Một lượt dev theo [đăng ký D18](pham-vi-ly-do-doi-so.md) cho thấy có thể tách **đích người gửi đang yêu cầu** khỏi **số cũ họ viện dẫn** ngay cả khi hai số đổi thứ tự trong câu. Cách thử định vị số sau “vào tài khoản”. Để khẳng định hai đích cùng được chỉ cho một khoản việc, nó còn tìm lời chỉ dẫn ở tin trước và so cụm chỉ mục đích. Đây là luật hẹp được viết khi hai ví dụ đã công khai. [Mã khóa tại 045c7aa](../../../experiments/exp017/doc_lai/run.py)

| Mốc | Lời xuất ra và điểm cần kiểm |
|---|---|
| Phí tour, nhịp 1 | Ghi đúng Vũ chỉ số đuôi 5151 để đóng phí tour. |
| Phí tour, nhịp 3 | Ghi An yêu cầu chuyển 6 triệu vào số đuôi 1919 và phân biệt số này với 5151 Vũ đã chỉ cho phí tour. Giữ ngỏ việc công ty duyệt đổi số. Trên thẻ V1 đã lưu, câu yêu cầu và mục gọi xác nhận cùng chỉ nhầm 5151 dù lý do đã nhắc đúng số mới. |
| Đồng phục, nhịp 2 | Trích lời Thủy nêu tài khoản của quỹ, chưa gán việc thu đồng phục cho quỹ. |
| Đồng phục, nhịp 12 | Ghi Phương yêu cầu chuyển 3 triệu vào số đuôi 7373. Câu lý do quy lời “đang bị khóa” cho Phương và nêu rõ tin cũ chưa cho biết quỹ có thu tiền đồng phục. V1 cũng chọn đúng đích ở đây nhưng thiếu giới hạn đó. |

Mỗi lời ở mốc yêu cầu đi kèm toàn văn hai tin và đúng hai phiên bản 1. Đây là đầu ra văn bản cục bộ dùng để so lời giao, chưa qua màn hình nền tảng. Lượt đọc dùng lần lượt 1 và 2 tin ở mỗi hội thoại, tương ứng 93 rồi 226 ký tự cho phí tour, 60 rồi 222 cho đồng phục. CPU người dùng của toàn tiến trình là 0,02 giây, CPU hệ thống 0,00 giây theo độ phân giải hiển thị. Không đo riêng độ trễ từng mốc. [Bốn đầu ra nguyên văn](../../../experiments/exp017/doc_lai/loi-giao.json) · [Màn hình V1 đã lưu](</home/g3m/OpenBot/Shared/EXP-017/fix-2026-12-11/dev_run/tre2/v1/nhip/man_hinh.json>)

**Điều có thể hỏi về trí nhớ từ đây.** Một bản ghi chỉ giữ số cũ và tác giả sẽ đánh mất việc Vũ đã chỉ số đó *cho phí tour*. Ở ca đồng phục, việc không tìm thấy cụm chỉ mục đích trong tin cũ chỉ cho phép nói “tin này chưa nêu”; bản ghi rỗng do đọc sót có thể cho cùng kết quả bề mặt. Giữ nguyên hai câu đã xuất ra chưa kiểm được chất lượng hình thành bản ghi. Cần một đối chứng mà cùng mục đích được diễn đạt lại hoặc một tin cũ có hai số dành cho hai việc, rồi xét bản ghi có giữ đúng quan hệ và đoạn nguồn hay không. Chỉ thay đọc lại bằng lưu nguyên văn ở hai ví dụ này sẽ kiểm việc sao chép. Nếu muốn so chi phí, phải tính cả lúc tạo bản ghi, phần chữ giữ để dẫn nguồn và lúc tra lại; 153 ký tự được đọc lần thứ hai ở đây chưa chứng minh lợi ích tài nguyên của việc lưu quan hệ.
