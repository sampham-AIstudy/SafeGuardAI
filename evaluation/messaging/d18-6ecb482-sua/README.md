# Tự kiểm bản sửa ba ca D18 tại `6ecb482` (đợt 2 D38)

**Ba ca chặn/cao trong [báo cáo kiểm độc lập](../d18-6ecb482/README.md) đã được sửa và tái hiện trước/sau trên Chromium cục bộ và trên đồng hồ do script điều khiển.** Đây là tự kiểm của bên triển khai, chưa phải kiểm độc lập. “Trước” là bản trích `a2b2f1e` (mã ứng viên `6ecb482` cộng commit bằng chứng của người kiểm). “Sau” là cây làm việc của bản sửa. Mỗi bên dùng một SQLite mới. Mọi tên, tin và tệp đều hư cấu, máy chủ chỉ nghe trên `127.0.0.1`.

## Kết quả

| Ca | Trước (`a2b2f1e`) | Sau (bản sửa) |
|---|---|---|
| Biên nhận, 201 tin tồn đọng | Chromium dựng 201 bong bóng, gửi một yêu cầu 201 mục. Trong khoảng 6 s có 54 yêu cầu, đều HTTP 400. SQLite: 201 tin, 0 thao tác biên nhận. [Ảnh](truoc-201-tin-nguoi-nhan.png) | 3 yêu cầu, đều 200. SQLite: 3 thao tác, 201 `nhan` và 8 `doc` (8 bong bóng trong vùng nhìn). Máy chủ: lô 201 mục trả 400 `bien_nhan_khong_hop_le`; lô 200 rồi 1 ghi 200 + 1; gửi lại mục cuối ghi 0. |
| Biên nhận, 650 tin, nhiều lô | (không thử, hỏng từ 201 tin) | Mỗi yêu cầu biên nhận bị proxy làm chậm 1,5 s. Trong lúc còn lô, tab 1 chuyển sang ẩn, mở tab 2, tab 1 cuộn khi ẩn rồi hiện lại và cuộn lên đầu. Kết quả: tab 1 gửi 200 (hiện) rồi 200, 200, 50 (ẩn, chỉ `nhan`). Tab 2 gửi trùng 200 và 50 (ghi 0) rồi 8 `doc`. Tab 1 sau khi hiện gửi 8 + 8 `doc`. Mọi yêu cầu trả 200. SQLite: 650 `nhan`, 24 `doc`, mỗi mục một lần. |
| Biên nhận, lỗi tạm | (không thử) | Proxy trả 503 cho 3 yêu cầu đầu (không tới Lab). Cửa sổ thử lại sau khoảng 1,2 s, 1,6 s, 2,4 s, rồi gửi 199 + 10 mục, đều 200. SQLite: 201 `nhan`, 8 `doc`. |
| URL sau khi sửa | Đồng hồ tay: sau khi sửa m1 thành bản có URL, trước nhịp giao bản 2, hàng liên kết ghi “đã nhận nguyên văn / đã xử lý” dù lượt cuối là `e2` bản 1, không chứa URL. [Ảnh](truoc-url-truoc-nhip.png) | Trước nhịp: “chưa tới nhịp / không có đầu vào”, “bản V1 2 ← bản nền tảng 2: chờ giao e3; lần giao chữ gần nhất: lượt #1 e2 bản V1 1”, “V1 chưa thấy nguyên văn”. [Ảnh](sau-url-truoc-nhip.png). Sau một nhịp: “đã nhận nguyên văn / đã xử lý”, “giao lượt #2 e3, nhịp 2, nguyên văn”, “V1 đã thấy nguyên văn ở lượt #2 e3 bản V1 2”. [Ảnh](sau-url-sau-nhip.png) |
| URL bị che rồi cấp quyền | Nhãn đúng mã nhưng không cho biết lượt hay bản | Gửi với chữ bị chặn: “chỉ nhận bản che … lượt e5, bản che (Không có quyền đọc)”. Cấp quyền trước nhịp: vẫn “chỉ nhận bản che”. Sau nhịp: “đã nhận nguyên văn … giao lại khi cấp quyền”. |
| Quyền từng tệp khi gửi | Khay PDF + MP4. Menu trước gửi chỉ có “chữ” và “tệp đính kèm, tin thoại”, khay không có điều khiển theo tệp. [Ảnh](truoc-khay-pdf-mp4.png) | Khay PNG, PDF, MP4. Bấm nút của PDF để đổi sang “🔒 không đọc”, nhãn chung thành “Safeguard đọc chữ + 2/3 tệp” ([ảnh](sau-khay-1-chan-pdf.png)). Bỏ PNG: PDF thành mục 1 vẫn 🔒, MP4 thành mục 2 vẫn 🛡 ([ảnh](sau-khay-2-bo-png.png)); ô “tệp” trong menu ở trạng thái lưng chừng ([ảnh](sau-khay-3-menu.png)). Gửi: SQLite có một thao tác `gui` chứa `quyen f1=false` trước `tin` (c1, f1 PDF, f2 MP4). Vai Safeguard đọc f1 bị 403, f2 trả 200. Menu “⋯” của tin cho thấy chữ ☑, PDF ☐, video ☑ ([ảnh](sau-menu-tin-sau-gui.png)); bỏ chọn video ghi thao tác `quyen f2=false`, sau đó f2 cũng bị 403. |

