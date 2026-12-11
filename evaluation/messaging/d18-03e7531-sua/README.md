# Tự kiểm bản sửa sáu ca D18 đợt 1 (`03e7531` → `8c1de2f`)

**Sáu ca trong [kiểm độc lập tại `03e7531`](../d18-03e7531/README.md) đều tái hiện được trên `03e7531` (6 lỗi) và không còn trên `8c1de2f` (0 lỗi). Các ca có trạng thái lưu (1, 2, 4) cho cùng kết quả sau khi đóng và mở lại SQLite.** Đây là tự kiểm của người sửa, chưa phải kiểm độc lập. Dữ liệu đều hư cấu, máy chủ chỉ nghe trên loopback.

- Bản mã đã kiểm: `8c1de2f` trên nền `35b390c`. Chỉ sửa mã Lab (`simulator/lab/`) và thêm hồi quy. Không sửa V1, tệp đăng ký EXP-017, `test_lab.py` hay các báo cáo cũ.
- Môi trường: Linux (WSL2), Python 3.14.4, Node v24.23.0, Chromium nhúng của OpenBot (cửa sổ 1280×715).

## Kết quả từng ca

`ket-qua-03e7531.json` và `ket-qua-8c1de2f.json` là đầu ra của cùng một kịch bản, [`tai_hien.py`](tai_hien.py), chạy trên hai cây mã. Kịch bản dựng máy chủ Lab thật với kho SQLite tạm. Hai vai Minh và Lan gửi qua đúng API của cửa sổ chat, dùng tệp mẫu hư cấu. Mỗi ca ghi dữ kiện thô và một phán định `loi`.

| Ca | Trên `03e7531` | Trên `8c1de2f` |
|---|---|---|
| 1. ZIP kèm chú thích, chữ bị chặn rồi thu hồi | `c1.xu_ly = da_xu_ly`, lấy từ lượt #3 (thu hồi) | `xu_ly_ban_che`, lấy từ lượt #2 (e3, chữ bản che). Lượt #1 thu quyền và #3 thu hồi nằm riêng trong `su_kien_khac` |
| 2. PDF trống chú thích, thêm (OTP_1) rồi sửa (OTP_2) | Chú giải `m1@1` = “Lan: ”, `m1@2` = chữ OTP_1 cũ | `m1@1` = “Lan: Em đọc giúp anh mã OTP vừa nhận với · bản V1 1 ← bản nền tảng 2 · giao ở lượt #1”; `m1@2` = OTP_2, bản V1 2 ← bản nền tảng 3, lượt #2 |
| 3. Xuất luồng V1 | Nút “Xuất luồng V1” ghi là luồng “mà V1 nhận”, nhưng tệp chứa e3 nguyên văn và người gửi; không có bản xuất sau cổng | Nút “Xuất luồng V1 (trước cổng)”, tệp `luong-v1-truoc-cong-<phiên>.json`, chú giải “không phải điều V1 nhận”. Nút mới “Xuất đầu vào thực nhận” (`lab-dau-vao-sau-cong/1`): e3 chỉ còn `an_noi_dung: khong_co_quyen` |
| 4. Xóa hết chú thích | Bốn lớp chỉ còn `f1`, mất hàng `c1` | `f1` và `c1`. `c1` ghi “chỉ ở bản cũ” (có đến bản 1, không còn trong bản 2), “không còn trong bản”, “đã nhận nguyên văn” ở lượt #1 rồi thu quyền |
| 5. Mở lại khi thiếu hoặc hỏng byte PDF | `khoi_phuc.tep` có ghi thiếu/hỏng, nhưng lớp tồn tại vẫn là `co`, chat không đánh dấu, đầu trang không thông báo | Thiếu byte: `mo_ta_con_thieu_byte`, `byte_loi: thieu`, thông báo “Kiểm byte tệp: 1/2 tài sản thiếu byte…”. Hỏng byte: `mo_ta_con_hong_byte`, `byte_loi: hong`, thông báo “… 1 tài sản hỏng” |
| 6. Hạn mức phiên trước khi gửi | Trạng thái chat chỉ có `da_dung`; khung xem trước không ghi hạn mức phiên | Có thêm `con_lai`; khung xem trước ghi “tối đa 10.0 MB mỗi tệp · phiên đã dùng …, còn … trong 200.0 MB” và báo trước khi tệp vượt phần còn lại |
| **Tổng lỗi còn** | **6** | **0** |

