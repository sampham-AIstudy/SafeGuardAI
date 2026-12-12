# Tự kiểm đợt 3 D38 (`lab-messaging/3`)

**Đây là tự kiểm của người làm, chưa phải kiểm độc lập D18.** Bản mã đã kiểm là các commit đợt 3 trên nhánh `g3m`, tính từ bản đã đạt D18 đợt 2 (`3777ad9`, trạng thái `3fba4b7`):

| Commit | Nội dung |
|---|---|
| `4915cf3` | Bước 1: giao thức `/3` (hai hội thoại hai người, chuyển tiếp), trạng thái, phép chiếu, phát lại, ca viết tay, 8 kiểm thử |
| `4bb0aef` | Bước 2: phiên `/3` trong SQLite, HTTP, kiểm thành viên, chuyển tiếp, bốn lớp |
| `eea8631` | Bước 3: chọn hội thoại, hộp chuyển tiếp và nhãn bản sao trong cửa sổ nhắn tin; Inspector theo hội thoại |
| `aa114ad` | Bước 4: tài liệu giao thức và hướng dẫn khởi chạy/trải nghiệm |
| commit chứa thư mục này | Bước 5: bằng chứng tự kiểm, dữ liệu mẫu |

Mã chạy không đổi từ bước 3; bước 4 và 5 chỉ thêm tài liệu và thư mục này. Mọi số liệu dưới đây đo trên mã của bước 3.

## Môi trường

| Thành phần | Phiên bản |
|---|---|
| Hệ điều hành | Linux 6.18 (WSL2) |
| Python | 3.14.4, chỉ thư viện chuẩn |
| SQLite | 3.46.1 |
| Node | v24.23.0 |
| Trình duyệt | Chromium `Chrome/156.0.0.0` (trình duyệt riêng của OpenBot), điều khiển qua giao thức điều khiển trình duyệt (CDP) |

Máy chủ chỉ nghe trên `127.0.0.1` và dùng kho SQLite riêng ngoài kho mã. Mọi danh tính (Mây, Sỏi, Bút), chữ, số tài khoản và tệp đều hư cấu.

## Lệnh tái lập

Chạy từ gốc kho:

```bash
sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256
python3 -m unittest simulator.lab.test_lab simulator.lab.test_media simulator.lab.test_d18_dot1 simulator.lab.test_d18_gui_lai simulator.messaging.test_messaging experiments.integrated.test_integrated experiments.exp017.test_exp017 experiments.exp001.test_exp001 experiments.exp003.test_exp003 experiments.exp005.test_exp005 simulator.messaging.test_dot2 simulator.lab.test_dot2 simulator.lab.test_d18_dot2 simulator.messaging.test_dot3 simulator.lab.test_dot3
python3 evaluation/messaging/dot3-tu-kiem/tai_lap_http.py --out /tmp/ket-qua-http.json
git archive 3777ad9 | (mkdir -p /tmp/ma-3777ad9 && tar -x -C /tmp/ma-3777ad9)
python3 evaluation/messaging/dot3-tu-kiem/mo_phien_cu.py --cu /tmp/ma-3777ad9 --out /tmp/mo-phien-cu.json
python3 -m simulator.lab            # đường khởi chạy bình thường; thao tác tay theo docs/project/lab-guide.md bước 6d
python3 evaluation/messaging/dot3-tu-kiem/du_lieu_mau.py --url http://127.0.0.1:8765   # cửa sổ dòng lệnh thứ hai
```

Kết quả đã chạy:

- 22 dòng `OK` của tệp đăng ký EXP-017.
- `Ran 204 tests in 24.681s`, rồi `OK`, không có `skipped`: 177 kiểm thử có từ trước đợt 3 và 27 kiểm thử đợt 3 (8 trong `simulator.messaging.test_dot3`, 19 trong `simulator.lab.test_dot3`).
- `tai_lap_http.py`: `"dat": "46/46"`, mã thoát 0. Kết quả: [`ket-qua-http.json`](ket-qua-http.json).
- `mo_phien_cu.py`: `"dat": "3/3"`, mã thoát 0. Kết quả: [`mo-phien-cu.json`](mo-phien-cu.json).
- `du_lieu_mau.py` trên máy chủ loopback đang chạy: mã thoát 0, in đường dẫn Inspector và ba cửa sổ, bản sao `m4` ở `hoi-thoai-2` từ `m2@1` của Sỏi, và thẻ V1 của Mây ở `hoi-thoai-1` (căn cứ `m3@1`, `m1@1`). Gọi với địa chỉ không phải loopback thì từ chối, mã thoát 1.

**Đối chứng V1.** `git diff --name-only 3fba4b7 HEAD` không có tệp nào dưới `experiments/`, `docs/experiments/`, `evaluation/interactive/`, không có kiểm thử cũ nào, không có `docs/state.md` hay `docs/decisions.md`. Mã V1, 22 tệp đăng ký và kiểm thử cũ vì thế giữ nguyên; `experiments.exp017.test_exp017` và `experiments.integrated.test_integrated` nằm trong 204 kiểm thử trên.

## Tái lập HTTP (`tai_lap_http.py`, 46 mục)

Chạy qua HTTP thật trên kho tạm, không dùng trình duyệt:

- **Tạo phiên.** Ba danh tính, `hoi-thoai-1` = [A, B], `hoi-thoai-2` = [A, C]; thiếu danh tính (400 `can_ba_danh_tinh`); hội thoại không có ai được bảo vệ (400). Sỏi gửi vào hội thoại 2 bị từ chối (403).
- **Chuyển tiếp đúng phần.** Sỏi gửi chữ + PDF (Safeguard không đọc) + ảnh. Mây chuyển tiếp chữ + PDF (không ảnh) sang Bút. Bản sao giữ thứ tự của nguồn, đúng chữ, cùng `tai_san`; sha256 byte Bút tải qua bản sao trùng tệp mẫu. Nhãn ở Bút là `{tac_gia: "B", tac_gia_ten: "Sỏi", ban: 1}`, không có đường về nguồn. Quyền bản sao mặc định theo nguồn (`c1` được, `f1` chặn). Sỏi không thấy bản sao.
- **Gửi trùng.** Cùng `ma_yeu_cau` trả đúng kết quả cũ kèm `trung_yeu_cau: true`; Bút vẫn chỉ có một bản sao.
- **Không quyền ngược.** Bút gọi mọi đường tới tin nguồn: tệp nguồn và ảnh không chuyển (403), xem và lấy thẻ hội thoại 1, sửa, thu hồi, đổi quyền, chuyển tiếp (403 `khong_trong_hoi_thoai`), trả lời (403 `tra_loi_khac_hoi_thoai`), biên nhận (ghi 0, `khong_trong_hoi_thoai`).
- **Quyền Safeguard riêng ở đích.** Vai Safeguard bị chặn PDF của bản sao (403). Cấp quyền ở bản sao: đọc được qua bản sao, nguồn vẫn chặn. Thu lại: lần đọc đã cho vẫn trong nhật ký truy cập, lần sau bị chặn (`[False, True, False]`). Thu quyền chữ bản sao không đổi nguồn.
- **Sửa/thu hồi riêng.** Sỏi sửa nguồn: bản sao không đổi; Mây thấy “đã sửa, nay là bản 2”; chuyển tiếp với bản đã thấy cũ bị 409 `tin_goc_da_doi`; chuyển tiếp lần hai lấy bản 2. Sỏi thu hồi nguồn: bản sao còn, Mây mất đường về nguồn, chuyển tiếp tin đã thu hồi bị 409. Bản sao không sửa được; Mây thu hồi riêng bản sao, byte qua bản sao đã thu hồi bị chặn.
- **V1 theo hội thoại.** Thẻ chỉ có ở `A@hoi-thoai-1` (`A@hoi-thoai-2`, `B@hoi-thoai-1`, `C@hoi-thoai-2` không có); danh sách hội thoại báo ⚠ đúng chỗ. Luồng V1 có một sự kiện mở cho mỗi hội thoại, không có `chuyen_tiep` hay tên tệp; chữ bản sao tới V1 như tin của Mây ở hội thoại đích.
- **Phát lại và xuất.** Phát lại tương đương, nhóm D khớp. Xuất `lab-messaging/3`, rồi `python3 -m simulator.messaging.replay … --out <thư mục mới>`: `luong_v1.json` trùng luồng V1 của phiên, `tom_tat.json` dựng lại hai hội thoại và quan hệ chuyển tiếp.
- **Phiên cũ và mở lại.** Phiên `safeguard-stream/1`, `lab-messaging/1`, `lab-messaging/2` trong cùng kho vẫn gửi, phát lại khớp, từ chối chuyển tiếp (400 `phien_khong_ho_tro_chuyen_tiep`), không có danh sách hội thoại. Đóng rồi mở lại SQLite: bốn phiên khôi phục khớp, quan hệ chuyển tiếp còn nguyên.

