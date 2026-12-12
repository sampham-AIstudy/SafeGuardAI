# Tự kiểm bản sửa lỗi còn lại của D18 đợt 3 tại `79c3da5`

**Hàng “chuyển tiếp (bản sao)” trong Inspector nay ghi “nguồn lúc này” theo trạng thái có mặt và quyền hiệu lực của từng phần trong bản nguồn hiện hành.** Kết quả trùng với hàng phần của chính tin nguồn. Lỗi được nêu trong [biên bản kiểm độc lập](../d18-79c3da5/README.md). Đây là tự kiểm của bên triển khai, chưa phải kiểm độc lập.

- **Trước:** bản trích `7ca12d7`, tức ứng viên `79c3da5` cộng commit bằng chứng của người kiểm, không đổi mã.
- **Sau:** `f9f93ad`.
- **Dữ liệu:** mọi tên, tin và tệp đều hư cấu. Máy chủ chỉ nghe trên `127.0.0.1`.

## Kết quả trước/sau

Cùng một kịch bản [`tai_hien.py`](tai_hien.py) chạy trên máy chủ HTTP thật của từng mã. Câu Inspector do `inspect-core.js` của chính mã đó viết.

Kịch bản: Sỏi gửi chú thích + DOCX + PNG; Mây chuyển tiếp cả ba phần cho Bút. Bảng ghi phần chữ `c1` qua từng mốc.

| Mốc | Hàng phần c1 của nguồn | `7ca12d7`: hàng bản sao | `f9f93ad`: hàng bản sao |
|---|---|---|---|
| Vừa chuyển tiếp (nguồn bản 1) | được phép | nguồn lúc này: c1 được | nguồn lúc này (bản 1): c1 được |
| Sỏi bỏ chú thích (bản 2) | không còn trong bản | **c1 được** | c1 không còn trong bản |
| Sỏi thêm lại chú thích mới (bản 3) | được phép | c1 được | c1 được (nội dung khác bản sao) |
| Sỏi chặn chữ bản 3 | bị chặn | c1 chặn | c1 chặn (nội dung khác bản sao) |
| Cho phép lại, rồi bỏ chú thích lần nữa (bản 4) | không còn trong bản | **c1 được** | c1 không còn trong bản |
| Dừng và chạy lại máy chủ trên cùng SQLite | không còn trong bản | **c1 được** | c1 không còn trong bản |
| Sỏi thu hồi nguồn | tin đã thu hồi | nguồn không còn phần nào được giao | nguồn không còn phần nào được giao |

Ở cả hai mã:

- Bút vẫn thấy chú thích bản 1 trong bản sao.
- Quyền hiện hành của bản sao không đổi theo nguồn.
- Phát lại tương đương khớp.

Dữ liệu từng mốc: [`truoc-7ca12d7.json`](truoc-7ca12d7.json), [`sau-f9f93ad.json`](sau-f9f93ad.json).

## Chromium trên `f9f93ad`

Phiên tạo từ [dữ liệu mẫu](../dot3-tu-kiem/du_lieu_mau.py). Trong phiên, `m2` của Sỏi gồm chú thích, PDF bị chặn và PNG. Mây đã chuyển tiếp chữ và PDF của `m2` thành `m4` cho Bút. Sỏi thao tác trong cửa sổ của mình: “Sửa chú thích”, “Thêm chú thích”, ô “chữ” và “Thu hồi”. Mốc chi tiết ở [`ket-qua-chromium.json`](ket-qua-chromium.json).

| Thao tác của Sỏi | Inspector, hàng chuyển tiếp của `m4` |
|---|---|
| Bỏ hết chú thích | “nguồn lúc này (bản 2): **c1 không còn trong bản**, f1 chặn” ([ảnh](01-ban-sao-nguon-bo-chu-thich.png)) |
| Thêm chú thích mới | “nguồn lúc này (bản 3): c1 được (nội dung khác bản sao), f1 chặn” |
| Bỏ ô “chữ” | “nguồn lúc này (bản 3): c1 chặn (nội dung khác bản sao), f1 chặn”. Bản sao vẫn ghi “c1 được, f1 chặn” ([ảnh](02-ban-sao-nguon-them-lai-va-chan.png)) |

Sau đó:

- **Mở lại:** dừng rồi chạy lại máy chủ trên cùng kho, Inspector cho câu giống hệt. “Phát lại & kiểm tương đương”: khớp, mọi mục nền tảng khớp.
- **Thu hồi nguồn:** sau khi Sỏi thu hồi `m2`, hàng ghi “tin nguồn đã thu hồi … nguồn không còn phần nào được giao”.

## Sửa ở đâu (`f9f93ad`)

- **`simulator/lab/layers.py` `_forward_layers`:**
  - `nguon_luc_nay` nay là mã quyền hiệu lực của từng phần đã sao trong bản nguồn hiện hành (`duoc`, `bi_che` hoặc `khong_con_trong_ban`). Mã lấy bằng đúng `_permission` mà hàng phần của nguồn dùng. Trước đây giá trị là cờ quyền còn lưu, kiểu bool.
  - Hai khóa mới: `nguon_ban_hien_hanh` và `nguon_noi_dung` (`giong_ban_sao`, `khac_ban_sao` hoặc `khong_con_trong_ban`). `nguon_noi_dung` so chữ hoặc tài sản byte, không so nhãn.
  - Khi nguồn đã thu hồi, cả ba khóa là `None`.
