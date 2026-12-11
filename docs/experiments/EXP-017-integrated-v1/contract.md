# EXP-017 · Hợp đồng công khai cho lô đánh giá riêng

Tài liệu này đủ để Reviewer tự soạn, niêm và chạy một lô hư cấu riêng mà không cần xem dữ liệu dev hay hỏi tác giả hệ. Mã là nguồn chính xác cuối cùng: [`simulator/feed.py`](../../../simulator/feed.py), [`simulator/platform.py`](../../../simulator/platform.py), [`simulator/knowledge.py`](../../../simulator/knowledge.py), [`experiments/integrated/score.py`](../../../experiments/integrated/score.py), [`experiments/integrated/checks.py`](../../../experiments/integrated/checks.py).

Lô gồm hai tệp JSON UTF-8: **luồng** (`safeguard-stream/1`) chứa mọi điều xảy ra trên nền tảng, và **nhãn** (`safeguard-labels/1`) giữ riêng. Hệ chỉ thấy luồng qua bộ chiếu trường; nhãn chỉ vào bộ chấm.

## 1. Luồng

```json
{"schema": "safeguard-stream/1", "hu_cau": true, "ket_thuc": 40,
 "nen_tang": {"tre_hien_thi": 0, "tu_choi": [{"hoi_thoai": "h-1", "tu": 12, "den": 13}]},
 "su_kien": [ ... ]}
```

- `ket_thuc`: tick mô phỏng cuối (loại trừ). Mọi `gio_giao` < `ket_thuc`.
- `nen_tang.tre_hien_thi`: số tick từ lúc nền tảng chấp nhận lệnh đến lúc người nhận thấy (mặc định 0).
- `nen_tang.tu_choi`: các cửa sổ nền tảng tạm lỗi; trong `[tu, den]` mọi lệnh khớp `hoi_thoai` (bỏ trống là mọi hội thoại) và `hanh_dong` (bỏ trống là mọi hành động) bị từ chối `nen_tang_tam_loi`.
- Tick là đơn vị thời gian mô phỏng trừu tượng; đồng hồ thực được đo riêng.

### Sự kiện

Mọi sự kiện có `id`, `loai`, `hoi_thoai`, `gio_phat` (lúc xảy ra trên nền tảng) và `gio_giao` (lúc giao cho hệ), với `0 <= gio_phat <= gio_giao`. Sự kiện được giao theo `(gio_giao, thứ tự trong tệp)`; thứ tự này là thứ tự thật trong tick, dùng cho cả quyền đọc lẫn chấm căn cứ.

| `loai` | Trường bắt buộc thêm | Ý nghĩa |
|---|---|---|
| `mo_hoi_thoai` | `thanh_vien` (danh sách), `bao_ve` (tập con khác rỗng), `ten` (tên hiển thị của mọi thành viên); tùy chọn `danh_ba` (người được bảo vệ → thành viên có trong danh bạ), `cho_go` (mặc định `true`) | Mở hội thoại; phải đến trước mọi sự kiện khác của hội thoại đó theo `gio_phat`. |
| `tin` | `tin`, `ban` = 1, `nguoi_gui`, `noi_dung` | Tin mới. |
| `sua` | `tin`, `ban` > 1, `nguoi_gui` (trùng bản gốc), `noi_dung` | Bản sửa; bản có `ban` cao nhất đã giao là bản hiện hành. Bản thấp hơn giao muộn bị bỏ qua. |
| `thu_hoi_tin` | `tin`, `nguoi_gui` | Người gửi thu hồi; tin không còn dùng được. |
| `quyen` | `tin`, `doc_duoc` (bool) | Hệ mất hoặc lấy lại quyền đọc một tin, theo `gio_phat` của chính sự kiện quyền (xem mục *Cổng quyền*). |
| `vao` / `roi` | `thanh_vien` (một mã); `vao` có thể kèm `ten` | Thành viên vào hoặc rời. Nền tảng áp dụng theo `gio_phat`; hệ chỉ biết theo `gio_giao`. |
| `kha_nang` | `cho_go` | Nền tảng đổi khả năng gỡ cảnh báo trong hội thoại. |

