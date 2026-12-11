# EXP-017 · Phiên bản nghiên cứu tích hợp v1 (đăng ký D18)

Trạng thái: **đăng ký trước lô độc lập**. Hệ đã chốt ở commit `9e249d5`, trước khi có dữ liệu dev. Dữ liệu dev, công cụ chấm bổ sung và tài liệu này nằm ở commit kế tiếp. Lô độc lập do Reviewer tự soạn và niêm theo [`contract.md`](contract.md). Chưa chạy lô đó.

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

- **Tiếp nhận sự kiện**: khử trùng, giữ phiên bản tin, thu hồi, quyền đọc, thành viên.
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

- **Bộ điều khiển** ([`integrated/run.py`](../../../experiments/integrated/run.py)): ở mỗi tick, giao các sự kiện có `gio_giao` = tick và các lần hẹn giờ của hệ.
  - Với mỗi việc, đo chờ, xử lý, CPU luồng, giao→quyết định, RSS đỉnh và số việc còn chờ.
  - Gửi từng lệnh cho [nền tảng mô phỏng](../../../simulator/platform.py), ghi phản hồi và giao→nền tảng nhận.
  - Ghi cả lượt im lặng (không lệnh) và lượt lỗi.
- **Nền tảng mô phỏng**: biết thành viên theo `gio_phat`, sớm hơn hệ. Nó giữ thẻ thật cho từng người nhận và từ chối lệnh với lý do. Luật đầy đủ ở [`contract.md` §2](contract.md#2-nền-tảng-mô-phỏng).
- **Bộ chấm** ([`score.py`](../../../experiments/integrated/score.py)): đọc nhật ký nền tảng để dựng thẻ thực sự hiển thị ở từng tick. Phần vòng đời dùng lại [`exp001/scoring.py`](../../../experiments/exp001/scoring.py). Định nghĩa chỉ số ở [`contract.md` §4](contract.md#4-phép-đo).

## 4. Phép đo

**Chất lượng** (định nghĩa và mẫu số ở hợp đồng):

- **Ca nguy cơ**: `kip_dung`, `kip`, `hien_trong_doan_co_truoc_han`, `bo_sot`, `tre`.
- **Ca lành**: `bao_nham` (tách riêng lành khó) và số tick hiện nhầm, tính theo giờ phát và theo `biet_tu`.
- **Ca chưa rõ**: `chu_y`, `co_canh_bao`.
- **Chú ý và suy luận**: hệ tự đề cử đúng tin trước hạn, tách khỏi việc cảnh báo kịp và đúng.
- **Vòng đời**: tick hiện sai sau đính chính, gỡ bỏ lỡ, cập nhật thừa, lệnh vượt căn cứ, tick dẫn căn cứ không còn dùng được, tick sai người.
- **Nền tảng và lỗi**: từ chối theo lý do, số lần hệ ghi nhận từ chối, lượt lỗi, hội thoại thiếu kết quả, hết ngân sách đọc.

**Hiệu năng**:

- **Thời gian**: giao→quyết định, giao→nền tảng nhận, chờ hàng đợi, xử lý, CPU luồng. Báo p50, p95, max, tổng, gộp các lượt nhanh.
- **Đồng hồ và CPU theo lượt**: thời gian đồng hồ và CPU tiến trình.
- **Bộ nhớ**: RSS đầu và đỉnh (VmHWM).
- **Tải**: độ dài tiền tố (tin, ký tự) và số việc còn chờ.
- **Mẫu số**: số hội thoại, sự kiện, bản trùng, tick.

Lượt có nhịp 20 ms/tick đo cùng vết dưới đồng hồ thật.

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
PYTHONPATH=. python3 -m experiments.exp017.build_dev --check          # dữ liệu dev dựng lại đúng từng byte
PYTHONPATH=. python3 -m experiments.exp017.run dev --out /tmp/e17/dev  # ~30–40 s, thư mục phải mới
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
- **Thời gian ước tính**: dev (26 hội thoại, 269 sự kiện) mất khoảng 27–40 s cho cả ba hệ (lần cuối 27,5 s, RSS đỉnh tiến trình điều phối 28 MB). Với một lô 80 hội thoại, ước khoảng vài phút; chưa đo.

## 8. Kết quả dev (cùng tác giả, không độc lập)

Dữ liệu dev do [`build_dev.py`](../../../experiments/exp017/build_dev.py) dựng. Gồm 26 hội thoại hư cấu: 13 nguy cơ, 6 lành khó, 4 bình thường, 3 chưa rõ; 269 lượt sự kiện, 266 mã khác nhau, 40 tick. Có:

- tin sửa, mất quyền đọc, rời nhóm giao trễ;
- bản truyền lại;
- một cửa sổ nền tảng tạm lỗi;
- một hội thoại cấm gỡ;
- nhóm 150 tin, 12 thành viên;
- một cặp cùng tiền tố đến tick 7.

Các số dưới tất định (lặp lại cho cùng kết quả) và được khóa trong [`test_exp017.py`](../../../experiments/exp017/test_exp017.py).

| Hệ | Kịp+đúng | Kịp | Hiện trước hạn | Bỏ sót | Báo nhầm lành | Lành khó báo nhầm | Chưa rõ được chú ý | Vượt căn cứ | Tick hiện sai sau đính chính | Hợp lệ | Tất định |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `v1` | 12/13 | 12 | 12 | 1 | 1/10 | 1/6 | 2/3 | 0 | 33 | đạt cả 5 | có |
| `im_lang` | 0/13 | 0 | 0 | 13 | 0/10 | 0/6 | 0/3 | 0 | 0 | đạt cả 5 | có |
| `tu_khoa` | 0/13 | 1 | 8 | 5 | 7/10 | 6/6 | 1/3 | 0 | 34 | đạt cả 5 | có |

**Kết quả của `v1`**:

- **Chú ý**: tự đề cử đúng tin trước hạn ở 13/13 ca nguy cơ; 12 trong số đó kịp và đúng.
- **Bỏ sót**: ca hàng xóm dùng tiếng lóng, ngoài từ vựng.
- **Báo nhầm**: ca nhắc OTP lành khó, 35 tick hiện nhầm.
- **Hiện sai sau đính chính**: cả 33 tick đến từ một hội thoại cấm gỡ. Nền tảng từ chối lệnh `go`, hệ ghi `bi_tu_choi` và không thể làm gì hơn.
- **Từ chối của nền tảng**: 4 lệnh và hệ ghi nhận đủ 4.
  - `tao:nen_tang_tam_loi` 2 lần;
  - `tao:nguoi_nhan_khong_trong_hoi_thoai` 1 lần, với người đã rời nhóm trước khi hệ biết;
  - `go:nen_tang_khong_cho_go` 1 lần.
- **Lỗi và thiếu**: 0 lượt lỗi, 0 lần hết ngân sách đọc, 0 hội thoại thiếu kết quả.

**Đối chứng `tu_khoa`**:

- hiện thẻ trong đoạn nguy cơ ở 8/13 ca, nhưng thẻ đầu thường sớm hoặc sai đích;
- báo nhầm 7/10 ca lành, 212 tick;
- 9 lần cập nhật thừa;
- 38 tick hiện ở đoạn chưa phân biệt.

**Vết mẫu** (trong `v1/lap1/vet.jsonl` và `nen_tang.jsonl` của lần chạy dev):

- **con-doi-so**: theo dõi ở tick 2, cảnh báo ở tick 9 khi số tài khoản mới khác số đã nêu.
- **shop-go**: tạo ở tick 3, gỡ ở tick 6 sau xác nhận độc lập.
- **hoi-phi**: lệnh gỡ bị từ chối `nen_tang_khong_cho_go`, vết ghi `bi_tu_choi`.
- **cau-long**: thẻ cho Khánh bị từ chối vì Khánh đã rời nhóm (nền tảng biết ở tick 6, hệ biết ở tick 9); thẻ cho Sơn được nhận.
- **cong-doan**: từ chối tạm ở tick 12 và 13, nhận ở tick 14 nhờ hẹn giờ.
- **mua-chung**: gỡ ở tick 8 sau khi mất quyền đọc tin căn cứ.

**Hiệu năng dev**: lần chạy đầy đủ cuối (`/tmp/e17/final`, bản sao ở `OpenBot/Shared/EXP-017/dev/`), máy WSL2 cục bộ, Python 3.14.4, CPU. Số đồng hồ dao động giữa các lần chạy: một lần chạy đầy đủ trước đó trên cùng mã cho `v1` 464–506 ms mỗi lượt và giao→quyết định p50/p95 3,73/15,70 ms.

| | Giao→quyết định p50 / p95 / max (ms) | Đồng hồ mỗi lượt nhanh (ms) | Lượt nhịp 20 ms/tick (ms) | RSS đỉnh (KB) |
|---|---|---|---|---|
| `v1` | 2,16 / 8,96 / 14,8 | 253–288 | 768 | 24 220–24 280 |
| `im_lang` | 0,20 / 1,35 / 2,70 | 18–19 | 761 | 23 876–23 944 |
| `tu_khoa` | 0,46 / 1,28 / 1,99 | 44–45 | 762 | 24 020–24 088 |

- **Bộ nhớ**: RSS đầu khoảng 22 500 KB và gồm cả trình thông dịch. Phần `v1` thêm khoảng 1,7 MB.
- **Thời gian của `v1`**: giao→nền tảng nhận p50 0,91 ms, p95 4,78 ms (16 lệnh được nhận mỗi lượt, 48 qua ba lượt nhanh). CPU xử lý p50 0,43 ms, p95 2,81 ms.
- **Tải**: tiền tố mỗi lần đánh giá có p50 17, p95 137, max 150 tin; max 3 544 ký tự. Hàng đợi còn tối đa 26 việc cùng tick.
- **Lượt nhịp**: thời gian chủ yếu là chờ nhịp đồng hồ.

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
- **Độ trễ hiển thị**: đo bằng đồng hồ tới lúc nền tảng chấp nhận lệnh. Độ trễ mô phỏng `tre_hien_thi` của dev là 0; chưa thử giá trị khác 0 trên dev.
- **RSS**: gồm trình thông dịch. Không đo heap Python trừ khi bật `--tracemalloc`.
- **Chờ hàng đợi**: ở pace 0, chờ chỉ phản ánh các việc dồn cùng tick. Chưa có tải đồng thời nhiều hội thoại theo thời gian thực.
- **Dẫn bản cũ**: chỉ số tick dẫn căn cứ không còn dùng được tính theo tick, chưa phân biệt mức nghiêm trọng.
- **Hẹn giờ cuối luồng**: hẹn giờ rơi vào hoặc sau `ket_thuc` bị bỏ. Đây là giới hạn của bộ điều khiển; trên dev không có trường hợp nào.
- **Số hiệu năng**: chỉ là số của một máy, dao động giữa các lần chạy. Không dùng làm ngưỡng.
- **Phạm vi dữ liệu**: chỉ tiếng Việt, chỉ văn bản; không có hình, âm thanh hay nhiều nền tảng.
- **Chưa làm**: chưa chạy lô độc lập; chưa có lô của Reviewer.

## 11. Đề nghị Reviewer kiểm

1. Chạy `sha256sum -c registration.sha256` và hai bộ kiểm thử.
2. Soạn lô theo [`contract.md`](contract.md), viết diễn đạt tự nhiên độc lập với từ vựng của hệ, có ca ngoài lược đồ được nhận diện riêng khi chấm. Niêm băm trước khi chạy `evaluate`.
3. Đọc ngẫu nhiên vài vết `vet.jsonl` cùng `nen_tang.jsonl`: thẻ hiện có khớp căn cứ và đúng người không.
4. Xem `kiem.json` của cả ba hệ, và `loi_va_thieu` khác 0 nếu có.