- **`simulator/lab/static/inspect-core.js` `forwardEvidence`:** viết “nguồn lúc này (bản N): …”, thêm “(nội dung khác bản sao)” khi cần, và vẫn đọc được dạng bool cũ.
- **Không đổi:** nội dung, quyền, lịch sử quyền và lịch sử theo lượt của bản sao. Máy chủ, cửa sổ chat và V1 cũng không đổi.

## Hồi quy

`simulator/lab/test_d18_dot3_nguon.py` có 2 kiểm thử. Cả hai đi qua máy chủ HTTP thật; câu Inspector chạy bằng Node.

1. **Bỏ rồi thêm lại chú thích:**
   - bỏ chú thích, thêm lại với nội dung mới;
   - chặn rồi cho phép lại;
   - mỗi mốc so “nguồn lúc này” với hàng phần của nguồn;
   - bản sao giữ chữ, quyền, lịch sử quyền và một lượt nhận nguyên văn; V1 không nhận chữ mới;
   - phát lại khớp;
   - sau khi mở lại SQLite, hàng giống hệt.
2. **Thu hồi:** bỏ chú thích rồi thu hồi bản sao, sau đó thu hồi nguồn.

`simulator/lab/chat_core_dot3_run.js` có thêm hai câu mẫu.

Trong `test_dot3.py`, một giá trị kỳ vọng đổi từ `True` sang `"duoc"` theo dạng mới. Đây là kiểm thử đợt 3 của chính đợt này.

Trên `7ca12d7`, cả hai kiểm thử mới đều hỏng ở `nguon_luc_nay`: mã cũ trả `{'c1': True, …}`, kỳ vọng là `{'c1': 'khong_con_trong_ban', …}`.

## Tái lập

Từ gốc kho, tại `f9f93ad` hoặc mới hơn:

```
python3 -m unittest simulator.lab.test_lab simulator.lab.test_media simulator.lab.test_d18_dot1 simulator.lab.test_d18_gui_lai simulator.messaging.test_messaging experiments.integrated.test_integrated experiments.exp017.test_exp017 experiments.exp001.test_exp001 experiments.exp003.test_exp003 experiments.exp005.test_exp005 simulator.messaging.test_dot2 simulator.lab.test_dot2 simulator.lab.test_d18_dot2 simulator.messaging.test_dot3 simulator.lab.test_dot3 simulator.lab.test_d18_dot3 simulator.lab.test_d18_dot3_nguon
#   Ran 213 tests in 29.224s / OK
node simulator/lab/chat_core_dot3_run.js                       # dot3-core: OK
sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256   # 22/22 OK
git archive 7ca12d7 | tar -x -C /tmp/ma-7ca12d7
python3 evaluation/messaging/d18-79c3da5-sua/tai_hien.py --ma /tmp/ma-7ca12d7 --out truoc.json
python3 evaluation/messaging/d18-79c3da5-sua/tai_hien.py --ma . --out sau.json
git archive 3777ad9 | tar -x -C /tmp/ma-3777ad9
python3 evaluation/messaging/dot3-tu-kiem/mo_phien_cu.py --cu /tmp/ma-3777ad9 --out mo-phien-cu.json   # "dat": "3/3"
python3 evaluation/messaging/dot3-tu-kiem/tai_lap_http.py --out tai-lap-http.json                      # "dat": "46/46"
```

Kết quả lưu ở [`mo-phien-cu.json`](mo-phien-cu.json) và [`tai-lap-http.json`](tai-lap-http.json). Phần `tai-lap-http.json` gồm cả xuất và phát lại bằng dòng lệnh.

Cũng đã chạy chương trình đối chiếu của người kiểm, với mã `f9f93ad` và V1 tại `cc7fa46`:

```
python3 evaluation/messaging/d18-79c3da5/doi_chieu.py <bản trích f9f93ad> <bản trích cc7fa46>
```

Kết quả: thoát 0, “Khớp 17 lượt V1, 2 tệp và các mốc.” Câu “xác nhận sai nhãn” trong đầu ra nói về dữ liệu đã ghi trong gói bằng chứng của `79c3da5`, không về mã mới.

## Môi trường

- **Hệ thống:** Python 3.14.4, Node v24.23.0, Linux 6.18.33.2 WSL2.
- **Trình duyệt:** Chromium `Chrome/156.0.0.0` (trình duyệt riêng của OpenBot), điều khiển qua CDP. Mở hai tab: Sỏi và Inspector.

## Giới hạn

- **Chromium:** chỉ một trình duyệt, mỗi mốc thử một lần. Mốc bỏ chú thích lần hai (bản 4) chỉ kiểm bằng HTTP.
- **Cờ quyền của chú thích thêm lại:** chú thích thêm lại dùng cùng mã `c1`, nên mang theo cờ quyền đã lưu của `c1`. Đây là quy tắc sẵn có của nền tảng; hàng phần nguồn và hàng bản sao ghi giống nhau. Bản sửa này không đổi quy tắc đó.
- **`nguon_noi_dung`:** chỉ báo nội dung giống hay khác bản sao, không cho xem nội dung nguồn mới trong hàng bản sao. Nội dung đó vẫn xem được ở hàng phần của nguồn.
- **Hàm đọc khóa mới:** chỉ Inspector đọc `nguon_luc_nay` theo dạng mới. Gói bằng chứng cũ đã ghi bool vẫn hiển thị được.
