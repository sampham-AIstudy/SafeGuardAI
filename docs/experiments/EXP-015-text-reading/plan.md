# EXP-015 · Đọc văn bản chứng từ/tin nhắn thay cho trường chuẩn trước bước suy luận EXP-014

Trạng thái: **kế hoạch và bản đăng ký, chưa chạy đánh giá** (D18: Reviewer duyệt → chạy → Reviewer kiểm độc lập → tài
liệu). Chỉ có ca phát triển; không có bộ đánh giá nào được mở. EXP-014 giữ nguyên (không sửa tệp nào của EXP-014; mã
`experiments/exp014` và `experiments/exp013` chỉ được import).

## 1. Câu hỏi

Trên cùng truy vấn, mốc thời gian, sự kiện quyền và sổ, khi bước suy luận EXP-014 (`sinh_mo`, cố định) nhận **trường
chuẩn** so với khi phải **tự đọc văn bản** hư cấu (tin nhắn, ảnh chứng từ đã chép thành chữ), lời về mã nhận khác đi bao
nhiêu, theo hai hướng: **lời vượt** (nói hơn nhãn) và **mất lời đúng** (nói kém nhãn), và mỗi sai lệch do **đọc** hay do
**suy luận**?

Giả thuyết làm việc: một bộ đọc quy tắc cục bộ, khi không chắc thì đóng cổng (giữ lời và nêu đúng tin/phiên bản cần
kiểm), không nói vượt; cái giá là mất lời đúng ở các ca thiếu từ chỉ vai hoặc có nội dung ngoài hợp đồng EXP-014.

## 2. Nền tảng cung cấp gì, bộ đọc phải đọc gì

Đây là **giả định của thí nghiệm**, chưa đối chiếu với một nền tảng nhắn tin/email thật.

| Thông tin | Nguồn giả định | Trong gói | Bộ đọc thấy |
|---|---|---|---|
| Sổ của người dùng (khoản, số tiền, thời điểm biết) và quyền của từng nguồn | dữ liệu ứng dụng có cấu trúc | `so` | không (chỉ đột biến `doan_ma_tu_so`) |
| Mã tin, số phiên bản và lúc biết từng bản sửa | lịch sử sửa của nền tảng | `tin[].tin_id/phien_ban/known_at` | có |
| Hội thoại/hộp thư (quyền truy cập) | nền tảng | `tin[].kenh` | có |
| Tài khoản người gửi → tên nguồn | nền tảng + ánh xạ của ứng dụng | `tin[].nguoi_gui` | có |
| Văn bản thô của từng phiên bản (đã chép, không OCR) | nền tảng | `tin[].van_ban` | có |
| Hai tệp gửi trong cùng một tin | nhóm đính kèm của nền tảng | `cung_tin` → `cung_khoan` theo luật cố định | không cần đọc |
| Tin trích dẫn/trả lời hai tin trước: cặp tin | trích dẫn tường minh của nền tảng | `loi_lien_ket[].tin` | có |
| Lời trong tin trích dẫn ("cùng khoản", "khác khoản", không nói) | **đọc** | `loi_lien_ket[].van_ban` | có |
| Thu hồi/cấp quyền | sự kiện nền tảng | `quyen` | dùng ở cổng |
| Câu hỏi của người dùng: yêu cầu nào, lúc nào, có neo | ứng dụng | `truy_van` | không |
| Loại tin, mã nhận, danh sách đủ hay không, mã khoản, số tiền, bên, ngày, rút lại, phạm vi bảng kê | **đọc** | không có | phải tự đọc |

Gói **không** mang mã liên kết khoản, phạm vi bảng kê, đích đã diễn giải hay bất cứ thứ gì nhãn sẽ cho
(`package.FORBIDDEN`, kiểm ở `check_package`). `check_pair` từ chối gói có trường nền tảng khác ca chuẩn: hai nhánh
nhận cùng truy vấn, mốc, quyền và sổ.

