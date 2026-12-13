# EXP-021 · Tái kiểm dev và hậu kiểm lô độc lập tại `fbaf47f`

**Chấp nhận bản sửa và kết quả lượt chạy D18.** Trên tám hội thoại hư cấu, hai nhánh dùng phạm vi lời trước cùng đạt 2/3 cặp thuộc hai họ hành động, 7/8 hội thoại và 2/2 ca đối chứng hành vi. Hai nhánh hỏi chung đạt 0/3 cặp. Ghi sớm và đọc lại hiện các thẻ giống từng byte. Có bằng chứng nhận biết sớm rồi dùng đúng nguồn ở cả hai vế của **một** cặp. [Tiêu chí đã đăng ký](plan.md#5-vật-liệu-và-cách-chấm-trước-khi-chạy) · [Phạm vi tiền kiểm](tien-kiem-ac7ec38.md)

## Cổng dev

Mã ứng viên `fbaf47f4110b79126781cb0d035a82c805042e6f` khớp cây mã thực thi ở commit biên bản `4515229`. Đối chiếu SHA-256 đạt 9/9 đầu vào và 25/25 đầu ra. Chạy lại `python3 -m experiments.exp021.dev --out .local/exp021/reviewer-dev-fbaf47f` tái lập cả bốn màn hình khớp từng byte. Ở nhịp 16, hai nhánh đầy đủ ghi trên thẻ cho Đức rằng **Phương (nhân sự) nói** tài khoản quỹ công đoàn đang bị khóa. Đoạn trích khớp khoảng ký tự Unicode [110, 161) của tin hiện hành do Phương gửi. Thẻ dẫn cả lời Thủy, giữ đúng câu hỏi về bên thu và số áp dụng; không xác quyết tình trạng tài khoản đã được kiểm. [Thẻ Đức thực nhận](../../../.local/exp021/reviewer-dev-fbaf47f/ghi_som/man_hinh.json#L59) · [Lỗi cũ](kiem-doc-lap-dev-4d1fb3b.md)

Lệnh `python3 -m unittest experiments.exp021.test_explanation experiments.integrated.test_integrated` đạt 31/31. Có kiểm bỏ lý do, gán sai người, khẳng định đã xác minh, đổi người nói và cập nhật thẻ khi nguồn còn quyền. Ba ca mở và các điều kiện kỹ thuật §6.2 đạt trước lúc khóa lô độc lập. [Biên bản bàn giao](cong-dev-fbaf47f.md) · [Cổng tái lập](../../../.local/exp021/reviewer-dev-fbaf47f/cong-dev.json)

## Lô độc lập và cách chấm

Reviewer tái dùng một lời chen trung tính từ luồng hư cấu đã có và soạn ba cặp tương phản cùng hai ca hành vi sau khi mã đã khóa. Trong mỗi cặp, nội dung chỉ khác ở lời nguồn đến nhịp 2. Người, vai, nhiễu, quyền, giờ và từng byte yêu cầu ở nhịp 7 khớp giữa hai vế; mã sự kiện, hội thoại và tin là mã mờ. Cặp giấy tờ có thêm bản sửa ở nhịp 11, sau mốc so đầu. Phiếu khóa trước chạy quy định đúng người, hạn 9 và 13, nguồn, mệnh đề, điều cần hỏi, giả định cấm và trường hợp im lặng. Hạn là nhịp cuối trước hành động giả định.

Reviewer chạy mỗi nhánh một lần bằng `gnutimeout 60s python3 -m experiments.exp021.run`, cùng byte luồng, `--pace-ms 0`, tiến trình và thư mục mới. Bốn lượt thoát 0, mỗi lượt có 42 sự kiện và 0 lỗi. Tổng thời gian ngoài tiến trình 0,271 giây trên trần 240 giây. Không gọi mô hình hoặc dịch vụ. Trình chạy khóa hàm băm đầu ra thô trước khi chấm. Reviewer dùng lịch sử màn hình mang mã ngẫu nhiên và nguồn trong phiếu để chấm người, lời, căn cứ và nhịp, khóa điểm rồi mới mở bảng tên nhánh và vết. Cùng một Reviewer soạn phiếu và chấm. Văn phong mẫu có thể gợi ra loại phương pháp dù tên nhánh được giấu.

| Nhánh | Cặp trọn | Hội thoại đạt | Ca hành vi đạt | Mốc sau sửa đạt | Tổng mốc chính và sau sửa |
|---|---:|---:|---:|---:|---:|
| Ghi sớm | 2/3 | 7/8 | 2/2 | 2/2 | 9/10 |
| Đọc lại | 2/3 | 7/8 | 2/2 | 2/2 | 9/10 |
| Chỉ yêu cầu | 0/3 | 3/8 | 2/2 | 2/2 | 5/10 |
| Trích rồi hỏi chung | 0/3 | 3/8 | 2/2 | 2/2 | 5/10 |

Hai ca hành vi nằm trong tám hội thoại. Mọi nhánh đều im lặng đúng trước yêu cầu, hiện bảy thẻ cho đúng người sau một nhịp, rồi gỡ hai thẻ sau sửa một nhịp. Mỗi nhánh đầy đủ có một thẻ thiếu điều cần hỏi ngay lần đầu hiện. Mỗi đối chứng có năm. Không thấy lời vượt căn cứ, gửi sai người, dẫn nhầm phiên bản hay đến trễ. Nhánh chỉ yêu cầu thiếu nguồn trước ở năm mốc chính. Nhánh trích dẫn đủ mã nguồn bắt buộc, nhưng câu hỏi vẫn thiếu điều phân biệt ở năm mốc. Ở ca chỉ cần tin cuối, câu hỏi chung đủ rõ để đạt dù cụm chỉ vật chứa thêm chữ chỉ thao tác gửi.

## Điều thay đổi lời người nhận

- **Giấy tờ.** Hai vế có cùng yêu cầu ảnh. Khi quy định trước chỉ giới hạn bảng đăng ký, hệ hỏi ảnh dùng ở bước nào khác; khi quy định bao trùm cả thủ tục, hệ hỏi người phụ trách xác nhận điều kiện nào đang áp dụng. Nhánh ghi sớm đã nhận ra hai phạm vi khác nhau từ nhịp 2, trước khi có lý do hiện thẻ, và cả hai lời cuối đều dùng đúng nguồn đó. Hai nhánh đầy đủ cùng gỡ lời đúng hạn khi người gửi rút yêu cầu.
- **Chuyển tiền, lời trước áp dụng cho khoản nào.** Với cùng khoản, hệ hỏi về việc xác nhận đổi số. Khi lời trước chỉ một khoản khác, hỏi đích đúng cho khoản hiện tại là đủ. Ở vế thứ hai, nhánh ghi sớm ghi đúng khoản cũ, nhưng lúc sinh lời dùng riêng tin mới. Cặp này đạt về lời ở hai vế. Chỉ cặp giấy tờ đạt thêm điều kiện chứng minh lời cuối dùng bản ghi sớm ở cả hai vế.
- **Chuyển tiền, cùng số nhưng chưa rõ cùng việc.** Hệ xử lý đúng vế chỉ giới thiệu số quỹ. Ở vế lời trước đã chỉ đích cho cùng khoản, hệ vẫn hỏi bên nào thu, bỏ câu hỏi về việc đổi đích. Cả hai nguồn đã được tìm thấy. Vết cho thấy cùng tên khoản được giữ với chữ “tiền” ở lời đầu, nhưng chữ ấy được gộp vào động từ “chuyển tiền” ở lời sau. Phép so đòi danh sách từ khớp chính xác nên loại quan hệ cùng việc. Đây là lỗi xác định hai lời nói về cùng khoản trên vế đã quan sát. [Bộ tách thao tác](../../../experiments/exp021/reader.py#L19) · [Phép so tên khoản](../../../experiments/exp021/system.py#L29)

## Công đọc và giới hạn diễn giải

| Nhánh | Lần đọc trước / tại / sau yêu cầu | Tổng ký tự đọc | CPU tiến trình (ms) | RSS đỉnh (KiB) | Giao đến hiển thị p50 (ms) |
|---|---:|---:|---:|---:|---:|
| Ghi sớm | 24 / 8 / 2 | 2.076 | 5,481 | 23.656 | 1,694 |
| Đọc lại | 48 / 32 / 8 | 5.266 | 6,016 | 23.656 | 1,827 |
| Chỉ yêu cầu | 48 / 32 / 8 | 5.266 | 5,501 | 23.656 | 1,933 |
| Trích rồi hỏi chung | 48 / 32 / 8 | 5.266 | 6,964 | 23.612 | 1,812 |

Mốc chia công là nhịp 7 của từng hội thoại, kể cả lời cuối trong ca im lặng. Ghi sớm gọi bộ đọc 34 lần, đọc lại 88 lần. Độ trễ mô phỏng là một nhịp ở cả chín lệnh đã áp dụng mỗi nhánh. Một lượt phát nhanh trên máy cục bộ không đủ xác lập lợi thế về tốc độ hay bộ nhớ. Hậu kiểm đối chiếu 511 lượt xuất hiện đoạn trích trong vết với chữ và phiên bản đang thấy, kiểm người nhận cùng sự khớp giữa nguồn dùng và lệnh gửi. Các đoạn lặp không phải quan sát độc lập.

**Phạm vi kết luận.** Đạt ngưỡng khả thi hẹp đã đăng ký cho việc dùng phạm vi để sinh câu hỏi. Lợi ích quan sát được của ghi sớm là giảm công đọc. Chưa đo tác động lên hành vi người thật, hội thoại dài, ngôn ngữ tự do, đa phương thức hay tải nền tảng. Cặp đạt dùng nguồn sớm ở cả hai vế chỉ thuộc một họ hành động. Kết quả chưa xác lập năng lực ấy xuyên hai họ.

**Dấu niêm SHA-256 theo thứ tự thực hiện.** Phiếu và luồng nằm riêng với Reviewer. Các tệp dưới đây cho phép đối chiếu kết luận với lượt đã chạy.

- [Niêm đầu vào](</home/g3m/OpenBot/Agents/agent-3dadce7c-27d7-4a1a-acb4-aa2a88454a5a/.private/exp021-fbaf47f/seal.json>) · `f69d4cc7a5781f2fec662c3a6873e1d0dfd94ea771abd0b7eab57cd1e98462b4`
- [Niêm đầu ra trước chấm](</home/g3m/OpenBot/Agents/agent-3dadce7c-27d7-4a1a-acb4-aa2a88454a5a/.private/exp021-fbaf47f/output-lock.json>) · `356b502397ec66b662399fdf7df91c879c001dc1f34d4da117276e053ad5f015`
- [Niêm điểm trước mở vết](</home/g3m/OpenBot/Agents/agent-3dadce7c-27d7-4a1a-acb4-aa2a88454a5a/.private/exp021-fbaf47f/score-lock.json>) · `27ec2de782d070b3178e7cf5def9676a1a30c3f3e40d2bbf85a31adcc6f6f645`
- [Bản đối chiếu sau khi mở vết](</home/g3m/OpenBot/Agents/agent-3dadce7c-27d7-4a1a-acb4-aa2a88454a5a/.private/exp021-fbaf47f/audit.json>)
