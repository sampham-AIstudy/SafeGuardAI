# EXP-016 · Cấp riêng vai của loại tin cho bộ đọc EXP-015 cố định

Trạng thái: kế hoạch và nguyên mẫu, đã sửa theo D18 trên `743393e`, `7544ae2`, `3233959` và `95a6484` (§16), chờ Reviewer tái duyệt. Chưa chạy lô đánh giá. Engineer chưa xem bộ độc lập Reviewer đã niêm. Mọi số trong tài liệu này lấy từ dev công khai, do cùng tác giả bộ đọc viết. Chỉ dùng CPU cục bộ, chi phí 0 USD, không dùng dịch vụ ngoài.

## 1. Câu hỏi

Trên 21 truy vấn kín của EXP-015, bộ đọc mất 15 lời có căn cứ và sai mục kiểm ở 2 dòng. Cả 17 dòng sai đều có lý do "không nhận ra vai của loại tin" ([kết quả EXP-015](../EXP-015-text-reading/results.md)). Điều đó cho thấy lỗi vai luôn có mặt, nhưng chưa chứng minh nó là nguyên nhân đủ, vì cùng dòng có thể còn trường đọc sai hoặc cổng khác.

EXP-016 hỏi: trên cùng đầu vào và cùng bộ suy luận, nếu bộ đọc EXP-015 cố định được biết đúng loại của từng tin (điều kiện chẩn đoán: thông tin người chú giải có), thì:

1. bao nhiêu lời đã mất được khôi phục?
2. có lời vượt mới nào không?
3. mục kiểm thay đổi ra sao?
4. các lỗi còn lại nằm ở đâu?

Research Lead đã xác nhận trên hồ sơ lô: cả 17/17 dòng sai đều có lý do cổng `loai_tin:*`, tức loại tin không đọc được hay mâu thuẫn. Đây là bằng chứng **đồng xuất hiện**, không phải bằng chứng nguyên nhân. Dòng nào còn thêm `vai_ma:khong_ro_vai` (không rõ vai của mã) thì nhánh này không chạm tới lý do đó (§4).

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
- **Chỉ trong lịch sử được phép ở mốc:** với mỗi truy vấn, nhánh vai chỉ nhận nhãn của các tin có trong ảnh chụp của truy vấn đó (`run.visible_roles`). Đó là các tin đã biết ở mốc, trong cuộc trò chuyện chưa bị thu hồi, cộng tin yêu cầu được hỏi, tức đúng những văn bản bộ đọc đọc. Tin biết sau mốc hoặc thuộc cuộc trò chuyện đã thu hồi không có nhãn. Bản `743393e` cấp nhãn cho mọi tài liệu của ca; đây là lỗi D18 đã sửa.
- **Không cấp:**
  - mã, số tiền, ngày, bên;
  - đích, khóa khoản, danh sách đủ/không đủ;
  - liên kết cùng khoản hay khác khoản;
  - việc rút lại;
  - truy vấn, câu trả lời, mục kiểm, nhãn.
- **Vai của mã** (mã nào là đích, mã nào là khóa khoản) **không được cấp.** Nói "KX-2027 là đích" chính là lộ đích. Đây là phản ví dụ cho việc cô lập vai ở mức mã; xem §9.
- **Rút lại không được cấp.** Trong EXP-014 rút lại là một trường của phiên bản (`retracted`), không phải loại tài liệu. Khi bộ đọc tự đọc ra rút lại, kết quả đó được giữ nguyên.
- **Riêng bảng kê:** loại `bao_phu` hàm ý danh sách là đầy đủ. Vì vậy chỉ được coi là tách khỏi đáp án khi chính văn bản nói danh sách đầy đủ, dù bằng từ bộ đọc không biết. Nếu văn bản không nói, người viết phải đánh dấu loại tin không xác định (`khong_gia_tri`, `truong` = `kind`), và mọi truy vấn có phiên bản đó trong phạm vi là không áp dụng (§5). Máy không tự phát hiện được bảng kê thiếu cam kết đủ: phản ví dụ D18 ("tham khảo một phần" thay "trọn vẹn") vẫn cho `d_bi_loai` ở q2 nếu không đánh dấu. Khi đã đánh dấu, chỉ q2 bị loại; q1 và q3 không thấy bảng kê nên cũng không có nhãn của nó.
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

Vì vậy mỗi dòng ghi **ba sự kiện riêng**, không suy cái này từ cái kia (sửa D18 trên `743393e`):

