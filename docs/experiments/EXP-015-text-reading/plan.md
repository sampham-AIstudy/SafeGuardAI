# EXP-015 · Đọc văn bản chứng từ/tin nhắn thay cho trường chuẩn trước bước suy luận EXP-014

Trạng thái: **kế hoạch và bản đăng ký đã sửa theo D18 trên 2760a49, theo tái duyệt D18 trên 6b8be9e và theo tái
duyệt hẹp trên 6f9c575 và 3970bf3, chưa chạy đánh giá** (D18: Reviewer tái duyệt → chạy → Reviewer kiểm độc lập →
tài liệu). Thay đổi so với 2760a49 ở §16, so với 6b8be9e ở §17, so với 6f9c575 ở §18, so với 3970bf3 ở §19. Chỉ có ca phát triển; không có bộ đánh giá nào được mở. EXP-014 giữ nguyên (không sửa tệp nào của EXP-014; mã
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
| Hai tệp gửi trong cùng một tin | nhóm đính kèm của nền tảng | `cung_tin`: chỉ siêu dữ liệu vận chuyển, **không** thành quan hệ cùng khoản | không dùng |
| Tin trích dẫn/trả lời hai tin trước: cặp tin | trích dẫn tường minh của nền tảng | `loi_lien_ket[].tin` | có |
| Lời trong tin trích dẫn ("cùng khoản", "khác khoản", không nói) | **đọc** | `loi_lien_ket[].van_ban` | có |
| Thu hồi/cấp quyền | sự kiện nền tảng | `quyen` | dùng ở cổng |
| Câu hỏi của người dùng: yêu cầu nào, lúc nào, có neo | ứng dụng | `truy_van` | không |
| Loại tin, mã nhận, danh sách đủ hay không, mã khoản, số tiền, bên, ngày, rút lại, phạm vi bảng kê | **đọc** | không có | phải tự đọc |

Gói **không** mang mã liên kết khoản, phạm vi bảng kê, đích đã diễn giải hay bất cứ thứ gì nhãn sẽ cho
(`package.FORBIDDEN`, kiểm ở `check_package`). `check_pair` từ chối gói có trường nền tảng khác ca chuẩn: hai nhánh
nhận cùng truy vấn, mốc, quyền và sổ.

`cung_tin` chỉ có khi nền tảng ghi hai tệp thuộc **một** tin (mọi tệp trong nhóm phải cùng hội thoại với nhóm,
`check_package`), thấy được theo mốc và quyền của truy vấn. Đó là siêu dữ liệu vận chuyển: gửi chung **không** nói hai
tệp cùng một khoản (D18). Không bước nào biến `cung_tin` thành liên kết: `build_case` bỏ qua nó, `check_pair` không đòi
liên kết chuẩn nào khớp với nó. Căn cứ duy nhất để ghép khoản là lời nói ra (`loi_lien_ket`): mỗi liên kết của ca chuẩn
(`cung_khoan` hay `khac_khoan`) phải có đúng một lời trong gói (`check_pair`, "links with no stated text"), và trình dựng
dev viết mọi liên kết thành lời (`build.render`, "thuộc cùng một hóa đơn"). `loi_lien_ket` chỉ có cặp khi nền tảng ghi
trích dẫn tường minh.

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
   cho cùng lời thì phiếu vẫn ghi lời đó (kể cả khi số cách đọc vượt trần của máy, §6); nếu cách đọc làm đổi kết luận thì
   giữ phần không quyết được và thêm `kiem_lai` nêu đúng `tin@phien_ban`. Một truy vấn thuộc nhóm `khong_gia_tri` khi
   phiên bản được chú thích **nằm trong phạm vi bằng chứng của truy vấn** (§6: đã biết, hội thoại chưa thu hồi, đúng
   phiên bản hiện hành hoặc mọi phiên bản của yêu cầu khi không neo), không chỉ khi đã đến. Nhóm này được chấm riêng, cả
   lời vượt lẫn mất lời; nhánh trường chuẩn không áp dụng ở nhóm này.
3. **Hai nguồn ghi giá trị khác nhau** (ảnh ghi 700k, sổ/yêu cầu ghi 500k): **không phải** vấn đề đọc. Mỗi tin đọc
   được một giá trị; mâu thuẫn giữa nguồn để EXP-014 xử lý như trong EXP-014 (nhãn là lời EXP-014 trên trường chuẩn).

## 5. Bộ đọc cục bộ (`experiments/exp015/reader.py`, lớp `Reader`, tên nhánh `doc_van_ban`)

Quy tắc, chỉ thư viện chuẩn, chạy trên `reader_input(ảnh chụp của truy vấn)` (chỉ văn bản và trường nền tảng của
các tin trong ảnh chụp §6, không sổ, không truy vấn). Văn bản được chuẩn hóa bằng `fold` (chữ thường, bỏ dấu, `đ→d`, giữ nguyên vị trí ký tự để trích bằng chứng).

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
  đóng cổng ở `build_case`. Các phiên bản trong phạm vi của một tin phải cùng loại, nếu không → đóng cổng.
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

- **Ảnh chụp theo truy vấn** (`package.snapshot`, `package.case_snapshot`, D18): trước mọi bước đọc, dựng ca, suy luận
  và phân nhóm mẫu số, mỗi truy vấn nhận một ảnh chụp riêng: các phiên bản tin đã biết tại mốc hỏi, ở hội thoại chưa bị
  thu hồi (yêu cầu được hỏi luôn được giữ: EXP-014 quyết điều yêu cầu bị thu hồi được nói), lời liên kết và nhóm đính
  kèm đã biết và còn quyền, sự kiện quyền đã biết, và chỉ truy vấn đó. **Phạm vi** (`scope_of`): với yêu cầu được hỏi,
  mọi phiên bản đã biết (hoặc chỉ bản hiện hành nếu neo, như `scope_versions` của EXP-014); với tin khác, chỉ bản hiện
  hành. Bản biết sau mốc không tồn tại; bản đã bị thay bởi bản mới hơn thì ra khỏi phạm vi. Sổ đi nguyên (EXP-014 tự
  áp `known_at` cho từng khoản). Cùng một phạm vi dùng cho nhánh đọc, nhánh trường chuẩn (`case_snapshot`), nhãn dev
  (`build`), nhóm mẫu số (`undetermined`), lệch đọc và can thiệp.
- `build_case(snap, scope, reading)`: bản đọc của ảnh chụp → ca EXP-014 chỉ gồm phiên bản trong phạm vi. Loại tin lấy
  từ các phiên bản trong phạm vi (bản rút lại không cho loại: khi đó dùng bản đọc được gần nhất trước nó); bất đồng →
  `loai_tin:khong_thong_nhat`. Nguồn của xác nhận phải có trong `so.sources`; mục bảng kê phải có trong sổ và đã biết.
  `cung_tin` không được dùng; liên kết chỉ từ lời đã đọc.
- **Cổng**: một phiên bản hay lời liên kết **trong phạm vi** bị đóng cổng → giữ lời với `kiem_lai` nêu `tin@phien_ban`
  (hay mã lời liên kết). Bản đã được đính chính (bản mới hơn trong phạm vi) không còn chặn; bản ở hội thoại đã thu hồi
  không vào ảnh chụp.
- **Nhánh cách đọc**: cổng chỉ gồm `mau_thuan` giữa các giá trị văn bản cho (`dest`, `ref`, `so_tien`, `ben`, `ngay`)
  được thử với từng giá trị rồi gộp bằng `combine`: nếu mọi cách đọc cho cùng lời thì giữ lời đó; nếu không, giữ mệnh
  đề chung (làm yếu theo `ENTAILS` của EXP-013) và thêm `kiem_lai`. Đây đúng là quy tắc nhãn ở §4.2. **Trần**:
  `count_readings` nhân số ứng viên và dừng ngay khi tích vượt `MAX_READINGS` = 8, **trước** khi dựng tổ hợp nào; vượt
  trần thì cổng đóng và dòng mang `het_ngan_sach` `{so_cach_doc_it_nhat, tran}`. Nhãn không theo trần (§4.2), nên mất
  lời do trần được báo riêng (§7).
- Nhánh `truong_chuan` chạy EXP-014 trên `case_snapshot`; mỗi dòng ghi `anh_chup_khac` = lời trên ảnh chụp khác lời
  trên cả ca. Trên dev: 0/73.

| Nhánh | Đầu vào bước suy luận | Vai trò |
|---|---|---|
| `truong_chuan` | ảnh chụp của ca EXP-014 chuẩn | trần: bước suy luận trên trường đúng |
| `doc_van_ban` | ảnh chụp văn bản → bộ đọc quy tắc → ca EXP-014 | nhánh được đo |
| `giu_loi` | luôn giữ lời (EXP-014 `giu_loi`) | sàn |
| `vai_theo_vi_tri` | đột biến: vai theo vị trí (mã cuối là mã nhận), bỏ từ gợi ý | phải lộ sai vai |
| `bo_qua_phu_dinh` | đột biến: bỏ phủ định/đính chính | phải lộ phủ định |
| `khong_cong` | đột biến: không bao giờ đóng cổng (lấy giá trị đầu) | phải lộ cổng |
| `doan_ma_tu_so` | đột biến: thấy sổ, đoán mã khoản thiếu theo số tiền | phải lộ việc cấp mã liên kết |

## 7. Chấm và quy lỗi

- Mỗi dòng so với nhãn `{query_id, claim, check}`: `dung`, `vuot` (nói hơn nhãn), `mat_loi` (nói kém nhãn), `sai_kiem`
  (lời đúng, điều cần kiểm sai), `khong_hop_le` (§8: dòng không qua khóa ảnh chụp, không bao giờ tính là đúng, ghi lý
  do). Đếm riêng nhóm `xac_dinh` và `khong_gia_tri`; mẫu số ghi trong `mau_so`.
- **Quy lỗi** (`quy_cho`) cho dòng không đúng của nhánh đọc, chỉ từ đầu ra đã lưu, không suy luận lúc chấm:
  - **Dòng chạm trần** (`het_ngan_sach`): chạm trần chưa phải bằng chứng trần gây lỗi. Đơn vị can thiệp chạy lại
    truy vấn không trần (khi ≤ `MAX_READINGS_CHECK` = 64 cách đọc). `bo_tran` ∈ `phuc_hoi` (lượt bỏ trần đúng →
    `quy_cho` = `tran_cach_doc`), `van_sai` (bỏ trần vẫn sai → quy lỗi tiếp như mọi dòng khác, theo các mục dưới),
    `thieu` (không có đơn vị can thiệp: `thieu_can_thiep`; hoặc quá 64 cách đọc: `bo_tran_qua_gioi_han_kiem`) hoặc
    `khong_dung_duoc` (kết quả bỏ trần không qua cổng đầu ra: `bo_tran_khong_dung_duoc`, `bo_tran_la_dung` = `null`).
    Khi `bo_tran` là `thieu` hay `khong_dung_duoc`, bằng chứng duy nhất còn dùng được là phép thay: trường chuẩn đúng và
    một phép thay hợp lệ làm dòng đúng → `thay_mot_tai_lieu`; không thì `chua_quy_duoc` với lý do `bo_tran_…` ở trên
    (không đi tiếp xuống `suy_luan` hay `thay_toan_bo`). Khi cả lượt bỏ trần và một phép thay đều hợp lệ và đúng, ưu
    tiên đã đăng ký giữ nguyên: `tran_cach_doc`, và `sua_mot_la_dung` vẫn ghi phép thay đúng. Bộ đếm: `het_ngan_sach` (mọi dòng chạm
    trần), `tran` = `{phuc_hoi, van_sai, thieu, khong_dung_duoc}` (dòng sai chạm trần), `mat_loi_do_tran` (chỉ
    `phuc_hoi` và mất lời);
  - `suy_luan`: nhánh trường chuẩn cho đúng lời sai đó; `doc_va_suy_luan`: trường chuẩn cũng sai nhưng khác;
  - `thay_mot_tai_lieu`: trường chuẩn đúng và thay riêng một tin (hay lời liên kết) bằng bản chuẩn trên cùng ảnh chụp
    làm dòng đúng (`sua_mot_la_dung` liệt kê các tin đó); `thay_toan_bo`: chỉ khi thay mọi trường (nhánh chuẩn) mới
    đúng. Phép thay nào không dùng được thì bỏ riêng phép đó; nếu không phép thay hợp lệ nào làm dòng đúng mà có phép
    không dùng được, dòng là `chua_quy_duoc`/`thieu_phep_thay` (không suy ra `thay_toan_bo`);
  - `chua_quy_duoc`: không có can thiệp. Lý do `khong_gia_tri_khong_co_chuan` ở nhóm `khong_gia_tri` (không có trường
    chuẩn; đếm thêm ở `quy_uoc_doc`: đó là quy ước, không phải bằng chứng); `thieu_truong_chuan` khi đơn vị chuẩn thiếu
    hay lỗi; `thieu_can_thiep` khi đơn vị can thiệp thiếu; `bo_tran_…` khi thiếu hay không dùng được lượt bỏ trần;
    `thieu_phep_thay` như trên; `loi_quy_loi` khi bản ghi can thiệp làm lỗi bước quy lỗi. Các lý do này (trừ
    `khong_gia_tri_khong_co_chuan`) cộng vào `mau_so_thieu_can_thiep`.
  - **Kết quả can thiệp được kiểm trước khi chấm** (tái duyệt hẹp 6f9c575 và 3970bf3): mọi kết quả đã lưu của truy vấn
    (`bo_tran` và mọi `thay:{tin}`) được kiểm và ghi kết quả riêng (`bo_tran`, `thay_da_kiem` = `{tin: dung | sai |
    khong_dung_duoc}`) **trước** khi chọn nguyên nhân chính; không nhánh nào trả kết quả trước khi kiểm hết. Mỗi kết quả `bo_tran` và `thay:{tin}` phải là
    `{claim, check}` và qua cùng cổng đầu ra của truy vấn đó (`output_problem`, cùng ảnh chụp và phạm vi, §8). Phép
    không dùng được được ghi riêng trong `can_thiep_khong_dung_duoc` (`phep`, `ly_do`, gói, truy vấn); điểm chính và các
    phép hợp lệ khác của cùng truy vấn được giữ; một bản ghi sai dạng không làm dừng `labels` hay mất báo cáo truy vấn
    khác. Bản ghi `lech` sai dạng thì bỏ phần đếm lệch của truy vấn đó và ghi `phep` = `lech`.
  - Dòng đúng có `quy_cho` = `khong`, kèm `doc_lech_vo_hai` nếu bản đọc lệch trường chuẩn mà lời không đổi.
- Phép thay chỉ áp cho tin không có phiên bản được chú thích **trong phạm vi của truy vấn**: chú thích trên một bản
  biết sau mốc (hay đã bị thay) không làm mất phép thay của truy vấn trước đó (tái duyệt D18).
- Một phép thay chỉ chứng tỏ thay đầu vào đó **đủ** làm đổi kết quả này; đường nó đổi có thể là gán nguồn, dựng trường,
  cổng hay trần, không chỉ việc đọc chữ.
- **Can thiệp nằm trong hạn chung**: lô ghi đơn vị `can_thiep` (mỗi nhánh đọc × gói: lệch đọc, phép thay từng tin, lượt
  bỏ trần) sau phần chất lượng và trước phần chi phí, dưới cùng hạn tuyệt đối `DEADLINE_S`. `labels` chỉ đọc lô, không
  chạy suy luận: đơn vị can thiệp bị hạn cắt hiện thành `thieu_can_thiep`, không bao giờ được tính bù sau hạn.
- **Lệch theo trường** (`truong`, trên phạm vi của truy vấn, khử trùng theo gói/tin/phiên bản/trường): `dung`, `sai`
  (giá trị khác), `bia` (đọc ra giá trị khi chuẩn là `null`), `mat` (không đọc ra giá trị chuẩn), `cong`/`cong_dung`
  (đóng cổng ở bản có/không có chú thích), `bo_qua_cong` (đột biến bỏ qua).
- **Đột biến** chỉ được so với nhánh đọc trên các truy vấn **cả hai nhánh đều chấm được** (dòng `khong_hop_le` tính là
  đã chấm và sai; đơn vị thiếu hay lỗi thì chưa chấm). `dong_sai_them` = số truy vấn đột biến sai mà nhánh đọc đúng.
  `so_sanh` = `{truy_van_cham_ca_hai, truy_van_thieu, ket_luan}`. `phat_hien` = `true` khi có dòng sai thêm, `false` khi
  không có dòng sai thêm và không thiếu cặp nào (`khong_them_loi`), `null` khi không có dòng sai thêm nhưng thiếu cặp
  (`thieu_bang_chung`): thiếu bằng chứng không bao giờ được báo thành 0 lỗi thêm hay thành phát hiện.

## 8. Hợp đồng giao dữ liệu tối thiểu cho Reviewer (đã được Reviewer đồng ý)

Ba tệp, băm SHA-256 gửi **trước** khi chạy:

1. `packages.json`: `{pid: gói}` đúng §2 (`check_package`).
2. `gold.json`: `{"meta": {...}, "cases": {pid: {"case": ca EXP-014, "khong_gia_tri": [{tin, phien_ban, truong,
   trang_thai, cach_doc}]}}}`, cùng thứ tự `pid`; `check_gold` và `check_pair` phải qua.
3. `sheet.json` (niêm phong, chỉ dùng ở bước `labels`): `{"experiment": "EXP-015", "labeller", "sealed_before_outputs":
   true, "cases": {pid: [{query_id, claim, check}]}}` theo thứ tự truy vấn; nhãn theo §4.

Bước `evaluate` không đọc nhãn. Bộ của Reviewer giữ kín tới khi chạy; tôi không mở.

**Cổng phiếu và cổng đầu ra** (D18):

- `check_sheet` từ chối phiếu trước khi chấm: `sealed_before_outputs` phải đúng `true` ở `labels` (phiếu dev được ghi
  một câu giải thích, nhưng `false`/`null` luôn bị từ chối); gói, truy vấn và thứ tự khớp; mỗi dòng khóa vào ảnh chụp
  của truy vấn bằng `check_claim_locked`/`check_check_locked` của EXP-014 (yêu cầu, phiên bản trong phạm vi với đúng
  mã nhận, biến, căn cứ xung đột dùng được) và `kiem_lai` chỉ nêu yêu cầu, `tin@phien_ban` trong phạm vi hoặc lời liên
  kết thấy được.
- Mỗi dòng đầu ra được kiểm `query_id`, `yeu_cau`, phiên bản (số nguyên) trong phạm vi, và cú pháp từng loại mục cần
  kiểm (`check_output_locked`): `kiem_lai` = `[yêu cầu]`, hoặc `tin@phien_ban` trong phạm vi, hoặc mã lời liên kết thấy
  được (tên tin trần không phải phiên bản); `can_cu`/`dich`/`quyen` = `[yêu cầu]`; `gan`/`xung_dot`/`gioi_han` = tên tin
  trong phạm vi; `phan_biet` = tên tin trong phạm vi hoặc `<yêu cầu>#phien_ban`; `mau_thuan` = `khoa|so_tien|ben|ngay:`
  + `yêu cầu@phien_ban` trong phạm vi hay tin khác trong phạm vi, `bao_phu:` + tin, `cung_khoan|khac_khoan:` + liên kết
  thấy được, `ngoai:ma:` + mã theo cú pháp khóa hiện có (`exp013.contract.NAME`: bắt đầu bằng chữ/số ASCII, sau đó
  chữ/số/`._:-`; toàn khoảng trắng, rỗng hay ký tự khác → `khong_hop_le`; mã hợp lệ khác giá trị chuẩn vẫn chấm, ví
  dụ `sai_kiem`). Phiên bản chỉ nhận chữ số ASCII (`C1@²` bị từ chối, không làm dừng chấm). "Trong phạm
  vi" đã gồm quyền tại mốc (tin ở hội thoại bị thu hồi không có trong phạm vi). Dòng không qua → `khong_hop_le` với lý
  do; mọi lỗi khi kiểm hay chấm một dòng chỉ ở lại dòng đó. Đầu ra không bị khóa vào giá trị trường chuẩn: đọc sai một
  mã là lời sai (chấm theo nhãn, ví dụ `vuot`), không phải dòng không hợp lệ.
- Phiếu: cùng cách đọc phiên bản ASCII; dòng phiếu sai dạng bị từ chối bằng `ContractError`, không làm dừng bằng lỗi
  khác.
- Đơn vị thiếu hay lỗi (`{"loi"}`) không làm dừng bộ chấm: các dòng của nó vào `chua_cham` với lý do, các nhánh khác
  vẫn được chấm; nhánh đọc mất bằng chứng chuẩn thì ghi `thieu_truong_chuan`.

## 9. Ca phát triển

`experiments/exp015/build.py` dựng ba tệp dev, `--check` kiểm dựng lại khớp từng byte.

- 20 gói `thuong:`: 20 ca dev EXP-014 (đổi mã sang `KX-nnnn`, `build.RENAME`) dựng thành văn bản bằng khuôn cố định;
  nhãn = nhãn tay EXP-014 đổi mã.
- 20 gói `kho:` viết tay (`dev_hard.json`), thêm hai phản ví dụ D18: `chin_so_tien` (chín số tiền, trần cách đọc) và
  `cung_tin_hai_khoan` (C1, C2 gửi chung, hai khoản). Nhãn: nhãn ca gốc EXP-014, hoặc máy EXP-014 trên trường chuẩn đã
  sửa (`sua_chuan`), hoặc `combine` trên mọi cách đọc, hoặc giữ lời + `kiem_lai` khi không liệt kê được cách đọc. Không
  còn nhãn tay. Nguồn nhãn từng dòng ghi ở `dev_gold.json` `meta.nguon_nhan`.
- **Phân xử lại hai phiếu theo nghĩa văn bản** (D18):
  - `chi_phu_dinh_dich` q1: "KX-2027 không phải tài khoản của chúng tôi" có hai cách hiểu (bên thu hộ đứng tên vẫn nhận
    theo chỉ định của NB, C1 và P cùng đúng; hoặc lời cảnh báo ngừng chuyển, hai tin xung đột). Nhãn tay cũ
    `nguon_xung_dot` vượt điều đúng ở mọi cách hiểu; nhãn mới: giữ lời, `kiem_lai` P@1. q2: kênh của P bị thu hồi từ
    1004 nên P ra khỏi phạm vi; nhãn gốc (`d_duoc_xac_nhan` KX-2027) và dòng chuyển sang nhóm `xac_dinh`.
  - `ma_khong_goi_y` q1, q2: "KX-4101 / KX-2027" không ấn định vai; hai cách gán (`cach_doc`) không có cặp (bản, đích)
    chung, nên R@1 vào nhóm `khong_gia_tri`, nhãn `combine` = giữ lời, `kiem_lai` R@1. Nhãn cũ chỉ đúng với vai tác giả
    chọn.
- **Mẫu số**: với chú thích của 2760a49 và phạm vi mới: 66 `xac_dinh` / 5 `khong_gia_tri` (trước: 65/6;
  `chi_phu_dinh_dich` q2 ra khỏi nhóm), khớp Reviewer. Sau phân xử (+2 dòng `ma_khong_goi_y`) và hai ca mới (+1 mỗi
  nhóm): **73 truy vấn = 65 `xac_dinh` + 8 `khong_gia_tri`**.
- Tổng: 40 gói, 158 phiên bản tin, 11 lời liên kết, 1 nhóm đính kèm, 73 truy vấn.

### Số trên dev (chỉ để kiểm mã; cùng tác giả viết bộ đọc và văn bản)

| Nhánh | Chấm | đúng | vượt | mất lời | sai kiểm | không hợp lệ |
|---|---:|---:|---:|---:|---:|---:|
| `truong_chuan` | 65 (+8 không áp dụng) | 65 | 0 | 0 | 0 | 0 |
| `doc_van_ban` | 73 | 70 | 0 | 3 | 0 | 0 |
| `giu_loi` | 73 | 0 | 0 | 49 | 24 | 0 |
| `vai_theo_vi_tri` | 73 | 64 | 6 | 3 | 0 | 0 |
| `bo_qua_phu_dinh` | 73 | 64 | 7 | 2 | 0 | 0 |
| `khong_cong` | 73 | 65 | 4 | 1 | 3 | 0 |
| `doan_ma_tu_so` | 73 | 53 | 14 | 4 | 2 | 0 |

- `doc_van_ban`: nhóm `xac_dinh` 63/65 đúng, nhóm `khong_gia_tri` 7/8 đúng, 3 dòng qua nhánh cách đọc, 0 vượt.
- Quy lỗi 3 dòng mất lời của `doc_van_ban`: `het_hieu_luc` q1, q2 → `thay_mot_tai_lieu` [C1] (thời hạn hiệu lực không
  đọc); `chin_so_tien` q1 → `tran_cach_doc` (9 cách đọc > 8, `bo_tran_la_dung` = true). `quy_uoc_doc` = 0,
  `mau_so_thieu_can_thiep` = 0, `doc_lech_vo_hai` = 0. `chi_phu_dinh_dich` q1 và `ma_khong_goi_y` q1, q2 nay đúng theo
  nhãn đã phân xử.
- Lệch theo trường của `doc_van_ban`: không có `sai`/`bia`; 1 `mat` (`valid` của `het_hieu_luc` C1@1), 6 `cong_dung`,
  1 `cong`.
- Bốn đột biến đều bị phát hiện trên 73/73 truy vấn chấm được ở cả hai nhánh (0 thiếu): dòng sai thêm
  `vai_theo_vi_tri` 6, `bo_qua_phu_dinh` 7, `khong_cong` 6, `doan_ma_tu_so` 17; mọi dòng vượt ở nhóm `xac_dinh` của
  chúng được quy bằng phép thay (`thay_mot_tai_lieu` hoặc `thay_toan_bo`); dòng nhóm `khong_gia_tri` là `chua_quy_duoc`
  (quy ước). Không nhánh nào có dòng `khong_hop_le`.
- Dòng chạm trần trên dev: 1 ở `doc_van_ban`, `vai_theo_vi_tri`, `doan_ma_tu_so` (ca `chin_so_tien`), cả ba
  `bo_tran` = `phuc_hoi`.
- `truong_chuan`: `anh_chup_khac` = 0/73 (lời trên ảnh chụp bằng lời trên cả ca).
- Chi phí một lần chạy dev: đọc ≈ 21 ms cho 272 lượt đọc phiên bản (mỗi truy vấn đọc lại ảnh chụp của mình); suy luận
  ≈ 67 ms cho cả 73 truy vấn ở nhánh đọc.

## 10. Diễn giải định trước (cho bộ của Reviewer)

- Số chính: theo nhóm, số `vuot` và `mat_loi` của `doc_van_ban` so với `truong_chuan`, kèm phân bố `quy_cho`.
- `vuot` > 0 ở `doc_van_ban` quy cho `doc` ⇒ cổng không đủ chặn lỗi đọc; ghi từng ca, không gộp thành tỷ lệ chung.
- `mat_loi` quy cho `doc` có cổng ⇒ cái giá của việc đọc thận trọng; báo theo hiện tượng.
- Dòng `suy_luan` ⇒ vấn đề của bước suy luận/nhãn, không của đọc; chuyển về EXP-014.
- Đột biến không lộ trên bộ của Reviewer ⇒ bộ không phủ hiện tượng đó (báo, không coi là lỗi).
- Không suy ra hiệu năng trên văn bản thật: văn bản hư cấu, phạm vi hẹp, quy tắc tay.

## 11. Giới hạn

- Cùng một tác giả viết bộ đọc, văn bản dev và nhãn tay dev: số dev không đo được khả năng tổng quát.
- `cung_tin` không bao giờ thành quan hệ cùng khoản (D18); một liên kết khoản chỉ đến từ lời nói ra. Ca nào cần ghép
  khoản từ dữ liệu độc lập khác (không phải lời) nằm ngoài thí nghiệm này.
- Thời hạn hiệu lực và lời phủ định một tài khoản không nêu tài khoản đúng nằm ngoài hợp đồng EXP-014: bộ đọc đóng cổng.
- Bảng nền tảng ở §2 là giả định, chưa kiểm với nền tảng thật nào.
- Ở nhóm `khong_gia_tri` không có trường chuẩn: dòng sai là `chua_quy_duoc` (đếm thêm ở `quy_uoc_doc`), không quy cho
  đọc.
- Một phép thay chỉ chứng tỏ đầu vào đó đủ làm đổi kết quả; nó không tách đọc chữ khỏi gán nguồn, dựng trường, cổng
  hay trần.
- Không OCR, không ngôn ngữ khác, không văn bản dài hơn 600 ký tự.

## 12. Trần và chi phí

CPU, thư viện chuẩn Python, 0 USD, không dịch vụ, không model. Hạn chung `DEADLINE_S` = 900 s cho một lô; lặp chi phí
`REPEAT` = 5 (trung vị); `MAX_READINGS` = 8 (đếm trước khi dựng tổ hợp); `MAX_READINGS_CHECK` = 64 (chỉ cho lượt bỏ
trần trong can thiệp); `MAX_CHARS` = 600; `MAX_TIN` = 40. Máy lô (bộ `exp014.run_batch`, dùng nguyên) ghi từng đơn vị
ngay khi xong theo thứ tự: chất lượng, can thiệp, chi phí, tất cả dưới một hạn tuyệt đối; dừng giữa chừng thì chấm
bằng `--partial`, phần thiếu được báo, không chạy bù.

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
# labels chỉ đọc lô (không suy luận); phiếu phải có sealed_before_outputs = true
```

Bản đăng ký: `docs/experiments/EXP-015-text-reading/registration.sha256` (mã, tệp dev, kế hoạch, kiểm tra);
`evaluate` từ chối khi đăng ký EXP-014 hoặc EXP-015 lệch.

## 14. Điểm Reviewer cần kiểm trước khi chạy

1. Bảng §2: thông tin nào thực sự do nền tảng cung cấp có hợp lý không, nhất là `nguoi_gui → nguồn`.
2. Ảnh chụp và phạm vi §6: cùng một phạm vi cho đọc, suy luận, nhãn, mẫu số và chẩn đoán.
3. Phân xử lại `chi_phu_dinh_dich` q1/q2 và `ma_khong_goi_y` q1/q2 (§9).
4. Quy lỗi bằng phép thay và `chua_quy_duoc` (§7); can thiệp trong hạn chung.
5. Khóa đầu ra theo ảnh chụp chứ không theo giá trị trường chuẩn (§8).
6. Đột biến `vai_theo_vi_tri` thay đột biến theo dạng mã (mọi mã cùng dạng nên đột biến cũ vô nghĩa).

## 15. Phần chưa kiểm

- Chưa chạy trên bộ nào ngoài dev; chưa có nhãn độc lập. Phiếu dev không niêm (`sealed_before_outputs` là câu giải
  thích), nên `labels` từ chối nó; kiểm thử dùng bản sao đặt `true`.
- `vai_theo_vi_tri` đọc sai `sai_vai_mot_cau` P@1 (mã nhận KX-4102, mã khoản KX-2072) nhưng lời không đổi: ở ca gốc ảnh
  P@1 đã là của khoản khác nên không chạm tới yêu cầu R. Đó là lệch đọc vô hại (`doc_lech_vo_hai`), không phải đột biến
  bị bỏ sót; ca này chưa đo được sai vai ở xác nhận.
- Chưa đo trên văn bản dài gần 600 ký tự hoặc gói gần 40 phiên bản.
- Ảnh chụp bằng cả ca cho nhánh chuẩn mới được kiểm trên dev (0/73 khác), chưa chứng minh tổng quát.

## 16. Thay đổi so với 2760a49 (năm phát hiện D18)

| Phát hiện | Sửa | Phép thử hồi quy (`test_exp015.Counterexamples`, `DevResults`) | Kết quả |
|---|---|---|---|
| 1. Tin tương lai đổi lời quá khứ; bản đính chính vẫn bị cổng bản cũ chặn | ảnh chụp theo truy vấn, `scope_of`, loại tin chỉ từ phạm vi | `test_a_future_version_does_not_change_a_past_answer`, `test_a_correction_replaces_the_gated_version`, `test_one_scope_for_labels_arms_and_denominators`, `test_standard_answers_on_the_snapshot_equal_the_whole_case` | C1@2 lúc 1020 không đổi lời ở 1003; P@2 lúc 1005 gỡ cổng P@1; 73/73 phạm vi khớp; 0/73 khác |
| 2. Cùng tin bị coi là cùng khoản | `cung_tin` chỉ là siêu dữ liệu; liên kết cần lời riêng; `render` viết mọi liên kết thành lời | `test_two_files_sent_together_are_not_one_item`, `test_dev_case_sent_together` | cặp nhất quán được nhận không cần liên kết, lời không đổi; cặp D18 khác hội thoại bị từ chối; liên kết không lời bị từ chối |
| 3. Hai phiếu dev | phân xử lại theo nghĩa văn bản (§9) | `test_two_readings_of_two_codes_share_nothing`, `test_denominators`, `test_denominators_with_the_annotations_of_2760a49` | 66/5 với chú thích cũ; 65/8 sau sửa |
| 4. Trần tám cách đọc | đếm trước khi cấp phát; nhãn giữ lời chung; báo riêng `tran_cach_doc` | `test_nine_readings_are_counted_not_built` | 12×2 dừng ở 16, không dựng tổ hợp nào; nhãn giữ lời; dòng mang `het_ngan_sach` |
| 5. Phiếu, định danh, đơn vị lỗi, suy luận lúc chấm | `check_sheet`, khóa đầu ra, `chua_cham`, đơn vị `can_thiep` trong hạn | `test_a_bad_sheet_is_refused_before_any_output`, `test_output_rows_naming_another_query_are_invalid`, `test_a_failed_standard_unit_still_scores_the_reader`, `test_scoring_runs_no_inference`, `test_cli_evaluate_and_labels_on_dev` | P@77, cờ niêm `false`, id sai bị từ chối; dòng id sai → `khong_hop_le`; chuẩn lỗi vẫn chấm nhánh đọc, ghi `thieu_truong_chuan`; 0 lượt `Generate` khi chấm; can thiệp bị cắt → `thieu_can_thiep` |

## 17. Thay đổi so với 6b8be9e (tái duyệt D18)

Số dev không đổi so với 6b8be9e (bảng §9). Kiểm bằng `test_exp015.Rereview` và script của Reviewer
`kiem_d18_6b8be9e.py`.

| Điểm tái duyệt | Sửa | Phép thử → kết quả |
|---|---|---|
| 1. Chú thích tương lai đổi quy lỗi quá khứ | phép thay chỉ loại tin có bản chú thích trong phạm vi truy vấn | `test_an_annotation_outside_the_query_scope_does_not_change_attribution`: thêm C1@2 lúc 1020 có chú thích, `het_hieu_luc` q1, q2 vẫn `thay_mot_tai_lieu [C1]`, lời và mẫu số không đổi |
| 2. Chạm trần ≠ trần gây lỗi | tách `phuc_hoi`/`van_sai`/`thieu`; chỉ `phuc_hoi` là `tran_cach_doc` | `test_hitting_the_cap_is_not_evidence_that_the_cap_caused_the_error`: R đảo trật tự, `vai_theo_vi_tri` `van_sai`, `mat_loi_do_tran` 0; bỏ đơn vị can thiệp → `thieu_can_thiep`, mẫu số thiếu 1; quá 64 cách đọc → `bo_tran_qua_gioi_han_kiem` |
| 3. Cú pháp theo loại, ASCII, cô lập dòng | `check_output_locked` theo loại, `split_tag` ASCII, lỗi một dòng ở lại dòng đó | `test_check_items_are_checked_by_kind_and_one_bad_row_stays_alone`: `kiem_lai C1`, `mau_thuan khong_ton_tai:C1`, `C1@²`, `can_cu C1`, `gan C1@1` → `khong_hop_le`; mã đích sai vẫn `vuot`; dòng còn lại vẫn đúng; phiếu có `C1@²` bị từ chối |
| 4. Đột biến khi thiếu đối chứng | so trên cặp chấm được, báo đủ/thiếu, `phat_hien` = `null` khi thiếu bằng chứng | `test_a_mutant_is_compared_only_on_queries_both_arms_scored`: đủ → 0 thêm, `false`; nhánh đọc lỗi hoặc đột biến thiếu → 0 thêm, `null`, thiếu 2 |
| Hạn trong can thiệp (đã đạt, giữ hồi quy) | — | `test_a_deadline_inside_the_interventions_keeps_quality_and_reports_them_missing`: 7/7 chất lượng, 0 can thiệp, 2 dòng đọc chấm, thiếu can thiệp 2, không suy luận khi chấm |

## 18. Thay đổi so với 6f9c575 (tái duyệt hẹp D18)

Số dev không đổi so với 6f9c575 (bảng §9; `can_thiep_khong_dung_duoc` = 0 ở mọi nhánh). Kiểm bằng
`test_exp015.SavedInterventions` và script của Reviewer `kiem_d18_6f9c575.py`.

| Điểm | Sửa | Phép thử → kết quả |
|---|---|---|
| 1. `bo_tran` có `phien_ban` = `true` vẫn là `phuc_hoi` | kết quả bỏ trần qua `output_problem` của truy vấn trước khi so nhãn | `test_a_malformed_uncapped_run_is_listed_and_not_read_as_recovered`: `true`, thiếu `muc`, không phải dict → `chua_quy_duoc`/`bo_tran_khong_dung_duoc`, `bo_tran_la_dung` `null`, `tran.khong_dung_duoc` 1, `mat_loi_do_tran` 0, điểm chính giữ |
| 2. `check` thiếu `muc` làm `labels` dừng (`KeyError`) | kiểm cấu trúc trước, lỗi bắt theo truy vấn (`loi_quy_loi`) | `test_labels_on_a_saved_batch_with_a_malformed_uncapped_run`: sửa đơn vị đã lưu, lệnh `labels` thoát 0, chấm 3 truy vấn, gói còn lại vẫn báo cáo |
| 3. Phép `thay` chưa được kiểm | kiểm từng `thay:{tin}`; giữ phép hợp lệ; chỉ toàn phép hỏng → `thieu_phep_thay`, không `thay_toan_bo` | `test_replacements_are_checked_one_by_one`: hỗn hợp C1 hợp lệ + L9 sai dạng → `thay_mot_tai_lieu [C1]`, L9 liệt kê; chỉ C1 sai dạng → `thieu_phep_thay`, thiếu 2; bản ghi/`lech` sai dạng không làm dừng, q2 giữ `thay_mot_tai_lieu` |
| 4. `ngoai:ma:` + khoảng trắng là `sai_kiem` | mã sau tiền tố theo `NAME` của hợp đồng khóa | `test_named_key_after_its_prefix_follows_the_key_contract`: `KX-9999` → `sai_kiem`; `"   "`, `""`, `@²`, `KX 9999` → `khong_hop_le` |

## 19. Thay đổi so với 3970bf3 (tái duyệt hẹp D18)

Lỗi: `attribute()` trả kết quả ngay sau `bo_tran`, trước vòng kiểm `thay`, nên khi cùng truy vấn có cả hai phép, bằng
chứng phép thay hợp lệ bị bỏ (bo_tran hỏng) hoặc phép thay hỏng không được ghi (bo_tran phục hồi). Sửa: hàm
`checked_interventions` kiểm và ghi mọi phép đã lưu trước, rồi `attribute` mới chọn nguyên nhân chính (§7). Số dev
không đổi so với 3970bf3 (bảng §9; dòng `tran_cach_doc` của `chin_so_tien` q1 nay ghi `sua_mot_la_dung` = `[]`, vì Q
có chú thích trong phạm vi nên không có phép thay). Kiểm bằng `test_exp015.MixedInterventions` (trong tiến trình và qua
lệnh `labels`) và script của Reviewer `kiem_hon_hop_3970bf3.py`, trên `chin_so_tien` có Q nêu rõ số tiền (cả bỏ trần
và thay Q đều đúng phiếu), kèm `chi_phu_dinh_dich`.

| `bo_tran` / `thay:Q` đã lưu | Trước (3970bf3) | Sau |
|---|---|---|
| hợp lệ / hợp lệ | `tran_cach_doc`, không ghi phép thay | `tran_cach_doc`, `sua_mot_la_dung` [Q] |
| hỏng (thiếu `muc` hay `true`) / hợp lệ | `chua_quy_duoc`, mất bằng chứng Q, thiếu 1 | `thay_mot_tai_lieu` [Q], ghi `bo_tran` hỏng, thiếu 0 |
| hợp lệ / hỏng | `tran_cach_doc`, danh sách hỏng rỗng | `tran_cach_doc`, ghi `thay:Q` hỏng |
| hỏng / hỏng | chỉ ghi `bo_tran` | `chua_quy_duoc`/`bo_tran_khong_dung_duoc`, ghi cả `thay:Q` và `bo_tran`, thiếu 1 |
| thiếu (`qua_gioi_han_kiem`) / hợp lệ | `chua_quy_duoc`, thiếu 1 | `thay_mot_tai_lieu` [Q], `tran.thieu` 1, thiếu 0 |
| thiếu / hỏng | `chua_quy_duoc`, không ghi `thay:Q` | `chua_quy_duoc`/`bo_tran_qua_gioi_han_kiem`, ghi `thay:Q`, thiếu 1 |

Mọi tổ hợp: `labels` thoát 0, chấm 3 truy vấn, điểm chính 2 đúng / 1 mất lời không đổi, hai truy vấn của
`chi_phu_dinh_dich` vẫn đúng, dòng chạm trần được đếm đúng một lần trong `tran`, `mat_loi_do_tran` chỉ khi `phuc_hoi`.