Dữ liệu chi tiết: [phiên Chromium](phien-chromium.json), [tái lập trên mã trước](ket-qua-truoc.json), [tái lập trên mã sau](ket-qua-sau.json).

## Sửa ở đâu

- **Biên nhận.** `simulator/lab/session.py`: hằng `MAX_BIEN_NHAN_MOI_LO = 200`, kiểm ở `receipts()` và công bố qua `gioi_han.bien_nhan_moi_lo` cho phiên `/2`. `static/chat-core.js`: `receiptBatches` chia lô, không tách `nhan`/`doc` của cùng bản; `receiptsToRetry` trả các mục `doc` bị từ chối vì tab ẩn. `static/chat.js` `flushReceipts` gửi tuần tự từng lô và chỉ đánh dấu đang gửi cho lô đó. Lô lỗi thì bỏ dấu và giãn thời gian thử lại từ 0,5 s tới 8 s. Lọc lại theo trạng thái hiện của tab trước mỗi lô.
- **URL.** `simulator/lab/layers.py` `_link_layers`: chọn lần giao sau cổng của đúng `ban_v1` mà bản nền tảng hiện hành chiếu ra. Ưu tiên nguyên văn (gồm giao lại khi cấp quyền), rồi tới bản che. Chưa có lượt thì ghi `chua_toi_nhip` với `dang_cho`, kèm `v1_moi_nhat` làm bối cảnh. Mỗi địa chỉ có `ton_tai.v1_da_thay`. `static/inspect-core.js` `linkEvidence` viết các trường đó thành chữ trong Inspector.
- **Quyền từng tệp.** `static/chat.js`: mỗi mục khay có `doc` riêng (mặc định theo ô “tệp”) và nút 🛡/🔒. Bỏ mục không làm đổi quyền của mục khác. Ô “tệp” đặt cho mọi mục. Khi gửi, quyền được chụp cùng danh sách tệp, và `ChatCore.sendPermissions` lập `quyen` theo thứ tự hiện tại. `chat.html`/`app.css`: ghi chú trong menu và kiểu nút. Máy chủ không đổi, vì đã ghi `quyen` trước `tin` trong cùng thao tác.

## Hồi quy

`simulator/lab/test_d18_dot2.py` có 7 kiểm thử: lô 201/200+1/gửi lại qua `Session` và qua HTTP, giới hạn được công bố, bốn lớp URL ở bốn tình huống, chữ Inspector qua Node (`simulator/lab/link_evidence_run.js`), quyền PDF/MP4 khi gửi và đổi sau gửi. `simulator/lab/chat_core_run.js` (gọi từ kiểm thử đợt 2 có sẵn) thêm phần chia lô, mục cần gửi lại, quyền theo mục khay và nhãn nút. Trên mã trước, chép tệp kiểm thử mới vào bản trích (thay hằng số còn thiếu bằng 200): 5/7 kiểm thử hỏng (4 lỗi, 1 sai). Hai kiểm thử vẫn đạt: quyền khi gửi ở máy chủ (máy chủ vốn đúng, lỗi nằm ở giao diện) và giới hạn của phiên `/1`. Phần giao diện của ca 3 do `chat_core_run.js` kiểm; trên mã trước script dừng với `TypeError` vì chưa có các hàm mới.

## Tái lập

Từ gốc kho, sau commit bản sửa:

```sh
ev="$PWD/evaluation/messaging/d18-6ecb482-sua"
tmp=$(mktemp -d); mkdir "$tmp/truoc"
git archive a2b2f1e | tar -x -C "$tmp/truoc"
sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256
python3 -m unittest simulator.lab.test_lab simulator.lab.test_media simulator.lab.test_d18_dot1 simulator.lab.test_d18_gui_lai simulator.messaging.test_messaging experiments.integrated.test_integrated experiments.exp017.test_exp017 experiments.exp001.test_exp001 experiments.exp003.test_exp003 experiments.exp005.test_exp005 simulator.messaging.test_dot2 simulator.lab.test_dot2 simulator.lab.test_d18_dot2
python3 "$ev/tai_lap.py" > "$tmp/sau.json"; diff "$ev/ket-qua-sau.json" "$tmp/sau.json"
(cd "$tmp/truoc" && python3 "$ev/tai_lap.py") > "$tmp/truoc.json"; diff "$ev/ket-qua-truoc.json" "$tmp/truoc.json"
python3 evaluation/messaging/d18-6ecb482/lien_ket.py
python3 evaluation/messaging/d18-6ecb482/kiem_goi.py
python3 evaluation/messaging/dot2-tu-kiem/tai_lap_http.py
```

Chromium, mỗi bên một máy chủ:

- **Biên nhận.** `python3 -m simulator.lab --port P --db "$tmp/P.db"`, sau đó `python3 "$ev/tao_ton_dong.py" P 201` (hoặc 650). Mở đường dẫn người nhận và đếm bằng `python3 "$ev/dem_bien_nhan.py" "$tmp/P.db" <mã phiên>`. Để giữ nhiều lô còn chờ, đặt proxy trước Lab: `python3 "$ev/cham_bien_nhan.py" P2 P 1500`, mở đường dẫn người nhận qua cổng `P2`. Muốn giả lập lỗi tạm thì thêm đối số thứ tư, ví dụ `… P2 P 300 3`. Proxy in từng yêu cầu biên nhận (tab, trạng thái hiện, số mục, mã trả, số đã ghi).
- **URL.** Từ gốc mã cần thử, chạy `python3 "$ev/lab_dong_ho_tay.py" P "$tmp/tay.db"` (đồng hồ tắt, nhịp tiến bằng `curl -X POST 127.0.0.1:P/__nhip/<mã phiên>`). Tạo phiên `/2`, gửi `Chưa có đường dẫn`, tiến 2 nhịp, sửa thành `Lịch mới https://moi.invalid/` rồi mở Inspector, mục “Bốn lớp chi tiết”. Tiến thêm 1 nhịp và xem lại.
- **Quyền khay.** Tạo phiên `/2`, mở cửa sổ người gửi và chọn cùng lúc PNG, PDF, MP4 từ `simulator/messaging/mau`. Bấm nút của PDF, bỏ PNG, mở menu 🛡, gõ chú thích rồi gửi. Kiểm thao tác `gui` trong SQLite và `GET /api/inspect/<mã phiên>/safeguard/tep?tin=m1&phan=f1` (403) và `f2` (200).

## Giới hạn

- Một Chromium cục bộ qua giao thức điều khiển trình duyệt. Tệp chọn qua đầu vào tệp, không qua hộp thoại hệ điều hành. Tab nền được giả lập bằng cách ghi đè `document.visibilityState` và phát `visibilitychange`, vì mọi tab của trình duyệt thử đều báo đang hiện. Lỗi tạm và độ chậm do proxy cục bộ tạo ra. Chưa thử mạng thật, trình duyệt khác hay việc trình duyệt giãn bộ hẹn giờ ở tab nền.
- Mỗi tab giữ danh sách đang gửi riêng. Hai tab mở cùng lúc trên hội thoại tồn đọng có thể gửi trùng các lô. Máy chủ trả `da_co` và không ghi thêm, nhưng vẫn tốn yêu cầu.
- Yêu cầu lỗi 4xx lặp lại (không phải do lô quá lớn) vẫn được thử lại với thời gian giãn tối đa 8 s. Chưa có thông báo cho người dùng.
- Hàng chữ `c1` vẫn dùng ngữ nghĩa sẵn có của phần: “đã nhận nguyên văn” theo lượt gần nhất, có ghi bản và “đang chờ giao” khi bản mới chưa tới. Bản sửa chỉ đổi hàng liên kết, theo đúng ca được báo.
- Quyền tin thoại vẫn theo ô “tệp” của menu, vì tin thoại chỉ có một tệp. Kết luận chỉ áp dụng cho đợt 2 ở commit nêu trong lời nhắn kèm.