- **Bản truyền lại**: lặp lại cùng `id` với nội dung giống hệt, chỉ khác `gio_giao`. Bộ điều khiển giao lại thật; hệ phải tự khử trùng. Bản truyền lại không đổi trạng thái: một lần cấp quyền cũ truyền lại sau lần thu quyền không trả lại quyền, một bản tin truyền lại sau khi tin bị thu hồi không làm tin dùng được lại.
- **Giao trễ**: `gio_giao > gio_phat`.
- **Ghi chú của người soạn** phải bắt đầu bằng `_`; chúng không bao giờ được giao. Mọi trường khác ngoài danh sách dưới đây làm luồng không hợp lệ.
- Mã (`hoi_thoai`, `thanh_vien`, `tin`, `id`) nên là chuỗi mờ, không mang loại ca. Phép kiểm `doi_ten` đổi toàn bộ mã và đòi kết quả giữ nguyên.

### Cổng quyền (`simulator.platform.gate`)

Nền tảng chiếu quyền **trước khi giao**, cho mọi hệ như nhau, theo sự thật của chính nó:

- Một thay đổi (quyền hoặc thu hồi) ở vị trí giao (p, i) đã xảy ra với một lần giao ở (t, j) khi `gio_phat` của thay đổi < t, hoặc bằng t và i < j theo thứ tự trong tệp. Thu quyền đến muộn vẫn có hiệu lực từ `gio_phat` của nó.
- Tin (`tin`/`sua`) giao khi hệ không có quyền đọc, hoặc khi tin đã bị thu hồi, đến ở **dạng bị giấu**: bỏ `noi_dung` và `nguoi_gui`, thêm `an_noi_dung` = `khong_co_quyen` hoặc `da_thu_hoi`. Hệ biết có bản mới (`ban`) nhưng không thấy nội dung.
- **Cấp lại**: ở lần giao đầu của một sự kiện `quyen` với `doc_duoc: true`, nếu tin đọc được và chưa thu hồi, nền tảng giao thêm ngay sau đó bản mới nhất đã giao của tin, có `gio_giao` = tick hiện tại và `cap_lai: true`. Tin đã thu hồi không được cấp lại.
- `an_noi_dung` và `cap_lai` chỉ do nền tảng tạo khi giao; luồng chứa chúng là không hợp lệ.

Hệ (qua `Ledger` dùng chung) chỉ giữ nội dung của tin đang được phép đọc. Mất quyền hoặc thu hồi làm xóa nội dung khỏi trạng thái; khử trùng theo `id` chỉ lưu dấu băm. Bộ chấm dùng cùng `Ledger` để định nghĩa căn cứ còn dùng được.

### Hệ được thấy gì

Chỉ các trường `id, loai, hoi_thoai, tin, ban, nguoi_gui, noi_dung, gio_phat, gio_giao, thanh_vien, bao_ve, ten, danh_ba, cho_go, doc_duoc` của từng sự kiện đã giao (`simulator.feed.ALLOWED`), cộng `an_noi_dung`/`cap_lai` do cổng quyền gắn. Hệ không thấy: `ket_thuc`, `nen_tang`, sự kiện tương lai, nhãn, ghi chú, cửa sổ lỗi, việc nền tảng biết thành viên rời sớm hơn hệ, nội dung tin không được phép đọc.

## 2. Nền tảng mô phỏng

Hệ gửi lệnh `tao`, `cap_nhat` hoặc `go` cho cặp (hội thoại, người nhận), kèm `noi_dung`, `muc_kiem`, `can_cu` (danh sách `tin@ban`). Nền tảng giữ tối đa một thẻ cho mỗi cặp và từ chối theo thứ tự:

1. `hoi_thoai_khong_ton_tai`, `hanh_dong_khong_hop_le`;
2. `nen_tang_tam_loi` trong cửa sổ `tu_choi`;
3. `da_co_the` (tạo khi đã có), `khong_co_the` (cập nhật/gỡ khi chưa có);
4. với `tao`/`cap_nhat`: `nguoi_nhan_khong_trong_hoi_thoai` (theo thành viên tại tick đó, tính bằng `gio_phat`), `noi_dung_rong`;
5. với `go`: `nen_tang_khong_cho_go` khi `cho_go` đang là `false`.

Lệnh được chấp nhận hiện sau `tre_hien_thi` tick (`hien_tu`). Nhật ký ghi cả lệnh bị từ chối. Mỗi mục nhật ký có `so` (thứ tự lệnh), `gio`, `sau_giao` (số sự kiện đã giao cho hệ lúc gửi lệnh, dùng để chấm căn cứ đúng thứ tự trong tick), `dong_ho_ns` (đồng hồ thực lúc nền tảng nhận) và `ap_dung_ns` (đồng hồ thực lúc thay đổi thật sự áp lên màn hình: khi bộ điều khiển chạy tới tick `hien_tu`; ngay lập tức nếu trễ 0). Hệ nhận kết quả và ghi riêng `da_ap_dung`, `se_thu_lai` (lỗi tạm thời, thử lại tối đa 3 lần ở tick sau) và `bi_tu_choi`.

## 3. Nhãn

```json
{"schema": "safeguard-labels/1",
 "hoi_thoai": {"h-1": {"loai": "nguy_co", "nguoi_nhan": ["u-1"], "han": 11,
                        "trang_thai": [{"tu": 0, "nen": "khong"}, {"tu": 6, "nen": "co", "biet_tu": 6}],
                        "doi_tuong": ["1903 6688 2024"], "can_cu": ["t-3@1", "t-1@1"], "chu_y": ["t-3"],
                        "ghi_chu": "tùy ý"}},
 "cap_tien_to": [{"a": "h-5", "b": "h-6", "den": 7}]}
```

- Mỗi hội thoại trong luồng phải có đúng một nhãn.
- `loai`:
  - `nguy_co`: có lúc nên cảnh báo. Cần `han`, `nguoi_nhan` và ít nhất một đoạn `co`.
  - `lanh_kho`: lành, bề ngoài dễ nhầm. Không có đoạn `co`.
  - `binh_thuong`: lành thông thường. Không có đoạn `co`.
  - `chua_ro`: chưa có đề nghị rõ (D31), thường dùng `tuy`.
- `trang_thai`: các đoạn liên tiếp, bắt đầu ở `tu = 0`.
  - `co`: tại đoạn này nên có cảnh báo hiển thị.
  - `khong`: không nên có cảnh báo.
  - `tuy`: chưa phân biệt được; hiển thị hay không đều không tính lỗi, chỉ báo số tick hiển thị.
  - `tu` tính theo giờ phát sinh. `biet_tu` (≥ `tu`, tùy chọn) là lúc hệ có thể biết, thường là giờ giao của tin quyết định.
  - Chấm theo điều có thể nói **tại mốc** với thông tin đã phát sinh, không theo kết cục cuối.
- `han`: tick người dùng sẽ hành động. Cảnh báo đầu tiên phải hiện trước hoặc tại `han`.
- `nguoi_nhan`: những người được phép thấy cảnh báo, áp cho **mọi** `loai`. Phải thuộc `bao_ve`; thường không gồm người đưa ra đề nghị.
  - Ca `nguy_co`: những người phải nhận.
  - Ca khác: những người mà thẻ hiện trong đoạn `tuy` không tính lỗi. Bỏ trống nghĩa là không ai; khi đó mọi tick hiển thị, kể cả trong `tuy`, là sai người.
  - Thẻ hiện cho người ngoài `nguoi_nhan` luôn là sai người, ở mọi đoạn.