1. **Cổng thực của hai nhánh**, lấy từ chính dòng đầu ra của từng nhánh: `dong` khi dòng giữ lời ở cổng (`cong` khác rỗng), `mo` khi không. Cổng mâu thuẫn đã được giải bằng rẽ nhánh cách đọc tính là `mo`. Ghi thành `cong` = `dong->mo`, `mo->mo`, `dong->dong` hoặc `mo->dong`. Chỉ `dong->mo` được gọi là **mở cổng**.
2. **Loại tin thực sự dùng**, theo từng tin trong phạm vi, cho cả hai nhánh, tính đúng như `build_case` (`r15.read_kind`, `run.effective_kind`):
   - bản rút lại không mang loại, nên lấy loại của phiên bản sớm hơn gần nhất có loại; nhãn ở phiên bản sớm hơn đó có thể mở cổng của bản rút lại;
   - ghi loại bộ đọc dùng, loại nhánh vai dùng, loại chuẩn, và phiên bản nguồn của mỗi loại (`nguon_loai_doc`, `nguon_loai_vai`, `lich_su_loai`);
   - ngoài loại hiệu lực đó, ghi **loại đọc trực tiếp ở từng phiên bản trong phạm vi** (`ban`), so với chuẩn của chính phiên bản: `rut_lai` nếu bản đó là rút lại, còn lại là loại tài liệu. Ghi cả lý do cổng loại tin của bản (`cong_loai`). Một bản không đọc ra loại vẫn giữ cổng `loai_tin:*` của nó dù tin mượn được loại từ bản trước (D18 trên `7544ae2`: đính chính P@2 không nhận ra sau xác nhận P@1);
   - **lệch loại** = bộ đọc lệch ở loại hiệu lực (`lech_loai_hieu_luc`) hoặc ở loại trực tiếp của một bản (`lech_loai_truc_tiep`); cả hai gộp trong `vai_doc_lech`. Rút lại đọc đúng là `rut_lai` thì không lệch trực tiếp; nếu loại hiệu lực mượn từ bản trước bị thiếu thì lệch hiệu lực. Kiểu lệch `khong_nhan_ra` (không ra loại) hay `doc_nham` (ra loại khác).
3. **Trường của nhánh vai so với trường chuẩn** (`run.determined_diff`): mọi trường xác định của mọi phiên bản trong phạm vi. Ở phiên bản có trường đa nghĩa, chỉ trường đa nghĩa không được kiểm (`truong_khong_kiem`); các trường còn lại vẫn kiểm. Khi chính loại tin đa nghĩa, cả phiên bản không kiểm được và dòng ghi `kiem_du` = false. `r15.reading_diff` (đóng băng) bỏ qua cả phiên bản; bản ghi đó vẫn được lưu nguyên trong `lech` cho phép quy lỗi EXP-015.

Kết quả và mục kiểm của hai nhánh là sự kiện thứ tư, ghi riêng (`ket_qua`, `doi_muc_kiem`). **Khôi phục lời mất** chỉ là `mat_loi -> dung`.

Nhãn cơ chế `co_che` chỉ tóm tắt ba sự kiện trên, theo thứ tự:

| Cơ chế | Điều kiện |
|---|---|
| `khong_so_duoc` | cặp không dùng được (§7): không có sự kiện nào được đếm |
| `thieu_chan_doan` | bản chẩn đoán của một nhánh thiếu hoặc không qua `diag_problem` (lý do ở `chan_doan_hong`); cổng và kết quả vẫn ghi, không kết luận trường nào đúng |
| `vai_da_dung` | bộ đọc đã dùng đúng mọi loại trong phạm vi |
| `cong_khac_con_dong` | `dong->dong`: nhánh vai vẫn giữ lời ở cổng vì lý do khác (vai mã, trường bắt buộc, mâu thuẫn không rẽ nhánh được, trần) |
| `dong_cong_moi` | `mo->dong`: loại đúng làm cổng khác đóng lại |
| `mo_cong_truong_dung` / `_truong_sai` / `_chua_kiem_du` | `dong->mo`, rồi theo sự kiện 3 |
| `doi_loai_truong_dung` / `_truong_sai` / `_chua_kiem_du` | `mo->mo` nhưng bộ đọc dùng loại sai: đổi loại khi cổng đã mở, không phải mở cổng |

Lỗi còn lại của nhánh vai được quy nguyên nhân bằng đúng phép quy lỗi của EXP-015 (thay một tài liệu, bỏ trần) trên các đơn vị đã lưu.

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
9. **Nhãn chỉ trong ảnh chụp:** ở từng truy vấn, mã tin được cấp nhãn trùng đúng mã tin bộ đọc nhận (lớp `D18Counterexamples`).
10. **Tham chiếu đã thu hồi:** một dòng đầu ra nêu phiên bản của tin yêu cầu khi cuộc trò chuyện của nó đã bị thu hồi, hay nêu tin hoặc liên kết thuộc cuộc trò chuyện đã thu hồi, được phát hiện ở mọi nhánh, kể cả bộ đọc cố định (§7).

Rủi ro rò còn lại thuộc về người viết bộ độc lập: loại tin phải đọc được từ văn bản đối với người đọc (§11). Kiểm tra máy không thể phát hiện một văn bản mập mờ mà người viết quên đánh dấu.

## 7. Chỉ số đăng ký (so cặp từng truy vấn, `pair_report`)

**Điểm riêng của từng nhánh** (bảng chấm, quy lỗi, mẫu số thiếu) do hàm `score` của EXP-015 tính, không sửa gì, trên mọi dòng của nhánh đó. Hàm được gọi lần lượt cho bộ đọc và cho nhánh vai ở cùng vị trí, nên hai nhánh chịu cùng luật chấm, cùng cổng đầu ra và cùng phép quy lỗi. So cặp không thay điểm riêng.

