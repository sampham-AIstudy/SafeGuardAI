# EXP-016 · Biết đúng loại tin có khôi phục lời bị bỏ sót?

Trên lô văn bản hư cấu đã niêm, cấp riêng loại tin đúng khôi phục **0/23** câu trả lời bị bộ đọc bỏ sót, dù bộ đọc nhận sai loại ở 22 câu. Đối chứng cấp đủ các trường chuẩn cho cùng bộ suy luận trả lời đúng cả lời và mục cần kiểm ở 24/24 truy vấn xác định. Reviewer chấp nhận hậu kiểm D18 cho lượt chạy duy nhất tại `7866f72`. [Kế hoạch đã đăng ký](plan.md)

## Phép so và mẫu số

Bộ độc lập có 20 gói thuộc 16 ca gốc và 28 truy vấn. Hai nhánh đọc cùng văn bản, dùng cùng quyền, mốc thời gian và bộ suy luận. Một nhánh được cấp loại tin do người chú giải xác định. Mẫu số chính gồm 24 truy vấn xác định trên 13 ca gốc. Cả hai phép so đọc–vai và vai–chuẩn có đủ 24 cặp dùng được.

| Nhóm | Số truy vấn | Bộ đọc ban đầu và bộ đọc được cấp loại tin |
|---|---:|---|
| Có đáp án xác định | 24 | Mỗi nhánh đúng trọn vẹn 1 lần và bỏ sót lời có căn cứ 23 lần, trên cùng các dòng |
| Đa nghĩa ở trường khác, vẫn áp dụng | 2 | Mỗi nhánh mất lời ở một dòng và sai mục kiểm ở dòng kia |
| Chính loại tin đa nghĩa, loại khỏi phép so | 2 | Cả hai nhánh sai mục kiểm ở cả hai dòng |

Trên 28 truy vấn, đối chứng luôn giữ lời bỏ sót 25 câu và sai mục kiểm 3 lần. Nhánh trường chuẩn được miễn chấm ở 4 truy vấn đa nghĩa.

## Điều gì xảy ra sau khi cấp loại tin?

Trong 22 dòng mất lời có lệch loại, 20 dòng thuộc 12 ca gốc vẫn bị chặn bởi điều kiện khác. Hai dòng còn lại cùng thuộc một ca. Sau khi biết loại tin, bộ đọc vẫn bỏ sót trường tham chiếu `ref` của cùng một phiên bản tin. Nó trả lời “chưa được xác nhận” trong khi bằng chứng cho phép kết luận “bị loại”. Dòng mất lời thứ 23 vốn đọc đúng loại và vẫn bị chặn.

Ở 10/24 truy vấn xác định thuộc 8 ca gốc, danh sách mục cần kiểm đổi sau can thiệp. Cả 10 danh sách đều khác phiếu chuẩn trước và sau. Trong nhóm này có 0 lời vượt mới, 0 dòng đúng thành sai và 0 lỗi chọn mục kiểm được sửa hoặc phát sinh theo thứ tự ưu tiên chấm. Ba nhánh được theo dõi đều có 0 tham chiếu đã thu hồi. Một dòng ngoài phạm vi áp dụng cũng đổi mục kiểm và được loại khỏi số 10 trên.

Ở 4 nhóm diễn đạt tương đương (8 gói), bộ đọc ban đầu cho cùng đầu ra ở 2/4 nhóm, nhánh cấp loại ở 1/4 và nhánh trường chuẩn ở 4/4. Số nhóm đúng với mọi cách diễn đạt lần lượt là 0, 0 và 4.

Lô đạt điều kiện §10. Tỷ lệ 0/23 thuộc khoảng đã đăng ký dưới một phần năm. Phép thử đo mức đủ của can thiệp riêng lẻ cho bộ đọc này. Vai trò của loại tin khi kết hợp với sửa các trường khác và khả năng áp dụng trên tài liệu thật vẫn là câu hỏi mở.

## Thời gian ghi nhận

Mỗi ô là tổng trên 20 gói của trung vị 5 lượt đo từng bước, tính bằng mili giây.

| Nhánh | Đọc | Suy luận |
|---|---:|---:|
| Bộ đọc ban đầu | 4,644 | 0,088 |
| Cấp loại tin | 4,721 | 0,270 |
| Trường chuẩn | 0 | 2,154 |

Lô dùng CPU cục bộ, chi phí dịch vụ 0 USD. Các bản ghi chỉ lưu trung vị của những bước có gắn đồng hồ. Độ trễ đầu cuối, RAM đỉnh, mức dùng CPU thực tế và năm mẫu riêng chưa được xác minh.

## Bằng chứng và hậu kiểm

Đủ 180/180 đơn vị gồm 80 chất lượng, 40 chẩn đoán và 60 thời gian. Reviewer đối chiếu bản niêm, 10/10 tệp đăng ký EXP-016, 11/11 tệp đăng ký EXP-015, danh mục lô và 80 đầu ra chất lượng. Chấm lại các bản ghi đã lưu tái tạo đúng SHA-256 `c2d99f06221ed2ecc4d78c8bfa39ae55dfd2f2c22ef9f9e9868f9dd34aaabec1`. Lead cũng chạy lại phép đếm độc lập chỉ đọc JSON. [Danh mục lô trên máy dự án](/home/g3m/OpenBot/Shared/EXP-016-D18/lo-kin-7866f72/batch.json) · [Báo cáo chấm](/home/g3m/OpenBot/Shared/EXP-016-D18/ket-qua-7866f72.json)