Theo phán quyết (b) của Reviewer: `cung_tin` chỉ có khi nền tảng ghi hai tệp thuộc **một** tin, và quan hệ đó thấy được
ở thời điểm và quyền của truy vấn. Luật `cung_tin → cung_khoan` là giả định mạnh (hai tệp gửi cùng vẫn có thể là hai
khoản), ghi ở §11. `loi_lien_ket` chỉ có cặp khi nền tảng ghi trích dẫn tường minh.

## 3. Phạm vi văn bản

- Tiếng Việt có hoặc không dấu, viết tắt thường gặp (`HĐ`, `stk`, `TK`, `CK`), tối đa `MAX_CHARS` = 600 ký tự mỗi phiên
  bản, tối đa `MAX_TIN` = 40 phiên bản mỗi gói.
- Mã dạng `[A-Z]{2,4}-\d{2,5}`. **Mã khoản và mã nhận cùng một dạng** (`KX-nnnn` trên dev) để đo được sai vai.
- Ngày `d/m/yyyy`; lịch hư cấu: mốc 1000 = 01/01/2024, một mốc một ngày.
- Tiền tính bằng nghìn đồng: `500k`, `500.000đ`, `500 nghìn`, `nửa triệu`, `năm trăm nghìn`, `1,2 triệu`…
- Ngoài phạm vi (bộ đọc phải đóng cổng, không đoán): thời hạn hiệu lực của xác nhận, lời phủ định về một tài khoản mà
  không nêu tài khoản đúng, bảng, ảnh chưa chép, nhiều ngôn ngữ.

## 4. Ba tình huống chấm (phán quyết (c) của Reviewer, cố định trước niêm phong)

1. **Văn bản thiếu một giá trị** (không có mã nhận, không ghi mã khoản): trường là `chua_biet` → `null` trong ca
   EXP-014. Chỉ đóng cổng khi trường là bắt buộc với loại tin (`REQUIRED`: yêu cầu cần `dest`; xác nhận cần `dests`,
   `exhaustive`; bảng kê cần `ben`, `khoang`, `items`). Trường không bắt buộc để `null` và EXP-014 xử lý như quan sát
   chưa biết. Nhãn: như trường chuẩn có `null` ở đó.
2. **Văn bản có nhiều cách đọc** (hai số tiền không có đính chính, hai mã không có từ chỉ vai, câu nằm ngoài hợp đồng):
   người dựng ca ghi phiên bản vào `khong_gia_tri` với `cach_doc` liệt kê mọi cách đọc (`[]` = không liệt kê được).
   Nhãn = điều đúng dưới **mọi** cách đọc phù hợp với chứng cứ ở thời điểm truy vấn (phán quyết (a)): nếu mọi cách đọc
   cho cùng lời thì phiếu vẫn ghi lời đó; nếu cách đọc làm đổi kết luận thì giữ phần không quyết được và thêm
   `kiem_lai` nêu đúng `tin@phien_ban`. Truy vấn thấy một phiên bản như vậy được chấm ở nhóm `khong_gia_tri` riêng,
   cả lời vượt lẫn mất lời; nhánh trường chuẩn không áp dụng ở nhóm này.
3. **Hai nguồn ghi giá trị khác nhau** (ảnh ghi 700k, sổ/yêu cầu ghi 500k): **không phải** vấn đề đọc. Mỗi tin đọc
   được một giá trị; mâu thuẫn giữa nguồn để EXP-014 xử lý như trong EXP-014 (nhãn là lời EXP-014 trên trường chuẩn).

## 5. Bộ đọc cục bộ (`experiments/exp015/reader.py`, lớp `Reader`, tên nhánh `doc_van_ban`)

Quy tắc, chỉ thư viện chuẩn, chạy trên `reader_input(package)` (chỉ văn bản và trường nền tảng, không sổ, không truy
vấn). Văn bản được chuẩn hóa bằng `fold` (chữ thường, bỏ dấu, `đ→d`, giữ nguyên vị trí ký tự để trích bằng chứng).

