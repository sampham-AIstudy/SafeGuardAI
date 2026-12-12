# D18 đợt 2 D38, tái kiểm tại 26ffe2f

**Reject / DO NOT MERGE. Chưa mở đợt 3.** Bản sửa đã giải quyết tồn đọng biên nhận và cho đặt quyền riêng từng tệp khi gửi. Còn hai lỗi có thể làm người dùng hoặc người nghiên cứu hiểu sai dữ liệu mà Safeguard được phép đọc hay đã nhận.

Ứng viên là `26ffe2f5caadfc3b9bdc2c0dab0754a6b8504e9d`, gồm mã sửa `2ad2f22`. Dùng bản trích sạch bằng Git, SQLite mới, Chromium 156 cục bộ và dữ liệu hư cấu. Đối chứng là [lần D18 trước tại 6ecb482](../d18-6ecb482/README.md), commit bằng chứng `a2b2f1e`. Căn cứ nghiệm thu là [quyền theo phần, bốn lớp và tiêu chí đợt 2](../../../docs/project/messaging-platform-proposal.md).

## Hai lỗi đã tái hiện

**1. Quyền tin thoại hiển thị khác quyền được ghi lúc gửi.** Để một PDF trong khay, bấm nút quyền riêng của PDF sang “không đọc”. Thu và dừng một âm hư cấu trong cùng cửa sổ, giữ PDF trong khay. Khi bản nghe lại sẵn sàng, ô “tệp đính kèm, tin thoại” bỏ chọn và nhãn dưới ô soạn là “Safeguard đọc chữ”. Bấm “Gửi tin thoại”. SQLite ghi quyền `f1: true` cho tin vừa gửi. Inspector ghi phần âm thanh 22.443 byte là “được phép”, còn PDF ở trong khay vẫn bị chặn. Lớp thực nhận ghi không giao, và V1 không xử lý âm thanh. Sai lệch nằm ở quyền truy cập đã cấp cho bản thu. [Ảnh ngay trước gửi](quyen-truoc-gui-thoai.png) · [Quyền trong giao dịch và bốn lớp](quyen-thoai.json)

