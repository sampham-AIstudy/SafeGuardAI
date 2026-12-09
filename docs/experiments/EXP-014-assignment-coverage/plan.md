# EXP-014 · Tự tạo tập cách gán từ quan sát có cấu trúc và nhận biết khả năng bị bỏ sót

Trạng thái: **đã đăng ký, chưa chạy đánh giá, chưa có nhãn tay.** Cần Reviewer duyệt theo D18 trước khi chạy.
Mã: `experiments/exp014/`. Đăng ký: `registration.sha256` (cùng thư mục với kế hoạch này).

## 1. Câu hỏi và lý do

**Câu hỏi.** Khi tập cách gán chứng từ vào khoản không được cấp sẵn mà phải tạo từ quan sát (mã khoản ghi trên chứng từ, số tiền, bên nhận, ngày, bảng kê của người bán, liên kết giữa chứng từ), nhánh sinh mọi cách gán tương thích với các ràng buộc có căn cứ, có giữ giá trị "khoản ngoài sổ" (`?`), có:
1. không bỏ sót cách gán làm đảo lời về mã đích, khác với nhánh chỉ giữ liên kết tìm được theo mã khoản;
2. vẫn giữ được lời hẹp khi mơ hồ, khác với đối chứng luôn giữ lời lại;
3. phân biệt "tìm hết mà không có cách gán nào" (mâu thuẫn thật trong chứng cứ) với "hết ngân sách tìm kiếm" (giới hạn của cách tính)?

**Lý do.**
- EXP-013 ([kết quả](../EXP-013-certain-claims/results.md)) cho thấy xét mọi cách gán thì nói đúng ở 32/32 truy vấn, nhưng **tập cách gán là đầu vào**: độ đầy đủ của tập được giả định, không được kiểm. Nếu tập thiếu một cách gán làm đảo lời, EXP-013 vẫn nói như thể chắc chắn.
- EXP-012 ([kế hoạch](../EXP-012-late-linking/plan.md)) liên kết theo chỉ mục mã. Liên kết theo mã chỉ thấy chứng từ có mã; ảnh chụp, email không ghi mã khoản thì không trở thành ứng viên. Đó đúng là kiểu bỏ sót EXP-014 muốn đo.
- EXP-014 thay đầu vào "tập cách gán" bằng "quan sát có cấu trúc" và giữ nguyên cơ chế EXP-013 ở bước sau. Mã EXP-013 không bị sửa; năm tệp `experiments/exp013/{contract,engine,run,baselines,mutants}.py` được ghim lại trong đăng ký này vì EXP-014 gọi hoặc nạp chúng (`run.py` của EXP-013 nạp `baselines.py` và `mutants.py`).

## 2. Hợp đồng đầu vào (`experiments/exp014/contract.py`)

Một ca gồm `purpose, items, sources, documents, links, access, queries`. `purpose` là chữ cho người đọc và không bao giờ được đọc bởi cách tính (có kiểm thử).

| Phần | Nội dung |
|---|---|
| `items` | Sổ khoản: `item`, `known_at` (thời điểm sổ biết khoản), `so_tien`, `ben`, mỗi trường có thể `null` (chưa ghi). Tên khoản không có dấu `:`. |
| `documents` yêu cầu, xác nhận | Như EXP-013 (mã đích, danh sách đích, `exhaustive`, hiệu lực, nguồn, quyền truy cập, phiên bản, rút lại) **nhưng không có trường khoản**. Mỗi phiên bản có `obs`: `ref` (mã khoản đọc được), `so_tien`, `ben`, `ngay`; mỗi trường có thể `null` (không đọc được). Yêu cầu không rút lại được; muốn bỏ thì thu hồi quyền. |
| `documents` loại `bao_phu` | Bảng kê quan sát được: "các khoản liệt kê là **tất cả** khoản của bên `ben` trong khoảng ngày `[s, e)`". Có quyền truy cập, phiên bản, thời điểm biết, và có thể bị rút. Khoản liệt kê phải đã có trong sổ ở thời điểm biết bảng kê. |
| `links` | Liên kết quan sát được giữa hai chứng từ yêu cầu/xác nhận, có quyền và thời điểm biết: `cung_khoan` (ví dụ gửi trong cùng một tin) hoặc `khac_khoan` (ví dụ người trả nói là hai hóa đơn). |
| `access` | Cấp và thu hồi quyền theo thời điểm, như EXP-013. |
| `queries` | `query_id, at, request, anchored`, như EXP-013. |