## Mở phiên cũ (`mo_phien_cu.py`)

Mã đã nghiệm thu đợt 2 (`3777ad9`, giải nén bằng `git archive`) chạy trong tiến trình riêng và tạo ba phiên trong một tệp SQLite: `safeguard-stream/1`; `lab-messaging/1` có ảnh; `lab-messaging/2` có PDF và WebM, quyền từng phần, biên nhận, trả lời, sửa, thu hồi và đổi quyền. Mã đợt 3 mở đúng tệp đó và so với điều mã cũ thấy.

| Phiên | Khôi phục khớp | Phát lại tương đương | Nhóm D | Giống mã cũ mở lại (định dạng, sự kiện V1, cửa sổ từng người, đầu vào sau cổng, nền tảng) | Không có trường đợt 3 |
|---|---|---|---|---|---|
| `safeguard-stream/1` | ✓ | ✓ | (không áp dụng) | ✓ | ✓ |
| `lab-messaging/1` | ✓ | ✓ | ✓ | ✓ | ✓ |
| `lab-messaging/2` | ✓ | ✓ | ✓ | ✓ | ✓ |

So với lúc mã cũ **đang chạy**, mọi trường giống, trừ nhịp hiện tại: lúc chạy là 10, sau khi mở lại là 9 (`nhip` của cửa sổ, `ket_thuc` của đầu vào sau cổng). Mã cũ mở lại cũng ra 9, nên đây là hành vi có từ trước đợt 3: nhịp rỗng cuối cùng không được lưu. Kịch bản ghi riêng cặp số này (`nhip_luc_chay_va_luc_mo_lai`) và so phần còn lại.

## Thao tác trên Chromium

Phiên thử tay tạo từ trang chủ (đường khởi chạy bình thường, loại mặc định đợt 3). Mây, Sỏi, Bút mỗi người một tab, thêm một tab Inspector. Thao tác bấm và gõ qua CDP. Sự kiện nền tảng của phiên nằm trong [`phien-chromium.json`](phien-chromium.json) (rút qua “Xuất nền tảng”, không chép byte tệp), kèm lần phát lại cuối (tương đương khớp, mọi mục nhóm D khớp) và phát lại bằng dòng lệnh ở thư mục mới (`luong_v1.json` trùng luồng V1 của phiên).

Đã kiểm thật:

