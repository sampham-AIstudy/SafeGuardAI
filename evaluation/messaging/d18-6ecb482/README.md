# Nghiệm thu độc lập D18, đợt 2 D38

**Reject / DO NOT MERGE. Chưa mở đợt 3.** Tại `6ecb4821a3b24b0d5d4a1271de639152f5ca9bdd`, cửa sổ nhận có thể hiển thị toàn bộ hội thoại mà người gửi vẫn chỉ thấy “Đã gửi”. Inspector cũng có thể báo V1 đã nhận một URL trước khi V1 nhận bản sửa chứa URL đó. Khay nhiều tệp còn thiếu cách đặt quyền riêng cho mỗi tệp ngay lúc gửi.

Căn cứ là [phương án đã duyệt, mục Quyền và tham chiếu và cửa nghiệm thu đợt 2](../../../docs/project/messaging-platform-proposal.md). So với đợt 1 đã nghiệm thu, mốc bằng chứng `cc7fa46`. Thử trên bản trích riêng từ Git và SQLite mới, đối chiếu đủ 668 tệp của ứng viên với bản trích. Dùng Chromium 156 cục bộ, hai vai hư cấu Lan và Minh, Python 3.14.4 và Node. Mọi dữ liệu trong gói này phục vụ phát lại toàn nền tảng, kể cả chữ bị che đối với V1.

## Ba lỗi cần sửa