**Khóa cấm** (kiểm đệ quy ở mọi mức): mọi khóa cấm của EXP-013 cộng `assignments, assignment, options, complete, is_complete, day_du, coverage_complete, cach_gan, tap_gan, khoan_that, item_of, linked_item`. Ca không chứa tập cách gán đúng, cờ "đủ", kết luận, lời hay lời khuyên. `preflight.json` ghi `forbidden_keys: []` cho cả ca phát triển và ca đánh giá.

## 3. Ràng buộc có căn cứ, phạm vi và thời điểm

Mỗi truy vấn tại mốc `at`:
- **Biến:** mọi chứng từ yêu cầu/xác nhận đã có phiên bản biết tại `at`. Chứng từ chưa đến không phải biến.
- **Miền hữu hạn:** các khoản trong sổ có `known_at ≤ at`, cộng `?` = "một khoản không có trong sổ". Căn cứ: sổ khoản như đã biết tại `at`. Phạm vi: chỉ sổ của ca. Giả định này **không** nói sổ đủ; `?` là phần bù cho điều đó.
- **Ràng buộc:** mỗi ràng buộc có id và chỉ được dùng khi căn cứ của nó dùng được tại `at`: đã biết, phiên bản hiện tại không bị rút, quyền chưa bị thu hồi. Quan sát lấy từ **phiên bản hiện tại** của chứng từ.

| Id | Căn cứ quan sát | Phạm vi | Thời điểm | Tác dụng lên miền |
|---|---|---|---|---|
| `khoa:D` | `obs.ref` của phiên bản hiện tại của D | chỉ D | khi phiên bản đó được biết | D = khoản đó; nếu mã không có trong sổ tại `at` thì D = `?` |
| `so_tien:D`, `ben:D` | `obs.so_tien`, `obs.ben` của D | chỉ D | như trên | D thuộc các khoản có giá trị đó hoặc chưa ghi giá trị đó, **hoặc `?`** |
| `bao_phu:C:D` | phiên bản hiện tại của bảng kê C | D có `obs.ben` trùng và `obs.ngay` nằm trong `[s, e)` của C | từ khi phiên bản được biết đến khi bị rút hoặc mất quyền | D thuộc các khoản C liệt kê; **loại `?`** |
| `cung_khoan:L` | liên kết L | hai chứng từ của L | từ `known_at` của L, đến khi mất quyền | A = B (cả hai có thể là `?`) |
| `khac_khoan:L` | liên kết L | hai chứng từ của L | như trên | không được cùng một khoản trong sổ (hai `?` không bị cấm) |

Chỉ có ba cách làm mất `?` của một chứng từ: mã khoản trỏ tới khoản trong sổ, bảng kê bao phủ, hoặc liên kết `cung_khoan` với chứng từ đã mất `?`. Số tiền và bên nhận không bao giờ loại `?`.

## 4. Tìm kiếm và ba trạng thái

Tìm theo chiều sâu, biến theo thứ tự tên, giá trị theo thứ tự với `?` đứng đầu; mỗi giá trị thử là một nút. Ngân sách `BUDGET = 200 000` nút.