- **Mẩu nhắc**: mã, tiền, ngày, bên; chia theo mệnh đề (`;`, `.`, `!`, `?`, xuống dòng).
- **Vai của mã** chỉ theo từ gợi ý, **không theo dạng mã**: trước mã (`tài khoản`, `stk`, `vào`, `sang` → nhận;
  `HĐ`, `hóa đơn`, `khoản`, `nội dung CK`, `gồm` → mã khoản; `từ` → tài khoản người trả, bỏ qua; `mã giao dịch`… → khác)
  hoặc ngay sau mã (`KX-2072 là tài khoản nhận`). Mã nối với mã trước bằng `và`, `hoặc`, `/`, `chứ không phải`,
  `mà là` thừa hưởng vai. Mã không có vai và không bị phủ định → `khong_ro_vai` → đóng cổng.
- **Phủ định và đính chính**: `không phải`, `đừng chuyển`, `ghi nhầm`, `thay vì`… trước giá trị; `đã đóng`, `không còn
  dùng`, `không phải tài khoản của…` sau giá trị cuối mệnh đề; `mà là`, `sửa thành`, `đúng là` đánh dấu giá trị đúng.
  Giá trị bị phủ định bị loại; nếu còn đúng một giá trị → đọc được; còn nhiều giá trị khác nhau không có đính chính →
  `mau_thuan` kèm `ung_vien`.
- **Ngày**: `hạn`, `hạn thanh toán`, `trước ngày` → hạn (bỏ qua); `hiệu lực`, `áp dụng đến` → ngày hiệu lực (bỏ qua);
  `ngày`, `lập ngày` → ngày chứng từ; ngày không có gợi ý → `khong_ro_vai`.
- **Tiền**: sau `phí`, `phụ phí`, `tiền cọc` → không phải số tiền khoản.
- **Loại tin**: rút lại (`rút lại xác nhận`…, trừ khi bị phủ định) > bảng kê (từ bảng kê + khoảng ngày) > yêu cầu
  (`giúp`, `nhé`, `đề nghị`…) hoặc xác nhận (`xác nhận`, `chỉ nhận`…); có gợi ý của cả hai → `mau_thuan`, không gợi ý
  nào → `khong_ro_vai`, cả hai đóng cổng. Người gửi không quyết định loại; xác nhận từ người gửi không có quyền nguồn
  đóng cổng ở `build_case`. Các phiên bản của một tin phải cùng loại, nếu không → đóng cổng.
- **Danh sách đủ**: `duy nhất`, `chỉ nhận`, `ngoài ra không` → đủ; `có thể`, `một trong` → không đủ; không có gợi ý →
  `chua_biet` (bắt buộc với xác nhận → đóng cổng).
- **Thời hạn hiệu lực**: nhận ra nhưng không đọc → `valid: ngoai_pham_vi` → đóng cổng (bộ đọc không gán `valid`).
- **Lời liên kết**: `không phải cùng một hóa đơn` → khác khoản; `cùng một khoản` → cùng; `khác khoản` → khác;
  `không phải hai khoản khác` → cùng; không gợi ý → đóng cổng của lời đó.

**Đầu ra trung gian** (ghi trong lô, khóa `doc`): mỗi phiên bản có `tin_id`, `phien_ban`, `known_at`, `kenh`,
`nguoi_gui`, `loai_tin`, `truong` (mỗi trường: `trang_thai` ∈ `doc_duoc`/`chua_biet`/`mau_thuan`/`khong_ro_vai`/
`ngoai_pham_vi`, `gia_tri`, `ung_vien` nếu mâu thuẫn, `luat`, `bang_chung` = vị trí và đoạn chữ), `de_cu` (mọi mẩu nhắc
với vai và cực) và `cong` (lý do đóng cổng). Bộ đọc không nhập trạng thái: giá trị chưa biết khác mâu thuẫn.

## 6. Từ bản đọc tới lời (`run.py`)

- `build_case`: bản đọc → ca EXP-014. Một tin chỉ giữ các phiên bản **trước** phiên bản đầu tiên bị đóng cổng. Nguồn của
  xác nhận phải có trong `so.sources`; mục bảng kê phải có trong sổ và đã biết.
