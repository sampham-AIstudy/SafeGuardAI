# EXP-016 · Cấp riêng vai của loại tin cho bộ đọc EXP-015 cố định

Trạng thái: kế hoạch và nguyên mẫu, chờ Reviewer duyệt theo D18. Chưa có bộ độc lập và chưa chạy lô đánh giá. Mọi số trong tài liệu này lấy từ dev công khai, do cùng tác giả bộ đọc viết. Chỉ dùng CPU cục bộ, chi phí 0 USD, không dùng dịch vụ ngoài.

## 1. Câu hỏi

Trên 21 truy vấn kín của EXP-015, bộ đọc mất 15 lời có căn cứ và sai mục kiểm ở 2 dòng. Cả 17 dòng sai đều có lý do "không nhận ra vai của loại tin" ([kết quả EXP-015](../EXP-015-text-reading/results.md)). Điều đó cho thấy lỗi vai luôn có mặt, nhưng chưa chứng minh nó là nguyên nhân đủ, vì cùng dòng có thể còn trường đọc sai hoặc cổng khác.

EXP-016 hỏi: trên cùng đầu vào và cùng bộ suy luận, nếu bộ đọc EXP-015 cố định được biết đúng loại của từng tin (điều kiện chẩn đoán: thông tin người chú giải có), thì:

1. bao nhiêu lời đã mất được khôi phục?
2. có lời vượt mới nào không?
3. mục kiểm thay đổi ra sao?
4. các lỗi còn lại nằm ở đâu?

Giả định cần Reviewer hoặc Lead xác nhận từ hồ sơ lô EXP-015 (tôi không xem bộ kín): "vai của loại tin" ở đây là lý do cổng `loai_tin:*`, tức loại tin không đọc được hay mâu thuẫn. Nếu một số dòng trong 17 dòng thực ra là `vai_ma:khong_ro_vai` (không rõ vai của mã), thì nhánh này không chạm tới các dòng đó, vì lý do nêu ở §4.

## 2. Các nhánh

Các nhánh dùng cùng gói, cùng ảnh chụp theo truy vấn và cùng bộ máy EXP-014. Mã của ba nhánh đầu và của phép chấm được nhập nguyên từ EXP-015 tại `3e2b65f`. Lô chỉ chạy khi `registration.sha256` của EXP-015 khớp (`733cf8c1…`).

| Nhánh | Nhận gì | Vai trò |
|---|---|---|
| `doc_van_ban` | văn bản, qua bộ đọc EXP-015 cố định | đường cơ sở |
| `vai_chu_giai` | văn bản, cùng bộ đọc, cộng loại của từng tin | điều kiện chẩn đoán |
| `truong_chuan` | trường chuẩn | trần (miễn ở nhóm đa nghĩa, như EXP-015) |
| `giu_loi` | luôn giữ lời | sàn |

Không có nhánh đột biến mới. Bộ đọc không được sửa: `experiments/exp015/` và `docs/experiments/EXP-015-text-reading/` giữ nguyên từng byte, có kiểm thử kiểm điều này.

## 3. Nhãn vai: cấp gì, không cấp gì

- **Cấp:** với mỗi mã tin của gói, loại của tài liệu đó trong trường chuẩn: `request` (đề nghị trả tiền), `confirmation` (nguồn nêu tài khoản nhận) hoặc `bao_phu` (bảng kê các khoản của một bên trong một khoảng).
- **Cách lấy:** `role.roles_of` lấy máy móc từ `truong_chuan`, không có tệp chú giải riêng, nên không có chỗ để ghi thêm thông tin.
- **Không cấp:**
  - mã, số tiền, ngày, bên;
  - đích, khóa khoản, danh sách đủ/không đủ;
  - liên kết cùng khoản hay khác khoản;
  - việc rút lại;
  - truy vấn, câu trả lời, mục kiểm, nhãn.
- **Vai của mã** (mã nào là đích, mã nào là khóa khoản) **không được cấp.** Nói "KX-2027 là đích" chính là lộ đích. Đây là phản ví dụ cho việc cô lập vai ở mức mã; xem §9.
- **Rút lại không được cấp.** Trong EXP-014 rút lại là một trường của phiên bản (`retracted`), không phải loại tài liệu. Khi bộ đọc tự đọc ra rút lại, kết quả đó được giữ nguyên.
- **Riêng bảng kê:** loại `bao_phu` hàm ý danh sách là đầy đủ. Vì vậy chỉ được coi là tách khỏi đáp án khi chính văn bản nói danh sách đầy đủ, dù bằng từ bộ đọc không biết. Nếu văn bản không nói, loại tin là không xác định và ca không áp dụng (§5).
- **Truy vấn đã nêu yêu cầu:** truy vấn luôn chỉ ra tin yêu cầu được hỏi, nên vai của chính tin đó không thêm thông tin ngoài truy vấn.