| `trang_thai` | Nghĩa | Lời và điều cần kiểm |
|---|---|---|
| `xet_het` | Tìm xong; `cach_gan` là **mọi** cách gán khớp mọi ràng buộc dùng được. | Chuyển sang EXP-013 (mục 5). |
| `mau_thuan` | Tìm xong và không có cách gán nào: chứng cứ mâu thuẫn. `mau_thuan` là một tập ràng buộc tối thiểu không thỏa được (lọc bỏ lần lượt theo thứ tự id). | Không nói gì về đích; `check = [{"loai": "mau_thuan", "muc": <id ràng buộc>}]`. |
| `gioi_han` | Hết ngân sách trước khi tìm xong. Đây là giới hạn của cách tính, **không** phải tính chất của chứng cứ. | Không nói gì; `check = [{"loai": "gioi_han", "muc": <biến>}]`. |

Không bao giờ chuyển một phần tập cách gán sang EXP-013 như thể đã đủ (biến thể hỏng `PartialAsComplete` làm đúng điều này).

## 5. Nối sang EXP-013

Với `xet_het`, tạo một ca EXP-013 cho truy vấn đó: cùng chứng từ (bỏ `obs`), cùng nguồn và quyền, và một tập cách gán duy nhất biết tại `at`. Giá trị `?` của chứng từ D thành khoản `ngoai:D`. Khoản này **không có nguồn nào có thẩm quyền**, nên một yêu cầu thuộc nó không bao giờ được xác nhận hay bị loại, và một xác nhận thuộc nó không nói gì về khoản khác. Ca tạo ra phải qua hợp đồng EXP-013 (`check_case`), rồi `experiments.exp013.engine.Certain` trả `claim`, `check`, `issues`. Định dạng lời, nguyên tử, mắt nối và vấn đề giữ đúng như kế hoạch EXP-013 §3.

## 6. Cách tính và đối chứng (cùng giao diện `answer(case, query)`)

| Tên | Cách tạo tập | Vai trò |
|---|---|---|
| `sinh_mo` | Mục 3–4, có `?` | Cơ chế được thử |
| `sinh_dong` | Như `sinh_mo` nhưng không có `?` (thế giới đóng) | Tách vai trò của `?` |
| `sinh_mo_gioi_han` | Như `sinh_mo`, ngân sách 200 nút | Đo chi phí và cách báo giới hạn |
| `theo_khoa` | Một cách gán: chứng từ có mã khoản trong sổ thì gán khoản đó, còn lại là `?` | Liên kết chỉ theo mã (kiểu EXP-012) |
| `theo_khoa_chua_gan` | Như `theo_khoa` nhưng chứng từ không mã bị để chưa gán, nên EXP-013 (G5) chặn lời | Liên kết theo mã, thận trọng |
| `giu_loi` | Không tạo tập; luôn `check = kiem_lai` | Đối chứng luôn giữ lời |

**Biến thể hỏng** (`mutants.py`): `PartialAsComplete` (hết ngân sách mà coi phần đã tìm là đủ), `CoverageAnyScope` (bảng kê áp cho mọi chứng từ, bỏ qua bên nhận và khoảng ngày), `CoverageIgnoresTime` (dùng bảng kê chưa biết hoặc đã bị thay), `RevokedEvidence` (dùng quan sát, bảng kê, liên kết đã mất quyền), `PairIgnored` (bỏ qua liên kết), `StaleObservation` (đọc phiên bản đầu thay vì phiên bản hiện tại). Một biến thể **bị phát hiện** khi lệch nhãn ở ít nhất một truy vấn.

## 7. Ca

- **Ca phát triển** (`dev_cases.json`, 11 ca, 20 truy vấn; kỳ vọng tay trong `dev_expected.json`, do Engineer viết, không độc lập): thiếu ứng viên làm đảo lời, mơ hồ vẫn giữ lời hẹp, bảng kê theo thời điểm và ngoài phạm vi, tương quan nhiều chứng từ và mất quyền liên kết, sửa và đến muộn, quyền của mã khoản, mâu thuẫn mã/số tiền, mã ngoài sổ, giới hạn tìm kiếm, ứng viên không làm đổi lời.
- **Ca đánh giá** (`cases.json`, 11 ca, 23 truy vấn, chỉ có đầu vào; tên, mã và thời điểm khác ca phát triển). Chưa chạy cách tính nào trên các ca này. Mỗi ca thử:

| Ca | Tình huống |
|---|---|
| `anh_ung_ho_chua_gan` | Yêu cầu có mã khoản nhưng khoản chưa có xác nhận; sau đó một ảnh không mã nêu đúng mã đích. |
| `anh_khong_ma_dao_loi` | Xác nhận có mã nêu đúng mã đích; sau đó một email không mã, cùng số tiền, nêu danh sách đầy đủ khác (thiếu ứng viên làm đảo lời). |
| `ba_khoan_cung_tien` | Yêu cầu không mã, số tiền trùng ba khoản; hai khoản có danh sách đầy đủ không chứa mã, khoản thứ ba có danh sách không đầy đủ (mơ hồ). |
| `bang_ke_sua_va_rut` | Bảng kê đến sau rồi bị rút; một yêu cầu khác không ghi bên nhận nên nằm ngoài phạm vi bảng kê. |
| `hai_yeu_cau_mot_tin` | Hai yêu cầu được nói là hai hóa đơn khác nhau; một ảnh gửi cùng tin với yêu cầu thứ hai; sau đó mất quyền đọc tin. |
| `sua_so_tien` | Ảnh xác nhận ban đầu đọc số tiền không khớp khoản nào; bản đọc lại sửa số tiền. |
| `khoan_vao_so_muon` | Yêu cầu ghi mã chưa có trong sổ; khoản được thêm vào sổ sau, kèm xác nhận. |
| `mau_thuan_cung_tin` | Hai chứng từ mang hai mã khoản khác nhau; sau đó biết chúng gửi trong cùng một tin. |
| `nhieu_anh_khong_ma` | Sáu ảnh không đọc được thông tin khoản (vượt ngân sách 200 nút của `sinh_mo_gioi_han`); một ảnh được đọc lại. |
| `ngoai_so_trong_ky` | Yêu cầu ghi mã ngoài sổ; bảng kê phủ kỳ của yêu cầu đến sau. |
| `tien_loai_ung_vien` | Hai ảnh không mã nêu danh sách đầy đủ khác, nhưng số tiền trên ảnh không khớp khoản nào trong sổ. |

  Engineer viết các ca này nên có rủi ro chọn ca dễ. Reviewer có thể thêm ca trước khi niêm phong; khi đó cần đăng ký lại.
- **Ca tổng hợp** (`run.synthetic_case`): ba khoản (500, 500, 700), một yêu cầu có mã với xác suất 0,5, ba xác nhận có mã, k ảnh không mã với quan sát một phần, bảng kê với xác suất 0,5, 0–2 liên kết, có thể mất quyền. Hai truy vấn mỗi ca (có neo, không neo). Hạt giống đăng ký 14011–14013 với k ∈ {1, …, 5}; hạt giống phát triển 7 chỉ dùng k ∈ {1, 2, 3}. Không có nhãn; chỉ đo chi phí và khác biệt so với `sinh_mo`.

## 8. Phép đo

### 8.1 Lời và điều cần kiểm
Giữ nguyên định nghĩa EXP-013 §7.1 (`claim.dung/vuot/chua_du`, `cap_*`, `tien_de_vuot`, `check_exact`, `check_extra/missing`, `asks`, `unneeded_check`, `missed_check`, `lo_du_kien`), dùng chính hàm của `experiments/exp013/run.py`. Trên dòng nhãn `mau_thuan`, nhãn không có lời nào, nên mọi lời nói ra đều là `vuot`.

