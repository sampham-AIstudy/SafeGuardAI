# Tự kiểm bản sửa lỗi gửi lại tệp trùng băm (`ff6630b` → `2aef998`)

**Lỗi chặn trong [tái kiểm D18 tại `597bdcc`](../d18-597bdcc/README.md) đã được sửa ở `2aef998`.** Khi gửi lại một tệp mà kho đang giữ byte hỏng hoặc thiếu dưới cùng khóa băm, bản sửa kiểm dòng tài sản và phục hồi nó trong cùng giao dịch với tin. Nếu giao dịch lỗi, toàn bộ giao dịch rollback và máy chủ không báo gửi thành công. Kịch bản tái hiện cho 7 ca lỗi trên `ff6630b` và 0 ca lỗi trên `2aef998`. Đây là tự kiểm của người sửa, chưa phải kiểm độc lập. Dữ liệu đều hư cấu, máy chủ chỉ nghe trên loopback.

- Bản mã đã kiểm: `2aef998`, trên nền `ff6630b`. Commit sửa `simulator/lab/session.py`, `layers.py`, `server.py` và `static/common.js`, và thêm `simulator/lab/test_d18_gui_lai.py`. Không sửa V1, tệp đăng ký EXP-017, `test_lab.py`, `test_d18_dot1.py` hay báo cáo cũ.
- Môi trường: Linux (WSL2), Python 3.14.4, Node v24.23.0, Chromium nhúng của OpenBot.

## Nguyên nhân và cách sửa

- **Nguyên nhân thứ nhất.** Tại `ff6630b`, phiên ghi tài sản bằng `INSERT OR IGNORE`. Khi khóa băm đã có, byte vừa tải lên bị bỏ qua dù dòng hiện có đã hỏng. Tin vẫn được ghi, rồi trỏ tới byte hỏng.
- **Nguyên nhân thứ hai.** Trạng thái byte nằm riêng trong từng phiên. Một phiên khác dùng chung kho đã ghi lại byte, nhưng phiên này vẫn báo thiếu hoặc hỏng.

Cách sửa, ở [`Session._store_blob`](../../../simulator/lab/session.py) và `Session.byte_problems`:

1. Trong giao dịch ghi tin, dòng cùng băm được kiểm. Dòng lành giữ nguyên, không ghi lại, nên vẫn khử trùng theo băm. Dòng thiếu thì được thêm. Dòng hỏng (băm hoặc cỡ lệch) được phục hồi bằng byte vừa tải lên; byte này băm ra đúng khóa.
2. Sau khi ghi, dòng được đọc lại để kiểm. Nếu không bảo đảm được byte đúng, giao dịch rollback cả tin lẫn phần phục hồi, và máy chủ trả `500 tep_khong_luu_duoc`. Một lỗi khác trong giao dịch, ví dụ khi ghi thao tác, cũng rollback như vậy.
3. Cửa sổ chat báo “Máy chủ không lưu được đúng byte tệp; tin chưa được gửi” và giữ nguyên chữ cùng tệp trong khung soạn.
4. Kho có một bộ đếm lần ghi byte. Mỗi phiên dùng chung kho, khi thấy bộ đếm đổi, băm lại các tài sản nó đang ghi là thiếu hoặc hỏng. Inspector (`byte`, lớp tồn tại) và chat (`byte_loi`) vì vậy cập nhật ở lần thăm dò kế tiếp, không cần mở tệp.

## Kết quả tái hiện

[`tai_hien.py`](tai_hien.py) chạy trên cây mã ở thư mục hiện hành. Kịch bản dựng máy chủ Lab thật với kho SQLite tạm, rồi gửi PDF mẫu 717 B qua đúng đường gửi HTTP (base64) của cửa sổ chat. Lần gửi đầu, Lan đặt quyền để Safeguard không được đọc tệp.

- Trước khi gửi lại, dòng tài sản ở một trong bốn tình trạng:
  - `dung`: byte đúng (đối chứng);
  - `hong`: byte bị ghi đè bằng 10 B khi máy chủ dừng;
  - `thieu`: dòng bị xóa khi máy chủ dừng;
  - `hong_giua_phien`: byte bị ghi đè bằng một kết nối SQLite khác khi máy chủ đang chạy, không khởi động lại.
- Minh gửi lại đúng PDF từ phiên cũ (`phien_cu`) hoặc từ một phiên mới dùng chung kho (`phien_moi`).
- Phần rollback cấy lỗi vào giao dịch, theo hai cách: ghi thao tác lỗi, hoặc câu ghi byte không có tác dụng.

