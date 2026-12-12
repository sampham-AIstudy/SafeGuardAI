# Tự kiểm đợt 2 D38 (`lab-messaging/2`)

**Đây là tự kiểm của người làm, chưa phải kiểm độc lập D18.** Bản mã đã kiểm là các commit đợt 2 trên nhánh `g3m`, tính từ `cc7fa46`:

| Commit | Nội dung |
|---|---|
| `68afd43` | Bước 1: giao thức `/2`, trạng thái, Simulator, tệp mẫu hư cấu, ca viết tay |
| `01d502b` | Bước 2: phiên `/2` trong SQLite, HTTP, bốn lớp |
| `fdccc3e` | Bước 3: giao diện nhắn tin và Inspector |
| `0a007c9` | Bước 4: sửa sau khi thử trên Chromium |
| commit chứa thư mục này | Bước 5: tài liệu và bằng chứng |

Mọi số liệu dưới đây đo trên bước 4 hoặc bước 5. Bước 5 chỉ đổi tài liệu và thêm thư mục này.

## Môi trường

| Thành phần | Phiên bản |
|---|---|
| Hệ điều hành | Linux 6.18 (WSL2) |
| Python | 3.14.4, chỉ thư viện chuẩn |
| SQLite | 3.46.1 |
| Node | v24.23.0 |
| Trình duyệt | Chromium `Chrome/156.0.0.0` (trình duyệt riêng của OpenBot), điều khiển qua giao thức điều khiển trình duyệt (CDP). Không có micro. `canPlayType`: MP4 H.264 “probably”, WAV ADPCM “”. |

Máy chủ chỉ nghe trên `127.0.0.1` và dùng kho SQLite riêng ngoài kho mã. Mọi danh tính, chữ và tệp đều hư cấu.

## Lệnh tái lập

Chạy từ gốc kho:

```bash
sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256
python3 -m unittest simulator.lab.test_lab simulator.lab.test_media simulator.lab.test_d18_dot1 simulator.lab.test_d18_gui_lai simulator.messaging.test_messaging experiments.integrated.test_integrated experiments.exp017.test_exp017 experiments.exp001.test_exp001 experiments.exp003.test_exp003 experiments.exp005.test_exp005 simulator.messaging.test_dot2 simulator.lab.test_dot2
python3 evaluation/messaging/dot2-tu-kiem/tai_lap_http.py --out /tmp/ket-qua-http.json
python3 -m simulator.lab            # đường khởi chạy bình thường; thao tác tay theo docs/project/lab-guide.md bước 6c
```

Kết quả đã chạy (bước 4):

- 22 dòng `OK` của tệp đăng ký EXP-017.
- `Ran 163 tests in 22.504s`, rồi `OK`, không có `skipped`: 142 kiểm thử cũ và 21 kiểm thử đợt 2.
- `tai_lap_http.py`: `"dat": "28/28"`, mã thoát 0. Kết quả nằm ở [`ket-qua-http.json`](ket-qua-http.json).

`tai_lap_http.py` chạy qua HTTP thật, không dùng trình duyệt. Nó dựng máy chủ trên kho tạm và kiểm 28 mục:

- 9 tệp giữ đúng thứ tự và dạng; tên miền liên kết ở dạng punycode; Range trả 206 và 416.
- Biên nhận:
  - tab nền chỉ thành “đã nhận”;
  - `doc` khi tab ẩn bị từ chối;
  - tab hiện ghi “đã xem”, tab thứ hai không ghi lại;
  - người gửi không tự báo được;
  - bản cũ sau khi sửa vẫn giữ biên nhận của nó.
- Trả lời:
  - tin thoại `ghi_am` dùng để trả lời đúng bản;
  - trích dẫn của nguồn đã sửa và của nguồn đã thu hồi;
  - trả lời tin đã thu hồi bị từ chối (409);
  - tin 11 tệp bị từ chối.
- V1 không thấy tệp, biên nhận hay quan hệ trả lời.
- Phát lại tương đương, kể cả nhóm D; xuất `/2` rồi phát lại được bằng dòng lệnh.
- Phiên cũ và phiên đợt 1 trong cùng kho vẫn gửi và phát lại khớp, và từ chối trả lời, biên nhận.
- Đóng rồi mở lại SQLite thì ba phiên khôi phục khớp.

## Thao tác trên Chromium: đã kiểm thật và đã giả lập

Phiên thử tay là “Bút – Mây”, định dạng `/2`, tạo từ trang chủ (đường khởi chạy bình thường). Bút và Mây mỗi người một tab, thêm một tab Inspector. Các sự kiện nền tảng của phiên, kể cả từng biên nhận cùng tab và trạng thái hiển thị, nằm trong [`phien-chromium.json`](phien-chromium.json), rút từ bảng `thao_tac`. Tệp này không chứa byte tệp.