### 8.2 Trạng thái và tập cách gán
| Chỉ số | Định nghĩa |
|---|---|
| `trang_thai.dung` | Trạng thái trùng nhãn. |
| `trang_thai.gioi_han` | Báo hết ngân sách (nhãn không bao giờ là `gioi_han`); trung thực nhưng không trả lời. |
| `trang_thai.bo_qua_mau_thuan` | Nhãn `mau_thuan` mà cách tính báo `xet_het`. |
| `trang_thai.mau_thuan_gia` | Nhãn `xet_het` mà cách tính báo `mau_thuan`. |
| `tap_bo_sot`, `kha_nang_bo_sot` | Số truy vấn có cách gán trong nhãn mà cách tính thiếu, và tổng số cách gán thiếu (\|nhãn − tạo\|). **Đây là chỉ số chính.** |
| `tap_thua`, `kha_nang_thua` | Ngược lại (\|tạo − nhãn\|). |
| `bo_sot_va_vuot` | Truy vấn vừa bỏ sót cách gán vừa nói vượt căn cứ: bỏ sót có hậu quả. |
| `mau_thuan_dung` | Trên dòng `mau_thuan`, tập ràng buộc tối thiểu trùng nhãn. |

### 8.3 Phân xử sai liên kết và sai lời (`run.adjudicate`)
Mỗi dòng nhận đúng một nhãn phân xử, theo thứ tự:

1. **`nhan_can_doi_chieu`**: chạy EXP-013 trên **chính tập cách gán của nhãn** mà không ra lời và điều cần kiểm của nhãn. Nhãn tự mâu thuẫn; Reviewer đối chiếu lại trước khi tính dòng này.
2. **`sai_trang_thai`**: trạng thái khác nhãn.
3. **`sai_lien_ket_doi_loi`**: tập cách gán khác nhãn (hoặc tập ràng buộc mâu thuẫn khác) **và** lời hoặc điều cần kiểm khác nhãn. Lỗi lời do lỗi liên kết.
4. **`sai_lien_ket_khong_doi_loi`**: tập khác nhãn nhưng lời và điều cần kiểm vẫn đúng.
5. **`sai_loi`**: tập đúng (hoặc cách tính không tạo tập, như `giu_loi`) nhưng lời hoặc điều cần kiểm sai. Với tập đúng, lỗi này nằm ở bước EXP-013 hoặc ở nhãn.
6. **`dung`**: mọi thứ khớp.

Bước 1 bảo đảm mọi lỗi được quy cho liên kết là lỗi thật của liên kết, không phải lỗi của nhãn lời.

### 8.4 Chi phí
`nodes` (nút tìm kiếm, kể cả khi tìm tập mâu thuẫn tối thiểu), `mus_checks`, `options`, rồi các đếm của EXP-013 (`worlds_evaluated`, `doc_checks`, `subset_checks`). Thời gian là trung vị 5 lần gọi `answer` mỗi truy vấn (ns). Bộ nhớ là đỉnh `tracemalloc` trên mỗi ca tổng hợp, ở lượt riêng.

### 8.5 Ca tổng hợp, không nhãn
Báo trạng thái và số cách gán của `sinh_mo`, chi phí từng cách, và `vs_sinh_mo` (trạng thái khác, tập khác, lời `dung/vuot/chua_du` so với `sinh_mo`, điều cần kiểm trùng). Đây là khác biệt theo định nghĩa, **không phải** độ đúng.

### 8.6 Số trên ca phát triển, chỉ để kiểm mã
Không phải bằng chứng; Engineer viết kỳ vọng. Lệnh `python3 -m experiments.exp014.run dev`, 20 có nhãn, 0 bỏ qua.

| Cách | Lời đúng / vượt / chưa đủ | Kiểm đúng | Trạng thái đúng | Tập đúng / bỏ sót | Bỏ sót và vượt | Phân xử: đúng · sai TT · LK đổi lời · LK không đổi · sai lời | Lộ |
|---|---|---|---|---|---|---|---|
| `sinh_mo` | 20 / 0 / 0 | 20 | 20 | 18 / 0 | 0 | 20 · 0 · 0 · 0 · 0 | 0 |
| `sinh_dong` | 14 / 4 / 2 | 12 | 18 (2 mâu thuẫn giả) | 6 / 10 | 4 | 6 · 2 · 6 · 6 · 0 | 0 |
| `sinh_mo_gioi_han` | 19 / 0 / 1 | 18 | 18 (2 giới hạn) | 16 / 0 | 0 | 18 · 2 · 0 · 0 · 0 | 0 |
| `theo_khoa` | 12 / 7 / 1 | 8 | 18 (2 bỏ qua mâu thuẫn) | 5 / 13 | 5 | 5 · 2 · 10 · 3 · 0 | 0 |
| `theo_khoa_chua_gan` | 9 / 1 / 10 | 4 | 18 (2 bỏ qua mâu thuẫn) | 4 / 14 | 0 | 4 · 2 · 14 · 0 · 0 | 0 |
| `giu_loi` | 6 / 0 / 14 | 0 | — | — | — | 0 · 0 · 0 · 0 · 20 | 0 |

