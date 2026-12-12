# Tự kiểm bản sửa hai ca D18 tại 26ffe2f

**Tự kiểm của người sửa, chưa phải kiểm độc lập.** Bản sửa xử lý hai lỗi ở [lần tái kiểm tại `26ffe2f`](../d18-26ffe2f/README.md): quyền tin thoại hiển thị khác quyền được gửi khi khay còn PDF, và lịch sử URL trong Inspector so chuỗi con. Trước sửa là bản trích sạch `26ffe2f`; sau sửa là mã của commit chứa thư mục này. Cả hai chạy với SQLite mới, Chromium cục bộ trên loopback và dữ liệu hư cấu. V1 và 22 tệp đăng ký EXP-017 giữ nguyên.

## Kết quả

| Ca | Trước sửa (`26ffe2f`) | Sau sửa |
|---|---|---|
| Tin thoại, PDF trong khay đặt “không đọc”, bản thu mặc định | Thanh nghe lại không có nút quyền. Ô “tệp” bỏ chọn, nhãn “🛡 Safeguard đọc chữ”. Gửi thì phần âm thanh được phép (không có sự kiện chặn), Safeguard lấy được tệp: **200** | Thanh nghe lại ghi “🛡 Safeguard đọc bản thu”. Ô “tệp” lưng chừng, nhãn “🛡 Safeguard đọc chữ + 1/2 tệp”, PDF vẫn “🔒 không đọc”. Gửi `f1` được phép, Safeguard lấy được: **200**, khớp điều đã hiện |
| Chiều ngược: PDF “đọc”, bản thu đổi sang “không đọc” | Không đổi riêng được bản thu | Thanh ghi “🔒 Safeguard không đọc bản thu”. Gửi tạo sự kiện chặn `f1` trước sự kiện tin trong cùng thao tác, Safeguard bị từ chối: **403** |
| Khay sau khi gửi tin thoại | PDF còn trong khay | PDF còn trong khay, giữ đúng quyền của nó ở cả hai lần gửi |
| Hủy rồi thu lại | — | Bản thu bị đổi sang “không đọc” rồi hủy. Bản thu mới trở về mặc định như tệp mới thêm (“đọc”) |
| Ô “tệp” trong menu | — | Bỏ chọn thì đặt cùng lúc PDF và bản thu thành “không đọc”, chọn lại thì cả hai “đọc”. Mặc định cho bản thu sau cũng đổi theo |
| Gửi tệp thường sau đó | — | Hủy bản thu, gửi PDF kèm chữ: `c1` và `f1` được phép, Safeguard **200**, khay trống |
| URL ngắn sau khi bị che (V1 chỉ nhận URL dài ở tên miền khác tại lượt #1) | Inspector: “V1 đã thấy nguyên văn ở lượt #1 e2 bản V1 1”. Đối chiếu đầu vào sau cổng: 0 lượt | Inspector: “V1 chưa thấy nguyên văn”. Đối chiếu: 0 lượt |
| Sau khi cấp quyền và giao lại | Inspector liệt kê #1 và #5. Đối chiếu: chỉ #5 | Inspector chỉ liệt kê #5. Đối chiếu: #5 |
| Mở lại SQLite | — | Dừng Lab, mở lại cùng SQLite. Băm gói, vết, đầu vào và luồng chiếu khớp. Đối chiếu URL và quyền ba tin thoại/PDF giống trước khi dừng |

Thực nhận và thực xử lý của liên kết (bản che, rồi nguyên văn khi giao lại) giữ như cũ ở cả hai bản. Lần trước sửa, các nhãn này đã đúng; sai lệch chỉ nằm ở danh sách lịch sử từng URL.

Dữ liệu:
- Tin thoại: [cửa sổ từng bước](sau-thoai-cua-so.json), [máy chủ sau sửa](sau-thoai-may-chu.json), [máy chủ trước sửa](truoc-thoai-may-chu.json), [sau khi mở lại](sau-thoai-may-chu-sau-mo-lai.json).
- URL: [trước, đang che](truoc-url-che.json), [trước, đã cấp](truoc-url-cap.json), [sau, đang che](sau-url-che.json), [sau, đã cấp](sau-url-cap.json), [sau, trước khi dừng](sau-url-truoc-dung.json), [sau khi mở lại](sau-url-sau-mo-lai.json), [chụp mốc](chup-sau.json), [mở lại](mo-lai-sau.json).

Ảnh Chromium:
- Tin thoại: [trước sửa, lúc nghe lại](truoc-thoai-nghe-lai.png), [sau sửa, PDF chặn và bản thu đọc](sau-thoai-pdf-chan-thu-doc.png), [sau sửa, PDF đọc và bản thu chặn](sau-thoai-pdf-doc-thu-chan.png).
- Inspector: [trước sửa, đang che](truoc-inspector-url-che.png), [trước sửa, đã cấp](truoc-inspector-url-cap.png), [sau sửa, đang che](sau-inspector-url-che.png), [sau sửa, đã cấp](sau-inspector-url-cap.png).

## Thay đổi

- **Quyền bản thu.** Bản thu khi sẵn sàng nghe lại nhận quyền riêng `rec.doc`, lấy mặc định như một tệp mới thêm vào khay. Thanh nghe lại có nút 🛡/🔒 riêng cho bản thu. “Gửi tin thoại” chụp đúng giá trị này trước khi đọc tệp (`ChatCore.voicePermissions`), không còn dùng cờ chung `share.tep`. Nhãn nút, ô “tệp” và ghi chú lấy từ cùng danh sách quyền của các mục chờ gửi (`ChatCore.pendingFileFlags`: các mục khay rồi bản thu). Ô “tệp” đặt cho mọi mục chờ gửi. [chat.js](../../../simulator/lab/static/chat.js), [chat-core.js](../../../simulator/lab/static/chat-core.js)
- **Lịch sử URL.** Với mỗi lượt đã giao nguyên văn, mã tách các địa chỉ đầy đủ trong đúng đầu vào sau cổng. Phần tách dùng `links_of`, cùng quy tắc với phần hiển thị, rồi so nguyên địa chỉ. Lượt bản che không được tính. Cùng một URL xuất hiện ở nhiều bản thì vẫn ghi đủ các lượt. [layers.py](../../../simulator/lab/layers.py)
- **Hồi quy.** Thêm 7 kiểm thử vào `simulator.lab.test_d18_dot2` và các khẳng định mới trong `chat_core_run.js`.
  - Kiểm thử URL: tiền tố tên miền khi bị che rồi cấp lại; tiền tố đường dẫn theo hai chiều; cùng URL ở hai bản; mở lại SQLite; chữ Inspector qua Node.
  - Kiểm thử tin thoại: hai chiều quyền tin thoại khác PDF, cả phía máy chủ 403/200; nơi gửi trong `chat.js`.
  - Trên bản trích `26ffe2f`, 6 trong 7 kiểm thử mới thất bại. Kiểm thử cùng URL ở nhiều bản đạt ở cả hai bản vì nó giữ ca dương. [Kết quả](hoi-quy-tren-26ffe2f.txt)

## Kiểm đã chạy

- **Bộ kiểm.** Bộ kiểm cũ và mới ở thư mục làm việc trả về `Ran 177 tests`, `OK`, không bỏ qua: 170 kiểm thử trước đây và 7 kiểm thử mới.
- **Băm và cú pháp.** `sha256sum -c` cho **22/22 OK**. `node --check` các tệp JavaScript đã đổi đều đạt.
- **Script của người duyệt.**
  - `kiem_url.py` chạy trên mã sửa. So với `url.json` của lần tái kiểm, chỉ ca `khac_mien` khác: `luot_inspector_ghi` từ `[1]` thành `[]` ở ba mốc chờ giao, bản che, cấp quyền chưa giao; từ `[1, 5]` thành `[5]` sau giao lại. Chữ Inspector đổi tương ứng. Ở cả 12 mốc của hai ca, `luot_dung_url` và `luot_inspector_ghi` trùng nhau. [Đầu ra](kiem-url-nguoi-duyet-sau.json)
  - `kiem_goi.py` của lần D18 trước: đạt 8 tin, 18 biên nhận, 11 băm, 11 lượt. [Đầu ra](kiem-goi.txt)
  - `dot2-tu-kiem/tai_lap_http.py`: **28/28**. [Đầu ra](tai-lap-http.txt)

## Cách tái lập

Chạy từ gốc kho có commit này. Thư mục `$tmp` là chỗ trống.

```sh
ev="$PWD/evaluation/messaging/d18-26ffe2f-sua"
nguoi_duyet="$PWD/evaluation/messaging/d18-26ffe2f"
lich_su=$(git rev-parse --absolute-git-dir)
tmp=$(mktemp -d); mkdir "$tmp/truoc"
git archive 26ffe2f | tar -x -C "$tmp/truoc"
cp simulator/lab/test_d18_dot2.py "$tmp/truoc/simulator/lab/"
(cd "$tmp/truoc" && python3 -m unittest simulator.lab.test_d18_dot2)      # mong đợi FAILED (failures=6)
python3 "$nguoi_duyet/kiem_url.py" | diff "$nguoi_duyet/url.json" - # chỉ khác luot_inspector_ghi của khac_mien
sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256
GIT_DIR="$lich_su" python3 -m unittest simulator.lab.test_lab simulator.lab.test_media simulator.lab.test_d18_dot1 simulator.lab.test_d18_gui_lai simulator.messaging.test_messaging experiments.integrated.test_integrated experiments.exp017.test_exp017 experiments.exp001.test_exp001 experiments.exp003.test_exp003 experiments.exp005.test_exp005 simulator.messaging.test_dot2 simulator.lab.test_dot2 simulator.lab.test_d18_dot2
```

Chromium:

1. Chạy Lab trước sửa từ `$tmp/truoc` và Lab sau sửa từ gốc kho, mỗi bản một SQLite mới: `python3 -m simulator.lab --port CONG --db "$tmp/X/lab.sqlite3"`.
2. **Chuẩn bị phiên.** Tạo phiên đợt 2 và mở cửa sổ Mây. Thêm `simulator/messaging/mau/hoa-don-hu-cau.pdf` vào khay, rồi bấm nút quyền của PDF sang “🔒 không đọc”.
3. **Thu và gửi tin thoại.** Lần này dùng micro giả lập: sóng 275 Hz từ WebAudio thay cho `getUserMedia`. Bấm 🎤, rồi “■ Dừng”. So nút ở thanh nghe lại, ô “tệp” và nhãn dưới khung soạn, rồi “Gửi tin thoại”.
4. **Thử các chiều còn lại.** Đổi PDF sang “đọc”, thu lại, đổi bản thu sang “không đọc” rồi gửi. Thử thêm hủy/thu lại, ô “tệp”, và gửi PDF kèm chữ.
5. **Đọc kết quả gửi.** Chạy `python3 "$ev/kiem_thoai.py" CONG MA_PHIEN`. Script in phần tệp, sự kiện quyền và mã Safeguard trả về cho từng phần.
6. **Dựng ca URL.** Từ gốc mã đang thử, chạy `python3 "$ev/url_chromium.py" CONG MA_PHIEN /chat/TOKEN_A dung`, mở “Bốn lớp chi tiết” của m1 trong Inspector, rồi chạy với `cap` và mở lại. `xem` chỉ đối chiếu.
7. **Kiểm mở lại.** Chạy `python3 "$nguoi_duyet/kiem_phien.py" chup CONG MA_PHIEN_URL`, dừng Lab, rồi chạy `kiem_phien.py mo DB chup.json`. Bật lại Lab và chạy lại `url_chromium.py ... xem` và `kiem_thoai.py`.

## Giới hạn

- **Môi trường thử.** Một Chromium trên loopback. Micro là micro giả lập. Chưa thử micro vật lý, hộp quyền của hệ điều hành, trình duyệt khác, mất mạng giữa lúc gửi hay bắt gói mạng.
- **Cách kiểm quyền tin thoại.** Kiểm tự động chạy phần thuần `chat-core.js` bằng Node, kèm kiểm văn bản `chat.js`. Phần vẽ DOM và thao tác bấm chỉ được thử trên Chromium, theo các bước ở trên.
- **Nút tóm tắt.** Nút “Safeguard đọc …” tóm tắt chung chữ, các tệp trong khay và bản thu. Tin thoại vẫn đi trong một thao tác riêng: giá trị gửi là giá trị của nút trên thanh nghe lại.
- **Phạm vi so URL.** Mã so URL theo đúng chữ đã gõ sau khi `links_of` cắt dấu câu cuối. Hai cách viết khác nhau của cùng một địa chỉ, như khác hoa thường hay có/không dấu `/` cuối, được coi là hai địa chỉ khác nhau. Phần hiển thị cũng tách theo cách đó.
- **Ảnh chụp.** Ảnh Chromium trước sửa chụp lúc menu quyền đã đóng. Trạng thái ô “tệp” được đọc bằng DOM và ghi trong JSON.