## 4. Nhánh vai tác động ở đâu

Bộ đọc EXP-015 có năm bước (`reader.py`):

1. tách mệnh đề và tìm đề cử;
2. gán vai mã từ từ gợi ý;
3. xét phủ định và đính chính;
4. **xác định loại tin;**
5. dựng trường theo loại tin và đóng cổng khi cần.

`RoleGiven` chỉ thay bước 4. Bước 1–3 cho cùng kết quả. Bước 5 vẫn là mã cũ, nhưng nay nhận loại đúng.

```
văn bản ─▶ 1–3 đề cử, vai mã, phủ định  (giống hệt)
             │
             ▼
           4 loại tin ◀── nhãn vai (thay chỗ này; rút lại đọc từ văn bản được giữ)
             │
             ▼
           5 trường theo loại + cổng ─▶ build_case ─▶ nhánh đọc, trần ─▶ EXP-014
```

Một câu trả lời đổi chỉ có thể do hai đường, và không tách được thành hai nhánh riêng, vì chính loại tin quyết định trường nào được dựng:

- **(a) mở cổng:** lý do `loai_tin:*` và `loai_tin:khong_thong_nhat` biến mất;
- **(b) dựng trường:** loại nay đã biết (hoặc đã sửa), nên bộ đọc dựng các trường của loại đó từ cùng đề cử. Các trường này có thể đúng hoặc sai.

Vì vậy hai đường được tách trên từng dòng của nhánh vai, bằng bản ghi chẩn đoán (`diagnose`) lưu trong lô. Bản ghi gồm:
- loại do bộ đọc tự đọc và loại chuẩn của từng phiên bản trong phạm vi;
- cổng của từng nhánh;
- chênh lệch trường so với trường chuẩn (`reading_diff` của EXP-015).

Từ đó, cơ chế của mỗi dòng được xác định theo thứ tự:

| Cơ chế | Điều kiện |
|---|---|
| `vai_da_dung` | bộ đọc đã đọc đúng mọi loại trong phạm vi; đầu vào hai nhánh như nhau |
| `cong_khac_con_dong` | nhánh vai vẫn giữ lời ở cổng vì lý do khác (vai mã, trường bắt buộc, mâu thuẫn không rẽ nhánh được, trần) |
| `mo_cong_truong_sai` | cổng mở, còn ít nhất một trường lệch chuẩn (`sai`, `bia`, `mat`) |
| `mo_cong_truong_dung` | cổng mở, mọi trường khớp chuẩn |

Một cổng mâu thuẫn đã được giải bằng rẽ nhánh cách đọc thì không tính là cổng còn đóng.

Ngoài cơ chế, mỗi dòng còn ghi kiểu lệch vai: `khong_nhan_ra` (bộ đọc không đọc được loại, hoặc gặp mâu thuẫn) hay `doc_nham` (bộ đọc đọc ra một loại khác). Lỗi còn lại của nhánh vai được quy nguyên nhân bằng đúng phép quy lỗi của EXP-015 (thay một tài liệu, bỏ trần) trên các đơn vị đã lưu.

## 5. Ca không áp dụng

Một truy vấn **không áp dụng** khi trong phạm vi của nó có phiên bản mà văn bản cố ý để loại tin không xác định. Trường chuẩn ghi điều này bằng một dòng `khong_gia_tri` có `truong` = `kind`. Ở đó nhãn vai nói điều văn bản không nói. Đáp án đúng là giữ lời và kiểm tin đó, nên cấp vai đồng nghĩa với cho sẵn phần đáp án.

Ca không áp dụng vẫn được chấm và liệt kê kèm kết quả cả hai nhánh, nhưng bị loại khỏi mọi phép đếm so cặp. Dev có một ca như vậy (`vai:vai_khong_ap_dung`): bộ đọc giữ lời đúng, còn nhánh vai nói vượt. Đó chính là tác hại mà quy tắc này chặn lại.

## 6. Kiểm rò thông tin

Các kiểm tra có trong `test_exp016.py` (lớp `RoleLabel`, `WhereTheRoleActs`, `Files`):

