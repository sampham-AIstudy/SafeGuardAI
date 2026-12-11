# Tự kiểm đợt 1 D38 (trước khi chuyển Reviewer)

**Bản ứng viên đợt 1 chạy được cục bộ: hai người nhắn chữ, ảnh, PDF, tệp thường; quyền đọc từng phần; V1 nhận đúng phép chiếu chữ; luồng chỉ văn bản trùng mốc `f00ce18`.** Đây là tự kiểm của người triển khai, chưa phải kiểm độc lập.

- Phạm vi: [đề xuất](../../../docs/project/messaging-platform-proposal.md), [giao thức `lab-messaging/1`](../../../docs/project/lab-messaging-protocol.md), [hướng dẫn](../../../docs/project/lab-guide.md).
- Commit: `e6b903d` (giao thức, phép chiếu, mốc), `e3ad5c5` (lưu trữ, phát lại, bốn lớp), `9147dd1` (giao diện), và commit chứa tệp này (hướng dẫn, bằng chứng).
- Môi trường: Python 3.14.4, Node có sẵn, Linux WSL2, Chromium của OpenBot. Dữ liệu hư cấu; không dùng mạng ngoài.

## Đường chạy

```bash
python3 -m simulator.lab            # in địa chỉ loopback; mở trang đầu, tạo phiên, mở hai cửa sổ và Inspector
```

## Kiểm thử tự động

```
$ python3 -m unittest simulator.lab.test_lab simulator.lab.test_media simulator.messaging.test_messaging experiments.integrated.test_integrated experiments.exp017.test_exp017 experiments.exp001.test_exp001 experiments.exp003.test_exp003 experiments.exp005.test_exp005
Ran 132 tests in 9.696s
OK
$ sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256 | grep -c ': OK$'
22
```

- 114 kiểm thử cũ vẫn qua, không `skipped`; 18 kiểm thử mới (`test_media` 11, `test_messaging` 7 với 12 tình huống viết tay).
- `git diff --name-only f00ce18` không chạm tệp đăng ký EXP-017, `simulator/{feed,platform,knowledge,replay}.py`, `experiments/` hay `evaluation/interactive/`.
- So luồng V1: kịch bản chỉ văn bản chạy qua `lab-messaging/1` cho luồng `safeguard-stream/1`, vết, lệnh, nhật ký nền tảng và lịch sử màn hình trùng mốc sinh từ mã `f00ce18` (`simulator/lab/fixtures/van-ban-f00ce18.json`). Dòng SQLite của một phiên cũ mở lại khớp, phát lại khớp, bảng `thao_tac` không đổi.
- `node --check` qua cả năm tệp `simulator/lab/static/*.js`.

## Số đo tệp 10 MB

`python3 evaluation/messaging/dot1-tu-kiem/do_dac.py --out evaluation/messaging/dot1-tu-kiem/ket-qua.json` (máy chủ thật trên loopback, kho tạm, một PDF hư cấu 10 485 760 byte không nén được). Kết quả đầy đủ: [`ket-qua.json`](ket-qua.json). Thời gian là đồng hồ thực, chỉ để biết cỡ.

| Bước | Kết quả |
|---|---|
| Gửi qua HTTP (JSON base64 13 981 190 byte) | 200, 94,4 ms |
| Tải về vai người trong hội thoại | 200, 23,5 ms, byte khớp, `application/pdf` |
| Phát lại Simulator | 49,1 ms; mọi nhóm khớp, gồm nhóm D (luồng hợp lệ, chiếu V1, sự thật nền tảng, byte tệp) |
| Xuất luồng nền tảng kèm byte | 87,5 ms, 13 982 142 byte |
| Mở lại phiên | 10,5 ms; khôi phục khớp, phép chiếu khớp, 1 tệp băm lại khớp |
| Kích thước SQLite sau phiên | 10 563 584 byte |

## Thử tay trên Chromium

Kho tạm, cổng 8781, phiên “Mây” và “Bút”.

1. Mây gửi ảnh kèm chú thích; ảnh hiện trong tin, bấm mở xem lớn, Esc đóng.
2. Bút gửi PDF không chú thích, chặn Safeguard đọc tệp qua menu “🛡”; tin hiện 🔒 cạnh giờ.
3. Bút thêm chú thích và cấp quyền PDF qua menu “⋯” ([ảnh](chat-but-menu-quyen.png)).
4. Mây nhắn số tài khoản mới; Bút nhận thẻ cảnh báo V1 dẫn m3@1 và m1@1 (chú thích ảnh).
5. Inspector: nhãn bốn lớp từng phần, bảng bằng chứng ([ảnh](inspector-bon-lop.png)), “Xem như Safeguard” đọc byte ảnh qua cổng quyền và ghi nguồn `inspector` ([ảnh](inspector-xem-nhu-safeguard.png)), phát lại nhóm D đều ✓, ghi chú nguồn chiếu.
6. Phiên cũ: nút đính kèm ẩn; trang đầu ghi “phiên cũ · chỉ chữ”.

Ảnh `chat-but-menu-quyen.png` chụp trước khi sửa nhãn: tin có tệp chưa có chú thích nay ghi “Thêm chú thích” thay cho “Sửa chú thích”.

## Chưa kiểm

- Tệp được đưa vào trang bằng sự kiện thả tệp tạo trong trang; hộp chọn tệp của hệ điều hành và dán ảnh từ bộ nhớ tạm chưa thử tay.
- Chỉ thử một trình duyệt Chromium; chưa thử Firefox, Safari, điện thoại.
- Chưa đo phiên gần 200 MB; giới hạn này chỉ có kiểm thử đơn vị (hạn mức được hạ để thử).
- V1 không đọc nội dung ảnh, PDF hay tệp; đó là phạm vi, không phải lỗi.