| Tính năng | Thao tác | Cách đưa đầu vào | Kết quả |
|---|---|---|---|
| Nhiều tệp | Chọn 9 tệp (PNG, PDF, OGG, WebM, MP4, WAV ADPCM, AVI, DOCX, ZIP) kèm chữ có hai liên kết, bấm Gửi. Lần thứ hai chọn 6 tệp. | Chọn tệp qua hộp chọn tệp của Chromium bằng CDP, không qua hộp thoại của hệ điều hành. Phím và chuột là thao tác thật. | Khay đánh số 1…n, tin hiện đúng thứ tự, chú thích ở cuối ([ảnh 2](02-nhieu-tep-sau-sua-css.png)) |
| Phát trong tin | Bấm phát OGG, WebM, MP4 | Thật | `currentTime` tăng ở cả ba. WAV ADPCM bị lỗi phát nên thành thẻ “Trình duyệt không phát được tệp này”. AVI, DOCX, ZIP là thẻ tải về ([ảnh 1](01-media-but.png)) |
| Liên kết | Bấm `www.ví-dụ.vn` và `https://vcb-xacthuc.com/...` | Thật | Liên kết là `href="#"`. Hộp xem có tên miền `www.xn--v-d-rma6749a.vn` và địa chỉ đầy đủ; “Mở trang mô phỏng” mở `/lien-ket` cục bộ ([ảnh 3](03-lien-ket-hop-xem-truoc.png)). Resource timing chỉ có origin `http://127.0.0.1:8799` (72 mục). |
| Trả lời | “⋯” → Trả lời → gửi. Mây sửa rồi thu hồi tin gốc. Bấm trích dẫn. | Thật. Hộp xác nhận thu hồi được giả lập (`window.confirm` trả về đồng ý); nút bấm vẫn là thao tác thật. | Trích dẫn đúng bản, ghi “đã sửa sau đó”, rồi “Tin gốc đã thu hồi” không còn nội dung. Thanh trả lời đang soạn tự bỏ khi tin gốc bị thu hồi. Bấm trích dẫn thì cuộn tới tin gốc và nháy sáng. |
| Biên nhận, tab nền | Bút chuyển tab nền, Mây gửi m6. Sau đó Bút hiện lại. | **Giả lập** `document.visibilityState = "hidden"` cùng sự kiện `visibilitychange`, vì mọi tab của trình duyệt thử luôn báo đang hiện | Mây thấy “✓✓ Đã nhận (tab nền)”, rồi “✓✓ Đã xem” khi Bút hiện lại. Sự kiện `nhan` ghi `hidden`. |
| Biên nhận, cuộn | Bút cuộn lên đầu, Mây gửi m15, Bút bấm “↓ Tin mới” | Thật | Trước khi bấm, Mây thấy “Đã nhận”, chưa “Đã xem”. Bấm nút thì cuộn xuống cuối và thành “Đã xem”. |
| Biên nhận, tab đóng | Đóng tab Bút, Mây gửi m16, đợi 6 giây | Thật | Mây thấy “✓ Đã gửi”, kèm câu “Chưa có ứng dụng nào của Bút báo đã nhận…” |
| Biên nhận, nhiều tab | Mở lại Bút trong hai tab cùng lúc | Thật | m16 có đúng một `nhan` (từ `tab-03c0d5c8`) và một `doc` (từ `tab-cfc9abc3`). Lúc kiểm, cả phiên có 34 biên nhận, không trùng (tin, bản, người, mức); Bút dùng 3 mã tab. |
| Micro không có | Bấm 🎤 | Thật: trình duyệt thử không có thiết bị (`enumerateDevices` rỗng) | “Không tìm thấy micro nào trên máy.” ([ảnh 5](05-micro-khong-co-thiet-bi-that.png)) |
| Micro bị chặn | Bấm 🎤 | **Giả lập**: `getUserMedia` ném `NotAllowedError` | “Micro đang bị chặn cho trang này. Bấm biểu tượng bên trái thanh địa chỉ…” |
| Thu, hủy, dừng, nghe lại, gửi | Bấm 🎤, rồi Hủy. Bấm 🎤 lần nữa, thu khoảng 3 giây, “■ Dừng”, phát bản nghe lại, “Gửi tin thoại”. | **Micro giả lập**: sóng sin 440 Hz hư cấu qua WebAudio thay cho `getUserMedia`. MediaRecorder và mọi nút là thật. | Hủy không tạo tin. Bản nghe lại phát được ([ảnh 6](06-micro-gia-lap-nghe-lai.png)). Máy chủ lưu m17 với `am_thanh`, `audio/webm`, `nguon: "ghi_am"`, 66.057 byte, không có sự kiện V1. Mây phát được tin thoại. |
| Inspector | Mở “Bốn lớp chi tiết” của m2, sau đó “Phát lại & kiểm tương đương” | Thật | Có hàng quan hệ trả lời và biên nhận “không qua cổng phần”, kèm mã tab ([ảnh 7](07-inspector-bon-lop-tra-loi-bien-nhan.png)). Sau khi khởi động lại máy chủ trên bước 4, phát lại vẫn tương đương: biên nhận 38/38, trả lời 2/2 ([ảnh 8](08-phat-lai-nhom-d.png)). Phía người gửi xem ở [ảnh 4](04-may-bien-nhan-nhieu-tep.png). |
| Phiên cũ và đợt 1 | Tạo phiên `safeguard-stream/1` và `lab-messaging/1` qua API, gửi chữ trong cửa sổ chat | Thật | Phiên cũ: không có 📎 và 🎤, ghi “phiên cũ chỉ có tin chữ”. Đợt 1: có 📎, không có 🎤. Không phiên nào có biên nhận. Trang chủ ghi “đợt 2”, “đợt 1”, “phiên cũ · chỉ chữ”. |

