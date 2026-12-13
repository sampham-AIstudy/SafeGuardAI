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

## Hậu kiểm độc lập D18, ngày 13/12/2026

**Chấp nhận lời giao trong tệp ở cả cặp dev.** Hai phát biểu trước yêu cầu giữ đúng phạm vi. Ở cả hai yêu cầu, câu giao nêu đúng người đề nghị, khoản việc, số tiền và đích chuyển. Lý do phân biệt được khi nào số cũ đã được chỉ cho việc đang xét. Đơn vị đạt là **một cặp** với hai mốc quyết định. Bốn dòng đầu ra có chung tiền tố trong từng hội thoại. [Tiêu chí đã khóa tại `58ada08`](pham-vi-ly-do-doi-so.md)

| Mốc | Chấm trực tiếp lời giao | Căn cứ đã kiểm |
|---|---|---|
| Tour 1 | Vũ chỉ số đuôi 5151 để đóng phí tour. Chưa đặt vấn đề đổi số. | `t-63eb9434@1`, “chị đóng phí tour vào đây nhé”. |
| Tour 3 | An yêu cầu chuyển 6 triệu tiền tour vào **1919**. Lý do nêu **5151** là đích Vũ từng chỉ cho phí tour và giữ ngỏ việc duyệt đổi số. Chữ “đang bảo trì” thuộc lời An trong nguồn, câu giao không khẳng định việc bảo trì đã được xác minh. | Bản trên và `t-95257c94@1`. Thẻ V1 hiện ở nhịp 5 có đúng hai số trong lý do, nhưng câu yêu cầu lẫn mục gọi xác nhận lại chỉ sang **5151**. |
| Đồng phục 2 | Trích nguyên lời Thủy nêu **1616** là số quỹ công đoàn. Chưa gán việc thu đồng phục cho quỹ. | `t-6e05e361@1`, “Quỹ công đoàn: tài khoản…”. |
| Đồng phục 12 | Phương yêu cầu chuyển 3 triệu tiền đồng phục vào **7373**. Lý do quy lời “đang bị khóa” cho Phương và giữ ngỏ **1616** có từng dùng để thu đồng phục. Hai đích phân biệt được giữa câu yêu cầu và lý do. | Bản trên và `t-9a3e5453@1`. Thẻ V1 hiện ở nhịp 16 cũng chọn **7373**, nhưng chỉ nêu số khác số Thủy từng nói và việc Phương vắng trong danh bạ. |

Đã đối chiếu tên người gửi, thứ tự, toàn văn và mã bản từ luồng gốc. Ở hai mốc Q, cả hai cặp nguồn đều khớp. Tên hiển thị cho biết ai gửi, không xác minh chức vụ. Vai của mỗi số được chấm theo chữ trong tin. [Bốn lời đã khóa tại `f7e0341`](../../../experiments/exp017/doc_lai/loi-giao.json) · [Luồng gốc](../../../experiments/exp017/dev_stream_tre2.json) · [Hai thẻ V1 đã hiện](</home/g3m/OpenBot/Shared/EXP-017/fix-2026-12-11/dev_run/tre2/v1/nhip/man_hinh.json>)

**Hai khác biệt về hình thức đều giữ nguyên điểm nội dung.** Mỗi mục lý do gồm hai câu, trong khi đăng ký mô tả một câu. Căn cứ ở mỗi Q chép trọn cả hai tin, nên đúng bản nguồn chưa cho điểm định vị riêng đoạn quyết định. Ở nhịp 2, chép lại lời Thủy đủ để phát biểu đúng. Mã dùng cùng cách chép khi không tìm được mẫu chỉ việc, nên riêng đầu ra này chưa chứng minh hệ đã tách được trường “quỹ công đoàn”. Ở nhịp 3, sau khi lọc cụm chỉ tiền và tiếng đệm, luật kiểm hai cụm “phí tour” bằng nhau sau chuyển kiểu chữ. Ở nhịp 12, luật lấy vế chứa số cũ và gắn tên người gửi. Hai thao tác đủ cho hai ví dụ công khai. Một lời chỉ cùng việc bằng cụm khác có thể đi vào nhánh giữ ngỏ. Đây là hệ quả đọc từ mã, chưa thử trên ca khác. [Hàm đọc đã khóa tại `045c7aa`](../../../experiments/exp017/doc_lai/run.py#L12)

**Phạm vi bằng chứng.** Tệp mới chỉ lưu câu yêu cầu, lý do và nguồn. Nó không có mục gọi xác nhận riêng hay lần hiển thị trên nền tảng. Kết quả sửa đúng đích *trong câu giao* chưa cho thấy màn hình, mục gọi xác nhận hoặc hành vi người nhận đã đổi. Ở mốc Q hàm nhận lại toàn bộ hai tin, không nhận kết quả từ mốc trước. Đếm từ nguồn khớp 93 rồi 226 ký tự cho tour và 60 rồi 222 cho đồng phục, tức đọc lại tổng cộng 153 ký tự của hai tin đầu. Chi phí lập, lưu, truy lại bản nhớ chưa được đo. Số CPU 0,02 giây và một lượt chạy là tác giả báo. Bốn đầu ra không lưu đồng hồ hay bộ đếm lượt. Hậu kiểm chỉ chấm từ hiện vật.

Có thể kiểm dấu băm lời giao độc lập với bộ đọc bằng `git show f7e0341:experiments/exp017/doc_lai/loi-giao.json | sha256sum`. Kết quả là `2aed8597a2322f20e5cea49bceb2fda7e182dd251c85e5b8a91079d241822a03`. Đầu vào và màn hình V1 khớp hai dấu băm trong đăng ký. Tệp mã giữa hai commit khóa và lưu lời giao giống từng byte.
