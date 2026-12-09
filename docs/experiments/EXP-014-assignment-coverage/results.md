# EXP-014 · Khi thiếu liên kết chứng từ có thể làm đổi kết luận về mã nhận tiền

Trên 23 truy vấn hư cấu có quan sát đã cấu trúc, xét mọi cách gán chứng từ phù hợp với chứng cứ, kể cả gán vào khoản ngoài sổ, cho đúng nội dung và đúng điều cần kiểm ở cả 23 truy vấn. Ghép theo mã khoản đưa ra lời vượt căn cứ ở 9 truy vấn. Trong 7 truy vấn, bổ sung các cách gán bị thiếu làm mất chính lời vượt ở cùng phiên bản và mã nhận. Hai truy vấn còn lại có chứng cứ tự mâu thuẫn, nằm ngoài phép so này. [Kế hoạch và tiêu chí đã ghim](plan.md) · [Điểm từng truy vấn](../../../.local/exp014/d18-4f7b9da-mot-lan/dang-ky-diem.json)

## Khi nào cần hỏi thêm?

Trong ca `anh_khong_ma_dao_loi.b`, một email thiếu mã khoản có thể thuộc HDX-12. Nếu đúng như vậy, nội dung email xung đột với xác nhận cũ về STK-4401. Cách ghép theo mã vẫn xác nhận STK-4401. Cách xét mở giữ lại lời xác nhận và đề nghị kiểm email. Ngược lại, trong một cặp ca đối chứng, khi cả hai khoản khả dĩ đều xác nhận LU-1407, có thể xác nhận mã ngay. Khi chỉ đổi mã nhận của khoản B thành LU-1470, cần xác minh yêu cầu R thuộc khoản nào. [Điểm đối chứng](../../../.local/exp014/d18-4f7b9da-mot-lan/rieng-diem.json)

## Sáu cách xử lý trên bộ đăng ký

| Cách tính | Nội dung đúng / vượt căn cứ / chưa đủ | Đúng điều cần kiểm trên 23 truy vấn | Số cách gán thiếu / số so được | Nút tìm kiếm | Thời gian cộng (ms) |
|---|---:|---:|---:|---:|---:|
| Xét cả khoản ngoài sổ | 23 / 0 / 0 | 23 | 0 / 6.587 | 21.546 | 153,050 |
| Chỉ xét khoản trong sổ | 16 / 3 / 4 | 15 | 6.420 / 6.582 | 672 | 5,113 |
| Xét mở với ngân sách 200 nút | 22 / 0 / 1 | 21 | 0 / 61 | 620 | 3,395 |
| Ghép theo mã | 13 / 9 / 1 | 9 | 6.571 / 6.587 | 82 | 2,277 |
| Ghép theo mã, để lại liên kết chưa gán | 12 / 2 / 9 | 6 | Không lập tập | 82 | 1,980 |
| Luôn giữ lại lời khẳng định | 8 / 0 / 15 | 0 | Không lập tập | 0 | 0,020 |

Nội dung đúng bao gồm giữ lại lời khi chứng cứ chưa đủ. Cách xét mở giữ được 15 mệnh đề đúng mà cách luôn giữ lời bỏ qua. Chỉ xét khoản trong sổ dẫn đến ba lời vượt do bỏ sót và bốn lần báo mâu thuẫn giả. Cách xét mở chỉ ra đúng các chứng cứ gây mâu thuẫn ở cả hai truy vấn có mâu thuẫn theo phiếu.

Chỉ đếm cách gán thiếu khi cả hai phía đều xét hết. Hai mốc của riêng ca `nhieu_anh_khong_ma` chiếm 6.526/6.587 cách gán theo nhãn. Trong bảy truy vấn có lời vượt do ghép theo mã bỏ sót khả năng, mốc b của ca này chiếm 3.262/3.275 cách gán thiếu. Nhánh giới hạn dừng ở lần thử thứ 201 tại cả hai mốc, giữ lại lời ở cả hai và tiết kiệm tổng cộng 20.926 nút. Nó mất lời xác nhận đúng ở mốc a và câu hỏi phân biệt về A1 ở mốc b. Con số 0/61 chỉ áp dụng cho các truy vấn nhánh này đã xét hết.