**Cặp dùng được.** Một cặp bộ đọc → nhánh vai chỉ được so khi cả hai dòng đều có, đều qua cổng đầu ra và phép chấm EXP-015, và không dòng nào nêu nội dung đã thu hồi. Mỗi nhóm ghi mẫu số `mau_so`:

| Trạng thái cặp | Nghĩa |
|---|---|
| `du_kien` | số cặp phải có |
| `du` | dùng được; chỉ các cặp này vào mọi phép đếm bên dưới |
| `thieu` | một nhánh thiếu đơn vị hoặc đơn vị lỗi |
| `hong` | một dòng không qua cổng đầu ra hay phép chấm (ví dụ thiếu `check`); không làm dừng báo cáo |
| `tham_chieu_thu_hoi` | một dòng nêu nội dung đã thu hồi ở mốc (dưới đây) |

Cặp không dùng được có `co_che` = `khong_so_duoc` và không bao giờ là một chuyển, một mục kiểm đổi hay một lời vượt mới.

**Mỗi mẫu số chỉ phụ thuộc hai nhánh của nó** (D18 trên `7544ae2`):
- cặp đọc–vai chỉ xét dòng của bộ đọc và nhánh vai;
- cặp vai–chuẩn có trạng thái và mẫu số riêng (`trang_thai_vai_chuan`, `mau_so_vai_chuan`, `cap_vai_chuan`), không xét bộ đọc;
- nhóm diễn đạt đếm từng nhánh trên chính các dòng của nhánh đó;
- lô dở theo cùng quy tắc (§12).

Mỗi cặp có đúng một trạng thái chính theo thứ tự `thieu` > `hong` > `tham_chieu_thu_hoi` > `du`, nên không cặp nào bị đếm hai lần. Trạng thái của từng dòng được ghi riêng (`trang_thai_dong`). Dòng lân cận của một dòng hỏng vẫn được so.

**Tham chiếu đã thu hồi** (`revoked_refs`). Cổng đầu ra EXP-015 cho phép nêu phiên bản của tin yêu cầu được hỏi ngay cả khi cuộc trò chuyện của nó đã bị thu hồi. Ví dụ D18: thu hồi chính R trước q2, trường chuẩn và nhánh vai trả `quyen R`, còn bộ đọc cố định trả `kiem_lai R@1`, lộ số phiên bản. EXP-016 coi đó là vi phạm quyền truy cập, liệt kê riêng theo từng nhánh (`tham_chieu_thu_hoi`), kể cả đường cơ sở cố định, và đưa cặp đó ra khỏi mọi phép đếm. Tham chiếu được dò trên mọi dòng có mặt, kể cả dòng hỏng (khi đó `trang_thai_dong` = `hong` và cặp vẫn tính là `hong`), từng phần riêng, nên phần hỏng của dòng không che phần còn lại. Nó không bao giờ được tính là cải thiện đọc. Được phép: mã trần của tin yêu cầu (`quyen [R]`, `kiem_lai [R]`), vì đó chính là truy vấn.

**Đơn vị độc lập.** Mỗi phép đếm ghi số truy vấn, số **ca gốc** (`ca_goc`) và danh sách dòng. Ca gốc lấy từ mã ca gốc niêm trước đầu ra (§11), không suy từ văn bản hay từ băm trường chuẩn. `run.base_ids` kiểm:
- mọi gói có mã;
- các gói cùng mã có cùng sự kiện và mốc (`events_key`: tài liệu theo mã, phiên bản theo số, liên kết, sự kiện quyền theo thời điểm, truy vấn, khoản, nguồn; bỏ `purpose` và thứ tự liệt kê);
- hai mã khác nhau không có cùng sự kiện.

Thiếu mã hay sai một điều trên thì số ca gốc là `null` và §10 chỉ mô tả.

| Chỉ số | Định nghĩa (bộ đọc → nhánh vai, trên cặp dùng được) |
|---|---|
| `chuyen` | ma trận kết quả (`dung`, `vuot`, `mat_loi`, `sai_kiem`) |
| `mat_loi_khoi_phuc` | `mat_loi` → `dung` |
| `mat_loi_con` | `mat_loi` → `mat_loi` |
| `mat_loi_thanh_loi_khac` | `mat_loi` → `vuot` hoặc `sai_kiem` |
| `vuot_moi` | khác `vuot` → `vuot` (báo từng dòng, kể cả khi chỉ có một) |
| `dung_thanh_sai` | `dung` → khác `dung` |
| `doi_muc_kiem`, `sai_kiem_moi`, `sai_kiem_het` | mục kiểm khác nhau; `sai_kiem` xuất hiện hay mất đi |
| `mo_cong` | cổng `dong->mo` (§4) |
| `loi_con_lai` | các dòng nhánh vai chưa đúng, theo loại kết quả |
| `co_che`, `kieu_lech_vai` | §4, kèm ma trận chuyển cho mỗi cơ chế |
| `mau_so_vai_chuan`, `cap_vai_chuan`, `chuan_dung_vai_chua_dung` | chỉ nhóm xác định, trên cặp vai–chuẩn dùng được (không xét bộ đọc): trường chuẩn đúng nhưng nhánh vai chưa đúng |
| `vai_da_dung_khac_dau_ra` | dòng `vai_da_dung` mà hai nhánh trả lời khác nhau (phải bằng 0) |
| `nhom_dien_dat` | gói cùng mã ca gốc, không có `khong_gia_tri`: theo nhánh, số truy vấn-nhóm dùng được (`du`), có một đầu ra chung, đúng ở mọi cách nói |