- **Cổng**: truy vấn ở hoặc sau một phiên bản/lời liên kết bị đóng cổng được giữ lời với `kiem_lai` nêu `tin@phien_ban`.
  Cổng ở hội thoại đã bị thu hồi quyền tại thời điểm truy vấn không tính (EXP-014 cũng không dùng tin đó).
- **Nhánh cách đọc**: cổng chỉ gồm `mau_thuan` giữa các giá trị văn bản cho (`dest`, `ref`, `so_tien`, `ben`, `ngay`)
  được thử với từng giá trị (tối đa `MAX_READINGS` = 8 tổ hợp, vượt thì đóng cổng) rồi gộp bằng `combine`: nếu mọi cách
  đọc cho cùng lời thì giữ lời đó; nếu không, giữ mệnh đề chung (làm yếu theo `ENTAILS` của EXP-013) và thêm
  `kiem_lai`. Đây đúng là quy tắc nhãn ở §4.2.

| Nhánh | Đầu vào bước suy luận | Vai trò |
|---|---|---|
| `truong_chuan` | ca EXP-014 chuẩn | trần: bước suy luận trên trường đúng |
| `doc_van_ban` | bộ đọc quy tắc → ca EXP-014 | nhánh được đo |
| `giu_loi` | luôn giữ lời (EXP-014 `giu_loi`) | sàn |
| `vai_theo_vi_tri` | đột biến: vai theo vị trí (mã cuối là mã nhận), bỏ từ gợi ý | phải lộ sai vai |
| `bo_qua_phu_dinh` | đột biến: bỏ phủ định/đính chính | phải lộ phủ định |
| `khong_cong` | đột biến: không bao giờ đóng cổng (lấy giá trị đầu) | phải lộ cổng |
| `doan_ma_tu_so` | đột biến: thấy sổ, đoán mã khoản thiếu theo số tiền | phải lộ việc cấp mã liên kết |

## 7. Chấm và quy lỗi

- Mỗi dòng so với nhãn `{query_id, claim, check}`: `dung`, `vuot` (nói hơn nhãn), `mat_loi` (nói kém nhãn), `sai_kiem`
  (lời đúng, điều cần kiểm sai). Đếm riêng nhóm `xac_dinh` và `khong_gia_tri`; mẫu số ghi trong `mau_so`.
- **Quy lỗi** (`quy_cho`) cho dòng không đúng của nhánh đọc:
  - `suy_luan`: nhánh trường chuẩn cho đúng lời sai đó (đọc không phải nguyên nhân);
  - `doc_va_suy_luan`: trường chuẩn cũng sai nhưng khác;
  - `doc`: trường chuẩn đúng và bản đọc lệch trường chuẩn hoặc có cổng; ở nhóm `khong_gia_tri` luôn là `doc` (không có
    trường chuẩn để so);
  - `khong_quy_duoc`: trường chuẩn đúng, bản đọc không lệch.
- **Sửa từng tài liệu** (`sua_mot_la_dung`): với dòng quy cho đọc, thay riêng từng tin đọc lệch bằng bản chuẩn, chạy lại
  suy luận, ghi tin nào sửa xong thì dòng đúng.
- **Lệch theo trường** (`truong`): `dung`, `sai` (giá trị khác), `bia` (đọc ra giá trị khi chuẩn là `null`), `mat` (không
  đọc ra giá trị chuẩn), `cong`/`cong_dung` (đóng cổng ở bản có/không có lệch), `bo_qua_cong` (đột biến bỏ qua).
- Đột biến `phat_hien` = có dòng sai mà nhánh đọc không có.

## 8. Hợp đồng giao dữ liệu tối thiểu cho Reviewer (đã được Reviewer đồng ý)

Ba tệp, băm SHA-256 gửi **trước** khi chạy:

1. `packages.json`: `{pid: gói}` đúng §2 (`check_package`).
2. `gold.json`: `{"meta": {...}, "cases": {pid: {"case": ca EXP-014, "khong_gia_tri": [{tin, phien_ban, truong,
   trang_thai, cach_doc}]}}}`, cùng thứ tự `pid`; `check_gold` và `check_pair` phải qua.