| Mức | Điều kiện và hậu quả đã xác nhận | Vị trí ở ứng viên và cách kiểm bản sửa |
|---|---|---|
| Chặn | Để tab người nhận đóng, tạo 201 tin rồi mở tab. Chromium dựng 201 bong bóng nhưng gửi cả danh sách biên nhận trong một yêu cầu. Máy chủ trả HTTP 400 ở các lần thử tiếp theo. SQLite chỉ có mở phiên và 201 thao tác gửi, chưa có biên nhận. Ngưỡng áp cho số mục, nên một tin có thể chiếm cả mục nhận và mục xem. | [chat.js, hàm flushReceipts](../../../simulator/lab/static/chat.js#L429), [giới hạn máy chủ](../../../simulator/lab/session.py#L518). Chia danh sách theo giới hạn máy chủ, chỉ giữ dấu đang gửi cho lô tương ứng, tiếp tục phần còn lại. Trên bản sao của cùng phiên, một lô 201 mục trả 400, còn lô 200 rồi 1 ghi đủ 201, gửi lại mục cuối ghi thêm 0. Kiểm tab nền, cuộn và mở tab thứ hai khi còn nhiều lô. |
| Chặn | Gửi bản 1 không có URL, cho V1 xử lý, rồi sửa thành bản 2 có URL mới. Trước nhịp giao bản 2, bốn lớp của URL đã ghi “nhận nguyên văn” và “đã xử lý”. Đầu vào cuối vẫn là `e2` bản 1 và có 0 lượt chứa URL. Sang nhịp sau mới có lượt `e3` chứa URL. Phép phát lại cuối phiên có thể khớp hoàn toàn dù nhãn ở thời điểm quan sát sai. | [layers.py, hàm _extras](../../../simulator/lab/layers.py#L252). Ghép bằng chứng nhận và xử lý với đúng phiên bản của phần chữ chứa URL. Giữ trạng thái chờ hoặc bị che cho đến khi có lượt tương ứng và cho thấy mã lượt/bản. [Dữ liệu trước và sau nhịp](lien-ket.json) |
| Cao | Trong cùng khay có PDF và MP4, menu trước gửi chỉ có hai ô “chữ” và “tệp đính kèm, tin thoại”. Muốn cho Safeguard mở MP4 từ lúc gửi nhưng giữ kín PDF, người dùng không thể diễn đạt lựa chọn đó. Nếu cho phép cả hai rồi mới thu quyền PDF thì PDF đã có một khoảng được phép. Nếu chặn cả hai, MP4 cũng bị chặn lúc đầu. | [Hai ô của khay soạn](../../../simulator/lab/static/chat.html#L39), [cách lập quyền khi gửi](../../../simulator/lab/static/chat.js#L558). Cho đặt quyền trên từng mục trong khay và gửi quyết định cùng tệp tương ứng. Kiểm cả thứ tự sau khi bỏ một mục. Sau gửi, menu của tin hiện đã điều chỉnh riêng được từng tệp. |

## Cửa sổ nhắn tin và dấu vết vận hành

| Phép thử | Kết quả và cách đọc |
|---|---|
| Gửi và nhận hai chiều | Tin đầu có chữ và sáu tệp, theo thứ tự PDF, OGG, WebM, WAV ADPCM, PNG, ZIP. Chiều ngược có MP4, WAV, DOCX, AVI. Khay đánh số, clip và âm thanh phát ngay trong bong bóng, ảnh hiện tại chỗ, tài liệu và định dạng không phát được hiện thẻ tải. Ở cửa sổ Lan, bộ phát cho thấy thời gian phát tiến lên cho MP4, WAV và tin thoại. Tệp lớn hơn 10 MiB bị chặn trước gửi. [Ảnh cửa sổ Lan](chat-lan.png) |
| Micro và liên kết | Thử dừng, phát bản nghe lại, hủy và gửi. Bộ ghi MediaRecorder của Chromium chạy với nguồn WebAudio hư cấu 330 Hz. Chỉ tin được gửi xuất hiện trong gói, là `m3`, audio/webm, 31.169 byte, nguồn `ghi_am`. Kiểm thông báo từ chối bằng lỗi micro giả lập. URL hiển thị tên miền và mở hộp thông tin cục bộ. Danh sách tài nguyên đã ghi trong trang chỉ có loopback. |
| Trả lời và quyền | Minh trả lời `m1@1` của Lan. Sau sửa, quan hệ ở `m2` vẫn trỏ bản 1 và Inspector ghi nguồn đã sửa. Sau thu hồi, cửa sổ Minh hiện “Tin gốc đã thu hồi”. Trước thu hồi, bỏ quyền riêng PDF `f1`; nhật ký vai Safeguard ghi từ chối `f1` và cho phép OGG `f2`. Chữ vẫn tới V1. [Bốn lớp trước thu hồi](bon-lop-truoc-thu-hoi.json) |
| Biên nhận thông thường | Tin đầu được lưu ở nhịp 41 khi phía nhận còn đóng; đến nhịp 81 mới có xác nhận. Với tab mô phỏng ở nền, `m5` được nhận ở nhịp 479. Với tab đang hiện nhưng tin dưới vùng nhìn, `m6` được nhận ở nhịp 498. Sau cuộn, cả hai mới báo xem ở nhịp 511. Hai tab của Minh báo hai mức của `m7` với hai mã tab khác nhau, mỗi mức chỉ có một bản ghi. “Đã xem” cho biết bong bóng vào vùng nhìn; không đo việc người dùng đọc, nghe hay hiểu. |
| Sử dụng hằng ngày | Soạn chữ, đính kèm, thu âm, trả lời và phát tệp trong cùng một cửa sổ. Khay cho xem thứ tự, mỗi tệp có nút bỏ. Điều khiển quyền nằm dưới ô soạn và có nhãn nghiên cứu. Hai vấn đề người dùng gặp trực tiếp là thiếu lựa chọn quyền trước gửi và biên nhận đứng yên ở hội thoại tồn đọng. |

## V1, mở lại và phát lại

- Gói [phiên Chromium hư cấu](ban-cuoi.json.gz) có 31 sự kiện nền tảng, 8 tin, 18 biên nhận, 1 quan hệ trả lời và 11 tài sản, tổng 269.219 byte tệp gốc. Gói giữ bản sửa và byte lịch sử của tin đã thu hồi.
- Đóng tiến trình Lab và mở lại cùng SQLite. Đối chiếu xuất ở đúng mốc 686 với bản đã lấy khi còn chạy cho kết quả bằng nhau; cả 9 đầu vào và 9 lượt xử lý đầu cũng khớp. Mốc cuối lưu thêm tin số 8. Sau mở lại có 11/11 lượt và 11/11 tài sản khớp. Bản cuối trước cổng còn chữ của tin số 8, còn V1 chỉ nhận `an_noi_dung: khong_co_quyen`. Biên nhận, trích dẫn, tên, byte và tin chỉ có tiếng không trở thành nội dung V1.
- Chạy CLI ở thư mục mới chỉ có gói xuất và đối chiếu với [dữ liệu đã lưu của Lab](doi-chieu.json). Khớp luồng chiếu, vết quyết định, băm từng tài sản và đầu vào sau quyền. Chạy riêng V1 của `cc7fa46` trên cùng luồng chiếu cũng khớp 11 lượt. Phiên này có 0 lệnh cảnh báo. Đối chứng lịch sử `d18-03e7531/phien-hu-cau.json` khớp các trường kỳ vọng về lỗi, tệp, số tin, sự kiện V1 và lượt xử lý (4 băm, 5 tin, 14 sự kiện, 16 lượt).
- Tạo hai phiên có gửi và sửa tin bằng chính mã `cc7fa46`, một `safeguard-stream/1` và một `lab-messaging/1` có PDF. Mở SQLite đó bằng `6ecb482` và so nguyên luồng, các lượt, kết quả V1 và gói có byte nếu có. Cả hai khớp, mỗi phiên 3 lượt và phát lại đạt.
- **163/163 kiểm thử đạt**, gồm 142 cũ và 21 mới, không bỏ qua; **22/22 băm EXP-017 khớp**. Chạy lại bộ HTTP của triển khai được 28/28. Các ca độc lập ở trên cho thấy khoảng trống của bộ kiểm.
- Đo một lần trên một tin như `m4`, bốn tệp 183.036 byte, SQLite sau khi đóng là 253.952 byte. Trong tiến trình Python, gửi mất 0,989 ms, dựng lại phiên 0,556 ms, phát lại kèm lưu kết quả 1,261 ms. Phép đo loại phần đọc tệp đầu vào, mạng, vẽ giao diện và khởi động tiến trình. Dùng để tái lập trên cùng mẫu; chưa đo phân vị hay tải nhiều người.

## Tái lập

Từ gốc kho có commit bằng chứng này, trích riêng mã ứng viên và mã trước đợt 2. Mọi SQLite dùng cho bước này nằm trong thư mục tạm.

```sh
ev="$PWD/evaluation/messaging/d18-6ecb482"
tmp=$(mktemp -d)
mkdir "$tmp/src" "$tmp/cu"
git archive 6ecb482 | tar -x -C "$tmp/src"
git archive cc7fa46 | tar -x -C "$tmp/cu"
cd "$tmp/src"
sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256
python3 -m unittest simulator.lab.test_lab simulator.lab.test_media simulator.lab.test_d18_dot1 simulator.lab.test_d18_gui_lai simulator.messaging.test_messaging experiments.integrated.test_integrated experiments.exp017.test_exp017 experiments.exp001.test_exp001 experiments.exp003.test_exp003 experiments.exp005.test_exp005 simulator.messaging.test_dot2 simulator.lab.test_dot2
python3 evaluation/messaging/dot2-tu-kiem/tai_lap_http.py
python3 "$ev/kiem_goi.py"
python3 "$ev/lien_ket.py" > "$tmp/lien-ket.json"
diff -u "$ev/lien-ket.json" "$tmp/lien-ket.json"
(cd "$tmp/cu" && python3 "$ev/phien_cu.py" tao "$tmp/phien-cu")
python3 "$ev/phien_cu.py" mo "$tmp/phien-cu"
python3 "$ev/do_mau.py"
python3 -m simulator.lab --port 0 --db "$tmp/thu.db"
```

Để tái hiện biên nhận, trong terminal khác chạy `python3 ton_dong.py CONG` từ thư mục bằng chứng, dùng cổng Lab vừa in. Script gửi tin qua HTTP khi vai kia chưa mở. Mở đường dẫn người nhận do script in bằng Chromium. Kiểm 201 phần tử `.bubble-row.peer`, HTTP 400 ở yêu cầu `bien_nhan` qua vài vòng hỏi tin, và số biên nhận của phiên trong Inspector hoặc SQLite. Để tái hiện quyền khay, tạo phiên ở trang chủ, chọn cùng lúc PDF và MP4 từ `simulator/messaging/mau`, mở menu Safeguard trước gửi và kiểm các ô lựa chọn.

**Giới hạn.** Kiểm một Chromium cục bộ, chọn tệp qua đầu vào tệp của trình duyệt. Trạng thái nền và lỗi từ chối micro được giả lập; chưa thử hộp quyền hệ điều hành, thiết bị thật, lịch giãn bộ hẹn giờ khi thu nhỏ, nghe bằng loa, kéo thả/clipboard hệ điều hành, trình duyệt khác hay bắt gói mạng. Chưa thử phiên sát hạn mức, nhiều tiến trình ghi chung hoặc mất điện. Kết luận chỉ áp dụng cho đợt 2 ở commit nêu trên.