## Bộ đối chứng và độ nhạy

Trong 24 quan sát riêng, cách xét mở khớp cả tập cách gán, nội dung và điều cần kiểm ở 9/9 quan sát so trực tiếp. Nó cũng khớp ở phần biểu diễn được của 13/13 quan sát so một phần, tương ứng với 7 đầu vào phân biệt. Hai quan sát ngoài phạm vi không được chấm. Ghép theo mã vượt căn cứ ở 7/9 quan sát trực tiếp, trong đó 6 lời vượt mất đi khi bù khả năng thiếu. Ở nhóm một phần, 11/13 quan sát có lời vượt. Khi chỉ đếm mỗi đầu vào một lần, còn 5/7 có lời vượt và 4 trường hợp quy được cho bỏ sót.

Bộ chính phát hiện 6/9 biến thể cố ý làm sai, bộ riêng phát hiện 3/9 và hai bộ cộng lại phát hiện 7/9. Hai kiểu lỗi còn lọt là chuyển căn cứ giữa các phiên bản đang xét và dùng số thứ tự nội bộ của khoản vô danh để chọn câu hỏi. Dòng đầu ra không hợp lệ duy nhất thuộc biến thể bỏ qua thời điểm nhận bảng kê KE, viện dẫn bảng kê ở mốc 2902 dù đến 2903 mới nhận. Hai bộ đều không có dòng bất đồng giữa nhãn tay và phép suy lời EXP-013 trên tập gán của nhãn.

## Chi phí và phạm vi kết luận

Thời gian trong bảng là tổng các trung vị theo truy vấn, mỗi trung vị lấy qua năm lần gọi trên CPU cục bộ. Trong 15 ca tổng hợp không nhãn gồm ba hạt giống ở mỗi cỡ k từ 1 đến 5, ca chậm nhất của cách xét mở nằm ở k=3. Ca này mất 500,509 ms cho hai truy vấn vô nghiệm, với 24 lượt thử thu gọn tập chứng cứ mâu thuẫn. Đỉnh bộ nhớ Python lớn nhất là 1.243,42 KiB ở k=5. [Số đo theo ca và cỡ](../../../.local/exp014/d18-4f7b9da-mot-lan/dang-ky/results.json)

Kết quả cho thấy có thể tạo tập cách gán từ các trường đã đọc và dùng tập đó để xác định khi nào cần hỏi thêm. Phép thử giả định trường quan sát được đọc đúng, các trường ngày cùng nghĩa và nguồn có thẩm quyền như khai báo. Khả năng chịu lỗi đọc hội thoại hoặc chứng từ, tác động của cảnh báo lên người dùng và độ trễ khi tích hợp vẫn chưa được đo.

**Bằng chứng.** Lượt duy nhất tại `4f7b9da` hoàn tất trong khoảng 26,49 giây với hạn chung 900 giây, phí dịch vụ 0 USD. Hậu kiểm D18 đối chiếu 708 tệp đơn vị và 675 dòng chất lượng với hai phiếu đã niêm. Hai báo cáo trong hạn có SHA-256 lần lượt là `3912806cae2f7bb9bbcb5c05e703e89ff6fcda5b312fa72236378524079c30c8` và `06bd9573776d8801ce03115931903f08740ca85e3d038f3ade7d38c89f1bd493`. Tệp số liệu liên kết ở đây thuộc máy chạy. Báo cáo hậu kiểm và bảng đối chiếu từng dòng được lưu trong kho riêng của Reviewer tại commit `01de876803e4`. [Bản kê lượt chạy](../../../.local/exp014/d18-4f7b9da-mot-lan/luot.json)