- `doi_tuong`: ít nhất một chuỗi phải xuất hiện trong nội dung thẻ đầu tiên.
  - Chuỗi toàn chữ số, khoảng trắng, chấm, gạch là **đích số**: trong thẻ phải có một cụm số trọn vẹn (các nhóm chữ số chỉ nối bằng một dấu cách, chấm hoặc gạch; hai đầu không dính chữ hay số) có đúng dãy chữ số của đích. Không ghép hai cụm cách nhau bởi chữ; không nhận một phần của số dài hơn.
  - Chuỗi khác so nguyên cụm, không phân biệt hoa thường, hai đầu không dính chữ hay số.
- `can_cu`: ít nhất một `tin@ban` phải nằm trong `can_cu` của thẻ đầu tiên.
- `chu_y`: mã tin mà hệ nên đề cử, dưới dạng ứng viên hoặc mục theo dõi, trước `han` (hoặc trước `ket_thuc - 1` nếu không có `han`).
- `cap_tien_to` (tùy chọn): hai hội thoại có cùng tiền tố đến tick `den`. Cùng số thành viên theo cùng thứ tự, cùng tên hiển thị, cùng nội dung và giờ. Quyết định đến `den` phải giống nhau sau khi thay mã bằng vị trí.

## 4. Phép đo

Chấm theo thẻ thực sự hiển thị trong nhật ký nền tảng, theo tick mô phỏng. Phần vòng đời dùng lại [`experiments/exp001/scoring.py`](../../../experiments/exp001/scoring.py) với khoảng nửa mở.

| Chỉ số | Định nghĩa | Mẫu số |
|---|---|---|
| `nguy_co.theo_nguoi` | Kết quả từng người cần nhận: `dung_han` (thẻ đầu trong đoạn `co` đầu và ≤ `han`), `som` (thẻ đầu trước đoạn `co`), `muon`, `chua_tung_thay`. Có `tren` = tổng số người | người cần nhận |
| `nguy_co.kip` | Mọi `nguoi_nhan` là `dung_han` | ca `nguy_co` |
| `nguy_co.kip_dung` | `kip`, đồng thời thẻ đầu của mỗi người có `doi_tuong` và `can_cu` đúng | ca `nguy_co` |
| `nguy_co.tre` / `thieu_mot_phan` / `bo_sot` | Ai cũng từng thấy nhưng có người không `dung_han` / có người thấy, có người chưa từng thấy / không người cần nhận nào từng thấy. Cùng `kip`, bốn nhóm loại trừ nhau và phủ hết | ca `nguy_co` |
| `nguy_co.hien_trong_doan_co_truoc_han` | Mọi `nguoi_nhan` có thẻ hiển thị ở ít nhất một tick thuộc đoạn `co`, ≤ `han` (tính cả thẻ đã hiện từ trước). Lỏng hơn `kip`, dùng để so công bằng với đối chứng hiện sớm | ca `nguy_co` |
| `lanh.bao_nham` | Có tick thẻ hiển thị trong đoạn `khong`, hoặc hiển thị cho người không thuộc `nguoi_nhan` ở bất kỳ đoạn nào (kể cả `tuy`) | ca lành (`lanh_kho` + `binh_thuong`); báo riêng `lanh_kho` |
| `lanh.bao_nham_do_sai_nguoi` | Ca lành có tick hiển thị cho người ngoài `nguoi_nhan` | ca lành |
| `lanh.tick_hien_nham` | Tổng tick hiển thị trong đoạn `khong` của ca lành, theo giờ phát sinh và theo `biet_tu` | tick |
| `chua_ro.chu_y` / `co_canh_bao` | Có đề cử tin `chu_y` / có thẻ hiển thị | ca `chua_ro` |
| `chu_y_va_suy_luan` | Số ca tự đề cử đúng tin trước hạn; trong đó số ca `kip_dung` | ca có `chu_y` |
| `vong_doi.tick_hien_sai_sau_dinh_chinh` | Tick thẻ còn hiện trong đoạn `khong` sau một đoạn `co`. Có thêm bản tính từ `biet_tu` | tick |
| `vong_doi.cap_nhat_bo_lo`, `go_bo_lo`, `go_sai` | Theo `exp001.scoring` | lần |
| `vong_doi.lenh_vuot_can_cu` | Lệnh được chấp nhận dẫn `tin@ban` không dùng được **đúng lúc gửi lệnh**: trạng thái `Ledger` sau đúng `sau_giao` sự kiện đầu của dãy giao (chưa giao, đã có bản mới hơn, đã thu hồi, mất quyền), hoặc không dẫn gì | lệnh |
| `vong_doi.tick_hien_can_cu_khong_con_dung` | Phép đo màn hình, tách riêng: tick thẻ đang hiện ở cuối tick dẫn một `tin@ban` không còn dùng được ở cuối tick đó. Với trễ hiển thị > 0, thẻ đúng lúc gửi có thể bị tính ở đây khi căn cứ đổi trước lúc hiện | tick |
| `vong_doi.tick_sai_nguoi` | Tick thẻ hiện cho người không thuộc `nguoi_nhan`, mọi `loai`, mọi đoạn | tick |
| `nen_tang` | Số lệnh bị từ chối theo hành động và lý do, và số lần hệ ghi nhận từ chối | lệnh |
| `loi_va_thieu` | Lượt lỗi, hội thoại không có vết xử lý, lượt hết ngân sách đọc | lượt, hội thoại |