**Sau khôi phục.** Phần `sau_khoi_phuc` đóng SQLite giữa chừng rồi mở lại các phiên của ca 1, 2 và 4. Trên `8c1de2f`, ba ca đều có `khoi_phuc_khop`, bốn lớp và bản V1 thực nhận như trước khi đóng. Trên `03e7531`, kết quả cũng “như trước”, nghĩa là lỗi vẫn ổn định qua khôi phục; bản cũ không có `ban_v1_nhan`, nên trường đó so `null` với `null`. Ca 5 tự nó là phép mở lại, chạy trên bản sao SQLite đã xóa hoặc làm hỏng byte PDF.

**Cách lấy chú giải căn cứ ở bản cũ.** Ở `03e7531`, chú giải căn cứ không nằm trong hàm thuần có thể gọi từ Node. Kịch bản tính lại theo đúng quy tắc của `static/inspect.js` tại `03e7531` (tra `m.ban` theo số bản nền tảng) và đánh dấu `mo_phong_quy_tac_cu`. Ở bản sửa, chú giải lấy từ hàm `refNote` của `inspect-core.js`.

## Chromium (thao tác tay trên giao diện thật)

Phiên `D18 sửa đợt 1` chạy trên cây làm việc trùng nội dung với `8c1de2f`. Minh được bảo vệ. Tệp được chọn qua hộp chọn tệp của Chromium (giao thức điều khiển trình duyệt), không phải sự kiện thả tệp tạo trong trang.

| Ảnh | Ca | Thấy |
|---|---|---|
| [ca1-xu-ly-theo-luot-chu.png](ca1-xu-ly-theo-luot-chu.png) | 1 | Bốn lớp của m1. `c1` ghi “chỉ nhận bản che” và “xử lý bản che”, kèm “chữ ở lượt #2 (e3, bản V1 1 ← bản nền tảng 1). Sự kiện khác của tin hệ đã xử lý (không phải xử lý chữ): #1 thu quyền (e2, chiếu từ tin mới p3), #3 thu hồi (e4)” |
| [ca4-chu-thich-da-xoa.png](ca4-chu-thich-da-xoa.png) | 4 | Bốn lớp của m3 (ảnh của Minh, chú thích đã xóa). Hàng `c1` ghi “chỉ ở bản cũ / không còn trong bản / đã nhận nguyên văn lượt #6 … sau đó: thu quyền / đã xử lý”. Lượt #7 thu quyền ghi “chiếu từ sửa tin p9”. Hàng ánh xạ: bản 2 → không có bản V1 |
| [ca5-thieu-byte-inspector.png](ca5-thieu-byte-inspector.png) | 5 | Bản sao SQLite đã xóa byte PDF, mở bằng máy chủ thứ hai. Thanh đỏ đầu trang ghi “Kiểm byte tệp: 1/3 tài sản thiếu byte, 0 tài sản hỏng…”. Bốn lớp của m2: `f1` ghi “mô tả còn, thiếu byte”. Cũng thấy ca 2 ở đây: ánh xạ bản 1 → không có bản V1, bản 2 → V1 1, bản 3 → V1 2 |
| [ca5-hong-byte-chat.png](ca5-hong-byte-chat.png) | 5 | Bản sao SQLite có byte PDF bị ghi đè. Cửa sổ của Lan hiện thẻ tệp “!”, “717 B · dữ liệu trong kho bị hỏng”, không có nút tải |
| [ca6-han-muc-truoc-gui.png](ca6-han-muc-truoc-gui.png) | 6 | Khung xem trước CSV 37 B: “tối đa 10.0 MB mỗi tệp · phiên đã dùng 3.0 KB, còn 200.0 MB trong 200.0 MB” |

Các quan sát khác trên cùng phiên, đọc từ DOM vì không chụp được:

- **Ca 2.** Chú giải (thuộc tính `title`) của chip căn cứ là: `m2@1` = “Lan: Em đọc giúp anh mã OTP vừa nhận với · bản V1 1 ← bản nền tảng 2 · giao ở lượt #4”; `m2@2` = “Lan: Em gửi anh mã OTP mới giúp nhé · bản V1 2 ← bản nền tảng 3 · giao ở lượt #5”. Thẻ cảnh báo của Minh dẫn `m2@2`. Chú giải trình duyệt không hiện trong ảnh chụp.
- **Ca 3.** Hai nút xuất hiện cạnh nhau ở đầu Inspector (thấy trong các ảnh trên). Tệp xuất trước cổng có e3 nguyên văn kèm người gửi B; tệp sau cổng ghi e3 là `an_noi_dung: khong_co_quyen`, không có chữ.
- **Khôi phục.** Máy chủ được dừng rồi khởi động lại trên cùng kho, và phiên mở lại với `khop` và `chieu_khop` đúng, 3 tệp khớp sha256. Hai bản sao SQLite cho ca 5 được tạo bằng `sqlite3.backup` từ kho đó, rồi một bản xóa hàng `tep` của PDF, bản kia ghi đè byte.

## Hồi quy

Kiểm thử mới nằm ở `simulator/lab/test_d18_dot1.py` (7 kiểm thử), gồm `TextProcessingEvidence` (2), `CitationVersions` (2), `DeletedCaption`, `MissingBytes` và `ExportScopeAndQuota` (qua HTTP). Ca 1, 2 và 4 so trạng thái trước và sau khi mở lại SQLite. Nhãn và bằng chứng mà Inspector hiện được tính bằng chính `inspect-core.js`, chạy bằng Node qua `simulator/lab/inspect_layers_run.js`.

Kết quả trên bản giải nén sạch của `8c1de2f` (`git archive`):

```
$ sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256 | grep -c ': OK$'
22
$ python3 -m unittest simulator.lab.test_lab simulator.lab.test_media simulator.lab.test_d18_dot1 simulator.messaging.test_messaging experiments.integrated.test_integrated experiments.exp017.test_exp017 experiments.exp001.test_exp001 experiments.exp003.test_exp003 experiments.exp005.test_exp005
Ran 139 tests in 10.360s
OK
```

Có 139 kiểm thử, không có `skipped`: 132 kiểm thử cũ không đổi và 7 kiểm thử mới. Lệnh `node --check` qua 7/7 tệp JavaScript của Lab. So với `35b390c`, `git diff --name-only 35b390c 8c1de2f` chỉ có tệp trong `simulator/lab/`, không có tệp đăng ký EXP-017 nào và không có `test_lab.py`.

## Tái lập

Chạy từ gốc kho:

```bash
E=$PWD/evaluation/messaging/d18-03e7531-sua
for c in 03e7531 8c1de2f; do
  d=$(mktemp -d); git archive $c | tar -x -C $d
  (cd $d && python3 $E/tai_hien.py --nhan $c --out /tmp/ket-qua-$c.json)
done
```

Mỗi lần chạy in JSON. Trường `tong_loi_con` phải là 6 trên `03e7531` và 0 trên `8c1de2f`. Ngoài trường `ten_tep`, có chứa mã phiên ngẫu nhiên, kết quả phải trùng hai tệp trong thư mục này. Kiểm thử chạy như ở mục Hồi quy; với bản giải nén, đặt thêm `GIT_DIR=<kho>/.git GIT_WORK_TREE=<thư mục giải nén>`.

## Giới hạn

- Đây là tự kiểm của người sửa, chưa có kiểm độc lập.
- Mới thử giao diện trên Chromium. Ca 2 được kiểm qua thuộc tính `title` và qua `refNote` trong Node, không qua chú giải hiện trên màn hình.
- Chưa đo ở gần ngưỡng 200 MiB. Lời báo vượt hạn mức phiên được kiểm bằng mã nguồn và qua `con_lai`, chưa gửi thật một tệp vượt.
- Byte tệp vẫn chưa đi vào V1 (phép chiếu chỉ mang chữ). Sửa này chỉ làm Inspector nói đúng điều đó.
- Một số lượt `quyen` được phép chiếu sinh ra từ sự kiện tin của nền tảng (ví dụ e2 “chiếu từ tin mới p3” ở ca 1). Inspector ghi đúng nguồn theo `projection.origin`, không đổi cách chiếu.