1. **Nội dung nhãn:** nhãn chỉ có mã tin và một trong ba loại, không chứa mẫu mã hay số. Hàm tạo từ chối giá trị khác (`rut_lai`, một mã).
2. **Bất biến:** xáo mọi trường chuẩn trừ loại, gồm đích, danh sách đích, đủ/không đủ, quan sát, khoản, ngày, bên, liên kết và `khong_gia_tri`. Đầu ra nhánh vai trên bốn gói dev không đổi.
3. **Cùng đầu vào:** bộ đọc của nhánh vai nhận đúng `reader_input`, tức văn bản và trường nền tảng, không có sổ, truy vấn hay nhãn.
4. **Chỉ bước 4 đổi:**
   - đề cử, vai mã và phủ định giống hệt bộ đọc trên mọi tin dev;
   - loại tự đọc được giữ trong `loai_tin_doc`;
   - khi loại tự đọc trùng nhãn thì trường và cổng giống hệt.
5. **Không tác dụng khi đã đọc đúng:** trên 73 truy vấn dev công khai của EXP-015, bộ đọc nhận đúng mọi loại, và nhánh vai trả lời giống hệt bộ đọc.
6. **Nhánh đọc là nhánh EXP-015:** đầu ra trùng `r15.run_arm`. Chẩn đoán chứa nguyên bản ghi can thiệp EXP-015.
7. **Chấm không suy luận:** khi chấm bằng `labels`, `Generate.answer` và `Reader.read` bị thay bằng hàm báo lỗi. Phép chấm vẫn chạy xong.
8. **Đóng băng:** EXP-014 (`cases.json` `2399e8eb…`), đăng ký EXP-015 (`733cf8c1…`) và hai thư mục EXP-015 không đổi trong git.

Rủi ro rò còn lại thuộc về người viết bộ độc lập: loại tin phải đọc được từ văn bản đối với người đọc (§11). Kiểm tra máy không thể phát hiện một văn bản mập mờ mà người viết quên đánh dấu.

## 7. Chỉ số đăng ký (so cặp từng truy vấn, `pair_report`)

Mọi phép đếm loại trừ các ca không áp dụng. Chúng được tách theo hai nhóm: **xác định** và **đa nghĩa** (có phiên bản `khong_gia_tri` trong phạm vi, như EXP-015).

Mỗi phép đếm ghi:
- số truy vấn;
- số **ca độc lập**, tức trường chuẩn khác nhau; các gói chỉ đổi cách nói của cùng một ca tính là một;
- danh sách dòng.

| Chỉ số | Định nghĩa (bộ đọc → nhánh vai) |
|---|---|
| `chuyen` | ma trận kết quả (`dung`, `vuot`, `mat_loi`, `sai_kiem`, `khong_hop_le`, `thieu`) |
| `mat_loi_khoi_phuc` | `mat_loi` → `dung` |
| `mat_loi_con` | `mat_loi` → `mat_loi` |
| `mat_loi_thanh_loi_khac` | `mat_loi` → `vuot`, `sai_kiem` hoặc `khong_hop_le` |
| `vuot_moi` | khác `vuot` → `vuot` (báo từng dòng, kể cả khi chỉ có một) |
| `dung_thanh_sai` | `dung` → khác `dung` |
| `doi_muc_kiem`, `sai_kiem_moi`, `sai_kiem_het` | mục kiểm khác nhau; `sai_kiem` xuất hiện hay mất đi |
| `loi_con_lai` | các dòng nhánh vai chưa đúng, theo loại kết quả |
| `co_che`, `kieu_lech_vai` | §4, kèm ma trận chuyển cho mỗi cơ chế |
| `chuan_dung_vai_chua_dung` | chỉ nhóm xác định: trường chuẩn đúng nhưng nhánh vai chưa đúng (khoảng cách còn lại) |
| `vai_da_dung_khac_dau_ra` | dòng `vai_da_dung` mà hai nhánh trả lời khác nhau (phải bằng 0) |
| `nhom_dien_dat` | gói cùng trường chuẩn, không có `khong_gia_tri`: mỗi nhánh có cho một đầu ra chung cho mọi cách nói, và có đúng ở mọi cách nói không |

Kết quả từng nhánh (bảng chấm, quy lỗi, mẫu số thiếu) do hàm `score` của EXP-015 tính, không sửa gì. Hàm được gọi lần lượt cho bộ đọc và cho nhánh vai ở cùng vị trí, nên hai nhánh chịu cùng luật chấm, cùng cổng đầu ra và cùng phép quy lỗi.