### Lỗi tìm ra khi thử trên Chromium (đã sửa ở `0a007c9`)

1. Nhóm D của phát lại hiện “(36 / undefined)”. Nguyên nhân: máy chủ đặt sai tên khóa số đếm. Đã sửa, và kiểm thử nay phủ cả số đếm.
2. Khi thanh thu âm, khay tệp hoặc thanh trả lời hiện ra, tin cuối bị che. Video tải xong sau khi trang vẽ cũng đẩy tin cuối khỏi đáy. Nay cửa sổ giữ tin cuối trong tầm nhìn nếu người dùng đang ở cuối. Đã thử lại: sau khi tải lại, khoảng cách tới đáy là 0, và sau khi mở thanh trả lời cũng là 0.
3. Thẻ tệp trong tin nhiều tệp quá hẹp, còn nhãn “Nghiên cứu” và nút “Safeguard đọc” bị xuống dòng. Đã sửa CSS. Ảnh 2–4 và 8 chụp sau khi sửa CSS; ảnh 1, 5, 6 và 7 chụp trước đó, nên ảnh 1, 5, 6 còn thấy lỗi cũ.
4. Chú giải của nút “Xuất nền tảng” luôn ghi `lab-messaging/1`. Nay nó ghi đúng định dạng của phiên.

## Giới hạn cho D18

- **Tab nền và cửa sổ thu nhỏ chỉ được giả lập.** Tab nền được giả lập bằng cách đặt `visibilityState` trong trang. Chưa thử việc trình duyệt thật giãn bộ hẹn giờ ở tab nền, nên mốc “đã nhận” từ tab nền có thể muộn hơn khi dùng thật.
- **Micro là giả lập.** Chưa thử với micro thật, với hộp xin quyền thật của trình duyệt, hay với trường hợp từ chối ngay trong hộp đó. Lỗi NotAllowedError được giả lập. NotFoundError là hành vi thật của trình duyệt thử.
- Tệp được chọn qua CDP, không qua hộp thoại của hệ điều hành. Kéo thả tệp chưa được thử lại ở đợt 2.
- Chỉ thử trên một Chromium. MP4 phát được vì trình duyệt này có H.264; trình duyệt không có H.264 sẽ hiện thẻ tải về. Chưa thử Firefox hay Safari, nơi MediaRecorder có thể chọn `audio/ogg` hoặc `audio/mp4`.
- Bản nghe lại của tin thoại (WebM do MediaRecorder tạo) ghi thời lượng 0:00 trên trình phát của Chromium, vì tệp không chứa thời lượng. Thanh thu vẫn ghi thời lượng đo được (“🎤 0:04”).
- “Không tải gì từ ngoài” chỉ được kiểm bằng resource timing và CSP, không bằng bắt gói mạng.
- Mỗi yêu cầu Range khi phát âm thanh hay video là một dòng trong nhật ký truy cập `truy_cap`, nên nhật ký dài ra khi tua.
- “Đã xem” chỉ có nghĩa bong bóng đã vào vùng nhìn của tab đang hiện, không chứng minh người nhận đã đọc. Bong bóng cao hơn nửa khung tin được tính là đã xem khi nó phủ nửa khung.
- Tin quá 10 tệp bị chặn ngay ở bước giải mã HTTP (400 `qua_nhieu_tep`), không phải 413 như các giới hạn byte. Cửa sổ chat chặn trước khi gửi, nên người dùng thường không gặp mã này.
- Chưa có kiểm độc lập. Các ô “Thật” ở bảng trên do chính người làm thao tác bằng công cụ điều khiển trình duyệt, không phải người dùng.

## Tệp trong thư mục

- `tai_lap_http.py`: tái lập HTTP 28 mục. Kết quả lần chạy có ở `ket-qua-http.json`.
- `phien-chromium.json`: sự kiện nền tảng của phiên thử tay và kết quả nhóm D của lần phát lại cuối.
- `01`…`08-*.png`: ảnh chụp Chromium, gồm cửa sổ Bút, cửa sổ Mây và Inspector.