Kết quả thô nằm ở [`ket-qua-ff6630b.json`](ket-qua-ff6630b.json) và [`ket-qua-2aef998.json`](ket-qua-2aef998.json).

| Ca | `ff6630b` | `2aef998` |
|---|---|---|
| `dung` × cũ/mới | Đạt: một dòng lành, không ghi lại | Đạt, như cũ |
| `hong` × cũ/mới | Gửi trả 200 nhưng kho còn 10 B; tin cũ và mới mở ra `500 tep_hong`; Inspector báo hỏng; phát lại lệch nhóm byte | Kho có 717 B đúng băm; vai kia mở được cả hai tin (200, sha256 khớp); Inspector và chat hết báo lỗi khi chưa ai mở; phát lại khớp |
| `thieu` × phiên cũ | Đạt (byte được thêm) | Đạt |
| `thieu` × phiên mới | Byte đã có lại nhưng Inspector và chat của phiên cũ vẫn báo “thiếu” | Phiên cũ hết báo lỗi ngay |
| `hong_giua_phien` × cũ/mới | Lần mở đầu trả `tep_hong`; gửi lại không phục hồi | Lần mở đầu trả `tep_hong` và Inspector chuyển sang báo hỏng; gửi lại thì phục hồi, cả hai tin mở được |
| Rollback, ghi thao tác lỗi | 500, không có tin. Gửi lại cùng mã yêu cầu thì 200 nhưng byte vẫn hỏng | 500, không có tin, dòng hỏng giữ nguyên. Gửi lại cùng mã yêu cầu thì 200 và byte được phục hồi |
| Rollback, ghi byte mất | Trả 200 và thêm tin trỏ tới byte hỏng | `500 tep_khong_luu_duoc`, không có tin, dòng hỏng giữ nguyên; gửi lại sau đó thì được |
| **Số ca lỗi** | **7** | **0** |

Mỗi ca còn kiểm thêm, và cả hai cây cho cùng kết quả ở các mục này:

- Safeguard mở tệp của tin cũ: vẫn `403 khong_co_quyen`.
- Hạn mức: gửi lại trong phiên cũ không tính thêm; phiên mới tính 717 B một lần.
- Gửi lại cùng mã yêu cầu trả cùng tin, không thêm tin.
- Phiên định dạng cũ (chỉ chữ) trong cùng kho vẫn phát lại khớp.
- Sau khi mở lại máy chủ, các phiên khôi phục khớp (`khop`, `chieu_khop`, `tep.khop`).

Kịch bản [`kiem_gui_lai.py`](../d18-597bdcc/kiem_gui_lai.py) của Reviewer, chạy trên `2aef998`, ra [`kiem_gui_lai-2aef998.json`](kiem_gui_lai-2aef998.json):

- Biến thể hỏng: kho có 717 B đúng băm. Tin cũ và tin mới mở được qua vai kia với sha256 khớp. Phát lại phiên cũ khớp. Phiên mới cùng kho ghi `byte: du`, và điều đó đúng vì kho đã được phục hồi.
- Biến thể thiếu: kết quả giống mục `doi_chung_gui_lai` của Reviewer.

## Hồi quy

[`test_d18_gui_lai.py`](../../../simulator/lab/test_d18_gui_lai.py) gồm 3 kiểm thử, đều qua HTTP:

- 6 ca gửi lại: ba tình trạng (hỏng, thiếu, hỏng giữa phiên) × hai nơi gửi (phiên cũ, phiên mới). Các ca kiểm quyền, hạn mức, khử trùng, phát lại, mở lại máy chủ và phiên định dạng cũ.
- 2 ca rollback.
- Từ chối byte tải lên không khớp băm.

Trên cây `ff6630b`, cùng tệp kiểm thử cho `FAILED (failures=8, errors=1)`, đầu ra ở [`hoi-quy-tren-ff6630b.txt`](hoi-quy-tren-ff6630b.txt). Ca `thieu` × phiên cũ trên cây cũ chỉ hỏng ở bộ đếm ghi byte (bộ đếm này chưa có); hành vi của ca đó vốn đã đúng.

Trên bản giải nén sạch của `2aef998` (`git archive`):

```
$ sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256 | grep -c ': OK$'
22
$ GIT_DIR=<kho>/.git GIT_WORK_TREE=$PWD python3 -m unittest simulator.lab.test_lab simulator.lab.test_media simulator.lab.test_d18_dot1 simulator.lab.test_d18_gui_lai simulator.messaging.test_messaging experiments.integrated.test_integrated experiments.exp017.test_exp017 experiments.exp001.test_exp001 experiments.exp003.test_exp003 experiments.exp005.test_exp005
Ran 142 tests in 21.396s
OK
```