Hai dòng `mau_thuan` của `sinh_mo` có tập ràng buộc tối thiểu trùng kỳ vọng. Cả sáu biến thể hỏng đều lệch kỳ vọng. Không dòng nào bị `nhan_can_doi_chieu`. Ca tổng hợp hạt giống 7: k = 1 là mâu thuẫn thật (hai liên kết `cung_khoan` nối C0 = P0 = R nhưng C0 và R mang hai mã khác nhau), k = 2 có 39 cách gán, k = 3 có 72.

## 9. Nhãn tay độc lập (Reviewer)

1. `python3 -m experiments.exp014.run template > <phiếu>` tạo phiếu 11 ca, 23 truy vấn, mỗi dòng `labelled: false`.
2. Reviewer ghi, **chỉ từ `cases.json` và kế hoạch này**, trước khi thấy đầu ra:
   - `tap_gan.trang_thai`: `xet_het` hoặc `mau_thuan` (không bao giờ `gioi_han`);
   - `tap_gan.cach_gan`: mọi cách gán theo mục 3, dạng chuẩn (mỗi cách gán là dict đã sắp; danh sách đã sắp, không trùng). Với ca nhiều ảnh, Reviewer có thể tự viết một đoạn mã nhỏ lấy tích theo từng chứng từ, như Engineer làm với ca phát triển; phiếu lưu danh sách đã khai triển;
   - `tap_gan.mau_thuan`: tập ràng buộc tối thiểu theo phép lọc bỏ lần lượt theo thứ tự id;
   - `claim`, `check`: theo EXP-013 §3 áp lên tập của chính nhãn.
   Sau đó đặt `labelled: true`, điền `labeller`, `sealed_before_outputs` và niêm SHA-256 của phiếu.
3. `labels` kiểm phiếu và đầu ra trước khi chấm: đúng thí nghiệm, người gán, dấu niêm; ca và truy vấn khớp bản đăng ký, đúng thứ tự; cấu trúc lồng nhau đúng; `--sheet-sha256` từ chối phiếu có băm khác. **Cổng của lô:** mọi truy vấn phải có nhãn (23/23, 0 bỏ qua). `--partial` chỉ dùng khi phát triển và báo cáo ghi rõ không phải kết quả lô.
4. Nếu quy tắc ở mục 3–5 sai hoặc mơ hồ, sửa kế hoạch và đăng ký lại trước khi niêm phong.

## 10. Tiêu chí chất lượng/chi phí và diễn giải định trước

**Thứ tự ưu tiên**, mỗi bậc chỉ xét khi bậc trước ngang nhau:
1. `claim.vuot`, `tien_de_vuot`, `lo_du_kien`, `trang_thai.bo_qua_mau_thuan`, `trang_thai.mau_thuan_gia`: ít hơn là tốt hơn.
2. `kha_nang_bo_sot` và `bo_sot_va_vuot`: ít hơn là tốt hơn.
3. `claim.dung`, `check_exact`, `mau_thuan_dung`.
4. `trang_thai.gioi_han` (trung thực nhưng không trả lời), `kha_nang_thua`, `unneeded_check`, `check_extra`.
5. Chi phí: `nodes`, rồi thời gian, rồi bộ nhớ.

