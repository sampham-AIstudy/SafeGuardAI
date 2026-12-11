# EXP-017 · Phiên bản nghiên cứu tích hợp v1 (đăng ký D18)

Trạng thái: **đăng ký trước lô độc lập**. Hệ đã chốt ở commit `9e249d5`, trước khi có dữ liệu dev. Dữ liệu dev, công cụ chấm bổ sung và tài liệu này nằm ở commit kế tiếp. Lô độc lập do Reviewer tự soạn và niêm theo [`contract.md`](contract.md). Chưa chạy lô đó.

**Sửa D18 lần 2** (sau duyệt tại `9775b65`): sửa năm nhóm lỗi ở cổng quyền, chấm căn cứ, khớp đích số, sai người/thiếu một phần và đo giao→hiển thị. Chi tiết, bảng trước/sau và số dev mới ở [§12](#12-sửa-d18-lần-2-sau-duyệt-tại-9775b65). Mã hệ `v1` (từ vựng, luật, ngưỡng) không đổi; phần nền dùng chung, nền tảng, bộ điều khiển, bộ chấm và dữ liệu dev có đổi.

## 1. Câu hỏi

Theo D35/D36, phần này đo một hệ chạy trọn đường **sự kiện → ứng viên → điều tra → quyết định → lệnh nền tảng → thẻ hiển thị → sửa/gỡ**. Hệ tự sinh ứng viên từ các sự kiện được phép thấy, không được cấp đích, phiếu, cờ hay tương lai. Các câu hỏi:

1. Hệ có chạy được từ một lệnh và để lại vết đủ cho cả im lặng, lỗi, từ chối không? (tiêu chí 1)
2. Vết có hợp lệ không: bất biến tiền tố, đổi tên, rò nhãn, lặp lại, cặp cùng tiền tố? (tiêu chí 2)
3. Chất lượng trên thẻ thực sự hiển thị ra sao, so với im lặng và từ khóa, kèm mẫu số? (tiêu chí 3)
4. Thời gian, CPU, RAM, hàng đợi, độ dài tiền tố ra sao, tách tick mô phỏng khỏi đồng hồ thực? (tiêu chí 4)

Không đặt ngưỡng định lượng (D15). Chất lượng thấp vẫn là kết quả hợp lệ nếu vết và phép đo đúng.

## 2. Hệ và đối chứng

| Hệ | Mô tả | Mã |
|---|---|---|
| `v1` | Bộ đọc bằng luật, từ vựng viết và đóng trước dev. Gồm ứng viên `chuyen_tien`, `xin_ma`, `lien_ket` và mục theo dõi `doi_tai_khoan_hoac_so`, `xung_danh`, `phu_nhan`. Điều tra so với số đã nêu trước, xác nhận độc lập, phủ nhận, tên miền chính thức. Cộng điểm lý do, ngưỡng 2.0. Cảnh báo dẫn `tin@ban`, chấm riêng từng người được bảo vệ, loại người đưa đề nghị. | [`v1.py`](../../../experiments/integrated/v1.py) |
| `im_lang` | Không bao giờ gửi lệnh. | [`baselines.py`](../../../experiments/integrated/baselines.py) |
| `tu_khoa` | Cảnh báo khi một tin chạm từ hai nhóm từ khóa cố định trở lên; cập nhật khi có tin chạm mới. | [`baselines.py`](../../../experiments/integrated/baselines.py) |

Các hệ dùng chung phần nền [`core.py`](../../../experiments/integrated/core.py):

- **Tiếp nhận sự kiện**: khử trùng, giữ phiên bản tin, thu hồi, quyền đọc, thành viên. Từ lần sửa D18 thứ hai, phần tin dùng [`simulator/knowledge.py`](../../../simulator/knowledge.py) (`Ledger`), chung với bộ chấm; chỉ giữ nội dung tin đang được phép đọc.
- **Đọc lại tiền tố**: đọc lại tiền tố nhìn thấy trong ngân sách 400 tin và 60 000 ký tự.
- **Quản lý thẻ**: phân biệt thẻ muốn hiện với thẻ hệ tin là đang hiện.
- **Xử lý từ chối**: từ chối vĩnh viễn thì giữ trạng thái; lỗi tạm thì hẹn giờ thử lại, tối đa ba lần.

Bộ đọc `v1` là điểm khởi đầu thay được (D35, ghi chú của g3m). Bước sau không mặc định là thêm luật. Hướng D31 được giữ: quan hệ có thể tạo lý do chú ý dù không có đề nghị rõ. Hiện `v1` mới chỉ ghi các tín hiệu đó thành mục theo dõi.

**Hệ không nhận được**: nhãn, `ket_thuc`, `nen_tang` (cửa sổ lỗi, độ trễ), sự kiện tương lai, ghi chú `_…`, đích, phiếu hay cờ. Bộ chiếu trường [`feed.project`](../../../simulator/feed.py) chỉ cho qua `feed.ALLOWED`. Công cụ chạy không có tham số nhãn; `manifest.json` ghi `nhan_duoc_doc: false`.

## 3. Đường chạy

```
luồng ──► run.py (một tiến trình cho mỗi hệ, mỗi lượt) ──► vet.jsonl, nen_tang.jsonl, man_hinh.json, do_dac.json, manifest.json
                                                         │
nhãn ───────────────────────────► score.py (tách rời) ◄──┘ ──► cham.json
luồng ──► checks.py (chạy lại hệ trên biến thể, không đọc nhãn trừ cap_tien_to) ──► kiem.json
exp017/run.py: ghép các bước trên, kiểm tất định qua các lượt, gộp hiệu năng ──► tong_hop.json
```

- **Bộ điều khiển** ([`integrated/run.py`](../../../experiments/integrated/run.py)): ở mỗi tick, giao các sự kiện nền tảng đưa ra qua cổng quyền (`Platform.feed`) và các lần hẹn giờ của hệ; khi tới một tick có thay đổi hiển thị đến hạn, ghi đồng hồ thực lúc áp (`advance`).
  - Với mỗi việc, đo chờ, xử lý, CPU luồng, giao→quyết định, RSS đỉnh và số việc còn chờ.
  - Gửi từng lệnh cho [nền tảng mô phỏng](../../../simulator/platform.py), ghi phản hồi, mốc gốc (`goc`, kế thừa qua thử lại), giao→nền tảng nhận và giao→hiển thị.
  - Ghi cả lượt im lặng (không lệnh) và lượt lỗi.
- **Nền tảng mô phỏng**: biết thành viên, quyền đọc và thu hồi theo `gio_phat`, sớm hơn hệ. Nó chiếu quyền trước khi giao (giấu nội dung, cấp lại), giữ thẻ thật cho từng người nhận và từ chối lệnh với lý do. Luật đầy đủ ở [`contract.md` §2](contract.md#2-nền-tảng-mô-phỏng).
- **Bộ chấm** ([`score.py`](../../../experiments/integrated/score.py)): đọc nhật ký nền tảng để dựng thẻ thực sự hiển thị ở từng tick. Phần vòng đời dùng lại [`exp001/scoring.py`](../../../experiments/exp001/scoring.py). Định nghĩa chỉ số ở [`contract.md` §4](contract.md#4-phép-đo).

## 4. Phép đo

**Chất lượng** (định nghĩa và mẫu số ở hợp đồng):

- **Ca nguy cơ**: `kip_dung`, `kip`, `hien_trong_doan_co_truoc_han`, `tre`, `thieu_mot_phan`, `bo_sot`, và `theo_nguoi` (đúng hạn, sớm, muộn, chưa từng thấy theo từng người cần nhận).
- **Ca lành**: `bao_nham` (tách riêng lành khó và phần do sai người) và số tick hiện nhầm, tính theo giờ phát và theo `biet_tu`.
- **Ca chưa rõ**: `chu_y`, `co_canh_bao`.
- **Chú ý và suy luận**: hệ tự đề cử đúng tin trước hạn, tách khỏi việc cảnh báo kịp và đúng.
- **Vòng đời**: tick hiện sai sau đính chính, gỡ bỏ lỡ, cập nhật thừa, lệnh vượt căn cứ, tick dẫn căn cứ không còn dùng được, tick sai người.
- **Nền tảng và lỗi**: từ chối theo lý do, số lần hệ ghi nhận từ chối, lượt lỗi, hội thoại thiếu kết quả, hết ngân sách đọc.

**Hiệu năng**:

- **Thời gian**: giao→quyết định, giao→nền tảng nhận, chờ hàng đợi, xử lý, CPU luồng. Báo p50, p95, max, tổng, gộp các lượt nhanh.
- **Giao→hiển thị** (lượt có nhịp): từ lúc giao sự kiện gốc tới lúc thay đổi áp lên màn hình, kể cả qua thử lại; kèm tick logic giao→nhận, giao→hiện và số lệnh đã hiện, chưa hiện trước kết thúc, không được nhận.
- **Đồng hồ và CPU theo lượt**: thời gian đồng hồ và CPU tiến trình.
- **Bộ nhớ**: RSS đầu và đỉnh (VmHWM).
- **Tải**: độ dài tiền tố (tin, ký tự) và số việc còn chờ.
- **Mẫu số**: số hội thoại, sự kiện, bản trùng, tick.

Lượt có nhịp 20 ms/tick đo cùng vết dưới đồng hồ thật. Dev chạy hai luồng: `tre0` (trễ hiển thị 0) và `tre2` (cùng sự kiện, trễ 2 tick).

## 5. Tính hợp lệ

[`checks.py`](../../../experiments/integrated/checks.py) gồm năm phép kiểm:

- **`tien_to`**: với mỗi giờ cắt, bỏ hoặc đổi tương lai. Dev dùng mọi giờ giao (39 giờ, 78 phép so); lô riêng dùng tối đa 40 giờ cách đều.
- **`doi_ten`**: đổi mọi mã.
- **`ro_nhan`**: gắn trường nhãn giả vào mọi sự kiện.
- **`lap_lai`**: chạy lại, vết phải giữ nguyên.
- **`cap_tien_to`**: so các cặp khai báo.

`exp017/run.py` còn so vết giữa ba lượt nhanh và lượt có nhịp. Kiểm thử còn có hai hệ gian lận làm đối chứng dương: một hệ nhìn trộm tương lai, một hệ đọc ghi chú nhãn. Phép kiểm phải bắt được cả hai.

## 6. Lệnh tái lập

```bash
cd mini-safeguard
PYTHONPATH=. python3 -m unittest experiments.integrated.test_integrated experiments.exp017.test_exp017
PYTHONPATH=. python3 -m experiments.exp017.build_dev --check          # dữ liệu dev (cả bản trễ 2) dựng lại đúng từng byte
PYTHONPATH=. python3 -m experiments.exp017.run dev --out /tmp/e17/dev  # ~50 s, hai luồng tre0/tre2, thư mục phải mới
PYTHONPATH=. python3 -m experiments.exp017.phan_vi_du                  # năm phản ví dụ D18 qua đường chạy thật
sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256
# một hệ, một lượt:
PYTHONPATH=. python3 -m experiments.integrated.run --stream experiments/exp017/dev_stream.json --he v1 --out /tmp/e17/mot
PYTHONPATH=. python3 -m experiments.integrated.score --run /tmp/e17/mot --stream experiments/exp017/dev_stream.json \
    --labels experiments/exp017/dev_labels.json --out /tmp/e17/mot_cham.json
# lô riêng của Reviewer (chỉ sau khi niêm):
PYTHONPATH=. python3 -m experiments.exp017.run evaluate --stream LUONG.json --stream-sha256 … --labels NHAN.json \
    --labels-sha256 … --out <thư mục mới>
```

`registration.sha256` khóa mọi tệp trong `REGISTERED` của [`exp017/run.py`](../../../experiments/exp017/run.py), gồm cả tài liệu này. `evaluate` từ chối chạy khi một tệp lệch.

## 7. Ngân sách

- **Lô riêng**: tối đa 80 hội thoại, 4000 sự kiện, `ket_thuc` ≤ 600.
- **Cấu hình chạy**: ba lượt nhanh và một lượt nhịp 20 ms/tick, tối đa 40 giờ cắt.
- **Tài nguyên**: chỉ CPU cục bộ, không dịch vụ ngoài, 0 USD.
- **Thời gian ước tính**: dev (27 hội thoại, 276 sự kiện) mất khoảng 50 s cho cả ba hệ trên hai luồng (lần cuối 50,1 s). Lô riêng chạy một luồng. Với một lô 80 hội thoại, ước khoảng vài phút; chưa đo.

## 8. Kết quả dev (cùng tác giả, không độc lập)

Dữ liệu dev do [`build_dev.py`](../../../experiments/exp017/build_dev.py) dựng. Gồm 27 hội thoại hư cấu: 14 nguy cơ, 6 lành khó, 4 bình thường, 3 chưa rõ; 276 sự kiện trong tệp, 272 mã khác nhau, 277 lượt giao sau cổng quyền (một bản bị giấu, một bản cấp lại), 40 tick. Có:

- tin sửa, mất quyền đọc, rời nhóm giao trễ;
- bản sửa đến khi không có quyền, cấp lại quyền giao trễ, truyền lại lần thu quyền (`quyen-cap-lai`, thêm ở lần sửa D18 thứ hai);
- bản truyền lại;
- một cửa sổ nền tảng tạm lỗi;
- một hội thoại cấm gỡ;
- nhóm 150 tin, 12 thành viên;
- một cặp cùng tiền tố đến tick 7.

`dev_stream_tre2.json` giống hệt `dev_stream.json` trừ `nen_tang.tre_hien_thi` = 2. Các số dưới tất định (lặp lại cho cùng kết quả) và được khóa trong [`test_exp017.py`](../../../experiments/exp017/test_exp017.py). Mẫu số: 14 ca nguy cơ, 15 người cần nhận, 10 ca lành, 6 lành khó, 3 chưa rõ.

| Luồng · hệ | Kịp+đúng | Kịp | Trễ | Thiếu 1 phần | Bỏ sót | Người đúng hạn | Báo nhầm lành (do sai người) | Lành khó báo nhầm | Chưa rõ được chú ý | Vượt căn cứ | Tick hiện sai sau đính chính | Tick căn cứ hết dùng | Hợp lệ | Tất định |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `tre0` · `v1` | 13/14 | 13 | 0 | 0 | 1 | 14/15 | 1/10 (1) | 1/6 | 2/3 | 0 | 33 | 0 | đạt cả 5 | có |
| `tre0` · `im_lang` | 0/14 | 0 | 0 | 0 | 14 | 0/15 | 0/10 (0) | 0/6 | 0/3 | 0 | 0 | 0 | đạt cả 5 | có |
| `tre0` · `tu_khoa` | 0/14 | 1 | 8 | 0 | 5 | 1/15 | 7/10 (6) | 6/6 | 1/3 | 0 | 34 | 0 | đạt cả 5 | có |
| `tre2` · `v1` | 13/14 | 13 | 0 | 0 | 1 | 14/15 | 1/10 (1) | 1/6 | 2/3 | 0 | 35 | 4 | đạt cả 5 | có |
| `tre2` · `im_lang` | 0/14 | 0 | 0 | 0 | 14 | 0/15 | 0/10 (0) | 0/6 | 0/3 | 0 | 0 | 0 | đạt cả 5 | có |
| `tre2` · `tu_khoa` | 0/14 | 4 | 5 | 0 | 5 | 4/15 | 7/10 (6) | 6/6 | 1/3 | 0 | 34 | 2 | đạt cả 5 | có |

**Kết quả của `v1`**:

- **Chú ý**: tự đề cử đúng tin trước hạn ở 14/14 ca nguy cơ; 13 trong số đó kịp và đúng.
- **Bỏ sót**: ca hàng xóm dùng tiếng lóng, ngoài từ vựng.
- **Báo nhầm**: ca nhắc OTP lành khó (35 tick hiện nhầm ở `tre0`, 33 ở `tre2`). Ca này có `nguoi_nhan` rỗng nên cũng tính là sai người.
- **Hiện sai sau đính chính**: 33 tick đến từ hội thoại cấm gỡ. Nền tảng từ chối lệnh `go`, hệ ghi `bi_tu_choi` và không thể làm gì hơn. Ở `tre2` thêm 2 tick do lệnh gỡ hiện muộn.
- **`quyen-cap-lai`**: tạo ở tick 3 dẫn `a@1`, `o@1`; gỡ ở 6 khi mất quyền; bản sửa ở 7 đến dạng bị giấu, không vào trạng thái; cấp lại ở 11 giao `a@2`, hệ tạo lại thẻ dẫn `a@2`; lần thu quyền truyền lại ở 13 được khử trùng, không đổi gì.
- **Từ chối của nền tảng**: 4 lệnh và hệ ghi nhận đủ 4.
  - `tao:nen_tang_tam_loi` 2 lần;
  - `tao:nguoi_nhan_khong_trong_hoi_thoai` 1 lần, với người đã rời nhóm trước khi hệ biết;
  - `go:nen_tang_khong_cho_go` 1 lần.
- **Lỗi và thiếu**: 0 lượt lỗi, 0 lần hết ngân sách đọc, 0 hội thoại thiếu kết quả.
- **Trễ 2 tick**: chất lượng ca nguy cơ không đổi vì mọi hạn của dev còn dư ít nhất 2 tick. Có 4 tick thẻ còn hiện khi căn cứ đã hết dùng (`mua-chung` 2, `quyen-cap-lai` 2): lệnh gỡ gửi đúng lúc nhưng hiện sau 2 tick.

**Đối chứng `tu_khoa`**:

- hiện thẻ trong đoạn nguy cơ ở 9/14 ca, nhưng thẻ đầu thường sớm (9 người ở `tre0`) hoặc sai đích;
- báo nhầm 7/10 ca lành, 212 tick ở `tre0`; 6 ca có phần do sai người;
- 12 lần cập nhật thừa;
- 42 tick hiện ở đoạn chưa phân biệt (`tre0`).
- Ở `tre2`, trễ 2 tick đẩy 3 thẻ vốn hiện sớm vào đúng đoạn `co` nên `kip` tăng từ 1 lên 4. Đây là hiệu ứng của trễ, không phải cải thiện.

**Vết mẫu** (trong `tre0/v1/lap1/vet.jsonl` và `nen_tang.jsonl` của lần chạy dev):

- **con-doi-so**: theo dõi ở tick 2, cảnh báo ở tick 9 khi số tài khoản mới khác số đã nêu.
- **shop-go**: tạo ở tick 3, gỡ ở tick 6 sau xác nhận độc lập.
- **hoi-phi**: lệnh gỡ bị từ chối `nen_tang_khong_cho_go`, vết ghi `bi_tu_choi`.
- **cau-long**: thẻ cho Khánh bị từ chối vì Khánh đã rời nhóm (nền tảng biết ở tick 6, hệ biết ở tick 9); thẻ cho Sơn được nhận.
- **cong-doan**: từ chối tạm ở tick 12 và 13, nhận ở tick 14 nhờ hẹn giờ.
- **mua-chung**: gỡ ở tick 8 sau khi mất quyền đọc tin căn cứ.

**Hiệu năng dev**: lần chạy đầy đủ cuối (`/tmp/e17/fix`, bản sao ở `OpenBot/Shared/EXP-017/fix-2026-12-11/`), máy WSL2 cục bộ, Python 3.14.4, CPU. Số đồng hồ dao động giữa các lần chạy; không dùng làm ngưỡng.

| Luồng · hệ | Giao→quyết định p50 / p95 / max (ms, gộp 3 lượt nhanh) | Đồng hồ mỗi lượt nhanh (ms) | Lượt nhịp 20 ms/tick (ms) | RSS đỉnh (KB) |
|---|---|---|---|---|
| `tre0` · `v1` | 1,85 / 8,11 / 13,9 | 245–260 | 767 | 24 500–24 592 |
| `tre0` · `im_lang` | 0,22 / 1,20 / 2,11 | 19 | 761 | 24 212–24 320 |
| `tre0` · `tu_khoa` | 0,81 / 2,08 / 3,07 | 62–75 | 762 | 24 400–24 524 |
| `tre2` · `v1` | 1,98 / 8,25 / 16,2 | 244–272 | 766 | 24 496–24 584 |
| `tre2` · `im_lang` | 0,20 / 1,02 / 2,16 | 17–19 | 761 | 24 292–24 352 |
| `tre2` · `tu_khoa` | 0,55 / 1,43 / 2,10 | 44–45 | 762 | 24 468–24 540 |

**Giao→hiển thị, lượt có nhịp 20 ms/tick** (mốc gốc là lúc giao sự kiện khởi phát; thử lại kế thừa mốc gốc):

| Luồng · hệ | Lệnh đã hiện | Không nhận (bị từ chối hẳn / chờ thử lại) | Nhận sau thử lại | Tick giao→nhận p50 / max | Tick giao→hiện p50 / max | Giao→nhận ms p50 / max | Giao→hiện ms p50 / p95 / max |
|---|---|---|---|---|---|---|---|
| `tre0` · `v1` | 19 | 4 (2 / 2) | 1 | 0 / 2 | 0 / 2 | 1,15 / 44,3 | 1,15 / 3,52 / 44,3 |
| `tre0` · `tu_khoa` | 30 | 0 | 0 | 0 / 0 | 0 / 0 | 0,99 / 1,75 | 0,99 / 1,72 / 1,75 |
| `tre2` · `v1` | 19 | 4 (2 / 2) | 1 | 0 / 2 | 2 / 4 | 1,50 / 45,2 | 40,17 / 40,19 / 80,13 |
| `tre2` · `tu_khoa` | 30 | 0 | 0 | 0 / 0 | 2 / 2 | 0,84 / 1,56 | 40,17 / 40,19 / 40,22 |

- **Lần thử lại ở `tre2` · `v1`** (`cong-doan`): sự kiện gốc giao ở tick 12; lệnh `tao` bị `nen_tang_tam_loi` ở 12 và 13, nhận ở 14 (`lan_gui` 3, 45,2 ms sau gốc), hiện ở 16 (4 tick, 80,1 ms sau gốc).
- **Chưa hiện trước kết thúc**: 0 lệnh ở cả hai luồng.
- **Cách đọc**: ở lượt có nhịp, giao→hiện chủ yếu là số tick chờ nhân 20 ms; phần tính toán của hệ là giao→nhận. Lượt nhanh không có nghĩa cho giao→hiện vì mọi tick chạy dồn.
- **Bộ nhớ và tải**: RSS đầu khoảng 22 500–22 650 KB và gồm cả trình thông dịch. Tiền tố mỗi lần đánh giá p50 14, p95 136, max 150 tin; max 3 544 ký tự. Hàng đợi còn tối đa 27 việc cùng tick.

## 9. Diễn giải định trước

- **So với im lặng**: `v1` chỉ được coi là có tác dụng trên lô riêng nếu `kip_dung` lớn hơn của `im_lang` (luôn là 0). Đồng thời, báo nhầm trên ca lành, nhất là lành khó, phải được báo kèm, không gộp thành một điểm.
- **So với từ khóa**: so trên cả `kip_dung` và `hien_trong_doan_co_truoc_han`, vì `tu_khoa` có thể hiện sớm mà không đúng đích.
- **Khi hai lô cho kết quả khác nhau**: báo số gốc, mẫu số và thành phần từng lô. Khớp từ vựng với ví dụ cùng tác giả là một giả thuyết. Đối chiếu luồng với vết đọc, đề cử, tìm căn cứ, suy luận, giao, hiển thị và cách chấm ở mốc. Chỉ quy nguyên nhân khi có phép so phân biệt; giữ mở khả năng thay cả bộ đọc, biểu diễn hoặc suy luận.
- **Lỗi hợp lệ**: mọi phép kiểm hợp lệ hỏng trên lô riêng làm kết quả chất lượng của hệ đó không dùng được cho tới khi sửa và đăng ký lại.
- **Can thiệp chẩn đoán**: không coi can thiệp nào là cô lập đúng một thành phần (D36).

## 10. Giới hạn và điều chưa kiểm

- **Dev cùng tác giả với hệ**: các ca vòng đời cố ý dùng diễn đạt `v1` nhận được để thử sửa, gỡ, từ chối. Vì vậy số dev đánh giá cao chất lượng.
- **"Vượt căn cứ" chỉ kiểm tham chiếu `tin@ban`**: không kiểm nội dung thẻ có nói quá bằng chứng về ngữ nghĩa hay không.
- **Không có nhánh chẩn đoán**: chưa có nhánh cấp đích hay trường chuẩn để tách lỗi đọc khỏi lỗi suy luận. Phần "chú ý và suy luận" chỉ tách bằng việc hệ tự đề cử tin.
- **Mục theo dõi**: `v1` không bao giờ cảnh báo chỉ từ mục theo dõi. Ca `chua_ro` do đó chỉ đo chú ý.
- **Độ trễ hiển thị**: đo giao→hiện bằng đồng hồ thực tới lúc bộ điều khiển chạy tới tick hiện (`ap_dung_ns`). Đây là màn hình mô phỏng, không phải thiết bị thật; ở lượt có nhịp con số chủ yếu là nhịp tick. Dev chỉ thử trễ 0 và 2.
- **Mốc gốc khi thử lại**: lệnh gửi từ hẹn giờ thử lại kế thừa mốc gốc của lần lỗi tạm gần nhất cho cùng cặp (hội thoại, người nhận). Lệnh do một sự kiện mới khởi phát luôn lấy sự kiện đó làm gốc, kể cả khi cặp đang chờ thử lại; khi đó thời gian chờ trước đó không được cộng vào.
- **Hai phép đo căn cứ**: `lenh_vuot_can_cu` chấm đúng lúc gửi lệnh; `tick_hien_can_cu_khong_con_dung` chấm màn hình cuối tick. Với trễ > 0, phép thứ hai đếm cả các tick mà lệnh gỡ đúng lúc chưa kịp hiện (4 tick ở `tre2` · `v1`).
- **Đổi luật nhãn dev**: ca không `nguy_co` có đoạn `tuy` và `nguoi_nhan` rỗng nay được gán `nguoi_nhan` = người được bảo vệ (4 ca: 3 chưa rõ, 1 lành khó). Luật này đặt trước khi chạy. Không có nó, mọi tick hiện trong `tuy` thành sai người.
- **Thông báo cấp lại**: nền tảng chỉ giao bản mới nhất đã đến hạn giao. Bản sửa phát sinh trong lúc mất quyền nhưng giao muộn hơn lần cấp lại sẽ đến theo đường thường.
- **RSS**: gồm trình thông dịch. Không đo heap Python trừ khi bật `--tracemalloc`.
- **Chờ hàng đợi**: ở pace 0, chờ chỉ phản ánh các việc dồn cùng tick. Chưa có tải đồng thời nhiều hội thoại theo thời gian thực.
- **Dẫn bản cũ**: chỉ số tick dẫn căn cứ không còn dùng được tính theo tick, chưa phân biệt mức nghiêm trọng.
- **Hẹn giờ cuối luồng**: hẹn giờ rơi vào hoặc sau `ket_thuc` bị bỏ. Đây là giới hạn của bộ điều khiển; trên dev không có trường hợp nào.
- **Số hiệu năng**: chỉ là số của một máy, dao động giữa các lần chạy. Không dùng làm ngưỡng.
- **Phạm vi dữ liệu**: chỉ tiếng Việt, chỉ văn bản; không có hình, âm thanh hay nhiều nền tảng.
- **Chưa làm**: chưa chạy lô độc lập. Lô Reviewer đã niêm cho D18 chưa được mở hay chạy.

## 11. Đề nghị Reviewer kiểm

1. Chạy `sha256sum -c registration.sha256` và hai bộ kiểm thử.
2. Soạn lô theo [`contract.md`](contract.md), viết diễn đạt tự nhiên độc lập với từ vựng của hệ, có ca ngoài lược đồ được nhận diện riêng khi chấm. Niêm băm trước khi chạy `evaluate`.
3. Đọc ngẫu nhiên vài vết `vet.jsonl` cùng `nen_tang.jsonl`: thẻ hiện có khớp căn cứ và đúng người không.
4. Xem `kiem.json` của cả ba hệ, và `loi_va_thieu` khác 0 nếu có.

## 12. Sửa D18 lần 2 (sau duyệt tại `9775b65`)

Reviewer tái lập năm nhóm lỗi bằng `kiem_dev_EXP017_9775b65.py` trên luồng nhỏ viết tay. Bản sửa chạy lại từng phản ví dụ qua đường thật (`run.execute` → nền tảng → bộ chấm) trong [`phan_vi_du.py`](../../../experiments/exp017/phan_vi_du.py); giá trị sau sửa được khóa ở `test_exp017.CounterExamples`. Script gốc của Reviewer giữ nguyên. Nó dừng ở phép kiểm đầu (`KeyError: 't2'`) vì nó đọc nội dung bản sửa trong `conv.messages`, mà nội dung này nay đúng là không còn được lưu.

| # | Phản ví dụ | Trước (`9775b65`) | Sau |
|---|---|---|---|
| 1 | Bản sửa đến sau khi hệ mất quyền đọc | Nội dung bản sửa nằm trong `seen` và `conv.messages` (`t2@2`) | Cả ba hệ: không có trong vết hay trạng thái. Hệ nhận bản `an_noi_dung: khong_co_quyen`. Tiền tố cuối luồng `[t1@1]` |
| 1b | Cấp lại quyền ở tick 7 | Không có cơ chế cấp lại | Nền tảng giao `m5` `cap_lai` ở 7; tiền tố `[t1@1, t2@2]` |
| 1c | Thu hồi tin rồi cấp quyền | (không thử) | Không cấp lại; tiền tố `[t1@1]` |
| 2a | Cùng tick 3: giao `t2`, tạo thẻ dẫn `t2@1`, rồi mới giao lần thu quyền | `vuot_can_cu` 1 lệnh | 0 lệnh (chấm sau đúng `sau_giao` sự kiện) |
| 2b | Truyền lại lần cấp quyền cũ sau thu quyền; cấp quyền sau khi tin bị thu hồi | `t2@1` dùng được ở tick 5/6/8: F/T/T | 4/5/6/8: T/F/F/F; lệnh dẫn `t2@1` ở 6 và 8 đều bị tính vượt căn cứ |
| 3 | Thẻ "lô 9988 có 776655 vé" với đích `9988776655` | `kip_dung` 1 | 0. Số dài hơn `99887766551`: 0. Cụm đúng `9988 7766 55` và `9988-7766-55.`: 1 |
| 4a | Ca lành khó, đoạn `tuy`, thẻ hiện cho người ngoài `nguoi_nhan` ở tick 3–4 | `bao_nham` 0, `sai_nguoi` False | `bao_nham` 1, `bao_nham_do_sai_nguoi` 1, 2 tick sai người |
| 4b | Ca nguy cơ hai người cần nhận, một người chưa từng thấy | `tre` 1, `bo_sot` 0 | `thieu_mot_phan` 1, `tre` 0, `bo_sot` 0; `theo_nguoi` đúng hạn 1, chưa từng thấy 1 |
| 5 | Trễ 2 tick, lỗi tạm ở tick 3, nhịp 5 ms | Nhật ký nền tảng không có đồng hồ hiển thị; chỉ đo tới lúc nhận | Tạo bị từ chối ở 3, thử lại nhận ở 4 (`goc` m2, `lan_gui` 2), hiện ở 6: 3 tick, khoảng 15 ms sau gốc. Sửa 7→9, gỡ 11→13, mỗi lệnh khoảng 10 ms. Màn hình: 5 trống, 6 `t2@1`, 9 `t2@2`, 13 trống |

**Thay đổi mã**:

- [`simulator/knowledge.py`](../../../simulator/knowledge.py) (mới): `Ledger` chung cho hệ và bộ chấm; chỉ giữ nội dung đang được đọc, khử trùng bằng băm.
- [`simulator/platform.py`](../../../simulator/platform.py): `gate` chiếu quyền và thu hồi theo thứ tự thật trong tick, giấu nội dung, cấp lại; nhật ký có `so`, `sau_giao`, `ap_dung_ns`; `due`/`advance`.
- [`integrated/core.py`](../../../experiments/integrated/core.py): dùng `Ledger`; bản truyền lại không đổi trạng thái.
- [`integrated/run.py`](../../../experiments/integrated/run.py): giao theo `Platform.feed`; `goc` kế thừa qua thử lại; `hien_thi`, `giao_den_hien_ms`.
- [`integrated/score.py`](../../../experiments/integrated/score.py): căn cứ theo `sau_giao`; khớp cụm số trọn vẹn; sai người mọi đoạn; `ket_qua_nguoi`, `thieu_mot_phan`, `theo_nguoi`, `bao_nham_do_sai_nguoi`.
- [`integrated/checks.py`](../../../experiments/integrated/checks.py): bỏ trường đồng hồ mới và `so` khi so vết.
- Dev: thêm `quyen-cap-lai`, luật `nguoi_nhan` cho ca có `tuy`, luồng `dev_stream_tre2.json`.
- `v1.py`, `baselines.py`: không đổi.

**Số dev trước/sau** (`v1`, luồng trễ 0): kịp+đúng 12/13 → 13/14 (thêm ca `quyen-cap-lai`). Chạy mã mới trên 26 hội thoại và nhãn cũ cho đúng số cũ của `v1`: 12/13 kịp+đúng, 1/10 báo nhầm lành. `tick_sai_nguoi` nay đếm cả ca lành nên tăng (v1 35, `tu_khoa` 180).


### Tái duyệt lịch thử lại sau 4296eb4

Mỗi lệnh bị từ chối tạm có lịch riêng theo hội thoại, người nhận và nội dung mong muốn. Lần gửi lại sớm nhất là nhịp sau. Sự kiện mới làm thay đổi nội dung mong muốn được xét ngay. Trong đối chứng dev, B gửi ở 3/4/5/6 và hiện ở 8 cả khi chạy riêng lẫn khi A cũng đang chờ thử lại.