Có 142 kiểm thử, không có `skipped`: 139 kiểm thử cũ không đổi và 3 kiểm thử mới. Lệnh `node --check` qua 7/7 tệp JavaScript của Lab.

## Chromium (thao tác tay trên giao diện thật)

Máy chủ chạy cây làm việc trùng nội dung với `2aef998`, trên kho tạm. Tệp được chọn qua hộp chọn tệp của Chromium (giao thức điều khiển trình duyệt), rồi gửi bằng Enter.

| Ảnh | Thấy |
|---|---|
| [lan-sau-gui-lai.png](lan-sau-gui-lai.png) | Ca của Reviewer. Kho giữ 10 B hỏng, máy chủ được mở lại, Minh gửi lại PDF 717 B. Trong cửa sổ Lan, cả tin cũ và tin mới hiện thẻ PDF bình thường. Mở hai tệp từ trang đều được 200, 717 B, sha256 `5667bb7d…4131`. |
| [inspector-phien-cu-truoc.png](inspector-phien-cu-truoc.png) | Phục hồi giữa phiên. Byte bị ghi đè khi máy chủ đang chạy, và lần mở đầu tiên trả 500. Inspector của phiên cũ báo “1 tài sản hỏng”, lớp tồn tại ghi “mô tả còn, byte hỏng”. |
| [inspector-phien-cu-sau-phien-moi-gui.png](inspector-phien-cu-sau-phien-moi-gui.png) | Cùng tab Inspector, không tải lại (trang đã mở 26 giây, trước lần gửi). Minh gửi PDF ở một phiên mới dùng chung kho. Thông báo đỏ biến mất, `f1` trở về “tồn tại”. Tệp của cả ba tin mở được (200). |
| [minh-giao-dich-loi.png](minh-giao-dich-loi.png) | Máy chủ thử [`may_chu_loi.py`](may_chu_loi.py) bỏ qua mọi câu `UPDATE tep`, chạy trên bản sao kho có byte hỏng. Gửi lại nhận `POST 500`. Cửa sổ hiện “Không thực hiện được: Máy chủ không lưu được đúng byte tệp; tin chưa được gửi”. Chữ và tệp còn trong khung soạn, không có tin mới. |

## Tái lập

Chạy từ gốc kho:

```bash
E=$PWD/evaluation/messaging/d18-597bdcc-sua
for c in ff6630b 2aef998; do
  d=$(mktemp -d); git archive $c | tar -x -C $d
  (cd $d && python3 $E/tai_hien.py --nhan $c --out /tmp/ket-qua-$c.json > /dev/null)
done
# ca_loi: 7 mục trên ff6630b, [] trên 2aef998; trùng ket-qua-*.json trong thư mục này
python3 -c "import json,sys; [print(f, json.load(open(f))['ca_loi']) for f in sys.argv[1:]]" /tmp/ket-qua-ff6630b.json /tmp/ket-qua-2aef998.json
```

- Hồi quy: chạy lệnh ở mục Hồi quy. Muốn thấy hồi quy bắt được lỗi, chép `simulator/lab/test_d18_gui_lai.py` vào cây `ff6630b` rồi chạy `python3 -m unittest simulator.lab.test_d18_gui_lai`.
- Kịch bản của Reviewer: từ gốc cây `2aef998`, chạy `python3 <kho>/evaluation/messaging/d18-597bdcc/kiem_gui_lai.py`.
- Giao diện lỗi: từ gốc cây mã, chạy `python3 -I <kho>/evaluation/messaging/d18-597bdcc-sua/may_chu_loi.py <cổng> <bản sao SQLite có byte hỏng>`, rồi gửi lại PDF từ cửa sổ chat.

## Giới hạn

- Đây là tự kiểm của người sửa, chưa có kiểm độc lập.
- Mới thử giao diện trên Chromium. Chưa thử kéo thả hay clipboard thật của hệ điều hành, phiên sát 200 MiB, hay mất điện giữa giao dịch.
- Byte bị sửa từ bên ngoài Lab khi máy chủ đang chạy chỉ được phát hiện ở lần mở tệp đầu tiên hoặc khi mở lại phiên; Lab không quét kho liên tục. Mọi lần Lab tự ghi byte đều được kiểm trong giao dịch.
- Bộ đếm lần ghi byte chỉ có trong một tiến trình máy chủ. Hai tiến trình Lab mở cùng một tệp SQLite sẽ không báo cho nhau.
- Khi gửi một tệp đã có trong kho, máy chủ băm lại dòng hiện có (tối đa 10 MB) trong giao dịch. Chưa đo độ trễ thêm ở cỡ tệp lớn.