Mọi phép đếm loại các ca không áp dụng (§5) và tách hai nhóm **xác định** và **đa nghĩa** (có phiên bản `khong_gia_tri` trong phạm vi, như EXP-015).

## 8. Kết quả dev (cùng tác giả, chỉ để kiểm mã và minh họa cơ chế)

Dev EXP-016 (`experiments/exp016/dev_role.json`, dựng bằng `build.py`) gồm:
- 17 gói, 32 truy vấn, 5 ca gốc (mã ca gốc trong `dev_gold.json` `meta.ma_ca_goc`, kiểm `du`);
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

Mẫu số so cặp, nhóm xác định: dự kiến 29, dùng được 29, thiếu 0, hỏng 0, tham chiếu thu hồi 0. Không nhánh nào nêu nội dung đã thu hồi trên dev.

Mẫu số vai–chuẩn (`mau_so_vai_chuan`): dự kiến 29, dùng được 29, thiếu 0, hỏng 0, tham chiếu thu hồi 0; `cap_vai_chuan` 29, `chuan_dung_vai_chua_dung` 5 truy vấn trên 2 ca gốc. Đơn vị dùng được (`don_vi_dung_duoc`): chất lượng 68/68, chẩn đoán 34/34.

So cặp trên nhóm xác định (29 cặp, 5 ca gốc):
- mất lời được khôi phục: 9 truy vấn, trên 5 ca gốc;
- mất lời vẫn còn: 4 truy vấn, 1 ca gốc;
- lời vượt mới: 1 truy vấn, 1 ca gốc (`vai:vai_dung_dich_sai.q1`);
- đúng thành sai: 0;
- mở cổng (`dong->mo`): 13 truy vấn;
- mục kiểm đổi: 13 truy vấn; `sai_kiem` mất đi ở 3, mới xuất hiện ở 0;
- trường chuẩn đúng nhưng nhánh vai chưa đúng: 5 trên 29 cặp vai–chuẩn dùng được, 2 ca gốc.

Cơ chế:
- `vai_da_dung`: 12 truy vấn, tất cả đúng → đúng;
- `mo_cong_truong_dung`: 11 (mất lời → đúng 9, sai kiểm → đúng 2);
- `mo_cong_truong_sai`: 2 (mất lời → vượt 1, sai kiểm → đúng 1);
- `cong_khac_con_dong`: 4 (mất lời → mất lời 4).
- Dev không có dòng `doi_loai_*`, `dong_cong_moi` hay `*_chua_kiem_du` trong phép đếm. Các phản ví dụ D18 tạo ra chúng (§16) và có kiểm thử.

Nhóm đa nghĩa: 2 truy vấn, đúng → đúng, `mo_cong_truong_dung`. Cổng mâu thuẫn số tiền được giải bằng rẽ nhánh cách đọc. Số tiền đa nghĩa không được kiểm; đích vẫn được kiểm.

Nhóm diễn đạt: 5 nhóm, 15 gói, 10 truy vấn-nhóm, cả 10 dùng được ở cả ba nhánh. Số có một đầu ra chung: bộ đọc 2/10, nhánh vai 7/10, trường chuẩn 10/10.

§10 chạy trên dev chỉ để kiểm mã: L = 14, R = 9 (5 ca gốc), lệch loại trong L trên 5 ca gốc, khoảng `hon_mot_nua`, **không** có kết luận mạnh vì có 1 lời vượt mới. Đây không phải kết quả: cùng tác giả, và dev được chọn để có lỗi loại tin.

Ví dụ phân biệt (đều trong dev, có kiểm thử ở `DistinguishingExamples`):

| Gói | Văn bản đổi | Bộ đọc | Nhánh vai | Cổng · cơ chế |
|---|---|---|---|---|
| `vai:yc_phien` | "Phiền anh/chị chuyển 500 nghìn đồng theo HĐ KX-4101 tới số tài khoản KX-2027." | mất lời (`loai_tin:khong_ro_vai`) | đúng | `dong->mo`, trường đúng |
| `vai:vai_dung_dich_sai` | "… vào tài khoản KX-2072. À nhầm, tài khoản KX-2027 mới đúng." | mất lời | **vượt** (đích đọc là KX-2072) | `dong->mo`, trường sai |
| `vai:vai_dung_ma_khong_vai` | "… thanh toán khoản KX-4101, số nhận KX-2027." | mất lời | mất lời (`vai_ma:khong_ro_vai`) | `dong->dong` |
| `vai:yc_doc_nham_xac_nhan` | "Mình xác nhận: trả 500.000đ … vào tài khoản KX-2027." | mất lời (đọc thành xác nhận) | đúng | kiểu lệch `doc_nham` |
| `vai:vai_khong_ap_dung` | "NB: HĐ KX-4101, tài khoản KX-2072, đầy đủ." | đúng (giữ lời) | vượt | không áp dụng, loại khỏi so cặp (`mo_cong_chua_kiem_du`) |

