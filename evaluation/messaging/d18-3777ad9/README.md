# D18 đợt 2 D38, tái kiểm tại 3777ad9

**Accept / OK TO MERGE. Đủ căn cứ chuyển sang đợt 3 theo D38.** Hai lỗi tại lần nghiệm thu trước đã được sửa. Quyền ngay cạnh bản thu trong cửa sổ chat khớp quyền được ghi và quyền mở byte theo cả hai chiều. Inspector chỉ ghi một URL là đã thấy ở những lượt thực sự nhận đúng địa chỉ đầy đủ.

Mã được kiểm là `3777ad982bb8ce595c9886c4ef7cb53125bf1357` (mã sửa `1cd1cde`). Dùng bản trích sạch bằng Git, SQLite mới, hai vai Mây và Nắng trên Chromium 156 cục bộ. Tất cả chữ, PDF và âm thanh đều hư cấu. [Tiêu chí đợt 2](../../../docs/project/messaging-platform-proposal.md) · [Đối chứng bị từ chối tại 26ffe2f](../d18-26ffe2f/README.md)

## Quyền bản thu và PDF

| Thao tác trong cửa sổ Mây | Quyền thấy tại lúc gửi | Giao dịch đầu và quyền mở byte qua vai Safeguard |
|---|---|---|
| Chặn riêng PDF, thu và nghe lại, gửi bản thu m1 | PDF tắt, bản thu bật; nhãn chung ghi “chữ + 1/2 tệp” | m1 chỉ có một phần âm thanh, quyền `f1=true`. Mở được HTTP 200, đúng kích thước và SHA-256. PDF vẫn ở khay và vẫn bị chặn. |
| Bật lại PDF, thu bản mới, chặn riêng bản thu m2 và gửi | PDF bật, bản thu tắt; thanh nghe lại ghi “Safeguard không đọc bản thu” | Cùng thao tác gửi ghi sự kiện chặn `f1` trước sự kiện tin. Quyền trả về là `false`; mở byte trả HTTP 403. PDF vẫn ở khay và được phép. |
| Thu lần thứ ba, đổi quyền, hủy rồi gửi PDF cùng chữ | Bản thu mới bắt đầu với quyền mặc định bật. Sau hủy còn PDF được phép. | m3 chỉ có PDF và chữ. PDF mở được HTTP 200, đúng băm. Cả phiên chỉ có ba thao tác gửi. |

Kiểm qua sự kiện gốc trong SQLite, bốn lớp Inspector và HTTP. Cả hai bản thu đều tồn tại với byte đầy đủ. V1 không nhận byte qua luồng và không xử lý âm thanh. Việc người kiểm mở byte qua cổng Inspector có nhật ký riêng. Trong lần đầu gửi m2, tiến trình Lab ban đầu đã dừng; SQLite lúc đó chỉ có m1. Khởi động lại cùng SQLite, bản nháp vẫn giữ đúng quyền, bấm gửi lại tạo đúng một m2. [Ảnh trước khi gửi m2](quyen-truoc-gui.png) · [Quyền, băm, mã HTTP và vết](doi-chieu.json)

## URL có chung tiền tố

Bản 1 của m3 chứa `https://lich.invalid.khac.invalid/tuan` và `https://lich.invalid/xy`. Sau khi V1 đã nhận bản 1, thu quyền chữ rồi sửa thành `https://lich.invalid` và `https://lich.invalid/x`. Như vậy một địa chỉ mới trùng phần đầu tên miền cũ, địa chỉ kia trùng phần đầu đường dẫn cũ. Phép đối chiếu độc lập dùng các từ nguyên vẹn trong đầu vào của fixture, không gọi hàm tách URL của ứng viên.

| Mốc | Đầu vào V1 và lịch sử Inspector của từng URL hiện hành |
|---|---|
| Bản 1 được phép | Cả hai URL dài chỉ xuất hiện nguyên vẹn ở lượt #1, sự kiện e2. |
| Bản 2 đã giao khi chữ bị chặn | Lượt #3 e4 là bản che, không có nguyên văn. Cả hai URL mới có 0 lượt. Chromium hiện “V1 chưa thấy nguyên văn”, “chỉ nhận bản che” và “xử lý bản che”. |
| Sau cấp lại quyền và giao | Chỉ lượt #5 e4 chứa cả hai URL mới, bản V1 2, có dấu giao lại. Inspector ghi đúng #5 cho mỗi địa chỉ. |

Dừng và mở lại tiến trình ở **cả mốc bị chặn lẫn mốc đã cấp lại**. Mỗi lần, so dữ liệu JSON trước và sau gồm lịch sử từng URL, quyền, đầu vào sau cổng, vết xử lý và kết quả mở từng tệp. Cả hai lần đều bằng nhau. Chạy lại 12 mốc bằng đồng hồ điều khiển từng nhịp của lần D18 trước, gồm các trạng thái đang chờ giao, cả 12 danh sách lượt đều khớp. [Inspector sau mở lại](inspector-sau-mo-lai.png) · [Đối chiếu phiên](kiem_phien.py)

## Hồi quy, phát lại và phạm vi kết luận