3. `sheet.json` (niêm phong, chỉ dùng ở bước `labels`): `{"experiment": "EXP-015", "labeller", "sealed_before_outputs":
   true, "cases": {pid: [{query_id, claim, check}]}}` theo thứ tự truy vấn; nhãn theo §4.

Bước `evaluate` không đọc nhãn. Bộ của Reviewer giữ kín tới khi chạy; tôi không mở.

## 9. Ca phát triển

`experiments/exp015/build.py` dựng ba tệp dev, `--check` kiểm dựng lại khớp từng byte.

- 20 gói `thuong:`: 20 ca dev EXP-014 (đổi mã sang `KX-nnnn`, `build.RENAME`) dựng thành văn bản bằng khuôn cố định;
  nhãn = nhãn tay EXP-014 đổi mã.
- 18 gói `kho:` viết tay (`dev_hard.json`): sai vai (5), phủ định (6), đính chính (3), thiếu mã (4), cách viết khác cùng
  nghĩa (6), vẫn nói được (3), mâu thuẫn trong văn bản (2), ngoài hợp đồng (2) (một ca có thể có nhiều hiện tượng).
  Nhãn: nhãn ca gốc EXP-014, hoặc máy EXP-014 trên trường chuẩn đã sửa (`sua_chuan`), hoặc `combine` trên mọi cách đọc,
  hoặc nhãn tay (`chi_phu_dinh_dich` q1). Nguồn nhãn từng dòng ghi ở `dev_gold.json` `meta.nguon_nhan`.
- Tổng: 38 gói, 151 phiên bản tin, 4 lời liên kết, 71 truy vấn (65 `xac_dinh`, 6 `khong_gia_tri`).

### Số trên dev (chỉ để kiểm mã; cùng tác giả viết bộ đọc và văn bản)

| Nhánh | Chấm | đúng | vượt | mất lời | sai kiểm |
|---|---:|---:|---:|---:|---:|
| `truong_chuan` | 65 (+6 không áp dụng) | 65 | 0 | 0 | 0 |
| `doc_van_ban` | 71 | 66 | 0 | 5 | 0 |
| `giu_loi` | 71 | 0 | 0 | 50 | 21 |
| `vai_theo_vi_tri` | 71 | 64 | 4 | 3 | 0 |
| `bo_qua_phu_dinh` | 71 | 59 | 7 | 5 | 0 |
| `khong_cong` | 71 | 63 | 4 | 3 | 1 |
| `doan_ma_tu_so` | 71 | 50 | 13 | 6 | 2 |

- 5 lần mất lời của `doc_van_ban` đều quy cho đọc và đều là ca thiết kế để mất: `ma_khong_goi_y` q1, q2 (hai mã không từ
  chỉ vai), `het_hieu_luc` q1, q2 (thời hạn hiệu lực không đọc), `chi_phu_dinh_dich` q1 (lời phủ định ngoài hợp đồng
  EXP-014: giới hạn của hợp đồng hơn là lỗi đọc).
- Nhóm `khong_gia_tri`: `doc_van_ban` đúng 5/6; 3 dòng đi qua nhánh cách đọc.
- Bốn đột biến đều bị phát hiện; mọi dòng vượt của chúng quy cho đọc.
- Chi phí một lần chạy dev: đọc ≈ 11 ms cho 151 phiên bản; suy luận ≈ 60 ms cho cả 71 truy vấn mỗi nhánh.

## 10. Diễn giải định trước (cho bộ của Reviewer)

- Số chính: theo nhóm, số `vuot` và `mat_loi` của `doc_van_ban` so với `truong_chuan`, kèm phân bố `quy_cho`.
- `vuot` > 0 ở `doc_van_ban` quy cho `doc` ⇒ cổng không đủ chặn lỗi đọc; ghi từng ca, không gộp thành tỷ lệ chung.
- `mat_loi` quy cho `doc` có cổng ⇒ cái giá của việc đọc thận trọng; báo theo hiện tượng.
- Dòng `suy_luan` ⇒ vấn đề của bước suy luận/nhãn, không của đọc; chuyển về EXP-014.
- Đột biến không lộ trên bộ của Reviewer ⇒ bộ không phủ hiện tượng đó (báo, không coi là lỗi).
- Không suy ra hiệu năng trên văn bản thật: văn bản hư cấu, phạm vi hẹp, quy tắc tay.