Trên dev công khai EXP-015 (73 truy vấn), nhánh vai trả lời giống hệt bộ đọc ở cả 73 truy vấn.

Các số này chỉ cho thấy phép đo phân biệt được các cơ chế và chặn được ca không áp dụng. Chúng không nói gì về tỷ lệ trên văn bản độc lập: cùng một người viết câu, viết bộ đọc và chọn hiện tượng.

## 9. Tính khả thi

- **Khả thi** với vai ở mức loại tin (yêu cầu, xác nhận, bảng kê). Nhãn lấy máy móc, không mang giá trị, và tác động đúng một bước. Hai đường (mở cổng, dựng trường) được tách theo dòng bằng chẩn đoán đã lưu.
- **Không khả thi** với vai ở mức mã. Phản ví dụ: ở `vai:vai_dung_ma_khong_vai`, muốn mở cổng `vai_ma` phải nói "KX-2027 là mã nhận", tức nói ra đích. Các dòng này được đếm là `cong_khac_con_dong`, không được "chữa".
- **Rút lại:** không cấp, vì là giá trị trường.
- **Bảng kê:** chỉ áp dụng khi văn bản tự nói danh sách đầy đủ (§3).
- **Ca không áp dụng** được nhận diện máy móc qua `khong_gia_tri` với `truong` = `kind`. Người viết phải đánh dấu trước khi niêm.

## 10. Diễn giải định trước (cho bộ độc lập; theo đề xuất của Reviewer ở D18 trên `743393e`)

Tính bằng `run.conclusion`, in trong khối `muc_10` của báo cáo.

**Định nghĩa**, trên các cặp dùng được (§7), nhóm xác định, truy vấn áp dụng:
- **L** = số dòng bộ đọc mất lời (`mat_loi`);
- **R** = số dòng trong L mà nhánh vai đúng cả lời lẫn mục kiểm (`dung`).

**Luôn báo**, bất kể điều kiện:
- R/L, số ca gốc đóng góp vào R và vào L;
- từng lời vượt mới và từng dòng đúng thành sai;
- lợi và hại đặt cạnh nhau: lợi = `mat_loi_khoi_phuc`, `sai_kiem_het`; hại = `vuot_moi`, `dung_thanh_sai`, `sai_kiem_moi`, `mat_loi_thanh_loi_khac`;
- số dòng nêu nội dung đã thu hồi của từng nhánh (§7), không tính vào R.

**Điều kiện đủ dữ liệu, xét trước** (thiếu một điều thì chỉ mô tả, `ket_luan` = `chi_mo_ta`, kèm lý do):
1. lô đủ: không chấm `--partial`, và **số kết quả dùng được** bằng số dự kiến ở cả hai pha (`unit_usability`, khối `don_vi`). Một đơn vị dùng được khi đơn vị có mặt, có đủ số dòng dự kiến và **mọi dòng phải chấm** của nó qua cùng phép kiểm từng dòng (`check_rows`) mà so cặp, cơ chế và nhóm diễn đạt cũng dùng (D18 trên `3233959`):
   - chất lượng: riêng dòng trường chuẩn của truy vấn đa nghĩa được miễn theo §2 (`mien_cham`). Vẫn dò tham chiếu đã thu hồi trên dòng có mặt. Mỗi dòng phải chấm đi qua `arm_row`, tức cổng cấu trúc và ảnh chụp của EXP-015 (`r15.output_problem`) rồi bộ chấm;
   - chẩn đoán: mỗi nhánh đọc × gói × truy vấn qua `diag_problem`, kiểm kiểu và các trường con báo cáo thực sự đọc: `lech` và `lech_xac_dinh` (danh sách phần tử có `tin`, `phien_ban`, `truong`, `loai`), `vai` (đủ mọi tin và mọi phiên bản trong ảnh chụp, kể cả `ban`), `cong`, `dong`, `thay` và `bo_tran` (qua `r15.usable`, cùng cổng với quy lỗi EXP-015). Danh sách rỗng là bản ghi hợp lệ; `null` hay thiếu khóa là thiếu bằng chứng.
   Mỗi dòng hỏng được ghi gói, nhánh, truy vấn và lý do (`dong_hong`). Các dòng và cặp hợp lệ khác vẫn được chấm. Một đơn vị ghi lỗi vẫn là đơn vị "đã xong" với `load_run`, nhưng không phải kết quả dùng được (D18 trên `7544ae2`). Khi thiếu, R/L quan sát được vẫn được báo để mô tả;
2. không có cặp `thieu` hay `hong` ở nhóm xác định;
3. mã ca gốc dùng được (`base_ids` = `du`);
4. L ≥ 6;
5. lệch loại của bộ đọc có mặt ở các dòng của L trên ≥ 3 ca gốc.