- **177/177 kiểm thử đạt**, gồm 170 kiểm trước và 7 kiểm mới, không bỏ qua. **22/22 băm EXP-017 khớp.** Bộ HTTP đạt 28/28. Mã V1, phép chiếu, SQLite, cơ chế biên nhận và fixture EXP-017 không đổi so với mốc nghiệm thu trước.
- Dùng [gói xuất của phiên Chromium](phien.json.gz) ở thư mục mới, CLI dựng lại ba tin, sáu lượt V1 và ba tài sản (47.551 byte gốc). Băm từng tệp và toàn bộ vết khớp. V1 ở `cc7fa46` nhận cùng đầu vào sau cổng và cho cùng vết trên luồng chiếu của gói này. Kết quả so Lab và Simulator cũng khớp về quyền, byte, biên nhận và vòng đời cảnh báo. Phiên này không sinh lệnh cảnh báo.
- Gói Chromium cũ của đợt 2 vẫn khớp 8 tin, 18 biên nhận, 1 quan hệ trả lời, 11 băm và 11 lượt V1. Tạo hai phiên bằng mã `cc7fa46`, mở và phát lại bằng ứng viên: cả `safeguard-stream/1` và `lab-messaging/1` đều khớp. Trên bản sao SQLite của lần D18 trước, cả ba phiên (404, 2 và 4 lượt) cũng mở lại và phát lại khớp, gồm phiên có 403 tin sau khi đóng/mở tab.
- Bằng chứng Chromium trước vẫn áp dụng cho biên nhận theo vùng nhìn, cuộn và nhiều tab, gửi nhiều tệp, phát trong cửa sổ, liên kết cục bộ và trả lời/sửa/thu hồi. Phần sửa tác động trực tiếp tới quyền trong khay, thanh nghe lại và lịch sử URL nên các phần này được thử lại trên Chromium. [Bằng chứng trải nghiệm ban đầu](../d18-6ecb482/README.md) · [Cuộn, nhiều tab và gửi lặp](../d18-26ffe2f/bien-nhan.json)

## Tái lập

Từ gốc kho có commit bằng chứng, trích hai bản mã vào thư mục tạm. Hai kiểm cũ EXP-005 cần đọc fixture từ lịch sử Git.

```sh
ev="$PWD/evaluation/messaging/d18-3777ad9"
lich_su=$(git rev-parse --absolute-git-dir)
tmp=$(mktemp -d)
mkdir "$tmp/src" "$tmp/cu"
git archive 3777ad9 | tar -x -C "$tmp/src"
git archive cc7fa46 | tar -x -C "$tmp/cu"
cd "$tmp/src"
python3 "$ev/kiem_goi.py" "$tmp/cu"
sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256
GIT_DIR="$lich_su" python3 -m unittest simulator.lab.test_lab simulator.lab.test_media simulator.lab.test_d18_dot1 simulator.lab.test_d18_gui_lai simulator.messaging.test_messaging experiments.integrated.test_integrated experiments.exp017.test_exp017 experiments.exp001.test_exp001 experiments.exp003.test_exp003 experiments.exp005.test_exp005 simulator.messaging.test_dot2 simulator.lab.test_dot2 simulator.lab.test_d18_dot2
python3 evaluation/messaging/d18-26ffe2f/kiem_url.py > "$tmp/url.json"
python3 -c 'import json,sys; rows=[r for case in json.load(open(sys.argv[1])).values() for r in case.values()]; assert len(rows)==12 and all(r["luot_dung_url"]==r["luot_inspector_ghi"] for r in rows)' "$tmp/url.json"
python3 evaluation/messaging/d18-6ecb482/kiem_goi.py
(cd "$tmp/cu" && python3 "$tmp/src/evaluation/messaging/d18-6ecb482/phien_cu.py" tao "$tmp/phien-cu")
python3 evaluation/messaging/d18-6ecb482/phien_cu.py mo "$tmp/phien-cu"
python3 evaluation/messaging/dot2-tu-kiem/tai_lap_http.py
python3 -m simulator.lab --port 0 --db "$tmp/lab.db"
```

**Tạo lại phiên trong trình duyệt.** Trong phiên đợt 2, chọn `simulator/messaging/mau/hoa-don-hu-cau.pdf`. Thực hiện ba hàng ở bảng đầu theo thứ tự. Ở bước gửi PDF, dùng chữ `Lịch hư cấu https://lich.invalid.khac.invalid/tuan và https://lich.invalid/xy`. Bản kiểm dùng sóng 315 Hz hư cấu của WebAudio và bộ MediaRecorder thật của Chromium. Với SQLite thử này, từ thư mục mã ứng viên, chạy `python3 "$ev/kiem_phien.py" MOC DB CONG MA_PHIEN`, lấy mã phiên từ đường dẫn Inspector.

1. Chạy ở mốc `goc` sau khi lượt V1 đầu tiên chứa chú thích. Chạy `sua-chan` để thu quyền chữ, đợi quyền có hiệu lực và sửa tin. Sau nhịp tiếp theo, chạy `che` và lưu JSON.
2. Dừng Lab, mở lại đúng DB, chạy lại `che` và so hai JSON theo giá trị. Chạy `cap-quyen`, sau nhịp giao lại chạy `cap` và lưu JSON. Thêm `--goi TEN_TEP_MOI.gz` để lấy gói toàn nền tảng.
3. Dừng và mở lại cùng DB lần nữa, chạy `cap` và so JSON theo giá trị. Mỗi lần quan sát đều kiểm có đúng ba thao tác gửi, quyền tại giao dịch đầu, mã mở byte, băm khi được phép, các lượt URL và vết V1. Băm và thời lượng bản thu thay đổi khi tự ghi mới.

**Giới hạn.** Một Chromium cục bộ với đầu vào âm thanh tổng hợp. Chưa kiểm micro vật lý, hộp quyền hệ điều hành, thiết bị di động, trình duyệt khác hoặc mất mạng sau khi máy chủ đã nhận yêu cầu nhưng chưa trả lời. “Đã xem” vẫn là tín hiệu giao diện. Kết luận áp dụng cho đợt 2 của D38.