1. Trang chủ tạo phiên `/3` với ba tên mặc định.
2. Sỏi gửi chữ + PDF (🔒 Safeguard không đọc) + PNG ở hội thoại Mây – Sỏi.
3. Mây mở “⋯” → “Chuyển tiếp”: hộp chọn đích Bút, chọn chữ và PDF, bỏ ảnh; khung “Nghiên cứu” mặc định chữ được đọc, PDF không ([`01-hop-chuyen-tiep.png`](01-hop-chuyen-tiep.png)).
4. Bút thấy bản sao “↪ Chuyển tiếp · tin của Sỏi · bản 1”, không có “Xem tin gốc”; tải PDF qua bản sao được (200); tệp nguồn và hội thoại 1 bị 403 ([`03-but-thay-ban-sao.png`](03-but-thay-ban-sao.png)).
5. Sỏi sửa nguồn: bản sao của Bút không đổi; ở Mây nhãn ghi “tin gốc đã sửa (nay là bản 2)”; bấm thì sang `#hoi-thoai-1` ([`02-may-ban-sao-nguon-da-sua.png`](02-may-ban-sao-nguon-da-sua.png)).
6. Sỏi thu hồi nguồn: bản sao còn, Bút vẫn tải được byte; Mây thấy “tin gốc đã thu hồi”. Mây thu hồi riêng bản sao; dưới tin nguồn ghi “↪ đã chuyển tiếp tới Bút · bản sao đã thu hồi”.
7. Cặp tin tài khoản ở hội thoại Mây – Sỏi: thẻ V1 chỉ hiện ở hội thoại đó; cột “Đoạn chat” của Mây có ⚠ ở hàng Sỏi, không ở hàng Bút ([`04-may-nguon-thu-hoi-canh-bao-theo-hoi-thoai.png`](04-may-nguon-thu-hoi-canh-bao-theo-hoi-thoai.png)).
8. Inspector: bộ lọc hội thoại (chọn một hội thoại còn 2 trên 8 lượt), bảng bốn lớp của bản sao có hàng “chuyển tiếp” ([`05-inspector-bon-lop-ban-sao.png`](05-inspector-bon-lop-ban-sao.png)). Dừng rồi chạy lại máy chủ trên cùng kho: Inspector mở lại phiên, khôi phục khớp.

## Tệp trong thư mục

- `tai_lap_http.py`, `ket-qua-http.json`: tái lập HTTP 46 mục và kết quả.
- `mo_phien_cu.py`, `mo-phien-cu.json`: mở phiên do `3777ad9` tạo và kết quả.
- `du_lieu_mau.py`: tạo phiên mẫu hư cấu trên máy chủ loopback đang chạy.
- `phien-chromium.json`: sự kiện nền tảng của phiên thử tay và kết quả phát lại.
- `01`–`05-*.png`: ảnh Chromium.

## Chưa kiểm và giới hạn

- Chưa kiểm độc lập. Chỉ thử trên một Chromium cục bộ qua CDP; chưa thử trình duyệt khác, màn hình điện thoại thật (giao diện hẹp chỉ có quy tắc CSS, chưa thử), hay hai người dùng thật cùng lúc.
- V1 nhận chữ bản sao như tin của người chuyển ở hội thoại đích, không biết đó là tin chuyển tiếp hay tác giả gốc. Nếu bản sao mang yêu cầu chuyển tiền, thẻ ở đích (nếu có) sẽ nói về người chuyển. Đây là hành vi V1 giữ nguyên, không đổi trong đợt này.
- Chuyển tiếp tiếp một bản sao ghi người chuyển trước là tác giả, không lần về tác giả đầu tiên.
- Tô sáng sau “Xem tin gốc” có thể mất nếu cửa sổ vẽ lại ngay sau đó; tin vẫn được cuộn tới.
- Hai hội thoại cố định (A–B, A–C); chưa tạo hội thoại mới, chưa có nhóm, chưa có V2.
- Sau khi mở lại, nhịp hiện tại có thể thấp hơn một so với lúc đang chạy (nhịp rỗng cuối không được lưu), có từ trước đợt 3.
- `python3 -m simulator.messaging.replay --out` với thư mục đã có thì dừng bằng lỗi Python (`FileExistsError`) thay vì thông báo gọn; hành vi có từ trước đợt 3.