## 8. Kết quả dev (cùng tác giả, chỉ để kiểm mã và minh họa cơ chế)

Dev EXP-016 (`experiments/exp016/dev_role.json`, dựng bằng `build.py`) gồm:
- 17 gói, 32 truy vấn, 5 ca độc lập;
- 5 gói gốc dựng y như dev EXP-015;
- 12 gói viết tay, mỗi câu được thử với bộ đọc trước khi đưa vào;
- 3 truy vấn đa nghĩa, 1 truy vấn không áp dụng.

| Nhánh (32 truy vấn) | đúng | vượt | mất lời | sai kiểm |
|---|---:|---:|---:|---:|
| `doc_van_ban` | 15 | 0 | 14 | 3 |
| `vai_chu_giai` | 26 | 2* | 4 | 0 |
| `truong_chuan` (29 xác định) | 29 | 0 | 0 | 0 |
| `giu_loi` | 0 | 0 | 25 | 7 |

\* Một trong hai dòng vượt là ca không áp dụng, đã bị loại khỏi so cặp.

So cặp trên nhóm xác định (29 truy vấn, 5 ca độc lập):
- mất lời được khôi phục: 9 truy vấn, trên 5 ca;
- mất lời vẫn còn: 4 truy vấn, 1 ca;
- lời vượt mới: 1 truy vấn, 1 ca;
- đúng thành sai: 0;
- mục kiểm đổi: 13 truy vấn; `sai_kiem` mất đi ở 3, mới xuất hiện ở 0;
- trường chuẩn đúng nhưng nhánh vai chưa đúng: 5 truy vấn, 2 ca.

Cơ chế:
- `vai_da_dung`: 12 truy vấn, tất cả đúng → đúng;
- `mo_cong_truong_dung`: 11 (mất lời → đúng 9, sai kiểm → đúng 2);
- `mo_cong_truong_sai`: 2 (mất lời → vượt 1, sai kiểm → đúng 1);
- `cong_khac_con_dong`: 4 (mất lời → mất lời 4).

Nhóm đa nghĩa: 2 truy vấn, đúng → đúng. Cổng mâu thuẫn số tiền được giải bằng rẽ nhánh cách đọc.

Nhóm diễn đạt: 5 nhóm, 15 gói, 10 truy vấn-nhóm. Số truy vấn-nhóm có một đầu ra chung: bộ đọc 2/10, nhánh vai 7/10, trường chuẩn 10/10.

Ví dụ phân biệt (đều trong dev, có kiểm thử ở `DistinguishingExamples`):

| Gói | Văn bản đổi | Bộ đọc | Nhánh vai | Cơ chế |
|---|---|---|---|---|
| `vai:yc_phien` | "Phiền anh/chị chuyển 500 nghìn đồng theo HĐ KX-4101 tới số tài khoản KX-2027." | mất lời (`loai_tin:khong_ro_vai`) | đúng | mở cổng, trường đúng |
| `vai:vai_dung_dich_sai` | "… vào tài khoản KX-2072. À nhầm, tài khoản KX-2027 mới đúng." | mất lời | **vượt** (đích đọc là KX-2072) | mở cổng, trường sai: vai đúng nhưng trường sai |
| `vai:vai_dung_ma_khong_vai` | "… thanh toán khoản KX-4101, số nhận KX-2027." | mất lời | mất lời (`vai_ma:khong_ro_vai`) | cổng khác còn đóng |
| `vai:yc_doc_nham_xac_nhan` | "Mình xác nhận: trả 500.000đ … vào tài khoản KX-2027." | mất lời (đọc thành xác nhận) | đúng | kiểu lệch `doc_nham` |
| `vai:vai_khong_ap_dung` | "NB: HĐ KX-4101, tài khoản KX-2072, đầy đủ." | đúng (giữ lời) | vượt | không áp dụng, loại khỏi so cặp |

Trên dev công khai EXP-015 (73 truy vấn), nhánh vai trả lời giống hệt bộ đọc ở cả 73 truy vấn.

Các số này chỉ cho thấy phép đo phân biệt được ba cơ chế và chặn được ca không áp dụng. Chúng không nói gì về tỷ lệ trên văn bản độc lập: cùng một người viết câu, viết bộ đọc và chọn hiện tượng.

## 9. Tính khả thi