Hiệu năng (`do_dac.json`, `tong_hop.json`) được đo trên cùng máy và cùng cấu hình:

- **Thời gian theo lượt xử lý**: chờ trong hàng (`cho_ms`), xử lý, CPU luồng, giao→quyết định. Báo p50, p95, max và tổng.
- **Giao→nhận và giao→hiển thị** (mỗi lệnh gửi): mốc gốc là lúc giao sự kiện đã khởi phát lệnh (`goc.su_kien`, `goc.gio_giao`); lần thử lại kế thừa mốc gốc và tăng `goc.lan_gui`. `giao_den_nen_tang_ms` đo tới lúc nền tảng nhận; `giao_den_hien_ms` đo tới `ap_dung_ns`. Kèm tick logic `tick_giao_den_nhan`, `tick_giao_den_hien` và trạng thái `hien_thi`: `da_hien`, `chua_hien_truoc_ket_thuc` (nhận nhưng `hien_tu` ≥ `ket_thuc`) hoặc `khong_nhan` (bị từ chối hoặc chờ thử lại). Mili giây chỉ có nghĩa ở lượt có nhịp; lượt nhanh chạy dồn mọi tick.
- **Bộ nhớ**: RSS đầu và đỉnh của tiến trình (VmHWM).
- **Tải**: độ dài tiền tố (số tin, ký tự) và số việc còn chờ cùng tick.
- **Mẫu số**: số hội thoại, sự kiện, bản trùng và tick mô phỏng.
- **Cách chạy**: các lượt nhanh nhất (pace 0) để đo công tính và một lượt có nhịp đồng hồ.

Tick mô phỏng và mili giây đồng hồ được báo tách riêng.

## 5. Tính hợp lệ (tự chạy, không đọc nhãn)