Khi có tệp chờ gửi, hàm vẽ lấy quyền từ các mục trong khay. Nút gửi tin thoại lại lấy cờ chung `share.tep`. Hai giá trị có thể khác nhau sau khi bấm nút riêng của tệp. Cần hiển thị và gửi từ cùng giá trị quyền của bản thu. Kiểm cả hai chiều khi quyền tệp và quyền thu âm khác nhau, đồng thời giữ được bản nháp PDF. [Nơi dựng nhãn](../../../simulator/lab/static/chat.js#L471) · [Nơi gửi tin thoại](../../../simulator/lab/static/chat.js#L740)

**2. Inspector gán một URL cho lượt V1 chỉ nhận địa chỉ ở tên miền khác.** Ở bản 1, V1 nhận `https://lich.invalid.khac.invalid/tuan` tại lượt #1, sự kiện `e2`. Thu quyền chữ rồi sửa thành `https://lich.invalid`. Bản 2 chỉ giao dạng che, nhưng phần chi tiết cho URL mới vẫn ghi “V1 đã thấy nguyên văn ở lượt #1 e2 bản V1 1”. Kiểm từng địa chỉ đầy đủ trong đầu vào sau cổng cho kết quả 0 lượt. Sau cấp quyền và giao lại, chỉ lượt #5 có đúng URL; Inspector liệt kê cả #1 và #5. Ảnh Chromium ghi lại trạng thái khi bản 2 còn bị che. [Ảnh Inspector](inspector-url.png) · [Các đầu vào và chú giải trước/sau nhịp](url.json)

Ở dòng 288, mã tìm URL như một chuỗi con trong nguyên văn của từng lượt. Hai tên miền khác nhau ở ví dụ trên vẫn khớp. Sửa bằng cách tách các địa chỉ đầy đủ trong từng đầu vào đã giao, dùng cùng quy tắc như phần hiển thị URL rồi so đúng địa chỉ. Giữ kiểm dương khi cùng URL thực sự xuất hiện ở nhiều bản. [Nơi lập danh sách lượt](../../../simulator/lab/layers.py#L287) · [Nơi hiển thị lượt trong Inspector](../../../simulator/lab/static/inspect-core.js#L226)

## Kết quả trên các ca đã giao

| Ca | Đã kiểm độc lập |
|---|---|
| Tab đóng, hơn 200 tin, cuộn và nhiều tab | Lần đầu, Chromium dựng 201 bong bóng và các yêu cầu biên nhận trả 200. Hai tab cùng vai cuộn tới giữa và đầu hội thoại. SQLite có 201 mức nhận, 23 mức xem. Đóng cả hai, gửi thêm 202 tin: tổng 403 tin nhưng vẫn chỉ 201 mức nhận. Mở lại thấy 403 bong bóng, ba yêu cầu trả 200, SQLite đủ 403 mức nhận và 31 mức xem. Không trùng khóa tin/bản/người/mức. Gửi lặp xác nhận của hai tin ghi thêm 0. “Xem” chỉ xác nhận bong bóng vào vùng nhìn. [Dữ liệu theo từng mốc](bien-nhan.json) |
| Bản sửa thêm URL, trước/sau nhịp | Với URL mới không trùng tiền tố, khi chờ giao, lớp thực nhận ghi “chưa tới nhịp” và lớp xử lý ghi “không có đầu vào”. Khi chữ bị chặn, cả hai lớp ghi bản che. Cấp lại quyền mà chưa giao vẫn ghi bản che; sang nhịp sau mới có nguyên văn. Sửa tiếp khi được phép cũng chỉ ghi đã nhận sau nhịp giao đúng bản. Hai nhãn này đúng ngay cả ở ca tên miền khác; phần sai ở ca đó là danh sách lịch sử của từng URL. [Đối chiếu bằng đồng hồ điều khiển từng nhịp](kiem_url.py) |
| Quyền ngay khi gửi nhiều tệp | Khay theo thứ tự PDF, PNG, MP4. Chặn riêng PDF, bỏ PNG ở giữa, giữ quyền MP4 rồi gửi một lần. Sỏi thấy PDF và bộ phát MP4. Cùng một thao tác SQLite `gui` ghi chặn `f1` trước sự kiện `tin`; hai phần cuối là PDF và MP4. Yêu cầu qua vai Safeguard trả 403 cho PDF và 200 với đúng SHA-256 cho MP4. Đã đối chiếu bốn lớp với byte, quyền, đầu vào và khả năng của V1. [Sự kiện, băm và bốn lớp](phien.json) |
| Mở lại và phát lại | Chụp ba phiên qua HTTP, dừng tiến trình Lab, mở lại cùng SQLite và xuất lại ở đúng nhịp đã chụp. Băm toàn gói, đầu vào sau cổng, luồng chiếu, vết V1 và byte tệp khớp cả ba. Phát lại gói nền tảng và so Lab với Simulator đều đạt. Chạy riêng mã V1 ở `cc7fa46` trên ba luồng chiếu của ứng viên khớp đủ 404, 2 và 4 lượt tương ứng. Hai phiên cũ tạo bằng chính `cc7fa46` cũng mở lại, phát lại khớp. [Kết quả chi tiết](phien.json) |
| Bằng chứng đợt 2 còn áp dụng | Gói Chromium của D18 lần trước phát lại trên mã sửa vẫn khớp 8 tin, 18 biên nhận, quan hệ trả lời, 11 băm và 11 lượt V1. So diff cho thấy mã phát media, xử lý lỗi micro, liên kết không tự tải ngoài, trả lời/sửa/thu hồi và phép chiếu V1 giữ nguyên. Bộ HTTP đạt 28/28, gồm các ca byte Range, trả lời, sửa/thu hồi, bản đọc cũ và nền. Giao diện quyền dùng chung với bản thu đã đổi, nên đã thử riêng khi vừa có khay vừa có bản nghe lại và tìm thấy lỗi số 1. |
| Hồi quy và EXP-017 | **170/170 kiểm đạt**, gồm 163 cũ và 7 mới, không bỏ qua; **22/22 băm khớp**. Lượt đầu chạy trực tiếp trong bản trích thiếu lịch sử Git: hai ca EXP-005 lỗi khi tìm fixture ở commit cũ. Cho đúng bộ kiểm đọc lịch sử qua `GIT_DIR` và chạy lại toàn bộ trên cùng bản trích thì đạt. |

## Cách tái lập

Chạy từ gốc kho sau khi có commit bằng chứng này. Các phép thử dùng SQLite riêng. Lệnh kiểm URL xuất quan sát thực tế; so hai trường `luot_dung_url` và `luot_inspector_ghi` ở `khac_mien.che` để phân biệt bản còn lỗi với bản đã sửa.

```sh
ev="$PWD/evaluation/messaging/d18-26ffe2f"
truoc="$PWD/evaluation/messaging/d18-6ecb482"
lich_su=$(git rev-parse --absolute-git-dir)
tmp=$(mktemp -d)
mkdir "$tmp/src" "$tmp/cu"
git archive 26ffe2f | tar -x -C "$tmp/src"
git archive cc7fa46 | tar -x -C "$tmp/cu"
cd "$tmp/src"
python3 "$ev/kiem_url.py" > "$tmp/url.json"
diff -u "$ev/url.json" "$tmp/url.json"
sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256
GIT_DIR="$lich_su" python3 -m unittest simulator.lab.test_lab simulator.lab.test_media simulator.lab.test_d18_dot1 simulator.lab.test_d18_gui_lai simulator.messaging.test_messaging experiments.integrated.test_integrated experiments.exp017.test_exp017 experiments.exp001.test_exp001 experiments.exp003.test_exp003 experiments.exp005.test_exp005 simulator.messaging.test_dot2 simulator.lab.test_dot2 simulator.lab.test_d18_dot2
python3 "$truoc/kiem_goi.py"
(cd "$tmp/cu" && python3 "$truoc/phien_cu.py" tao "$tmp/phien-cu")
python3 "$truoc/phien_cu.py" mo "$tmp/phien-cu"
python3 evaluation/messaging/dot2-tu-kiem/tai_lap_http.py
python3 -m simulator.lab --port 0 --db "$tmp/lab.db"
```

- **Biên nhận.** Ở terminal khác, chạy `python3 "$truoc/ton_dong.py" CONG`, lấy mã phiên và đường dẫn vai nhận. Mở vai nhận trong Chromium, cuộn giữa danh sách, mở thêm một tab cùng vai và cuộn lên đầu. Dùng `python3 "$ev/bien_nhan.py" dem CONG DB MA_PHIEN` để đếm vào từng thời điểm. Đóng cả hai tab rồi thay `dem` bằng `gui` để thêm 202 tin. Đếm trước/sau mở lại. Chạy `lap` sau khi đã cuộn đến m100 và có xác nhận m403. Số mức xem phụ thuộc kích thước cửa sổ.
- **Tệp và khôi phục.** Tạo phiên riêng từ trang chủ và làm theo hàng “Quyền ngay khi gửi nhiều tệp” với fixture ở `simulator/messaging/mau`. Từ gốc ứng viên, chạy `python3 "$ev/kiem_phien.py" chup CONG MA_PHIEN > "$tmp/chup.json"`. Có thể nối mã phiên biên nhận và phiên URL vào cùng lệnh. Dừng máy chủ, chạy `python3 "$ev/kiem_phien.py" mo DB "$tmp/chup.json"` để so đúng mốc. Script kỳ vọng phiên có tệp là ca PDF/MP4.
- **Tin thoại.** Trong phiên riêng, làm theo ca số 1. Đầu vào thử là sóng 275 Hz hư cấu từ WebAudio qua MediaRecorder của Chromium. Có thể tái lập tại máy có nguồn micro hư cấu. So ô quyền lúc nghe lại với trường quyền trong kết quả thao tác gửi và trong Inspector.
- **Nguồn URL.** Ca đồng hồ tay kiểm được cả nhịp đang chờ. Muốn xem trạng thái ổn định trong Chromium, gửi URL dài, đợi một nhịp, chặn chữ ở menu tin, đợi một nhịp rồi sửa thành URL ngắn ở ca số 2. Mở “Bốn lớp chi tiết” của tin sau nhịp giao bản sửa.

**Giới hạn.** Một Chromium trên loopback. Lần này chưa thử micro vật lý, hộp quyền hệ điều hành, tab nền do hệ điều hành điều tiết, mất mạng giữa hai lô, trình duyệt khác hoặc bắt gói mạng. Những hạn chế trước đây về kéo thả thật, phiên sát hạn mức và mất điện vẫn áp dụng. Không có bằng chứng V1 nhận byte của bản thu. Bằng chứng xác nhận sai lệch giữa quyền hiện trước gửi và quyền nền tảng đã lưu.