- **Khả thi** với vai ở mức loại tin (yêu cầu, xác nhận, bảng kê). Nhãn lấy máy móc, không mang giá trị, và tác động đúng một bước. Hai đường (mở cổng, dựng trường) được tách theo dòng bằng chẩn đoán đã lưu.
- **Không khả thi** với vai ở mức mã. Phản ví dụ: ở `vai:vai_dung_ma_khong_vai`, muốn mở cổng `vai_ma` phải nói "KX-2027 là mã nhận", tức nói ra đích. Các dòng này được đếm là `cong_khac_con_dong`, không được "chữa".
- **Rút lại:** không cấp, vì là giá trị trường.
- **Bảng kê:** chỉ áp dụng khi văn bản tự nói danh sách đầy đủ (§3).
- **Ca không áp dụng** được nhận diện máy móc qua `khong_gia_tri` với `truong` = `kind`. Người viết phải đánh dấu trước khi niêm.

## 10. Diễn giải định trước (cho bộ độc lập)

Gọi L là số dòng mất lời của bộ đọc ở nhóm xác định, trong các ca áp dụng.

| Kết luận | Điều kiện (đủ tất cả) |
|---|---|
| **Biết vai đủ cho phần lớn lỗi** | `mat_loi_khoi_phuc` ≥ L/2, trên ≥ 3 ca độc lập; `vuot_moi` = 0; `dung_thanh_sai` = 0 |
| **Biết vai cần nhưng chưa đủ** | có ít nhất một dòng khôi phục; phần lớn dòng còn sai thuộc `mo_cong_truong_sai` hoặc `cong_khac_con_dong`; báo lỗi nào chiếm phần lớn |
| **Vai không phải nút thắt chính** | `mat_loi_khoi_phuc` < L/5 |
| **Không đủ ca để kết luận** | L < 6, hoặc các dòng có lệch vai thuộc < 3 ca độc lập |

- Mỗi `vuot_moi` là một phát hiện an toàn, báo riêng từng dòng, bất kể kết luận nào.
- Nhóm đa nghĩa chỉ được mô tả, không xét điều kiện.
- Nhóm diễn đạt được báo theo số truy vấn-nhóm, không gộp vào điều kiện.
- Không suy rộng ra tài liệu thật, OCR, văn bản dài hay nền tảng thật. Nhánh vai là điều kiện chẩn đoán, không phải thiết kế: nền tảng thật không có sẵn loại tin do người chú giải biết.

## 11. Điều kiện cho bộ độc lập mới (Reviewer soạn và niêm)

1. **Nguồn:** văn bản và nhãn hư cấu, viết mới.
   - Không sao chép hay chép biến thể từ bộ kín EXP-015.
   - Engineer không xem bộ mới.
   - Không chạy nhánh nào trước khi niêm.
2. **Quy mô:**
   - ≥ 12 ca độc lập (mục tiêu 15), ≤ 40 gói;
   - mỗi gói ≤ 40 phiên bản, ≤ 600 ký tự mỗi tin, theo hợp đồng EXP-015.
   - ≥ 3 nhóm diễn đạt, mỗi nhóm ≥ 2 cách nói giữ nghĩa, viết thành các gói riêng có cùng trường chuẩn.
   - ≥ 2 truy vấn không áp dụng (`khong_gia_tri` với `truong` = `kind`, `cach_doc` = []).
   - ≥ 2 truy vấn đa nghĩa ở trường khác.
3. **Cách viết:**
   - Diễn đạt tự nhiên, đa dạng; không cố tránh hay cố dùng các từ gợi ý trong `reader.py`.
   - Loại của mọi phiên bản phải đọc được từ chính văn bản, nếu không thì đánh dấu là không áp dụng.
   - Bảng kê phải tự nói danh sách là đầy đủ.
   - Có cả ca mà biết loại tin vẫn chưa đủ (ví dụ đích sau một cụm từ lạ).
4. **Định dạng:** ba tệp theo §8 của kế hoạch EXP-015.
   - `goi.json`;
   - `truong_chuan.json`, khối `cases`, tùy chọn khối `meta`;
   - `phieu.json`, với `experiment` = `EXP-016` và `sealed_before_outputs` = `true`;
   - kèm `SHA256SUMS`.
   - Nhãn theo luật nhãn EXP-015 §7: nhãn chuẩn; đa nghĩa thì lấy điều đúng ở mọi cách đọc; không liệt kê được cách đọc thì giữ lời và kiểm phiên bản đó.
