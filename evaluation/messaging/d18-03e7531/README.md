# D18 · D38 đợt 1 · 03e7531

**Reject (DO NOT MERGE).** Hai vai gửi và mở được tệp đúng quyền. V1 và Simulator khớp trên phiên đã thử. Inspector vẫn có thể gán việc xử lý cho chữ chưa từng được giao, dẫn sai bản làm căn cứ và mô tả sai nội dung bản xuất. Các lỗi này ảnh hưởng trực tiếp đến việc dùng Lab để kết luận Safeguard đã thấy và xử lý gì.

Ứng viên `03e7531bf87fd0574cea4412eb1419ae1c1c11cb`, mốc trước triển khai `f00ce18`. Đã đối chiếu cả 604 tệp của cây thử với Git trước khi kiểm. Chỉ dùng dữ liệu hư cấu trên loopback, Python 3.14.4, Node 24.23.0, Chromium 156 trên Linux. Căn cứ nghiệm thu là [D38](../../../docs/decisions.md#d38-triển-khai-ba-đợt-mở-rộng-messaging-platform-và-nghiệm-thu-độc-lập-sau-từng-đợt) và [cửa nghiệm thu đợt 1](../../../docs/project/messaging-platform-proposal.md#thứ-tự-triển-khai-và-cửa-nghiệm-thu).

## Các ca cần sửa

| Mức | Cách tái hiện trên Chromium | Kết quả thực tế và điều cần sửa |
|---|---|---|
| Cao | Lan gửi ZIP kèm chú thích, bỏ quyền **chữ** trước khi gửi. Giữ nguyên quyền, thu hồi tin rồi mở **Bốn lớp chi tiết**. | Ở `m5/c1`, cột thực nhận ghi “chỉ nhận bản che”, cột thực xử lý chuyển sang “đã xử lý”. Ba đầu vào liên quan lần lượt là quyền, bản che và thu hồi. Không lượt nào mang nguyên văn. Hãy gắn bằng chứng xử lý với đúng đầu vào nội dung của phần/bản. Việc hệ xử lý sự kiện thu hồi cần thể hiện riêng. [Chọn dòng vết cuối của cả tin](../../../simulator/lab/layers.py#L70) · [ảnh Chromium](inspector-thu-hoi.png) |
| Cao | Lan gửi PDF trống chú thích. Thêm “Em đọc giúp anh mã OTP vừa nhận với”, sau đó sửa thành “Em gửi anh mã OTP mới giúp nhé”. Trong lượt sửa, rê chuột lên căn cứ của ứng viên. | Lượt #11 giao đúng câu thứ hai, bản nền tảng 3. Căn cứ V1 `m2@2` lại hiện câu thứ nhất. Ngay sau lần thêm đầu tiên, căn cứ `m2@1` có chú giải trống. Khi lấy nguyên văn cho căn cứ, cần nối mã bản V1 với đúng đầu vào hoặc bản nền tảng tương ứng. [Nơi tra bản bằng số trực tiếp](../../../simulator/lab/static/inspect.js#L320) |
| Cao | Với chú thích luôn bị che của `m5`, xem đầu vào ở Inspector, sau đó đọc mô tả và tệp tải từ **Xuất luồng V1**. | Nút mô tả đây là luồng “mà V1 nhận”. Trong tệp, `e8` có nguyên văn và người gửi. Đầu vào thật cùng mã chỉ có dấu che. Giữ luồng trước cổng phục vụ tái lập và ghi rõ phạm vi cả trên giao diện lẫn hướng dẫn. Chỉ gắn nhãn “thực nhận” cho dữ liệu sau cổng. [Nhãn xuất](../../../simulator/lab/static/inspect.html#L24) · [nguồn tệp xuất](../../../simulator/lab/server.py#L395) |
| Vừa | Minh gửi ảnh có chú thích được đọc mặc định. Từ menu sửa, xóa hết chú thích và lưu. Mở bốn lớp. | Ảnh còn, chữ đã bị gỡ quyền ở V1. Hộp bốn lớp chỉ còn hàng ảnh. Trong lịch sử vẫn có bản chữ đã giao. Cần giữ phần từng tồn tại từ các phiên bản cũ, kể cả khi quyền mặc định chưa từng được chỉnh trên nền tảng. [Cách tập hợp các phần](../../../simulator/lab/layers.py#L111) |
| Vừa | Mở lại **bản sao thử** có đủ nhật ký và vết nhưng thiếu byte của một PDF. | Máy chủ nhận ra băm bị thiếu. Inspector vẫn báo PDF “tồn tại”, không có thông báo khôi phục. Chỉ khi bấm đọc byte mới thấy “Thiếu byte tệp trong kho”. Hiện kết quả kiểm tài sản ngay khi khôi phục và phân biệt mô tả còn lưu với byte truy xuất được. [Báo cáo khôi phục](../../../simulator/lab/session.py#L206) · [điều kiện hiện cảnh báo](../../../simulator/lab/static/inspect.js#L64) · [lớp tồn tại](../../../simulator/lab/layers.py#L35) |
| Nhẹ | Chọn tệp CSV 37 B bằng nút đính kèm, xem khung soạn và chú giải trước khi gửi. | Khung hiện tên và 37 B, nút đính kèm cho biết tối đa 10 MB mỗi tệp. Hạn mức 200 MiB của phiên chỉ có trong API và hướng dẫn. Hiện hạn mức phiên trước khi gửi như D38 yêu cầu. [Khung xem trước](../../../simulator/lab/static/chat.js#L252) |

## Những gì đã đạt

| Phép thử | Bằng chứng độc lập |
|---|---|
| Hai vai và bốn kiểu tin | Dùng ba tab cục bộ. Minh gửi PNG có chú thích (`m1`) và không chú thích (`m4`). Lan gửi PDF không chú thích (`m2`) và có chú thích (`m3`). Ảnh hiển thị rộng 426 pixel tự nhiên, bấm mở lớn được. Vai kia thấy cả ảnh, chữ và thẻ PDF tương ứng. ZIP hiện thành thẻ tệp thường. Đã dùng nút 📎, Enter, Gửi, menu sửa/quyền/thu hồi và nút bỏ tệp đang soạn. |
| Quyền từng phần và byte | `m1` cho đọc chữ, chặn ảnh. `m3` chặn chữ, cho đọc PDF. Đọc PDF `m2` qua Inspector nhận 717 B. Sau khi Lan bỏ quyền PDF, bấm lại **chính nút còn mở** báo chặn. HTTP sau thu quyền trả 403 cho Safeguard và 200 cho cả hai người. Sau thu hồi `m5`, cả ba vai nhận 410. Lần đọc qua Inspector được ghi nguồn `inspector`; vết V1 không có byte tệp. |
| Mất rồi cấp quyền giữa phiên | Khi `m3` bị che, cả bản gốc lẫn bản sửa chỉ giao bản che. Cấp lại quyền chỉ giao nguyên văn bản sửa “Hẹn lại tại phòng lục.”. Ở `m2`, thu quyền chữ làm thẻ cảnh báo biến mất ở cửa sổ Minh. Cấp lại làm thẻ trở lại với đúng căn cứ V1. PDF/ảnh không có chú thích không tạo tin chữ giả. |
| Phiên mới qua lần dừng hẳn tiến trình | Khởi động lại cùng SQLite, tải lại Inspector. Đủ 5 tin, 16/16 dòng vết dựng lại, phép chiếu khớp, 4 tài sản riêng biệt với 3.688 B. Tám lượt tải lại của hai người cho bốn tin còn hiệu lực có băm trùng trước khi dừng. |
| Phiên cũ và văn bản V1 | Chạy mã thật `f00ce18` để tạo một SQLite cũ rồi mở bằng ứng viên. Trang chủ nhận đúng “phiên cũ · chỉ chữ”. Inspector khôi phục 20/20 dòng vết, phát lại khớp 18 đầu vào, 20 dòng vết và 9 lệnh. Sinh lại mốc văn bản từ `f00ce18`, cả `luong` và `xem` khớp fixture; bộ kiểm `OldTextFlow` so ứng viên với chính mốc này. |
| Simulator, toàn vẹn và hồi quy | Phát lại trên Inspector khớp cả nhóm A, B, D. Bản xuất của phiên thật có 19 sự kiện nền tảng. CLI đọc từ tệp ở thư mục mới, cho 14 sự kiện V1, 16 lượt xử lý, đủ 4 băm bằng tệp gốc. Chạy 114/114 kiểm cũ trên mốc, 132/132 trên ứng viên, không bỏ qua. 22/22 băm EXP-017 đúng ở cả hai cây. Bộ kiểm giao dịch mô phỏng lỗi ghi và xác nhận không có tin hoặc byte mồ côi. |
| Mẫu 10 MiB | Chạy lại phép đo có sẵn một lần. Gửi 96,6 ms, mở byte 24,1 ms, phát lại 52,6 ms, mở lại 10,0 ms. SQLite sau checkpoint 10.563.584 B. Các số này mô tả một lần chạy. [Kết quả đo](do-10-mib.json) |

[Dữ liệu đối chiếu](doi-chieu.json) gồm các đầu vào thật sau cổng, bốn lớp, kết quả ba vai, khôi phục cũ/mới và bản lỗi. [Gói xuất từ phiên Chromium](phien-hu-cau.json) chứa toàn bộ sự thật nền tảng hư cấu và byte gốc, kể cả phần bị che. Có thể phát lại mà không cần tệp SQLite hay đường dẫn của hai vai.

## Lệnh tái lập

Chạy từ gốc kho chứa commit bằng chứng, dùng Bash, Python và Node trên PATH. Hai thư mục tạm chỉ chứa mã của commit tương ứng. Hai kiểm cũ cần đọc lịch sử Git.

```bash
set -eu
kho=$(pwd)
bang_chung="$kho/evaluation/messaging/d18-03e7531"
thu=$(mktemp -d)
mkdir "$thu/cu" "$thu/moi"
git archive f00ce18 | tar -x -C "$thu/cu"
git archive 03e7531 | tar -x -C "$thu/moi"
git diff --exit-code f00ce18 03e7531 -- experiments evaluation/interactive simulator/lab/test_lab.py
node --version
cu=(simulator.lab.test_lab experiments.integrated.test_integrated experiments.exp017.test_exp017
    experiments.exp001.test_exp001 experiments.exp003.test_exp003 experiments.exp005.test_exp005)
for cay in cu moi; do
  cd "$thu/$cay"
  sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256
  bo=("${cu[@]}")
  if [ "$cay" = moi ]; then bo+=(simulator.lab.test_media simulator.messaging.test_messaging); fi
  GIT_DIR="$kho/.git" GIT_WORK_TREE="$PWD" python3 -m unittest -v "${bo[@]}"
done
cd "$thu/cu"
python3 "$thu/moi/simulator/lab/fixtures/kich_ban_van_ban.py" --out "$thu/cu.json" --nguon f00ce18
PYTHONPATH="$thu/moi/simulator/lab/fixtures" python3 - "$thu/cu.sqlite3" <<'PY'
from kich_ban_van_ban import Store, play
import sys
store = Store(sys.argv[1])
play(store)
store.close()
PY
cd "$thu/moi"
python3 - "$thu/cu.json" <<'PY'
import json, sys
with open(sys.argv[1]) as h, open("simulator/lab/fixtures/van-ban-f00ce18.json") as f:
    before, fixture = json.load(h), json.load(f)
assert all(before[k] == fixture[k] for k in ("luong", "xem"))
PY
python3 -m simulator.messaging.replay "$bang_chung/phien-hu-cau.json" --out "$thu/phat-lai"
python3 - "$bang_chung" "$thu/phat-lai" <<'PY'
import base64, hashlib, json, sys
from pathlib import Path
e, out = map(Path, sys.argv[1:])
j = json.loads((e/"doi-chieu.json").read_text())
p = json.loads((e/"phien-hu-cau.json").read_text())
r = json.loads((out/"tom_tat.json").read_text())
assert not r["loi"] and not r["tep"]["thieu"]
for name, h in j["sha256_mau"].items():
    local = (Path("simulator/messaging/mau")/name).read_bytes()
    assert local == base64.b64decode(p["tai_san"][h]["base64"], validate=True)
    assert hashlib.sha256(local).hexdigest() == r["tep"]["bam"][h] == h
v1 = json.loads((out/"luong_v1.json").read_text())["su_kien"]
print("e8 trước cổng", next(e for e in v1 if e["id"] == "e8"))
print("e8 sau cổng", next(x["dau_vao"] for x in j["dau_vao_V1_sau_cong"] if x["dau_vao"]["id"] == "e8"))
PY
python3 evaluation/messaging/dot1-tu-kiem/do_dac.py
python3 -m simulator.lab --port 0 --db "$thu/moi.sqlite3"
```

Mở địa chỉ được in, tạo phiên Lan/Minh với tùy chọn mặc định và mở hai cửa sổ từ Inspector. Dùng tệp ở `simulator/messaging/mau/`, gửi bốn tin theo thứ tự `m1…m4` ở bảng trên, rồi ZIP `m5`. Thực hiện các ca trong bảng lỗi. Nhịp và thời gian có thể thay đổi. Bấm **Phát lại & kiểm tương đương**. Dừng máy chủ rồi chạy lại đúng lệnh cuối để mở phiên mới. Đổi đối số DB thành `"$thu/cu.sqlite3"` để mở phiên cũ do mã trước D38 ghi.

Để tái hiện ca thiếu byte, tạo **tệp mới** từ SQLite hư cấu đã dừng ở bước trên. Các bảng nhật ký được giữ nguyên trong bản thử, bảng tài sản để trống. Mở Inspector trước, rồi đọc một tệp còn hiệu lực qua **Xem như Safeguard**.

```bash
python3 - "$thu/moi.sqlite3" "$thu/thieu.sqlite3" <<'PY'
import sqlite3, sys
from pathlib import Path
assert Path(sys.argv[1]).is_file() and not Path(sys.argv[2]).exists()
with sqlite3.connect(sys.argv[1]) as src, sqlite3.connect(sys.argv[2]) as dst:
    for line in src.iterdump():
        if not line.startswith('INSERT INTO "tep"'):
            dst.execute(line)
PY
python3 -m simulator.lab --port 0 --db "$thu/thieu.sqlite3"
```

**Giới hạn.** Nút đính kèm dùng đường chọn tệp của Chromium qua công cụ trình duyệt. Kéo thả và dán đã thử bằng sự kiện DOM với ảnh hư cấu rồi hủy bản nháp. Chưa thử chuột/clipboard thật của hệ điều hành, trình duyệt khác, phiên sát 200 MiB hoặc mất điện giữa giao dịch. Không đo chất lượng phát hiện ngoài bộ đã đăng ký. Đợt 2 và 3 nằm ngoài lần nghiệm thu này.