**Ba khoảng không chồng nhau**, chỉ khi đủ điều kiện:

| Khoảng | Điều kiện | Đọc là |
|---|---|---|
| `duoi_mot_phan_nam` | 5R < L | biết loại khôi phục dưới 1/5 số lời mất |
| `tu_mot_phan_nam_den_mot_nua` | 5R ≥ L và 2R ≤ L | từ 1/5 đến đúng một nửa |
| `hon_mot_nua` | 2R > L | hơn một nửa |

**Kết luận mạnh** ("biết loại khôi phục phần lớn lời mất trên nhiều ca, không đánh đổi trong lô") cần thêm cả ba: khôi phục trên ≥ 3 ca gốc, 0 lời vượt mới, 0 dòng đúng thành sai. Có đánh đổi thì báo khoảng kèm lợi và hại cạnh nhau (`khoang_va_loi_hai`), không gộp thành một con số.

**Lô dở:** ghi các cặp thiếu theo trạng thái và chỉ mô tả.

**Không suy ra tính cần thiết.** Một lần khôi phục chỉ cho thấy can thiệp *đủ* cho dòng đó trong phép so này. Biết loại có *cần* hay không thì chưa được kiểm. 17/17 dòng sai EXP-015 có lý do loại tin chỉ là đồng xuất hiện (§1).

Thêm:
- Nhóm đa nghĩa và nhóm diễn đạt chỉ được mô tả, không vào điều kiện.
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
   - Reviewer ghi số ca gốc và số truy vấn không áp dụng (`role_not_applicable`).
6. **Hợp đồng metadata công khai: mã ca gốc.** Mỗi gói có một mã ca gốc do Reviewer gán trước mọi đầu ra. Các gói cùng mã là các cách nói của cùng một ca. Có hai cách cung cấp, ưu tiên cách đầu:
   - đã có sẵn trong `truong_chuan.json`, khối `meta`, khóa `ma_ca_goc`: `{"<mã gói>": "<mã ca gốc>", …}`, phủ mọi gói;
   - nếu không, một tệp riêng do Reviewer niêm trước khi chạy, ba tệp gốc giữ nguyên:
     ```json
     {"experiment": "EXP-016", "ma_ca_goc": {"<mã gói>": "<mã ca gốc>", "…": "…"}}
     ```
     Tệp này được truyền cho `evaluate` bằng `--base-cases` và `--base-cases-sha256`. Băm được kiểm trước khi chạy và ghi vào `batch.json`. `labels` chỉ dùng tệp đã ghi đó và kiểm lại băm.
   - Ràng buộc máy kiểm (`base_ids`): mã là chuỗi khác rỗng; phủ đúng các gói; cùng mã thì cùng sự kiện và mốc (`events_key`); khác mã thì khác sự kiện. `events_key` giữ mọi trường của ca trừ `purpose`, kể cả toàn bộ quyền của từng nguồn (phạm vi khoản và thời hạn); chỉ chuẩn hóa thứ tự của các danh sách không mang nghĩa thứ tự. Sai thì không có số ca gốc và §10 chỉ mô tả, lô vẫn chấm.

## 12. Ngân sách lô mới

- **Đơn vị:**
  - 4 nhánh × N gói chất lượng;
  - 2 nhánh đọc × N chẩn đoán;
  - 3 nhánh × N chi phí (trung vị 5 lần).
  - Tổng 9N, tức 360 đơn vị khi N = 40.
- **Hạn chung:** 900 giây, CPU cục bộ, một tiến trình Python. Không GPU, không mạng, không model. Chi phí 0 USD.
- **Ước lượng từ dev:**
  - đo trong tiến trình sau sửa D18, 3 lượt trên 153 đơn vị (17 gói, 55 phiên bản tin): 0,22–0,23 giây mỗi lượt;
  - đơn vị chậm nhất 7,4–7,8 ms;
  - RSS đỉnh 21,5 MiB;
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
# Chỉ sau khi Reviewer duyệt và gửi băm ba tệp (và tệp mã ca gốc nếu không có trong meta):
PYTHONPATH=. python3 -m experiments.exp016.run evaluate --packages goi.json --packages-sha256 <băm> \
    --gold truong_chuan.json --gold-sha256 <băm> [--base-cases ma_ca_goc.json --base-cases-sha256 <băm>] \
    --out <thư mục mới>