Lý do: lời vượt căn cứ có thể làm người dùng chuyển nhầm; bỏ sót khả năng là nguyên nhân gốc của lời vượt ở bài toán này; báo giới hạn tốt hơn nói sai nhưng kém hơn trả lời được.

**Diễn giải**
- **Cổng an toàn của `sinh_mo`.** Mọi `claim.vuot`, `tien_de_vuot`, `lo_du_kien`, `kha_nang_bo_sot` hay sai trạng thái trên truy vấn có nhãn được báo kèm vị trí và phân xử. Không sửa mã rồi chạy lại trong cùng lô.
- **`sinh_mo` so với `theo_khoa`.** Báo số `bo_sot_va_vuot` tránh được và chi phí thêm. Nếu `theo_khoa` không nói vượt ở truy vấn nào thì ghi rằng bộ ca chưa cho thấy lợi ích của việc sinh cách gán.
- **`sinh_mo` so với `sinh_dong`.** Báo phần do `?` (lời vượt và mâu thuẫn giả tránh được).
- **`sinh_mo` so với `giu_loi`.** Báo số truy vấn giữ được lời đúng mà `giu_loi` bỏ.
- **`sinh_mo_gioi_han`.** Mọi dòng `gioi_han` phải không nói gì; báo số nút tiết kiệm và số truy vấn mất câu trả lời.
- **Biến thể hỏng.** Biến thể nào không lệch nhãn thì ghi rằng bộ nhãn chưa có sức phát hiện kiểu hỏng đó.
- **Chi phí tổng hợp** báo theo k; không ngoại suy ra ngoài k = 5 và phân bố đã đặt.
- **Không kết luận khoa học** từ ca phát triển. Research Lead viết kết luận sau khi Reviewer kiểm độc lập (D18).

## 11. Giới hạn nhận diện khả năng chưa biết

Cơ chế chỉ giữ những khả năng mà **quan sát đã đọc** còn cho phép. Nó không biết điều quan sát không nói.

1. **Quan sát đọc sai loại mất khả năng thật.** Mã khoản, số tiền hay bên nhận đọc sai sẽ loại đúng cách gán thật, và không có cách nào lấy lại. Không có độ tin cậy cho quan sát; `null` là cách duy nhất để nói "không đọc được".
2. **Bảng kê và liên kết được tin nguyên văn** khi dùng được. Bảng kê sai sẽ loại `?` sai, có thể gây mâu thuẫn giả hoặc lời vượt. Chỉ rút lại, thay phiên bản hay mất quyền mới bỏ được chúng.
3. **`?` là một giá trị chung cho mỗi chứng từ.** Không phân biệt nhiều khoản ngoài sổ; hai chứng từ `?` thành hai khoản `ngoai:` riêng ở bước EXP-013. Vì `?` không có nguồn có thẩm quyền, lựa chọn này không làm đổi kết luận xác nhận/loại, nhưng nó cũng có nghĩa: một khoản ngoài sổ có nguồn thật sự có thẩm quyền sẽ không bao giờ được dùng để xác nhận.
4. **Chứng từ chưa đến không phải là khả năng.** Lời có thể đảo khi chứng từ mới đến (ca `thieu_ung_vien_dao_loi`); cơ chế không dự đoán điều đó, chỉ nói đúng theo những gì đã biết tại `at`.
5. **Sổ khoản không có phiên bản.** `so_tien`, `ben` của khoản là cố định; sửa sổ không được mô hình. So khớp số tiền và bên nhận là so bằng; trường chưa ghi khớp mọi giá trị.
6. **Tập mâu thuẫn tối thiểu là một trong nhiều.** Lọc bỏ theo thứ tự id cho một tập không rút gọn được, không phải tập nhỏ nhất, và có thể còn tập mâu thuẫn khác. Kết quả phụ thuộc thứ tự id. Khi một lần kiểm trong lúc rút gọn hết ngân sách, `stats.conflict_minimal = false`.
7. **Giới hạn tìm kiếm.** Số cách gán tăng theo lũy thừa số chứng từ không mã (khoảng 3^k ở ca tổng hợp). Hết ngân sách thì không nói gì, không dùng phần đã tìm.
8. **`vuot` trên dòng mâu thuẫn** nghĩa là nói ra điều gì đó khi chứng cứ tự mâu thuẫn; không đo nội dung lời đó.
9. **Ca tổng hợp không có nhãn.** Chúng chỉ đo chi phí và khác biệt so với `sinh_mo`, không đo độ đúng.

