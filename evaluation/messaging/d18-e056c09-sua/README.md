# Tự kiểm bản sửa bốn lỗi D18 đợt 3 tại `e056c09`

**Bốn ca trong [báo cáo kiểm độc lập](../d18-e056c09/README.md) đã được sửa.** Mỗi ca được tái hiện trước/sau bằng cùng một kịch bản HTTP và đã thử trên Chromium cục bộ. Đây là tự kiểm của bên triển khai, chưa phải kiểm độc lập.

- **Trước:** bản trích `e056c09`.
- **Sau:** `f560282` (bản sửa) và `769fb44` (nhãn đọc tệp bản sao đã thu hồi).
- **Dữ liệu:** mọi tên, tin và tệp đều hư cấu. Máy chủ chỉ nghe trên `127.0.0.1`. Mỗi lần chạy dùng một SQLite mới.
- **Mã tin:** kịch bản và phiên Chromium tự đánh số tin, nên “m6/m7” của báo cáo là `m1/m2` trong `truoc-e056c09.json`/`sau-769fb44.json` và `m6/m7` trong phiên Chromium.

## Kết quả

| Ca | Trước (`e056c09`) | Sau |
|---|---|---|
| 1. Chuyển tiếp lấy quyền mặc định cũ | Sỏi gửi chữ + PNG, cho đọc cả hai. Mây mở hộp, chỉ giữ ảnh, không chạm ô quyền. Trong lúc đó Sỏi thu quyền ảnh, rồi Mây gửi. Thân yêu cầu có `quyen {f2: true}`, nên bản sao ghi `f2: true`. Vai Safeguard đọc ảnh: nguồn 403, **bản sao 200**. | Thân yêu cầu không có `quyen`. Máy chủ đọc quyền nguồn trong chính giao dịch ghi bản sao, nên bản sao ghi `f2: false` và `quyen_chon {f2: theo_nguon}`. **Bản sao 403.** Trên Chromium, ô ảnh trong hộp tự bỏ tick khi Sỏi thu quyền, nhãn vẫn là “theo tin gốc lúc gửi” ([trước](01-hop-chuyen-tiep-truoc-thu-quyen.png), [sau](02-hop-chuyen-tiep-sau-thu-quyen.png)). Sau khi bấm Chuyển tiếp: `m2` có `phan {f1: false}` và `quyen_chon {f1: theo_nguon}`; vai Safeguard đọc `m2/f1` trả 403. |
| 2. Quyền chữ của bản nháp dùng chung cả tab | `chat.js` chỉ lưu `{text, replyTo, tray}` theo hội thoại, còn `share` là một biến chung của tab. Chưa có `switchDraft`/`draftOf`. Hành vi lỗi đã ghi trong báo cáo kiểm; kịch bản không chạy lại `chat.js` cũ. | Chromium: ở Bút đặt 🔒 chữ và gõ nháp, rồi sang Sỏi. Ở Sỏi nút ghi “🛡 Safeguard đọc”, đặt đọc chữ. Quay lại Bút, nháp và “🔒 Safeguard không đọc” vẫn còn ([ảnh](03-ban-nhap-but-giu-quyen-chu.png)). Bấm Gửi: V1 nhận `quyen doc_duoc=false` (lượt #3), rồi `tin m3` với `an_noi_dung: khong_co_quyen` và không có chữ (lượt #4). |
| 3. Inspector sau khi thu hồi bản sao | Bản sao được tạo với `quyen {c1: false, f1: true}`. Vai Safeguard đọc f1: 200, thu hồi, đọc lại: 410. Các hàng phần ghi `tin_da_thu_hoi`, nhưng hàng chuyển tiếp ghi “**bản sao: c1 chặn, f1 được** · nguồn lúc này: …”. Giống hệt sau khi mở lại. | Hàng chuyển tiếp ghi: “bản sao đã thu hồi ở nhịp N: không phần nào được giao · nguồn lúc này: … · lịch sử quyền bản sao: c1 thu ở nhịp … · lịch sử: cờ quyền lưu trước thu hồi c1 chặn, f1 được”. Phần quyền hiện hành (`hien_hanh`) trùng với các hàng phần. Thực nhận/xử lý theo lượt có “#7 c1 bản che”. Các lần vai Safeguard đọc tệp bản sao: “cho phép”, rồi “tin đã thu hồi”. Kết quả giống hệt khi đang chạy và sau khi dừng/chạy lại máy chủ trên cùng kho ([ảnh](04-inspector-ban-sao-thu-hoi.png)). |
| 4. Báo “đã nhận” trước khi tải nội dung | Mây mở thẳng hội thoại với Bút. Phản hồi chỉ chứa `can_bao_nhan [m@1, m@1]`, không có nội dung. Biểu thức `flushReceipts` cũ sinh ngay hai mục `nhan`, và Sỏi thấy “nhận” cho cả hai. | Với cùng phản hồi, `windowReceipts` trả `[]` và `conversationsToLoad` trả `[hoi-thoai-1]`. Sỏi không thấy “nhận”. Chromium, nhật ký fetch trong tab Mây: danh sách báo `m6@1, m7@1`; 7 ms sau tab GET `trang_thai?hoi_thoai=hoi-thoai-1` (có `m6@1, m7@1`); 3 ms sau đó mới POST `nhan` m6@1, m7@1. Sỏi thấy “nhận”, chưa “xem”. Khi Mây mở hội thoại Sỏi, tab mới gửi `doc` cho m4, m6, m7. |

Ca “bản bị sửa giữa lúc nhận danh sách và lúc tải” chỉ kiểm qua HTTP: tab báo `nhan` cho bản 2 đã tải, không báo bản 1 trong danh sách cũ (`test_d18_dot3`).

### Dữ liệu chi tiết

- [`truoc-e056c09.json`](truoc-e056c09.json) và [`sau-769fb44.json`](sau-769fb44.json): `tai_hien.py` chạy trên mã trước và mã sau.
- [`ket-qua-chromium.json`](ket-qua-chromium.json): phiên Chromium.
  - các thao tác chuyển tiếp/quyền/thu hồi;
  - đầu vào V1 của `m3`;
  - các hàng chuyển tiếp;
  - thứ tự fetch;
  - biên nhận Sỏi thấy;
  - phát lại tương đương (`khop: true`, mọi mục nền tảng khớp).
- [`mo-phien-cu.json`](mo-phien-cu.json): mở phiên cũ.
- [`tai-lap-http.json`](tai-lap-http.json): tái lập HTTP đợt 3, gồm xuất và phát lại bằng dòng lệnh.

## Sửa ở đâu (`f560282`, `769fb44`)

- **Chuyển tiếp.**
  - `simulator/lab/session.py` `forward`: mặc định lấy bằng `platform.allowed` của phần nguồn ngay trong giao dịch ghi (đang giữ khóa phiên). `quyen` chỉ ghi đè các phần có mặt trong đó. Kết quả có `quyen_chon` (`theo_nguon`/`chu_dong`). Giá trị không phải bool bị từ chối với `quyen_khong_hop_le`.
  - Gửi lặp cùng `ma_yeu_cau` trả đúng kết quả cũ.
  - `static/chat-core.js`: `forwardDefaults` thêm `chu_dong`; `forwardBody` chỉ gửi ô đã chỉnh; `forwardLive` cập nhật ô chưa chỉnh khi trạng thái mới về.
  - `static/chat.js`: hộp ghi “theo tin gốc lúc gửi” / “bạn đã chọn”.
- **Bản nháp.** `chat-core.js` `draftOf`/`switchDraft` lưu `share {chu, tep}` cùng chữ, trả lời và khay của từng hội thoại. `chat.js` `switchConversation` dùng hai hàm này.
- **Inspector.** `simulator/lab/layers.py` `_forward_layers`:
  - `duoc_phep` có các khóa sau:
    - `hien_hanh`, lấy từ hàng phần;
    - `lich_su` theo phần;
    - `thu_hoi_nhip`;
    - `co_quyen_luu_truoc_thu_hoi`;
    - `nguon_luc_nay`.
  - `thuc_nhan`/`xu_ly` có `theo_luot` và `doc_tep_vai_safeguard`. Khóa cũ `ban_sao` đã bỏ.
  - `static/inspect-core.js` `forwardEvidence` viết thành chữ, tách “lúc này” khỏi “lịch sử”.
- **Biên nhận.** Mục `can_bao_nhan` của danh sách nay chỉ là tín hiệu cần tải.
  - `chat-core.js`: `conversationsToLoad` chọn hội thoại cần tải. `windowReceipts` chỉ báo `nhan` cho tin và bản có trong phản hồi đã tải; `doc` vẫn chỉ cho bong bóng đang hiện trong hội thoại đang mở.
  - `chat.js`: `loadOthers` GET `trang_thai?hoi_thoai=…` (không có tác dụng phụ), rồi `flushReceipts`. Đã bỏ `otherReceipts`.

## Hồi quy

`simulator/lab/test_d18_dot3.py` có 7 kiểm thử, chạy qua máy chủ HTTP thật và `static/chat-core.js` thật bằng Node (cầu `simulator/lab/d18_dot3_run.js`):

- **Ca 1:** hộp đang mở thì nguồn bị thu quyền; ghi đè chủ động được giữ; `forwardLive`; giá trị không hợp lệ; gửi lặp.
- **Ca 2:** hai chiều; đầu vào V1 của tin gửi.
- **Ca 3:** khi đang chạy và sau khi mở lại SQLite.
- **Ca 4:** danh sách → tải → nhận đúng bản sau khi sửa → xem; tab ẩn.
- **Kiểm tĩnh:** `chat.js` gọi đúng các hàm.

`simulator/lab/chat_core_dot3_run.js` đổi theo dạng mới. Hai kiểm thử đợt 3 của chính đợt này đổi khóa:

- `ban_sao` → `hien_hanh`;
- `otherReceipts` → `conversationsToLoad`.

Trên bản trích `e056c09` có chép tệp kiểm thử mới, `test_d18_dot3` cho 5 hỏng và 2 lỗi. Phần lớn là do thiếu hàm hay khóa mới, nên hành vi trước/sau nằm trong `tai_hien.py`, không trong kiểm thử.

## Tái lập

Từ gốc kho, tại `769fb44` hoặc mới hơn:

```
python3 -m unittest simulator.lab.test_lab simulator.lab.test_media simulator.lab.test_d18_dot1 simulator.lab.test_d18_gui_lai simulator.messaging.test_messaging experiments.integrated.test_integrated experiments.exp017.test_exp017 experiments.exp001.test_exp001 experiments.exp003.test_exp003 experiments.exp005.test_exp005 simulator.messaging.test_dot2 simulator.lab.test_dot2 simulator.lab.test_d18_dot2 simulator.messaging.test_dot3 simulator.lab.test_dot3 simulator.lab.test_d18_dot3
#   Ran 211 tests in 28.047s / OK
node simulator/lab/chat_core_dot3_run.js
#   dot3-core: OK
sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256
#   22/22 OK
git archive e056c09 | tar -x -C /tmp/ma-e056c09
python3 evaluation/messaging/d18-e056c09-sua/tai_hien.py --ma /tmp/ma-e056c09 --out truoc.json
python3 evaluation/messaging/d18-e056c09-sua/tai_hien.py --ma . --out sau.json
git archive 3777ad9 | tar -x -C /tmp/ma-3777ad9
python3 evaluation/messaging/dot3-tu-kiem/mo_phien_cu.py --cu /tmp/ma-3777ad9 --out mo-phien-cu.json
#   "dat": "3/3", mã thoát 0 (phiên safeguard-stream/1, lab-messaging/1, lab-messaging/2)
python3 evaluation/messaging/dot3-tu-kiem/tai_lap_http.py --out tai-lap-http.json
#   "dat": "46/46", mã thoát 0
```

- `tai_hien.py` luôn thoát 0. Kết quả trước/sau nằm trong JSON, không có điểm đạt/không đạt.
- `mo-phien-cu.json` và `tai-lap-http.json` chạy trên `f560282`. Khác biệt duy nhất tới `769fb44` là nhãn chữ trong `inspect-core.js`, không đụng máy chủ.

## Môi trường

- **Hệ thống:** Python 3.14.4, Node v24.23.0, Linux 6.18.33.2 WSL2.
- **Trình duyệt:** Chromium `Chrome/156.0.0.0` (trình duyệt riêng của OpenBot), điều khiển qua CDP.
- **Máy chủ:** `python3 -m simulator.lab --port 8793 --db <thư mục tạm>/lab.sqlite3`.
- **Tab:** Mây, Sỏi và Inspector.
- **Chuẩn bị dữ liệu:** tin nguồn của Sỏi, lần thu quyền của Sỏi ở ca 1 và lần chuyển tiếp thứ hai ở ca 3 đi qua API cửa sổ của chính người đó. Thao tác của Mây đi qua giao diện: hộp chuyển tiếp, menu Safeguard đọc, đổi hội thoại, gửi, thu hồi.
- **Hộp xác nhận thu hồi:** đây là hộp `confirm` của trình duyệt, nên được trả lời OK bằng cách thay `window.confirm`.

## Giới hạn còn lại

- **Chromium:** chỉ thử một trình duyệt, một máy, một lần mỗi ca.
- **Ca 1:** cuộc đua “nguồn đổi sau lượt làm mới cuối nhưng trước khi bấm gửi” chỉ kiểm qua HTTP và Node. Máy chủ vẫn đúng ở ca này, vì quyền được đọc lúc ghi.
- **Ca 2:** phía “trước” không được chạy lại trên Chromium.
- **Bản nháp:** chỉ giữ trong bộ nhớ tab, như trước. Tải lại tab thì mất nháp và quyền đi kèm.
- **Tải nền:** với mỗi hội thoại khác có `can_bao_nhan`, cửa sổ GET thêm một lần trước khi báo nhận.
- **Lịch sử quyền:** cờ quyền lưu trước khi thu hồi vẫn hiện trong Inspector, nhưng có nhãn “lịch sử”.
- **Đếm ở hàng phần:** hàng phần f1 vẫn đếm lần đọc tệp sau thu hồi (410) vào “bị chặn” trong số đếm gộp, như trước. Câu theo từng lần ở hàng chuyển tiếp ghi đúng “tin đã thu hồi”.