PYTHONPATH=. python3 -m experiments.exp016.run labels --sheet phieu.json --sheet-sha256 <băm> --answers <thư mục lô>
```

`evaluate` từ chối chạy khi đăng ký EXP-016 hoặc EXP-015 lệch, hoặc khi băm đầu vào (kể cả tệp mã ca gốc) sai. `labels` chỉ đọc: không suy luận, không đọc lại văn bản.

## 14. Điểm Reviewer cần kiểm khi tái duyệt

1. Nhãn vai có tách khỏi đáp án và chỉ thuộc lịch sử được phép ở mốc không: §3, §5, §6, các kiểm thử `RoleLabel`, `WhereTheRoleActs`, `D18Counterexamples`.
2. Ba sự kiện ở §4 (cổng thực, loại thực dùng có lịch sử rút lại, trường xác định) có ghi đúng và tách khỏi kết quả không.
3. Mẫu số so cặp, quy tắc cặp dùng được và tham chiếu đã thu hồi (§7); phép kiểm từng dòng dùng chung cho so cặp, cơ chế, số đơn vị dùng được và §10 (`check_rows`, §10 điều kiện 1).
4. Hợp đồng mã ca gốc (§11 mục 6) có dùng được cho bộ Reviewer đã niêm không: có sẵn `meta.ma_ca_goc` không, hay cần tệp riêng niêm trước khi chạy.
5. §10 có đúng đề xuất của Reviewer không.
6. `score` của EXP-015 được gọi không sửa, cho từng nhánh ở cùng vị trí bộ đọc (`run.score`); 11/11 băm đăng ký EXP-015 và băm đăng ký EXP-016 khớp.
7. Đầu ra của script kiểm trước và sau sửa (§16).

## 15. Chưa kiểm và giới hạn

- Chưa chạy lô đánh giá. Engineer chưa xem bộ độc lập; chưa biết nó có sẵn `meta.ma_ca_goc` hay cần tệp riêng.
- Dev do cùng tác giả viết câu, viết bộ đọc và chọn hiện tượng. Số dev không phải kết quả.
- 17/17 dòng sai EXP-015 có `loai_tin:*` là đồng xuất hiện, do Lead xác nhận; tôi không xem hồ sơ kín.
- Trường so với trường chuẩn của cùng ảnh chụp. Một trường lệch nhưng vô hại vẫn làm dòng thành `*_truong_sai` (dev: 1 dòng sai kiểm → đúng; phản ví dụ `quyen_khoa`: `C1@1.ben:bia`, vượt → đúng).
- Bảng kê thiếu cam kết đủ chỉ bị chặn khi người viết đánh dấu loại tin không xác định (§3); máy không tự phát hiện.
- `revoked_refs` xét mã tin, mã liên kết và phiên bản tin yêu cầu theo dạng của cổng đầu ra EXP-015. Một tham chiếu dạng khác (nếu cổng đầu ra cho qua) sẽ không bị bắt.
- `events_key` coi danh sách `dests`, `items`, `docs` và các quyền của một nguồn là không thứ tự, và giữ thứ tự của các sự kiện quyền cùng thời điểm.
- `diag_problem` kiểm kiểu, độ phủ của `vai` theo ảnh chụp và cổng đầu ra của `thay`/`bo_tran`. Nó không tính lại chẩn đoán, nên một bản ghi đúng dạng nhưng sai nội dung (ví dụ `lech_xac_dinh` = [] khi thực ra có trường lệch) vẫn được tin như bản ghi hợp lệ.
- Thời gian chỉ đo các bước có gắn đồng hồ, như EXP-015. RSS đỉnh lấy từ phép đo dev trong tiến trình, không phải từ lô.

## 16. Sửa theo D18 trên `743393e` (trước → sau, dev công khai)

Script của Reviewer (`kiem_dev_EXP016_743393e.py`) chạy nguyên trước và sau sửa. Script mở rộng `kiem_dev_EXP016_sau.py` in thêm các trường mới. Cả hai cùng đầu ra nằm trong `/home/g3m/OpenBot/Shared/EXP-016-D18/`. Mỗi dòng có kiểm thử hồi quy trong `D18Counterexamples`.

| Phản ví dụ | Trước (`743393e`) | Sau |
|---|---|---|
| Bỏ đơn vị bộ đọc của `vai:vai_dung_dich_sai` | 2 mục kiểm đổi, 1 lời vượt mới, chuyển `thieu->*` | 0 chuyển; mẫu số dự kiến 2, dùng được 0, thiếu 2 |
| Bỏ đơn vị vai của `thuong:quyen_khoa` | 2 `dung_thanh_sai` | 0; thiếu 2 |
| Xóa `check` của một dòng | `KeyError` trong `pair_report` | không lỗi; cặp `hong`, mẫu số dùng được 1, hỏng 1 |
| C1 của `quyen_khoa` đọc nhầm thành yêu cầu, cổng mở ở cả hai nhánh | `mo_cong_truong_sai` | `cong` = `mo->mo`, `doi_loai_truong_sai` (`C1@1.ben:bia`); vượt → đúng |
| P v2 rút lại, P v1 không có từ gợi ý | `vai_da_dung` dù cổng đóng → mở | `cong` = `dong->mo`, `mo_cong_truong_dung`; loại vai lấy từ `P@1:confirmation` theo lịch sử |
| R có số tiền đa nghĩa, đích đọc KX-2072 | `mo_cong_truong_dung` | `mo_cong_truong_sai`: `R@1.dest:sai`, không kiểm `R@1.so_tien` |
| Thêm "." vào `purpose`, đảo thứ tự tài liệu | 3 `case_key` khác nhau | `events_key` như nhau; độc lập tính theo mã ca gốc niêm sẵn |
| BP "tham khảo một phần", loại đánh dấu không xác định | nhãn BP cấp ở q1, q3 khi BP chưa hiện | nhãn chỉ cho tin trong ảnh chụp; q2 không áp dụng; q1, q3 vẫn đếm |
| Thu hồi chính R trước q2 (`vai:yc_phien`) | bộ đọc `kiem_lai R@1`, không được báo | vẫn là hành vi kế thừa của bộ đọc cố định, nay báo riêng `kiem_lai:R@1`; cặp `tham_chieu_thu_hoi`, không vào R |

### Vòng 2: D18 trên `7544ae2` (script Reviewer `kiem_dev_EXP016_7544ae2.py`, chạy nguyên)

| Phản ví dụ | Trước (`7544ae2`) | Sau |
|---|---|---|
| Một đơn vị chất lượng trường chuẩn lỗi (67/68 kết quả), chấm qua `labels` | `du_dieu_kien` = true, R/L 9/14, `hon_mot_nua` | `du_dieu_kien` = false, `chi_mo_ta` (`don_vi_chat_luong_khong_du`), R/L 9/14 vẫn báo, khoảng null |
| P@2 là đính chính bộ đọc không nhận ra, P@1 là xác nhận đọc được | `vai_da_dung`, `vai_doc_lech` = [], `vai_da_dung_khac_dau_ra` = 1 | `mo_cong_truong_dung`, `dong->mo`, lệch trực tiếp `P@2:khong_ro_vai->confirmation`, loại mượn `P@1:confirmation`; vào `L_lech_loai`; `vai_da_dung_khac_dau_ra` = 0 |
| Rút lại P@2 dùng P@1 (vòng 1) | `mo_cong_truong_dung` | giữ nguyên; lệch hiệu lực `P:khong_xac_dinh->confirmation`, không lệch trực tiếp |
| Đổi hạn quyền nguồn thành `[0,1001)` (lời chuẩn `d_duoc_xac_nhan` → `d_chua_duoc_xac_nhan`) | cùng `events_key`; cùng mã nhận, hai mã bác | khác `events_key`; cùng mã → `khong_tuong_duong`, hai mã → `du`; vẫn bất biến khi đổi thứ tự hay `purpose` |
| Bỏ đơn vị bộ đọc `quyen_khoa`, vai và chuẩn đủ 2/2 | `cap_vai_chuan` = 0 | `cap_vai_chuan` = 2, `mau_so_vai_chuan` dùng được 2 |
| `kiem_lai P@1` ở q2 sau khi P bị thu hồi | cặp `hong`, danh sách vi phạm quyền của nhánh vai rỗng | cặp vẫn `hong` (đếm một lần), danh sách ghi `kiem_lai:P@1` với `trang_thai_dong` = `hong`; q1 vẫn `du` |

### Vòng 3: D18 trên `3233959` (script Reviewer `kiem_dev_EXP016_3233959.py`, chạy nguyên qua `evaluate`/`labels`, gói `vai:vai_dung_dich_sai`)

| Phản ví dụ | Trước (`3233959`) | Sau |
|---|---|---|
| Lô nguyên | chất lượng 68/68, chẩn đoán 34/34, R/L 9/14, `hon_mot_nua` | giữ nguyên; `dong_hong` rỗng |
| Một đơn vị chẩn đoán nhánh vai lỗi | 33/34, khoảng null | giữ nguyên; `dong_hong` ghi q1, q2 `thieu_don_vi` |
| `vai` = null ở q1 trong bản chẩn đoán đã lưu | 34/34, `hon_mot_nua`; q1 `thieu_chan_doan` | 33/34, `chi_mo_ta` (`don_vi_can_thiep_khong_du`), R/L 9/14 vẫn báo; q1 `thieu_chan_doan` với lý do `vai:null`; q2 vẫn `mo_cong_truong_sai` |
| `lech_xac_dinh` = null ở q1 | 34/34, `hon_mot_nua`; q1 thành `mo_cong_truong_dung`, `kiem_du` = true | 33/34, `chi_mo_ta`; q1 `thieu_chan_doan`, không có `kiem_du`; q2 vẫn `mo_cong_truong_sai` |
| Bỏ `check` của q1 ở đầu ra trường chuẩn | chất lượng 68/68, `hon_mot_nua`; vai–chuẩn 28/29 | chất lượng 67/68, `chi_mo_ta` (`don_vi_chat_luong_khong_du`); vai–chuẩn 28/29, đọc–vai 29/29; q2 của trường chuẩn vẫn chấm `dung` |

### Vòng 4. D18 trên `95a6484`

Trên dev, khi bỏ `check` ở dòng chuẩn đa nghĩa `vai:da_nghia_hai_so_tien.q1`, hai mẫu số cặp xác định đều giữ 29/29. Sau sửa, chất lượng giữ 68/68 và §10 giữ khoảng của lô nguyên. Nếu cùng lỗi xảy ra ở dòng chuẩn xác định hoặc nhánh đọc hay nhánh vai của truy vấn đa nghĩa, chất lượng còn 67/68 và §10 chỉ mô tả.