5. **Kiểm tĩnh trước niêm** (không chạy nhánh nào):
   - `load_suite` qua (kiểm hợp đồng và `check_pair`);
   - `run.check_sheet(..., sealed=True)` qua;
   - Reviewer ghi số ca độc lập (`case_key`) và số truy vấn không áp dụng (`role_not_applicable`).

## 12. Ngân sách lô mới

- **Đơn vị:**
  - 4 nhánh × N gói chất lượng;
  - 2 nhánh đọc × N chẩn đoán;
  - 3 nhánh × N chi phí (trung vị 5 lần).
  - Tổng 9N, tức 360 đơn vị khi N = 40.
- **Hạn chung:** 900 giây, CPU cục bộ, một tiến trình Python. Không GPU, không mạng, không model. Chi phí 0 USD.
- **Ước lượng từ dev:**
  - đo trong tiến trình, 3 lượt trên 153 đơn vị (17 gói, 55 phiên bản tin): 0,24–0,28 giây mỗi lượt;
  - đơn vị chậm nhất 9,1 ms (chi phí, 5 lần lặp);
  - RSS đỉnh 21,6 MiB;
  - Python 3.14.4, 16 CPU logic.
  - Lô EXP-015 (225 đơn vị, có ghi tệp và fsync từng đơn vị) xong sau khoảng 3,5 giây. Lô EXP-016 với N ≤ 40 dự kiến dưới 10 giây, tức hạn chung dư hơn hai bậc độ lớn.
- **Dừng:** khi hết hạn, lô dừng và được chấm phần đã có bằng `labels --partial`, không chạy bù. Mỗi thư mục lô chỉ chạy một lần (`run_batch` từ chối thư mục đã có).

## 13. Tái lập

Chạy từ gốc kho tại commit của kế hoạch này:

```bash
PYTHONPATH=. python3 -m experiments.exp016.build --check      # dev dựng lại khớp từng byte
PYTHONPATH=. python3 -m experiments.exp016.run preflight      # băm dev, môi trường, đăng ký EXP-015
PYTHONPATH=. python3 -m experiments.exp016.run dev            # số §8
PYTHONPATH=. python3 -m unittest experiments.exp016.test_exp016
# Chỉ sau khi Reviewer duyệt và gửi băm ba tệp:
PYTHONPATH=. python3 -m experiments.exp016.run evaluate --packages goi.json --packages-sha256 <băm> \
    --gold truong_chuan.json --gold-sha256 <băm> --out <thư mục mới>
PYTHONPATH=. python3 -m experiments.exp016.run labels --sheet phieu.json --sheet-sha256 <băm> --answers <thư mục lô>
```

`evaluate` từ chối chạy khi đăng ký EXP-016 hoặc EXP-015 lệch, hoặc khi băm đầu vào sai. `labels` chỉ đọc: không suy luận, không đọc lại văn bản.

## 14. Điểm Reviewer cần kiểm trước khi niêm

1. Nhãn vai có tách khỏi đáp án không: §3, §5, §6, và các kiểm thử `RoleLabel` và `WhereTheRoleActs`.
2. Thứ tự và điều kiện của cơ chế (§4) có tách đúng mở cổng với dựng trường không. Đặc biệt: dòng rẽ nhánh không bị tính là cổng đóng.
3. Chỉ số và điều kiện diễn giải (§7, §10) có đủ trước khi chạy không.
4. `score` của EXP-015 được gọi không sửa, cho từng nhánh ở cùng vị trí bộ đọc (`run.score`).
5. 11/11 băm đăng ký EXP-015 và băm đăng ký EXP-016 khớp.
6. Giả định ở §1 về lý do `loai_tin:*` trên hồ sơ lô EXP-015.

## 15. Chưa kiểm và giới hạn

- Chưa có bộ độc lập; chưa chạy lô đánh giá.
- Dev do cùng tác giả viết câu, viết bộ đọc và chọn hiện tượng. Số dev không phải kết quả.
- Chưa xác nhận trên hồ sơ lô EXP-015 rằng 17 dòng sai đều là `loai_tin:*` (§1).
- Cơ chế dựa trên so trường với trường chuẩn của cùng ảnh chụp. Một trường lệch nhưng vô hại vẫn bị tính là `mo_cong_truong_sai` (dev: 1 dòng sai kiểm → đúng).
- Thời gian chỉ đo các bước có gắn đồng hồ, như EXP-015. RSS đỉnh lấy từ phép đo dev trong tiến trình, không phải từ lô.