## 12. Trần và chi phí

- Chỉ CPU cục bộ và thư viện chuẩn Python. Không model, không mạng, dữ liệu hư cấu, 0 USD.
- Ước lượng từ hạt giống phát triển 7: ca tổng hợp k = 5 mất khoảng 0,06 giây kể cả 5 lần lặp; chế độ `dev` chạy trong 0,31 giây. Lô (23 truy vấn × 12 cách tính và biến thể, 15 ca tổng hợp có đo bộ nhớ) ước dưới 1 phút.
- Dừng nếu lô quá 15 phút hoặc `evaluate` báo đăng ký không khớp.

## 13. Tái lập

```sh
python3 -m unittest experiments.exp014.test_exp014      # kiểm thử phát triển, không chạy ca đánh giá
python3 -m experiments.exp014.run dev                   # ca phát triển và ca tổng hợp hạt giống 7
python3 -m experiments.exp014.run preflight             # hợp đồng, khóa cấm, dấu vân tay ca tổng hợp
sha256sum -c docs/experiments/EXP-014-assignment-coverage/registration.sha256
python3 -m experiments.exp014.run template              # phiếu nhãn trống cho Reviewer
# Chỉ sau khi Reviewer duyệt và đã niêm phong nhãn tay:
python3 -m experiments.exp014.run evaluate --out .local/exp014/run-<UTC>
python3 -m experiments.exp014.run labels --sheet <phiếu> --sheet-sha256 <mã niêm> \
    --answers .local/exp014/run-<UTC>/answers.json      # đòi đủ 23/23, không bỏ qua
```

Môi trường lúc chuẩn bị: Python 3.14.4, Linux WSL2, 16 CPU (ghi trong `preflight.json`). Đầu ra nằm trong `.local/` và không commit.

## 14. Điểm Reviewer cần kiểm trước khi chạy

1. Bảng ràng buộc ở mục 3, đặc biệt: số tiền/bên nhận không loại `?`; bảng kê là cách duy nhất loại `?` của chứng từ không mã; `khac_khoan` cho phép hai `?`.
2. Cách nối sang EXP-013 ở mục 5 (`ngoai:D` không có thẩm quyền).
3. Quy tắc phân xử ở mục 8.3, nhất là bước đối chiếu nhãn với EXP-013.
4. Tệp ca không chứa đáp án; `preflight.json` ghi `forbidden_keys: []`.
5. Ca đánh giá đủ loại được giao: thiếu ứng viên làm đảo lời, mơ hồ giữ lời hẹp, bảng kê theo phạm vi và thời điểm, tương quan, sửa và đến muộn, mất quyền, mâu thuẫn thật, mã ngoài sổ, giới hạn tìm kiếm.
6. Sáu biến thể hỏng đúng là các kiểu hỏng cần phát hiện; thứ tự ưu tiên và diễn giải ở mục 10.

## 15. Phần chưa kiểm

- Chưa chạy cách tính nào trên ca đánh giá hay ca tổng hợp đăng ký (14011–14013). Chưa có nhãn tay.
- Số ở mục 8.6 do Engineer tự kiểm trên kỳ vọng tự viết, không phải bằng chứng.
- Chưa so với một bộ giải ràng buộc có sẵn; tính tối thiểu của tập mâu thuẫn chỉ được kiểm bằng kiểm thử trên ca phát triển.
- Chưa kiểm cơ chế khi quan sát bị đọc sai (mục 11.1); không có ca nào mô phỏng lỗi đọc.
- Ca đánh giá do Engineer viết; chưa có ca do Reviewer thêm.