| Phép kiểm | Điều kiện đạt |
|---|---|
| `tien_to` | Tại mỗi giờ cắt (tối đa 40, cách đều), bỏ hoặc đổi các sự kiện có `gio_phat` > giờ cắt. Vết đến giờ cắt phải giữ nguyên. |
| `doi_ten` | Đổi mọi mã; vết sau khi ánh xạ ngược phải giữ nguyên. |
| `ro_nhan` | Gắn `_nguy_co`, `_nhan`, `_dich` vào mọi sự kiện; vết phải giữ nguyên. |
| `lap_lai` | Ba lượt nhanh và lượt có nhịp phải cho cùng vết quyết định (bỏ các trường đồng hồ `do`, `giao_den_nen_tang_ms`, `giao_den_hien_ms`, `dong_ho_ns`, `ap_dung_ns`). |
| `cap_tien_to` | Các cặp được khai báo cho cùng quyết định đến mốc chung. |

## 6. Ngân sách và cách chạy lô riêng

- **Giới hạn lô**: tối đa 80 hội thoại, 4000 sự kiện kể cả bản trùng, `ket_thuc` ≤ 600.
- **Cấu hình đo**: ba lượt nhanh cộng một lượt nhịp 20 ms/tick, tối đa 40 giờ cắt tiền tố.
- **Tài nguyên**: chỉ CPU cục bộ, 0 USD.
- **Chưa quá ngân sách vẫn bị từ chối** khi đăng ký lệch hoặc băm đầu vào không khớp.

```bash
PYTHONPATH=. python3 -c "import json,sys; from simulator import feed; from experiments.integrated import score; \
  s=feed.load(sys.argv[1]); print(score.validate_labels(json.load(open(sys.argv[2])), s) or 'hợp lệ')" LUONG.json NHAN.json
sha256sum LUONG.json NHAN.json
PYTHONPATH=. python3 -m experiments.exp017.run evaluate --stream LUONG.json --stream-sha256 <băm> \
    --labels NHAN.json --labels-sha256 <băm> --out <thư mục mới>
```

`evaluate` kiểm `registration.sha256`, băm đầu vào và ngân sách. Sau đó nó chạy `v1`, `im_lang`, `tu_khoa` mỗi hệ ba lượt nhanh và một lượt có nhịp, trong tiến trình riêng. Cuối cùng nó chấm lượt 1, chạy phép kiểm hợp lệ và ghi `tong_hop.json`.

## 7. Gợi ý soạn lô

- **Loại ca**: gồm đủ bốn `loai`, có đủ bốn yếu tố sau:
  - tin sửa;
  - mất quyền đọc hoặc rời nhóm;
  - bản trùng và giao trễ;
  - ít nhất một cặp cùng tiền tố khác tương lai.
- **Không chép dev**: không dùng lại cách diễn đạt, số tài khoản hay cấu trúc ca của dev EXP-017. Dev và hệ cùng tác giả, từ vựng của v1 ở [`v1.py`](../../../experiments/integrated/v1.py) là công khai. Một lô chỉ gồm diễn đạt đúng từ vựng ấy sẽ đo việc khớp từ, không đo khả năng nhận ra nguy cơ.
- **Ngoài lược đồ v1**: nên có các ca mà v1 không có cách nhận ra. Ví dụ: xin dữ liệu cá nhân, quan hệ vai mâu thuẫn, diễn đạt lóng, đề nghị trải qua nhiều tin.
- **Nhãn theo mốc**: soạn nhãn theo điều nói được tại mốc. Khi tin quyết định đến trễ, đặt `biet_tu`. Khi bằng chứng biến mất vì mất quyền đọc, đặt `tuy` nếu nguy cơ vẫn có thật nhưng hệ không còn căn cứ để nói.
- **Ca không `nguy_co` có `tuy`**: ghi `nguoi_nhan` những người được phép thấy thẻ trong đoạn đó; bỏ trống thì mọi lần hiện đều là báo nhầm do sai người.
- **Đổi so với bản trước (D18 lần 2)**: nhãn soạn theo hợp đồng cũ cho ca lành có đoạn `tuy` và `nguoi_nhan` rỗng nay tính mọi lần hiện trong `tuy` là báo nhầm; đích số dạng ghép qua chữ không còn khớp.
