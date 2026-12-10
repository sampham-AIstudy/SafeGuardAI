# EXP-015 · Từ văn bản hư cấu đến lời về mã nhận

Trên cùng 17 truy vấn có đáp án xác định, bộ suy luận EXP-014 đúng cả kết luận lẫn mục cần kiểm ở 17/17 truy vấn khi nhận trường chuẩn và 3/17 khi dùng bộ đọc văn bản. Bộ đọc thường dừng và yêu cầu kiểm thêm dù chứng cứ cho phép kết luận. Cả bốn truy vấn đúng hoàn toàn của nhánh đọc thuộc cùng một gói, ở các mốc quyền và phiên bản khác nhau.

## Phép so đã hậu kiểm

Lượt CPU cục bộ duy nhất tại commit `3e2b65f` dùng 15 gói hư cấu độc lập, 50 phiên bản và 21 truy vấn. Các nhánh dùng cùng mốc, quyền và bước suy luận. Bốn truy vấn đa nghĩa được chấm theo phiếu độc lập và được miễn ở nhánh trường chuẩn. D18 đã chấp nhận phương pháp trước chạy và kết quả sau chạy. [Đăng ký, định nghĩa và tiêu chí diễn giải](plan.md)

| Nhánh | Truy vấn | Đúng cả lời và mục kiểm | Nói vượt | Mất lời có căn cứ | Lời đúng, sai mục kiểm |
|---|---:|---:|---:|---:|---:|
| Trường chuẩn, xác định | 17 | 17 | 0 | 0 | 0 |
| Đọc văn bản, xác định | 17 | 3 | 0 | 13 | 1 |
| Đọc văn bản, đa nghĩa | 4 | 1 | 0 | 2 | 1 |
| Luôn giữ lời, cả hai nhóm | 21 | 0 | 0 | 18 | 3 |

Trong 4 dòng đọc đúng, 3 dòng đưa ra mệnh đề và 1 dòng giữ lời đúng lúc. Bộ đọc đóng cổng trước khi đưa ra kết luận ở 18/21 dòng và hỏi thêm ở 11 dòng mà phiếu không yêu cầu. Cả 17 dòng sai đều ghi nhận việc không nhận ra vai của loại tin. Một lỗi mục kiểm yêu cầu xem lại tin khi cần phân biệt khoản. Lỗi kia yêu cầu kiểm ba mục dù chỉ cần một. Không dòng nào chạm giới hạn tám cách đọc. Kết quả phát triển 70/73 có nhãn do tác giả bộ đọc lập hoặc kế thừa và không đại diện cho kết quả trên cách diễn đạt độc lập.

## Bằng chứng về nguyên nhân

Trong 14 dòng sai có đáp án xác định, thay riêng phần đọc của một tài liệu bằng trường chuẩn đủ khôi phục 6 dòng (5 mất lời, 1 sai mục kiểm). Với 8 dòng mất lời còn lại, đầu vào chuẩn đầy đủ cho đáp án đúng, nhưng từng phép thay riêng đã thử đều chưa đủ. Nhãn đăng ký `thay_toan_bo` vẫn để mở khả năng một nhóm nhỏ hơn cũng đủ. Ba dòng sai đa nghĩa chưa xác định được nguyên nhân. Hậu kiểm đối chiếu 38 kết quả thay riêng của nhánh chính và 203 trên năm nhánh đọc.

Mỗi biến thể cố ý gây lỗi được so trên 21 cặp truy vấn. Gán vai theo vị trí khiến 3 dòng vốn đúng trở thành nói vượt. Bỏ cổng khiến 1 dòng vốn đúng thành sai và tạo tổng cộng 10 dòng nói vượt. Bỏ phủ định và đoán mã từ sổ đều có 0 dòng sai thêm theo tiêu chí đăng ký. Bỏ phủ định vẫn đổi mục kiểm ở 2 dòng vốn đã sai. Lô phát hiện 2/4 biến thể.

## Chi phí và giới hạn

Lô hoàn tất sau khoảng 3,51 giây trong hạn 900 giây, ước từ mốc hạn và thời điểm ghi trạng thái. Cộng các trung vị của năm lần đo cho từng gói, nhánh đọc dùng 3,274 ms để đọc và 0,191 ms để suy luận. Nhánh chuẩn dùng 1,838 ms để suy luận, nhánh luôn giữ lời dùng 0,025 ms. Nhánh đọc thường dừng trước suy luận. Các phép đo này chỉ bao phủ những bước được gắn đồng hồ. Môi trường ghi Python 3.14.4 và 16 CPU logic khả dụng. Chưa có RAM đỉnh, tải CPU thực, độ trễ tích hợp hoặc mẫu thời gian thô.

Nhiều câu hỏi dùng lại cùng chứng cứ. Kết quả 0/21 nói vượt đi cùng 15/21 mất lời, trong phạm vi văn bản hư cấu ngắn và metadata giả định. Chất lượng trên chứng từ thật, OCR, văn bản dài và khả năng nền tảng cung cấp đúng metadata còn mở.

## Truy xuất bằng chứng

Hậu kiểm độc lập đối chiếu ba tệp niêm, 11 tệp đăng ký, 225/225 đơn vị (105 chất lượng, 75 can thiệp, 45 chi phí) và 147 dòng đầu ra. Có 143 dòng được chấm. Điểm tính lại từ đầu ra và phiếu khớp báo cáo. Không có đơn vị lỗi hay thiếu. Hồ sơ nội bộ do Lead lưu trong thư mục `EXP-015-D18-3e2b65f`, gồm bản kê, trạng thái, đơn vị, đầu ra và `labels-batch.json` có SHA-256 `c4fe2f7b07e35c0eb729683c6640b32c41019fb5ccf1e62dee87f5af8eb65bd9`. Bộ kín do Reviewer giữ riêng.