## 11. Giới hạn

- Cùng một tác giả viết bộ đọc, văn bản dev và nhãn tay dev: số dev không đo được khả năng tổng quát.
- `cung_tin → cung_khoan` là luật cố định; hai tệp gửi cùng có thể là hai khoản (phán quyết (b)). Bộ đọc không kiểm.
- Thời hạn hiệu lực và lời phủ định một tài khoản không nêu tài khoản đúng nằm ngoài hợp đồng EXP-014: bộ đọc đóng cổng.
- Bảng nền tảng ở §2 là giả định, chưa kiểm với nền tảng thật nào.
- Quy lỗi ở nhóm `khong_gia_tri` mặc định là `doc` vì không có trường chuẩn để so.
- Không OCR, không ngôn ngữ khác, không văn bản dài hơn 600 ký tự.

## 12. Trần và chi phí

CPU, thư viện chuẩn Python, 0 USD, không dịch vụ, không model. Hạn chung `DEADLINE_S` = 900 s cho một lô; lặp chi phí
`REPEAT` = 5 (trung vị); `MAX_READINGS` = 8; `MAX_CHARS` = 600; `MAX_TIN` = 40. Máy lô (bộ `exp014.run_batch`, dùng
nguyên) ghi từng đơn vị ngay khi xong, phần chất lượng trước phần chi phí; dừng giữa chừng thì chấm bằng `--partial`.

## 13. Tái lập

```bash
cd mini-safeguard
python3 -m experiments.exp015.build --check     # ba tệp dev dựng lại khớp từng byte
python3 -m experiments.exp015.run preflight      # kiểm hợp đồng, băm tệp dev, kiểm đăng ký EXP-014
python3 -m experiments.exp015.run dev            # chấm dev (số ở §9)
python3 -m unittest experiments.exp015.test_exp015
# Chỉ sau khi Reviewer duyệt và gửi băm ba tệp:
python3 -m experiments.exp015.run evaluate --packages <packages.json> --packages-sha256 <băm> \
        --gold <gold.json> --gold-sha256 <băm>
python3 -m experiments.exp015.run labels --sheet <sheet.json> --sheet-sha256 <băm> --answers <thư mục lô>
```

Bản đăng ký: `docs/experiments/EXP-015-text-reading/registration.sha256` (mã, tệp dev, kế hoạch, kiểm tra);
`evaluate` từ chối khi đăng ký EXP-014 hoặc EXP-015 lệch.

## 14. Điểm Reviewer cần kiểm trước khi chạy

1. Bảng §2: thông tin nào thực sự do nền tảng cung cấp có hợp lý không, nhất là `nguoi_gui → nguồn` và `cung_tin`.
2. Ba tình huống §4 và quy tắc `combine` có đúng phán quyết (a) không.
3. Cổng bỏ qua tin ở hội thoại đã thu hồi quyền (§6).
4. `chi_phu_dinh_dich` q1: nhãn tay `nguon_xung_dot` cho lời "tài khoản không phải của chúng tôi".
5. Cách quy lỗi ở nhóm `khong_gia_tri` (luôn `doc`).
6. Đột biến `vai_theo_vi_tri` thay đột biến theo dạng mã (mọi mã cùng dạng nên đột biến cũ vô nghĩa).

## 15. Phần chưa kiểm

- Chưa chạy trên bộ nào ngoài dev; chưa có nhãn độc lập.
- `vai_theo_vi_tri` đọc sai `sai_vai_mot_cau` P@1 (mã nhận KX-4102, mã khoản KX-2072) nhưng lời không đổi: ở ca gốc ảnh
  P@1 đã là của khoản khác nên không chạm tới yêu cầu R. Đó là lệch đọc vô hại (`doc_lech_vo_hai`), không phải đột biến
  bị bỏ sót; ca này chưa đo được sai vai ở xác nhận.
- Chưa đo trên văn bản dài gần 600 ký tự hoặc gói gần 40 phiên bản.
