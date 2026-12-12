# D18 đợt 3 · kiểm lại bản sửa để bàn giao theo D38

**Accept with fixes / FIX FIRST tại `79c3da5abed5da5196c5c3a396fc48d3dc5616ee`.** Bốn tình huống đã bác ở `e056c09` đều đạt trên Chromium. Còn một sai lệch ở cột **Được phép** của Inspector khi người gửi bỏ chú thích của tin nguồn. Cần sửa và kiểm lại trước khi bàn giao làm công cụ nghiên cứu.

Ngày 12/12/2026. Bản clone cục bộ sạch, SQLite mới, một Chromium với ba cửa sổ Mây, Sỏi, Bút và Inspector. Python 3.14.4, Node 24.23.0, WSL2. Chỉ dùng loopback và mẫu hư cấu. So với [D38](../../../docs/decisions.md#d38-triển-khai-ba-đợt-mở-rộng-messaging-platform-và-nghiệm-thu-độc-lập-sau-từng-đợt), [giao thức](../../../docs/project/lab-messaging-protocol.md) và [biên bản trước](../d18-e056c09/README.md).

## Phát hiện còn lại · mức trung bình

Sỏi gửi chú thích kèm PDF và PNG. Mây chuyển tiếp cả ba phần cho Bút ở bản nguồn 1. Sỏi dùng “Sửa chú thích” để bỏ hết chữ và giữ hai tệp. Sự kiện sửa `p39` của `m2@2` chỉ có `f1` và `f2`. Ở nguồn, Inspector ghi phần chữ `c1` chỉ ở bản cũ, quyền hiện hành là `khong_con_trong_ban`. Ở bản sao `m6`, cũng trong cột Được phép, Inspector lại ghi **“nguồn lúc này: c1 được”**. Kết quả này còn sau khi thu hồi bản sao và sau khi mở lại máy chủ. Bản sao giữ đúng chú thích của bản 1. Sai lệch ảnh hưởng diễn giải của người nghiên cứu, chưa thấy ảnh hưởng đến quyền mở tệp hoặc đầu vào V1. [Ảnh tại bản nguồn 2](inspector-nguon-da-bo-chu.png)

Hàm lập hàng chuyển tiếp lấy cờ quyền đã lưu cho mỗi phần của bản sao và dùng giá trị mặc định cho phép. Nó chưa kiểm phần đó còn trong bản hiện hành của nguồn hay không. Nên lấy trạng thái quyền hiệu lực như hàng phần của chính nguồn và hiển thị “không còn trong bản”. Ca nghiệm thu bản sửa cần so hai hàng khi xóa chú thích, khi thêm lại và sau khi mở lại phiên. [Tính quyền nguồn](../../../simulator/lab/layers.py#L305) · [Hiển thị ở Inspector](../../../simulator/lab/static/inspect-core.js#L181)

## Bốn tình huống đã đạt

| Tình huống trên giao diện | Kết quả đối chiếu |
|---|---|
| Chuyển tiếp `m2@1` khi Sỏi đổi quyền | Trong hộp của Mây, chủ động chặn chữ và cho đọc PDF, giữ mặc định cho ảnh. Khi Sỏi thu quyền ảnh, chỉ ô ảnh tự đổi. Giao dịch ghi hai lựa chọn chủ động và một lựa chọn theo nguồn. Safeguard đọc PDF ở nguồn 403, ở đích 200 đúng 717 byte. Ảnh trả 403 ở cả hai nơi. Bút thấy đúng nhãn tác giả, phiên bản và nội dung bản sao. |
| Quyền bản nháp khi đổi hội thoại hai chiều | Bản nháp cho Bút giữ nguyên chữ và lựa chọn chặn. Bản nháp cho Sỏi giữ lựa chọn cho phép. Mây gửi cả hai. V1 nhận bản che của `m7` ở lượt 10 và nhận nguyên văn `m8` ở lượt 11, đúng hội thoại. |
| Thu hồi riêng bản sao, đóng và mở lại | Bút thấy `m6` đã thu hồi, bản sao khác `m4` vẫn còn. PDF của `m6` đổi từ 200 sang 410. Hàng chuyển tiếp ghi cả ba phần đã thu hồi, giữ riêng lần đọc cũ thành công và lần đọc mới bị từ chối. Lượt 8 nhận chữ bị che và xử lý bản che. Mở lại Lab từ trang chủ cho cùng bốn lớp và lịch sử. |
| Nhận đúng phiên bản đã tải, xem đúng hội thoại | Khi Mây mở Bút, tạm giữ yêu cầu tải nền hội thoại Sỏi ngay trong tab thử. Sỏi gửi hai tin, rồi sửa tin đầu khi danh sách đã báo bản 1. Trước khi cho tải tiếp, cả hai bong bóng của Sỏi vẫn là “Đã gửi”. Phản hồi thực chứa `m9@2` và `m10@1` cùng nội dung. Tab mới gửi hai biên nhận “đã nhận” ở nhịp 313. Khi Mây mở Sỏi, hai bong bóng vào vùng nhìn và được báo “đã xem” ở nhịp 333. Nhật ký nền tảng không có biên nhận `m9@1`. |

## Khả năng vận hành và bảo toàn kết quả

- Lệnh khởi chạy trong hướng dẫn và lệnh tạo mẫu cho một phiên có thể dùng trực tiếp từ trang chủ. Ba nút mở đúng ba danh tính. Mẫu tạo hai hội thoại, có PDF, ảnh, bản sao, trả lời và thẻ cảnh báo riêng ở Mây–Sỏi. Phiên kiểm cuối có 10 tin, 41 sự kiện nền tảng và 20 biên nhận.
- Chạy lại 46/46 ca HTTP của ứng viên, gồm chọn phần, không cấp quyền ngược, gửi lặp, sửa và thu hồi nguồn, bản sao độc lập, thẻ theo hội thoại và phát lại. Chạy trực tiếp 211/211 kiểm thử của 16 mô-đun trong 28,563 giây, không bỏ qua. Cầu Node in `dot3-core: OK`. Cả 22/22 băm EXP-017 khớp. Ba định dạng phiên do `3777ad9` tạo mở lại khớp 3/3.
- Dừng tiến trình, chạy lại cùng SQLite, mở qua trang chủ. Khôi phục khớp 17/17 dòng vết và 2.854 byte của hai tệp. Các trường hai gói xuất giống nhau trừ nhịp kết thúc. Phát lại trên Inspector khớp cả nhóm D. Phát lại bằng dòng lệnh trong thư mục mới, giải mã và so byte với PDF/PNG trong kho. Cả 17 đầu vào và vết khớp V1 tại `cc7fa46`. Khi so vết đang chạy với vết phát lại, bỏ phép đo thời gian/tài nguyên theo quy ước của biên bản trước. Hai vết phát lại được so nguyên vẹn.
- Gói lịch sử ở D18 `e056c09` cũng phát lại được bằng mã ứng viên, khớp 12 lượt V1, hai tệp, và phát hiện bản gói thử có byte bị thay. Phép này kiểm khả năng đọc gói cũ. Bốn ca ở bảng trên dùng phiên mới của bản sửa.

## Tái lập

Từ gốc kho chứa biên bản, kiểm [gói bằng chứng](phien.json.gz) bằng [chương trình đối chiếu](doi_chieu.py). Gói có đầu vào và vết, các mốc bốn lớp, quyết định quyền, hai bản xuất kèm byte, hồi quy và kết quả đối chứng. Tệp này chỉ chứa dữ liệu hư cấu.

```bash
review_dir=$(mktemp -d)
mkdir "$review_dir/ung-vien" "$review_dir/v1"
git archive 79c3da5 | tar -x -C "$review_dir/ung-vien"
git archive cc7fa46 | tar -x -C "$review_dir/v1"
python3 evaluation/messaging/d18-79c3da5/doi_chieu.py "$review_dir/ung-vien" "$review_dir/v1"
```

Để lặp trên giao diện, trong clone tại đúng commit chạy hai lệnh dưới ở hai cửa sổ dòng lệnh. Mở trang chủ, chọn phiên mẫu, mở ba cửa sổ chat từ Inspector. Thực hiện các tình huống trong bảng. Để thấy lỗi còn lại, chỉ cần mẫu ban đầu: Sỏi bỏ chú thích của tin có PDF và ảnh. Trong Inspector so hàng chữ của nguồn với “nguồn lúc này” ở phần Bốn lớp chi tiết của bản sao mà mẫu đã tạo. Sửa khi ô quyền chữ nguồn đang cho phép. Kiểm cả sau khi mở lại cùng SQLite.

```bash
python3 -m simulator.lab --port 8796 --db "$review_dir/lab.sqlite3"
python3 evaluation/messaging/dot3-tu-kiem/du_lieu_mau.py --url http://127.0.0.1:8796
```

Để lặp đúng thứ tự biên nhận, sau khi Mây mở Bút, dùng một bộ chờ thử nghiệm trong tab Mây để tạm hoãn GET trạng thái hội thoại Sỏi trước khi gửi yêu cầu tới máy chủ. Ghi số bản từ danh sách, nội dung và số bản của phản hồi tải, rồi các POST biên nhận. Cho GET tiếp tục sau khi Sỏi lưu bản 2. Không thay nội dung trả về, mã ứng dụng hay dữ liệu SQLite. Các lệnh hồi quy, HTTP, ba định dạng cũ và băm nằm trong [hồ sơ bản sửa](../d18-e056c09-sua/README.md#tái-lập).

**Giới hạn.** Một người thao tác trên một Chromium, các lượt trong cùng phiên hư cấu. Việc giữ GET là phép kiểm có điều khiển. Chưa thử mất mạng sau khi máy chủ ghi nhưng chưa trả lời, trình duyệt khác, điện thoại, micro vật lý hay cách ly giữa những người cùng truy cập máy chủ. Bản nháp được kiểm khi đổi hội thoại trong cùng tab. Mặc định tệp của bản nháp được kiểm bằng Node. Không đo chất lượng phát hiện V1 trên dữ liệu thật. Máy chủ thử đã dừng.

**Điều kiện bàn giao.** Sửa cách Inspector mô tả phần chữ đã biến mất ở nguồn, đối chiếu lại với hàng phần nguồn và bản sao trên commit sửa. Kết luận cho `79c3da5`: **accept with fixes / FIX FIRST**.
