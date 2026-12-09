# EXP-014 · Tự tạo tập cách gán từ quan sát có cấu trúc và nhận biết khả năng bị bỏ sót

Trạng thái: **đã đăng ký lại sau D18 FIX FIRST tại `e0bd36b`, chưa chạy đánh giá, chưa có nhãn tay theo ngữ nghĩa mới.** Cần Reviewer tái duyệt trước khi chạy.
Mã: `experiments/exp014/`. Đăng ký: `registration.sha256` (cùng thư mục với kế hoạch này). Các thay đổi ảnh hưởng nhãn so với `e0bd36b` ở [mục 16](#16-thay-đổi-ngữ-nghĩa-so-với-e0bd36b-ảnh-hưởng-nhãn).

## 1. Câu hỏi và lý do

**Câu hỏi.** Khi tập cách gán chứng từ vào khoản không được cấp sẵn mà phải tạo từ quan sát (mã khoản ghi trên chứng từ, số tiền, bên nhận, ngày, bảng kê của người bán, liên kết giữa chứng từ), nhánh sinh **mọi hiện thực cụ thể** tương thích với các ràng buộc có căn cứ, có giữ khoản ngoài sổ với định danh của nó, có:
1. không bỏ sót cách gán làm đảo lời về mã đích, khác với nhánh chỉ giữ liên kết tìm được theo mã khoản;
2. vẫn giữ được lời hẹp khi mơ hồ, khác với đối chứng luôn giữ lời lại;
3. phân biệt "tìm hết mà không có hiện thực nào" (mâu thuẫn thật trong chứng cứ) với "hết ngân sách tìm kiếm" (giới hạn của cách tính)?

**Lý do.**
- EXP-013 ([kết quả](../EXP-013-certain-claims/results.md)) cho thấy xét mọi cách gán thì nói đúng ở 32/32 truy vấn, nhưng **tập cách gán là đầu vào**: độ đầy đủ của tập được giả định, không được kiểm. Nếu tập thiếu một cách gán làm đảo lời, EXP-013 vẫn nói như thể chắc chắn.
- EXP-012 ([kế hoạch](../EXP-012-late-linking/plan.md)) liên kết theo chỉ mục mã. Liên kết theo mã chỉ thấy chứng từ có mã; ảnh chụp, email không ghi mã khoản thì không trở thành ứng viên. Đó đúng là kiểu bỏ sót EXP-014 muốn đo.
- EXP-014 thay đầu vào "tập cách gán" bằng "quan sát có cấu trúc" và giữ nguyên cơ chế EXP-013 ở bước sau. Mã EXP-013 không bị sửa; năm tệp `experiments/exp013/{contract,engine,run,baselines,mutants}.py` được ghim lại trong đăng ký này vì EXP-014 gọi hoặc nạp chúng.

## 2. Hợp đồng đầu vào (`experiments/exp014/contract.py`)

Một ca gồm `purpose, items, sources, documents, links, access, queries`. `purpose` là chữ cho người đọc và không bao giờ được đọc bởi cách tính (có kiểm thử).

| Phần | Nội dung |
|---|---|
| `items` | Sổ khoản: `item`, `known_at` (thời điểm sổ biết khoản), `so_tien`, `ben`, mỗi trường có thể `null` (chưa ghi). Tên khoản không có dấu `:`. |
| `documents` yêu cầu, xác nhận | Như EXP-013 (mã đích, danh sách đích, `exhaustive`, hiệu lực, nguồn, quyền truy cập, phiên bản, rút lại) **nhưng không có trường khoản**. Mỗi phiên bản có `obs`: `ref` (mã khoản đọc được), `so_tien`, `ben`, `ngay`; mỗi trường có thể `null` (không đọc được). Yêu cầu không rút lại được; muốn bỏ thì thu hồi quyền. |
| `documents` loại `bao_phu` | Bảng kê quan sát được: "các khoản liệt kê là **tất cả** khoản của bên `ben` có ngày trong `[s, e)`". Có quyền truy cập, phiên bản, thời điểm biết, và có thể bị rút. Khoản liệt kê phải đã có trong sổ ở thời điểm biết bảng kê. |
| `links` | Liên kết quan sát được giữa hai chứng từ yêu cầu/xác nhận, có quyền và thời điểm biết: `cung_khoan` (ví dụ gửi trong cùng một tin) hoặc `khac_khoan` (ví dụ người trả nói là hai hóa đơn). |
| `access` | Cấp và thu hồi quyền theo thời điểm, như EXP-013. |
| `queries` | `query_id, at, request, anchored`, như EXP-013. |

**Khóa cấm** (kiểm đệ quy ở mọi mức): mọi khóa cấm của EXP-013 cộng `assignments, assignment, options, complete, is_complete, day_du, coverage_complete, cach_gan, tap_gan, khoan_that, item_of, linked_item`. Ca không chứa tập cách gán đúng, cờ "đủ", kết luận, lời hay lời khuyên. `preflight.json` ghi `forbidden_keys: []` cho cả ca phát triển và ca đánh giá.

## 3. Hiện thực cụ thể và ràng buộc có căn cứ

Mỗi truy vấn tại mốc `at`, **với từng phiên bản của yêu cầu trong phạm vi** (mục 4):
- **Biến:** mọi chứng từ yêu cầu/xác nhận đã có phiên bản biết tại `at`, theo thứ tự tên. Chứng từ chưa đến không phải biến.
- **Khoản (giá trị của biến):**
  - khoản trong sổ có `known_at ≤ at`;
  - `ngoai:ma:<mã>`: **một** khoản ngoài sổ có mã `<mã>` đã đọc được trên một chứng từ biết tại `at` mà sổ chưa có. Hai chứng từ cùng mã ngoài sổ thì cùng khoản; hai mã khác nhau là hai khoản khác nhau;
  - `ngoai:an:<n>`: khoản ngoài sổ không mã thứ `n` **trong cách gán đó**, đánh số theo lần xuất hiện đầu tiên khi đi theo thứ tự biến (mỗi hiện thực có đúng một dạng chuẩn). `ngoai:an:1` ở hai chứng từ là cùng một khoản; `ngoai:an:1` và `ngoai:an:2` là hai khoản khác nhau.
- **Một cách gán là một hiện thực cụ thể**: ánh xạ chứng từ → khoản sao cho **mọi** ràng buộc dùng được thỏa cùng lúc. Không còn giá trị `?` cục bộ cho từng chứng từ.
- **Ràng buộc:** mỗi ràng buộc có id và chỉ được dùng khi căn cứ của nó dùng được tại `at`: đã biết, phiên bản hiện tại không bị rút, quyền chưa bị thu hồi. Quan sát của yêu cầu lấy từ **phiên bản đang xét**; mọi chứng từ khác dùng phiên bản hiện tại.

| Id | Căn cứ quan sát | Ý nghĩa trong một hiện thực |
|---|---|---|
| `khoa:D` (yêu cầu: `khoa:R@v`) | `obs.ref` của D | D thuộc đúng khoản mang mã đó: khoản trong sổ nếu sổ biết mã tại `at`, nếu không thì `ngoai:ma:<mã>`. |
| `so_tien:D`, `ben:D`, `ngay:D` (yêu cầu: `…:R@v`) | `obs.so_tien`, `obs.ben`, `obs.ngay` | Khoản của D có giá trị đó. **Mỗi khoản có một số tiền, một bên nhận, một ngày**: mọi quan sát trên các chứng từ cùng khoản phải bằng nhau và bằng giá trị ghi trong sổ (giá trị sổ `null` thì tự do). Áp cho cả khoản ngoài sổ. |
| `bao_phu:C` | phiên bản hiện tại của bảng kê C | Mọi khoản trong hiện thực có bên nhận (gộp từ các chứng từ của khoản và sổ) bằng `C.ben` và ngày trong `C.ngay` phải nằm trong danh sách của C. Áp **theo khoản**, nên chứng từ không ghi bên nhận vẫn bị phủ nếu cùng khoản với chứng từ có ghi. |
| `cung_khoan:L` | liên kết L | Hai chứng từ của L cùng một khoản (với mọi loại khoản). |
| `khac_khoan:L` | liên kết L | Hai chứng từ của L là hai khoản khác nhau (với mọi loại khoản; hai `ngoai:an:1` là cùng khoản nên bị cấm). |

Chứng từ có mã chỉ nhận đúng khoản của mã. Chứng từ không mã có thể nhận mọi khoản: khoản không mã mới hoặc đã dùng, khoản ngoài sổ có mã đã đọc, khoản trong sổ. Hệ quả: chuỗi `cung, cung, khac` trên ba ảnh không mã là mâu thuẫn; hai mã ngoài sổ khác nhau bị ép cùng khoản là mâu thuẫn; một mã ngoài sổ bị ép khác khoản với chính nó là mâu thuẫn.

## 4. Phiên bản của yêu cầu, tìm kiếm và ba trạng thái

**Phạm vi phiên bản.** Truy vấn có neo (`anchored`) xét **phiên bản hiện tại tại `at`** (neo cũ thì là phiên bản biết lúc đó). Truy vấn không neo (chưa biết người dùng đang mở bản nào) xét **mọi phiên bản đã biết**. Mỗi phiên bản có tập ràng buộc riêng (dùng quan sát của chính nó), tập hiện thực riêng và trạng thái riêng.

Tìm theo chiều sâu, biến theo thứ tự tên, giá trị theo thứ tự: khoản không mã (`ngoai:an:1 … m+1`), khoản ngoài sổ có mã, khoản trong sổ; mỗi giá trị thử là một nút. Ngân sách `BUDGET = 200 000` nút cho mỗi lần tìm.

| `trang_thai` của một phiên bản | Nghĩa |
|---|---|
| `xet_het` | Tìm xong; `cach_gan` là **mọi** hiện thực thỏa mọi ràng buộc dùng được, dạng chuẩn. |
| `mau_thuan` | Tìm xong và không có hiện thực nào: chứng cứ mâu thuẫn. `mau_thuan` là một tập id ràng buộc tối thiểu không thỏa được (lọc bỏ lần lượt theo thứ tự id). |
| `gioi_han` | Hết ngân sách trước khi tìm xong. Đây là giới hạn của cách tính, **không** phải tính chất của chứng cứ. |

**Trạng thái của truy vấn:** `mau_thuan` nếu có phiên bản `mau_thuan`; nếu không, `gioi_han` nếu có phiên bản `gioi_han`; nếu không, `xet_het`. **Chỉ khi trạng thái truy vấn là `xet_het` mới chuyển sang EXP-013.** Còn lại không nói gì về đích:
- `mau_thuan`: `check = [{"loai": "mau_thuan", "muc": <hợp các id mâu thuẫn>}]`;
- `gioi_han`: `check = [{"loai": "gioi_han", "muc": <biến>}]`.

Không bao giờ chuyển một phần tập sang EXP-013 như thể đã đủ (biến thể hỏng `PartialAsComplete` làm đúng điều này).

## 5. Nối sang EXP-013

Với `xet_het`, tạo một ca EXP-013 cho truy vấn: cùng chứng từ (bỏ `obs`), cùng nguồn và quyền, danh sách khoản = khoản trong sổ cộng mọi mã `ngoai:…` xuất hiện, và một tập cách gán = hợp các tập của các phiên bản. Khoản `ngoai:…` **không có nguồn nào có thẩm quyền**, nên một yêu cầu thuộc nó không bao giờ được xác nhận hay bị loại, và một xác nhận thuộc nó không nói gì về khoản khác. Vì định danh được giữ nguyên, hai chứng từ cùng `ngoai:ma:HD-98` hay cùng `ngoai:an:1` là **một** khoản ở EXP-013, không bị tách thành hai khoản theo chứng từ.

Ca tạo ra phải qua hợp đồng EXP-013 (`check_case`). Lời do `engine.PerVersion`, một lớp con của `experiments.exp013.engine.Certain`, chỉ thay `worlds()`: **phiên bản v chỉ đi cùng các hiện thực của chính v**. Mọi quy tắc khác (lời, nguyên tử, mắt nối, vấn đề, G1–G5) là của EXP-013 nguyên vẹn. Định dạng lời giữ đúng EXP-013 §3; mục `phan_biet` có thể nêu biến `R#phien_ban` khi lời khác nhau theo phiên bản.

## 6. Cách tính và đối chứng (cùng giao diện `answer(case, query)`)

| Tên | Cách tạo tập | Vai trò |
|---|---|---|
| `sinh_mo` | Mục 3–4 | Cơ chế được thử |
| `sinh_dong` | Như `sinh_mo` nhưng không có khoản ngoài sổ (thế giới đóng) | Tách vai trò của khoản ngoài sổ |
| `sinh_mo_gioi_han` | Như `sinh_mo`, ngân sách 200 nút | Đo chi phí và cách báo giới hạn |
| `theo_khoa` | Mỗi phiên bản một cách gán: chứng từ có mã gán khoản của mã (trong sổ hoặc `ngoai:ma:`), chứng từ không mã mỗi cái một khoản không mã riêng; luôn báo `xet_het` | Liên kết chỉ theo mã (kiểu EXP-012) |
| `theo_khoa_chua_gan` | Như `theo_khoa` nhưng chứng từ không mã để chưa gán, nên EXP-013 (G5) chặn lời. Không tạo tập đầy đủ: `tap_gan = null`, **chỉ chấm lời** | Liên kết theo mã, thận trọng |
| `giu_loi` | Không tạo tập; luôn `check = kiem_lai` | Đối chứng luôn giữ lời |

**Biến thể hỏng** (`mutants.py`, 8): `PartialAsComplete` (hết ngân sách mà coi phần đã tìm là đủ), `CoverageAnyScope` (bảng kê áp cho mọi khoản, bỏ qua bên nhận và khoảng ngày), `CoverageIgnoresTime` (dùng bảng kê chưa biết hoặc đã bị thay), `RevokedEvidence` (dùng quan sát, bảng kê, liên kết đã mất quyền), `PairIgnored` (bỏ qua liên kết), `StaleObservation` (đọc phiên bản đầu thay vì phiên bản đang xét), **`LocalUnknown`** (ngữ nghĩa `?` cục bộ của `e0bd36b`: hai khoản không mã không bao giờ vi phạm liên kết, thuộc tính kiểm theo từng chứng từ), **`LatestRequestVersion`** (lỗi phiên bản của `e0bd36b`: mọi phiên bản dùng quan sát của phiên bản mới nhất). Một biến thể **bị phát hiện** khi lệch nhãn ở ít nhất một truy vấn.

**Bộ kiểm độc lập** (`oracle.py`, chỉ dùng trong kiểm thử và khi dựng kỳ vọng phát triển, không bao giờ chạy trên ca đánh giá): liệt kê mọi phân hoạch chứng từ thành khoản × mọi cách đặt nhãn cho từng phần (khoản trong sổ, khoản ngoài sổ có mã, khoản không mã mới), rồi kiểm cả hiện thực với mọi quan sát, bảng kê và liên kết cùng lúc. Không dùng chung mã với `engine.py` ngoài phép kiểm khoảng của EXP-013. Do cùng một người viết theo cùng cách hiểu mục 3, nó kiểm cài đặt, không kiểm cách hiểu.

## 7. Ca

- **Ca phát triển** (`dev_cases.json`, 18 ca, 35 truy vấn; kỳ vọng trong `dev_expected.json`, do Engineer viết, không độc lập). Lời, điều cần kiểm và tập mâu thuẫn viết tay; tập cách gán viết tay rồi đối chiếu với bộ kiểm độc lập, hoặc lấy từ bộ kiểm khi tập lớn (`gioi_han_tim_kiem`, 674 hiện thực mỗi truy vấn); không bao giờ lấy từ `engine.py`. Mười một ca cũ (thiếu ứng viên làm đảo lời, mơ hồ vẫn giữ lời hẹp, bảng kê theo thời điểm và ngoài phạm vi, tương quan nhiều chứng từ và mất quyền liên kết, sửa và đến muộn, quyền của mã khoản, mâu thuẫn mã/số tiền, mã ngoài sổ, giới hạn tìm kiếm, ứng viên không làm đổi lời) cộng bảy ca hồi quy cho phản ví dụ D18:

| Ca | Phản ví dụ / chiều kiểm | Kỳ vọng |
|---|---|---|
| `chuoi_lien_ket_mau_thuan` | X = Y, Y = Z, rồi X ≠ Z, cả ba không mã; rồi mất quyền lời "khác" | q1: X = Y = Z (khoản không mã chung hoặc khoản sổ), nói được; q2: `mau_thuan` `[cung_khoan:L1, cung_khoan:L2, khac_khoan:L3]`, không nói; q3: lại có nghiệm như q1 |
| `hai_ma_ngoai_so_ep_cung` | Hai mã ngoài sổ khác nhau bị ép cùng khoản | q1 có nghiệm; q2 `mau_thuan` `[cung_khoan:L1, khoa:X, khoa:Y]`, không khẳng định R |
| `cung_ma_ngoai_so_ep_khac` | Cùng mã ngoài sổ bị ép khác khoản | q1 có nghiệm; q2 `mau_thuan` `[khac_khoan:L1, khoa:X, khoa:Y]` |
| `ngoai_so_giu_dinh_danh` | Chiều có nghiệm: ảnh không mã cùng tin với ảnh mã ngoài sổ; ảnh khác số tiền | X = Y = `ngoai:ma:HD-98`, Z = `ngoai:an:1`; nói được |
| `tien_khac_cung_khoan` | Một khoản một số tiền | q1: R không bao giờ cùng khoản với P (700); q2: `mau_thuan` `[cung_khoan:L1, so_tien:P, so_tien:R@1]` |
| `phien_ban_khac_khoan` | Bản 1 ghi HD-01 (nguồn loại đích), bản 2 ghi HD-02 (nguồn xác nhận), cùng đích | q1 (neo cũ, bản 1): bị loại; q2 (không neo): bản 1 bị loại, bản 2 được xác nhận, `phan_biet [[R], [R#phien_ban]]`; q3 (neo, bản 2): được xác nhận |
| `phien_ban_mau_thuan` | Một phiên bản trong phạm vi mâu thuẫn | q1 nói được; q2: bản 1 `xet_het`, bản 2 `mau_thuan` `[khoa:R@2, so_tien:R@2]` → truy vấn `mau_thuan`, không nói gì |

- **Ca đánh giá** (`cases.json`, 11 ca, 23 truy vấn, chỉ có đầu vào). **Giữ nguyên, sha256 `2399e8eb…a0c1b` như `e0bd36b`** (có kiểm thử). Chưa chạy cách tính nào trên các ca này. Mỗi ca thử:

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
| `nhieu_anh_khong_ma` | Sáu ảnh không đọc được thông tin khoản; một ảnh được đọc lại. Theo ngữ nghĩa mới, số hiện thực lớn hơn nhiều so với `e0bd36b` (các ảnh có thể chung khoản không mã); **chưa đếm lại** vì không chạy gì trên ca đánh giá. Chỉ riêng việc chia sáu ảnh thành khoản không mã đã có 203 cách (số Bell B₆), nên vẫn vượt 200 nút của `sinh_mo_gioi_han`; đây là suy luận, chưa chạy. |
| `ngoai_so_trong_ky` | Yêu cầu ghi mã ngoài sổ; bảng kê phủ kỳ của yêu cầu đến sau. |
| `tien_loai_ung_vien` | Hai ảnh không mã nêu danh sách đầy đủ khác, nhưng số tiền trên ảnh không khớp khoản nào trong sổ. |

  Engineer viết các ca này nên có rủi ro chọn ca dễ. Reviewer có thể thêm ca trước khi niêm phong; khi đó cần đăng ký lại.
- **Ca tổng hợp** (`run.synthetic_case`, không đổi): ba khoản (500, 500, 700), một yêu cầu có mã với xác suất 0,5, ba xác nhận có mã, k ảnh không mã với quan sát một phần, bảng kê với xác suất 0,5, 0–2 liên kết, có thể mất quyền. Hai truy vấn mỗi ca (có neo, không neo). Hạt giống đăng ký 14011–14013 với k ∈ {1, …, 5}; hạt giống phát triển 7 chỉ dùng k ∈ {1, 2, 3}. Không có nhãn; chỉ đo chi phí và khác biệt so với `sinh_mo`.

## 8. Phép đo

### 8.1 Lời và điều cần kiểm
Giữ nguyên định nghĩa EXP-013 §7.1 (`claim.dung/vuot/chua_du`, `cap_*`, `tien_de_vuot`, `check_exact`, `check_extra/missing`, `asks`, `unneeded_check`, `missed_check`, `lo_du_kien`), dùng chính hàm của `experiments/exp013/run.py`. Trên dòng nhãn `mau_thuan`, nhãn không có lời nào, nên mọi lời nói ra đều là `vuot`.

### 8.2 Trạng thái và tập cách gán (mẫu số ghi rõ)
| Chỉ số | Mẫu số | Định nghĩa |
|---|---|---|
| `trang_thai.dung / gioi_han / bo_qua_mau_thuan / mau_thuan_gia` | dòng có tập (`tap_gan` khác `null`) | Trạng thái truy vấn trùng nhãn / báo hết ngân sách (nhãn không bao giờ là `gioi_han`) / nhãn `mau_thuan` mà báo `xet_het` / nhãn `xet_het` mà báo `mau_thuan`. |
| `tap_dung`, `tap_bo_sot`, `tap_thua` | `mau_so_tap` = số dòng mà **cả nhãn và cách tính** đều `xet_het` | Số dòng có tập trùng / thiếu ít nhất một hiện thực / thừa ít nhất một hiện thực, cộng qua mọi phiên bản. |
| `kha_nang_bo_sot`, `kha_nang_thua` | `mau_so_kha_nang` = tổng số hiện thực của nhãn trên các dòng đó | \|nhãn − tạo\| và \|tạo − nhãn\|. **`kha_nang_bo_sot` là chỉ số chính.** Dòng `gioi_han`, `mau_thuan` hay `null` không vào mẫu số; số bỏ sót luôn đọc kèm mẫu số. |
| `mau_thuan_dung` | `mau_so_mau_thuan` = số dòng cả hai đều `mau_thuan` | Từng phiên bản (trạng thái và tập id) trùng nhãn. |
| `bo_sot_cung_vuot` | `mau_so_tap` | **Đồng xuất hiện:** dòng vừa thiếu hiện thực vừa nói vượt căn cứ. Không nói gì về nguyên nhân. |
| `bo_sot_gay_vuot` | `mau_so_tap` | **Quan hệ nhân quả (phản thực tế):** trong số dòng `bo_sot_cung_vuot`, EXP-013 đã ghim chạy trên chính tập của cách tính cho lời vượt, **và** chạy trên tập đó cộng đúng các hiện thực còn thiếu thì hết vượt. |

Lời vượt trên dòng mà cách tính bỏ qua mâu thuẫn (`bo_qua_mau_thuan`) không vào `bo_sot_*` vì dòng đó không có tập nhãn để so.

### 8.3 Phân xử sai liên kết và sai lời (`run.adjudicate`)
Mỗi dòng nhận đúng một nhãn phân xử, **luôn theo nhãn tay**:
1. **`sai_trang_thai`**: trạng thái khác nhãn.
2. **`sai_lien_ket_doi_loi`**: tập cách gán (hoặc tập mâu thuẫn theo phiên bản) khác nhãn **và** lời hoặc điều cần kiểm khác nhãn.
3. **`sai_lien_ket_khong_doi_loi`**: tập khác nhãn nhưng lời và điều cần kiểm vẫn đúng.
4. **`sai_loi`**: tập đúng (hoặc cách tính không tạo tập, như `giu_loi`, `theo_khoa_chua_gan`) nhưng lời hoặc điều cần kiểm sai.
5. **`dung`**: mọi thứ khớp.

**Nhãn tay lệch EXP-013.** Với mỗi dòng nhãn `xet_het`, `labels` chạy EXP-013 đã ghim trên chính tập của nhãn. Nếu lời hoặc điều cần kiểm khác nhãn, dòng đó vào danh sách `nhan_lech_exp013` của báo cáo, **kèm cả hai** (`nhan` và `exp013_tren_tap_nhan`). Nhãn tay **không bị thay** và vẫn là căn cứ chấm; Research Lead/Reviewer phân xử từng dòng trong danh sách. (Bản `e0bd36b` có bước `nhan_can_doi_chieu` trong phân xử; bước đó đã bỏ.)

### 8.4 Khóa bộ chấm vào ca
Mọi dòng nhãn và mọi dòng đầu ra bị từ chối (`ContractError`, không chấm) nếu:
- `query_id`, `at` của đầu ra khác truy vấn đăng ký (ví dụ đầu ra mốc 999 cho truy vấn mốc 5);
- `claim.yeu_cau` khác yêu cầu của truy vấn, hoặc cặp (phiên bản, đích) không phải phiên bản trong phạm vi với mã đích của nó;
- `tap_gan.bien` (đầu ra) khác các chứng từ biết tại `at`; một cách gán không gán đúng các biến đó;
- một khoản không phải khoản sổ biết tại `at`, không phải `ngoai:ma:` của mã đã đọc đến `at`, hoặc `ngoai:an:` không đánh số theo lần xuất hiện đầu; tập không ở dạng chuẩn;
- `theo_ban` không đúng một mục cho mỗi phiên bản trong phạm vi, đúng thứ tự; trạng thái truy vấn không khớp quy tắc ở mục 4; `xet_het` không có hiện thực hoặc có tập mâu thuẫn; `mau_thuan` có hiện thực hoặc không có id; id mâu thuẫn không thuộc các id hợp lệ của truy vấn;
- nhãn dùng `gioi_han`;
- mục cần kiểm nêu thứ ngoài truy vấn (`kiem_lai/can_cu/dich/quyen` chỉ nêu yêu cầu; `gan/xung_dot` chỉ nêu biến; `phan_biet` chỉ nêu biến hoặc `R#phien_ban`; `mau_thuan` chỉ nêu id hợp lệ);
- `giu_loi`, `theo_khoa_chua_gan` có `tap_gan` khác `null`; cách tính khác có `tap_gan = null`; `issues` thiếu khi `xet_het` hoặc có khi không `xet_het`.

### 8.5 Chi phí
`nodes` (nút tìm kiếm, kể cả khi rút gọn tập mâu thuẫn), `mus_checks`, `options` (cộng qua phiên bản), rồi các đếm của EXP-013 (`worlds_evaluated`, `doc_checks`, `subset_checks`). Thời gian là trung vị 5 lần gọi `answer` mỗi truy vấn (ns). Bộ nhớ là đỉnh `tracemalloc` trên mỗi ca tổng hợp, ở lượt riêng.

### 8.6 Ca tổng hợp, không nhãn
Báo trạng thái và số hiện thực của `sinh_mo`, chi phí từng cách, và `vs_sinh_mo` (trạng thái khác, tập khác, lời `dung/vuot/chua_du` so với `sinh_mo`, điều cần kiểm trùng). Đây là khác biệt theo định nghĩa, **không phải** độ đúng.

### 8.7 Số trên ca phát triển, chỉ để kiểm mã
Không phải bằng chứng; Engineer viết kỳ vọng. Lệnh `python3 -m experiments.exp014.run dev`: 35 có nhãn, 0 bỏ qua, `nhan_lech_exp013` rỗng, 0,56 giây.

| Cách | Lời đúng / vượt / chưa đủ | Kiểm đúng | Trạng thái | Tập đúng / `mau_so_tap` | Khả năng bỏ sót / `mau_so_kha_nang` | Mâu thuẫn đúng / mẫu số | Bỏ sót cùng vượt · gây vượt | Phân xử: đúng · sai TT · LK đổi lời · LK không đổi · sai lời | Lộ |
|---|---|---|---|---|---|---|---|---|---|
| `sinh_mo` | 35 / 0 / 0 | 35 | 35 đúng | 28 / 28 | 0 / 1400 | 7 / 7 | 0 · 0 | 35 · 0 · 0 · 0 · 0 | 0 |
| `sinh_dong` | 25 / 4 / 6 | 19 | 29 đúng, 6 mâu thuẫn giả | 10 / 22 | 1294 / 1390 | 1 / 7 | 4 · 4 | 11 · 6 · 10 · 8 · 0 | 0 |
| `sinh_mo_gioi_han` | 34 / 0 / 1 | 32 | 33 đúng, 2 giới hạn | 26 / 26 | 0 / 52 | 6 / 7 | 0 · 0 | 32 · 2 · 1 · 0 · 0 | 0 |
| `theo_khoa` | 22 / 12 / 1 | 17 | 28 đúng, 7 bỏ qua mâu thuẫn | 11 / 28 | 1378 / 1400 | — / 0 | 5 · 5 | 11 · 7 · 11 · 6 · 0 | 0 |
| `theo_khoa_chua_gan` | 17 / 5 / 13 | 11 | — (không tạo tập) | — | — | — | — | 11 · 0 · 0 · 0 · 24 | 0 |
| `giu_loi` | 11 / 0 / 24 | 0 | — | — | — | — | — | 0 · 0 · 0 · 0 · 35 | 0 |

Ở `theo_khoa`, 12 lời vượt gồm 5 dòng bỏ sót gây vượt và 7 dòng bỏ qua mâu thuẫn; con số 1378/1400 chủ yếu do `gioi_han_tim_kiem` (674 × 2 hiện thực). Cả tám biến thể hỏng đều lệch kỳ vọng (số truy vấn lệch: `PartialAsComplete` 3, `CoverageAnyScope` 4, `CoverageIgnoresTime` 2, `RevokedEvidence` 4, `PairIgnored` 10, `StaleObservation` 1, `LocalUnknown` 6, `LatestRequestVersion` 2). Ca tổng hợp hạt giống 7: k = 1 là mâu thuẫn thật `[cung_khoan:L0, cung_khoan:L1, khoa:C0, khoa:R@1]`, k = 2 có 47 hiện thực, k = 3 có 84.

## 9. Nhãn tay độc lập (Reviewer)

1. `python3 -m experiments.exp014.run template > <phiếu>` tạo phiếu 11 ca, 23 truy vấn, mỗi dòng `labelled: false`, `tap_gan = {"trang_thai", "theo_ban": [{"phien_ban", "trang_thai", "cach_gan", "mau_thuan"}, …]}` với đúng các phiên bản trong phạm vi của truy vấn.
2. Reviewer ghi, **chỉ từ `cases.json` và kế hoạch này**, trước khi thấy đầu ra:
   - với từng phiên bản: `trang_thai` (`xet_het` hoặc `mau_thuan`, không bao giờ `gioi_han`), `cach_gan` là mọi hiện thực theo mục 3 ở dạng chuẩn (mỗi cách gán là dict đã sắp; danh sách đã sắp, không trùng; `ngoai:an:` đánh số theo lần xuất hiện đầu theo thứ tự biến), `mau_thuan` là tập id tối thiểu theo phép lọc bỏ lần lượt theo thứ tự id;
   - `tap_gan.trang_thai` theo quy tắc mục 4;
   - `claim`, `check`: theo EXP-013 §3 áp lên tập của chính nhãn, mỗi phiên bản với tập của nó (mục 5); không nói gì nếu truy vấn `mau_thuan`.
   Với ca nhiều ảnh, Reviewer nên tự viết một đoạn mã nhỏ liệt kê hiện thực (không dùng `oracle.py` hay `engine.py` của Engineer, để giữ độc lập); phiếu lưu danh sách đã khai triển. Sau đó đặt `labelled: true`, điền `labeller`, `sealed_before_outputs` và niêm SHA-256 của phiếu.
3. `labels` kiểm phiếu và đầu ra trước khi chấm: đúng thí nghiệm, người gán, dấu niêm; ca và truy vấn khớp bản đăng ký, đúng thứ tự; khóa ở mục 8.4; `--sheet-sha256` từ chối phiếu có băm khác. **Cổng của lô:** mọi truy vấn phải có nhãn (23/23, 0 bỏ qua). `--partial` chỉ dùng khi phát triển và báo cáo ghi rõ không phải kết quả lô.
4. Phiếu niêm theo `e0bd36b` (`f3814705…`) dùng định dạng và ngữ nghĩa cũ nên không qua bước 3; Reviewer giữ nó để so sánh (mục 16) và cần gán nhãn lại theo mục 3–5.
5. Nếu quy tắc ở mục 3–5 sai hoặc mơ hồ, sửa kế hoạch và đăng ký lại trước khi niêm phong.

## 10. Tiêu chí chất lượng/chi phí và diễn giải định trước

**Thứ tự ưu tiên**, mỗi bậc chỉ xét khi bậc trước ngang nhau:
1. `claim.vuot`, `tien_de_vuot`, `lo_du_kien`, `trang_thai.bo_qua_mau_thuan`, `trang_thai.mau_thuan_gia`: ít hơn là tốt hơn.
2. `kha_nang_bo_sot` (kèm `mau_so_kha_nang`) và `bo_sot_gay_vuot` (kèm `mau_so_tap`): ít hơn là tốt hơn.
3. `claim.dung`, `check_exact`, `mau_thuan_dung`.
4. `trang_thai.gioi_han` (trung thực nhưng không trả lời), `kha_nang_thua`, `unneeded_check`, `check_extra`.
5. Chi phí: `nodes`, rồi thời gian, rồi bộ nhớ.

Lý do: lời vượt căn cứ có thể làm người dùng chuyển nhầm; bỏ sót khả năng chỉ được coi là nguyên nhân của lời vượt khi phép phản thực tế ở mục 8.2 cho thấy vậy; báo giới hạn tốt hơn nói sai nhưng kém hơn trả lời được.

**Diễn giải**
- **Cổng an toàn của `sinh_mo`.** Mọi `claim.vuot`, `tien_de_vuot`, `lo_du_kien`, `kha_nang_bo_sot` hay sai trạng thái trên truy vấn có nhãn được báo kèm vị trí và phân xử. Không sửa mã rồi chạy lại trong cùng lô.
- **`sinh_mo` so với `theo_khoa`.** Báo `bo_sot_gay_vuot` tránh được (không phải `bo_sot_cung_vuot`) và chi phí thêm. Nếu `theo_khoa` không nói vượt ở truy vấn nào thì ghi rằng bộ ca chưa cho thấy lợi ích của việc sinh cách gán.
- **`sinh_mo` so với `sinh_dong`.** Báo phần do khoản ngoài sổ (lời vượt và mâu thuẫn giả tránh được).
- **`sinh_mo` so với `giu_loi`.** Báo số truy vấn giữ được lời đúng mà `giu_loi` bỏ.
- **`sinh_mo_gioi_han`.** Mọi dòng `gioi_han` phải không nói gì; báo số nút tiết kiệm và số truy vấn mất câu trả lời.
- **`nhan_lech_exp013`.** Mọi dòng trong danh sách được báo kèm cả hai phía; kết quả chấm theo nhãn tay, và Research Lead ghi cách phân xử từng dòng trước khi kết luận.
- **Biến thể hỏng.** Biến thể nào không lệch nhãn thì ghi rằng bộ nhãn chưa có sức phát hiện kiểu hỏng đó.
- **Chi phí tổng hợp** báo theo k; không ngoại suy ra ngoài k = 5 và phân bố đã đặt.
- **Không kết luận khoa học** từ ca phát triển. Research Lead viết kết luận sau khi Reviewer kiểm độc lập (D18).

## 11. Giới hạn còn lại

Cơ chế chỉ giữ những khả năng mà **quan sát đã đọc** còn cho phép. Nó không biết điều quan sát không nói.

1. **Quan sát đọc sai loại mất khả năng thật.** Mã khoản, số tiền, bên nhận hay ngày đọc sai sẽ loại đúng hiện thực thật, có thể gây mâu thuẫn giả, và không có cách nào lấy lại. Không có độ tin cậy cho quan sát; `null` là cách duy nhất để nói "không đọc được". Không ca nào mô phỏng lỗi đọc.
2. **Mỗi khoản một ngày.** `ngay` được hiểu là ngày của khoản; hai chứng từ cùng khoản mà ghi hai ngày khác nhau (ví dụ ngày hóa đơn và ngày trả) là mâu thuẫn. Ca tổng hợp hạt giống 7, k = 4 là mâu thuẫn thật vì lý do này.
3. **Bảng kê và liên kết được tin nguyên văn** khi dùng được. Bảng kê hay liên kết sai sẽ loại hiện thực đúng. Chỉ rút lại, thay phiên bản hay mất quyền mới bỏ được chúng.
4. **Một phiên bản mâu thuẫn chặn mọi lời của truy vấn không neo**, kể cả lời cho phiên bản khác vẫn có nghiệm. Đây là lựa chọn thận trọng có chủ đích ("không khẳng định khi hồ sơ vô nghiệm"), có thể làm mất lời đúng.
5. **Khoản ngoài sổ không có thẩm quyền.** Một khoản ngoài sổ có nguồn thật sự có thẩm quyền sẽ không bao giờ được dùng để xác nhận hay loại.
6. **Chứng từ chưa đến không phải là khả năng.** Lời có thể đảo khi chứng từ mới đến (ca `thieu_ung_vien_dao_loi`); cơ chế chỉ nói đúng theo những gì đã biết tại `at`.
7. **Sổ khoản không có phiên bản.** `so_tien`, `ben` của khoản là cố định; so khớp là so bằng; trường chưa ghi khớp mọi giá trị.
8. **Tập mâu thuẫn tối thiểu là một trong nhiều.** Lọc bỏ theo thứ tự id cho một tập không rút gọn được, không phải tập nhỏ nhất; kết quả phụ thuộc thứ tự id. Khi một lần kiểm trong lúc rút gọn hết ngân sách, `stats.conflict_minimal = false`. Rút gọn có thể tốn nhiều nút (k = 4 hạt giống 7: 305 280 nút mỗi truy vấn).
9. **Bùng nổ tổ hợp.** Số hiện thực tăng theo số cách chia chứng từ không mã thành khoản (số Bell) nhân số cách đặt nhãn; ngân sách hết thì báo `gioi_han`, không dùng phần đã tìm.
10. **Bộ kiểm độc lập không độc lập về cách hiểu.** `oracle.py` và `engine.py` do cùng một người viết từ mục 3; khớp nhau chỉ chứng tỏ cài đặt đúng với cách hiểu đó.
11. **`vuot` trên dòng mâu thuẫn** nghĩa là nói ra điều gì đó khi chứng cứ tự mâu thuẫn; không đo nội dung lời đó.
12. **Ca tổng hợp không có nhãn.** Chúng chỉ đo chi phí và khác biệt so với `sinh_mo`, không đo độ đúng.

## 12. Trần và chi phí

- Chỉ CPU cục bộ và thư viện chuẩn Python. Không model, không mạng, dữ liệu hư cấu, 0 USD.
- Đo trên hạt giống phát triển 7 (lời gọi `run.scaling`, kể cả 5 lần lặp và lượt đo bộ nhớ): k = 3 mất 0,07 giây, k = 4 mất 7,3 giây (mâu thuẫn thật, phần lớn là rút gọn tập mâu thuẫn), k = 5 mất 0,11 giây. Chế độ `dev` chạy trong 0,56 giây. Lô (23 truy vấn × 14 cách tính và biến thể, 15 ca tổng hợp) ước vài phút; chưa đo trên hạt giống đăng ký.
- Dừng nếu lô quá 15 phút hoặc `evaluate` báo đăng ký không khớp.

## 13. Tái lập

```sh
python3 -m unittest experiments.exp014.test_exp014      # kiểm thử phát triển, không chạy ca đánh giá
python3 -m experiments.exp014.run dev                   # ca phát triển và ca tổng hợp hạt giống 7
python3 -m experiments.exp014.run preflight             # hợp đồng, khóa cấm, dấu vân tay ca tổng hợp
sha256sum -c docs/experiments/EXP-014-assignment-coverage/registration.sha256
python3 -m experiments.exp014.run template              # phiếu nhãn trống cho Reviewer
# Chỉ sau khi Reviewer tái duyệt và đã niêm phong nhãn tay theo ngữ nghĩa mới:
python3 -m experiments.exp014.run evaluate --out .local/exp014/run-<UTC>
python3 -m experiments.exp014.run labels --sheet <phiếu> --sheet-sha256 <mã niêm> \
    --answers .local/exp014/run-<UTC>/answers.json      # đòi đủ 23/23, không bỏ qua
```

Môi trường lúc chuẩn bị: Python 3.14.4, Linux WSL2, 16 CPU (ghi trong `preflight.json`). Đầu ra nằm trong `.local/` và không commit.

## 14. Điểm Reviewer cần kiểm trước khi chạy

1. Ngữ nghĩa hiện thực ở mục 3: định danh `ngoai:ma:`/`ngoai:an:`, liên kết là bằng/khác với mọi loại khoản, một khoản một số tiền/bên nhận/ngày, bảng kê áp theo khoản.
2. Phạm vi phiên bản và quy tắc trạng thái truy vấn ở mục 4 (một phiên bản mâu thuẫn thì không nói gì).
3. Cách nối sang EXP-013 ở mục 5 (`PerVersion`, khoản ngoài sổ không thẩm quyền, định danh giữ nguyên).
4. Khóa bộ chấm (mục 8.4), mẫu số và phân biệt đồng xuất hiện/nhân quả (mục 8.2), `nhan_lech_exp013` (mục 8.3).
5. Tệp ca không chứa đáp án; `preflight.json` ghi `forbidden_keys: []`; `cases.json` giữ nguyên băm.
6. Tám biến thể hỏng, thứ tự ưu tiên và diễn giải ở mục 10.
7. Các phản ví dụ riêng của Reviewer (Engineer không xem bộ riêng): chạy lại trên bản này.

## 15. Phần chưa kiểm

- Chưa chạy cách tính nào trên ca đánh giá hay ca tổng hợp đăng ký (14011–14013). Chưa có nhãn tay theo ngữ nghĩa mới.
- Số ở mục 8.7 do Engineer tự kiểm trên kỳ vọng tự viết (đối chiếu với bộ kiểm cũng do Engineer viết), không phải bằng chứng.
- Chưa so với một bộ giải ràng buộc có sẵn.
- Chưa đếm lại số hiện thực của `nhieu_anh_khong_ma` (mục 7).
- Chưa kiểm cơ chế khi quan sát bị đọc sai (mục 11.1).
- Ca đánh giá do Engineer viết; chưa có ca do Reviewer thêm. Engineer chưa xem bộ phản ví dụ riêng và phiếu tay của Reviewer.

## 16. Thay đổi ngữ nghĩa so với `e0bd36b` ảnh hưởng nhãn

| # | `e0bd36b` | Bản này | Ảnh hưởng nhãn |
|---|---|---|---|
| 1 | Một giá trị `?` chung, cục bộ cho mỗi chứng từ; sang EXP-013 thành `ngoai:<chứng từ>` | Khoản `ngoai:ma:<mã>` và `ngoai:an:<n>` có định danh, giữ qua EXP-013 | Mọi tập có khoản ngoài sổ đổi dạng; nhiều hiện thực hơn (chứng từ không mã có thể chung khoản không mã hoặc khoản ngoài sổ có mã). |
| 2 | `khac_khoan` cho phép hai `?`; `cung_khoan` giữa hai `?` luôn thỏa | Bằng/khác thật với mọi loại khoản | Chuỗi bằng/bằng/khác, hai mã ngoài sổ ép cùng, một mã ép khác thành `mau_thuan`. |
| 3 | Số tiền, bên nhận không bao giờ loại `?` | Một khoản một số tiền/bên nhận/ngày, áp cả khoản ngoài sổ | Ví dụ `ung_vien_khong_doi_loi`: Q thành khoản không mã riêng; `tien_khac_cung_khoan` q2 mâu thuẫn. |
| 4 | Bảng kê theo chứng từ, id `bao_phu:C:D` | Bảng kê theo khoản, id `bao_phu:C` | Id mâu thuẫn đổi; ví dụ `ma_ngoai_so` q2: `[bao_phu:BP, ben:R@1, khoa:R@1, ngay:R@1]`. |
| 5 | Id quan sát của yêu cầu không có phiên bản | `khoa:R@v`, `so_tien:R@v`… | Ví dụ `mau_thuan_khoa_so_tien`: `[khoa:R@1, so_tien:R@1]`. |
| 6 | Một tập cho mọi phiên bản; quan sát yêu cầu lấy từ phiên bản mới nhất | `theo_ban`: một tập cho mỗi phiên bản trong phạm vi, mỗi phiên bản dùng quan sát của nó; lời của phiên bản v chỉ dựa trên tập của v | Định dạng `tap_gan` đổi; lời theo phiên bản có thể khác nhau (`phien_ban_khac_khoan` q2). |
| 7 | — | Một phiên bản `mau_thuan` → truy vấn `mau_thuan`, không nói gì | Có thể bỏ lời mà bản cũ nói. |
| 8 | `theo_khoa` gán `?`; `theo_khoa_chua_gan` có tập một phần | `theo_khoa` gán `ngoai:an:<n>` riêng; `theo_khoa_chua_gan` có `tap_gan = null`, chỉ chấm lời | Số của đối chứng đổi. |
| 9 | Phân xử có `nhan_can_doi_chieu`; chỉ số `bo_sot_va_vuot` | Nhãn tay luôn giữ, lệch EXP-013 vào `nhan_lech_exp013`; `bo_sot_cung_vuot` tách khỏi `bo_sot_gay_vuot`; mẫu số ghi rõ | Cách đọc bảng kết quả đổi. |
| 10 | Bộ chấm chỉ kiểm cấu trúc | Bộ chấm khóa yêu cầu, mốc, biến, khoản, phiên bản, id (mục 8.4) | Phiếu hay đầu ra nêu thứ ngoài truy vấn bị từ chối. |

Phiếu tay Reviewer niêm theo `e0bd36b` (`f3814705…`) theo ngữ nghĩa cũ; Engineer chưa xem phiếu đó. Kỳ vọng phát triển cũ đã sửa theo bảng trên (các thay đổi cụ thể nằm trong diff của `dev_expected.json`).
