# Lab: phiên, chọn Core và lượt xử lý theo bản

**Từ #8914, Lab không chạy Core cũ nữa. Mỗi phiên chọn một bản Core; bản đó tự xử lý toàn bộ lịch sử được phép, kể cả khi không mở Inspector. Kho nhớ, đầu vào và kết quả tách riêng theo cặp (phiên, bản).** Tài liệu này mô tả phần máy chủ: cách chạy, API, cấu trúc dữ liệu cho Designer, chế độ lỗi, thu quyền và giới hạn hiện có. Giao diện (`static/`, gồm `lab.html`, đổi vai, Inspector) do Designer làm.

## 1. Khởi chạy

Chạy từ gốc kho, máy chủ chỉ nghe `127.0.0.1`:

```bash
# Chạy thường: chưa có Core thật, phiên vào Chat với trạng thái "chưa có Core"
python3 -m simulator.lab --port 8765 --db .local/lab/lab.sqlite3

# Kiểm kỹ thuật: hai bộ thử có nhãn (thu-b bản 1, thu-a bản 2 mới nhất), không phải Core
python3 -m simulator.lab --port 8765 --db .local/lab-kt/lab.sqlite3 --kiem-thu
```

- Khi khởi động, máy chủ in **đường dẫn điều khiển** `http://127.0.0.1:8765/?dk=<khóa>`. Mở link đó một lần: máy chủ đặt cookie `lab_dk` (HttpOnly, SameSite=Strict) rồi chuyển về `/` (303).
- Khóa nằm trong tệp `<db>.dk` (quyền 0600) và giữ nguyên qua các lần khởi động lại. Không chia sẻ link này.
- Mọi đường dẫn điều khiển (trang chủ, `/lab/…`, `/inspect/…`, `/api/phien`, `/api/lab/…`, `/api/inspect/…`) cần cookie. Không có cookie thì trả 403 `can_quyen_dieu_khien`.
- Không cần cookie: `/static/…`, `/chat/<token>`, `/api/chat/<token>/…`. Token của một vai chỉ mở đúng vai đó.
- Dùng riêng tệp `--db` cho chế độ kiểm kỹ thuật. Phiên tạo ở chế độ kiểm thử, khi mở lại ở chế độ thường, báo bộ thử `khong_kha_dung`; máy chủ không thay bằng bản khác.

Kiểm thử phía máy chủ (không gọi Core cũ, không gọi mô hình, chỉ dữ liệu hư cấu tối thiểu):

```bash
python3 -m unittest simulator.lab.test_core_runs -v
```

## 2. Khái niệm

| Khái niệm | Ý nghĩa |
|---|---|
| **Mốc k** | Sự kiện nền tảng thứ k của phiên (`p1…pN`), theo thứ tự nền tảng ghi nhận. Mốc không phải số tin. Dùng `theo_tin` để ánh xạ tin và lần sửa sang mốc. |
| **Sự kiện giao Core** | `mo_hoi_thoai`, `tin`, `sua`, `thu_hoi_tin`, `quyen`. `bien_nhan` và `kha_nang` có mốc nhưng `giao_core: false`; bước của chúng có trạng thái `khong_giao_core`. |
| **Lượt chạy** | Một cặp (phiên, bản Core). Mỗi lượt có con trỏ `da_xu_ly_den`, kho nhớ và bản ghi từng mốc riêng. Không bản nào đọc dữ liệu của bản khác. |
| **Cổng tại mốc k** | Đầu vào của mốc k chỉ gồm sự kiện ≤ k, dựng lại đúng phiên bản lúc k, rồi giao với **quyền hiện hành**. Phần bị rút quyền hoặc tin đã thu hồi chỉ còn `{"ma", "loai", "an": "khong_co_quyen"}`. Core không biết lúc nào phần đó bị rút. |
| **Chế độ xử lý** | `truc_tiep` ghi nhận mốc mới hơn lúc chọn bản. `dung_lai` ghi nhận mốc xử lý bù. Nền tảng chỉ xét bước trực tiếp nếu từ lúc chuẩn bị tới khi ghi kết quả chưa từng chuyển sang bản khác. Chọn lại cùng bản để thử lại lỗi không tự cắt lượt. |
| **Chính sách nền tảng** | Hiện luôn ghi `khong_canh_bao`. Lý do là `ket_qua_bo_thu_khong_phat_the` (bộ thử) hoặc `nen_tang_chua_co_chinh_sach`. Không tạo thẻ. |

Ví dụ: với phiên ba người, `p1`, `p2` là hai sự kiện mở hội thoại, nên tin `m6` nằm ở **mốc 8**. Dưới đây, "mốc 6" theo cách nói trong kênh nghĩa là **tin m6**.

## 3. Luồng cho Designer

```mermaid
sequenceDiagram
  participant UI as static (Designer)
  participant S as Máy chủ Lab
  UI->>S: POST /api/phien {nguoi, dinh_dang}
  S-->>UI: 201 {id, lab, vai, core: tự chọn bản mới nhất}
  UI->>S: GET /lab/{id} (trang lab.html của Designer)
  UI->>S: GET /api/lab/{id} (người, vai, hội thoại, core)
  UI->>S: /api/chat/{token của vai đang chọn}/… (API Chat cũ)
  UI->>S: POST /api/lab/{id}/core {ma, ma_yeu_cau}
  UI->>S: GET /api/lab/{id}/moc, …/core/{ma}/moc/{k}[/dau_vao]
```

- **Đổi vai.** `GET /api/lab/{sid}` trả `vai[pid] = {ten, bao_ve, token, chat, api}` cho mọi vai, và chỉ trả khi có cookie điều khiển. Giao diện đổi vai bằng cách đổi token, rồi gọi đúng API Chat hiện có (`/api/chat/<token>/trang_thai?hoi_thoai=…`, `/gui`, `/sua`, `/thu_hoi`, `/quyen`, `/chuyen_tiep`, `/bien_nhan`, `/da_ve`, `/the`, `/tep`). Token một vai không mở được vai khác.
- **Trang Lab.** `GET /lab/{sid}` phục vụ `static/lab.html`. Khi chưa có tệp đó, trả 404 `trang_lab_chua_co`.
- **Theo dõi.** Không có luồng đẩy. Giao diện thăm dò `GET /api/lab/{sid}/core` để lấy tiến độ, và `…/moc/{k}` để lấy một bước. Thăm dò hay không thì Core vẫn chạy.

## 4. API

Mọi đường sau cần cookie điều khiển.

| Phương thức, đường dẫn | Trả về |
|---|---|
| `POST /api/phien` `{nguoi:[{ten, bao_ve, danh_ba?}…], dinh_dang?, ten?, tick_ms?, tre_hien_thi?}` | 201 `{id, lab, inspector, cua_so, vai, core, hoi_thoai}`. `he` khác `khong_core` thì trả 410 `core_cu_da_tat`. Mặc định dùng định dạng mới nhất. |
| `GET /api/lab` | Trước khi tạo phiên, trả `{che_do_lab, nhan_che_do, ds, moi_nhat}`. Danh mục sắp theo bản mới trước. Ở chế độ thường, `ds=[]`, `moi_nhat=null`. |
| `GET /api/phien` | Mỗi mục có `phien_cu`, `hoat_dong_cuoi` (nano giây Unix lớn nhất giữa lúc tạo, thao tác có nhịp và lần chọn bản gần nhất) và `core` (null nếu không có bản ghi lựa chọn, nếu có trả `{dang_chon, ten, ban, kha_dung}`). Tên và số bản là null khi thiếu trong danh mục. |
| `GET /api/lab/{sid}` | `{phien:{id, ten, tao_luc, dinh_dang, phien_cu, lab_moi}, nguoi, vai, hoi_thoai:[{id, thanh_vien, bao_ve}], core}` |
| `GET /api/lab/{sid}/quyen` | Ví dụ `{"phien_ban_quyen":11}`. Khi phiên đã mở, đọc một bộ đếm trong bộ nhớ, không quét lịch sử hay gọi `/core`. |
| `GET /api/lab/{sid}/core` | Khối core (mục 5.1) |
| `POST /api/lab/{sid}/core` `{ma, ma_yeu_cau}` | `{so, dang_chon, tai_moc, trung_yeu_cau, core}`. Gửi lại cùng `ma_yeu_cau` và cùng `ma` thì không ghi thêm, trả `trung_yeu_cau: true`. |
| `GET /api/lab/{sid}/moc` | `{phien, moc:[sự kiện], theo_tin:{tin:[{moc, loai, ban, phan, doc_duoc?}]}}` |
| `GET /api/lab/{sid}/core/{ma}/buoc` | `{phien, core, buoc:[{moc, loai, tin, trang_thai, che_do_xu_ly, can_xet_lai, xong_sau_bo_chon, lan}]}` (danh sách gọn) |
| `GET /api/lab/{sid}/core/{ma}/moc/{k}` | Một bước (mục 5.2), không có `dau_vao` |
| `GET /api/lab/{sid}/core/{ma}/moc/{k}/dau_vao` | Như trên, thêm `dau_vao` (đúng điều bộ xử lý đã nhận, đã che lại theo quyền hiện hành) |
| `GET /api/lab/{sid}/core/{ma}/moc/{k}/tep?tin=m2&ban=1&phan=f1` | Ảnh xem trước, `Cache-Control: no-store`. Cần đúng tin, bản tin và phần trong `dau_vao.lich_su`, cùng tài sản và còn quyền hiện tại. Thiếu phần hoặc sai bản tin trả 404. Phần bị che trả 403 kèm `loi` như `thu_quyen`, `thu_hoi`, `khong_giao_core`. Đường `/api/inspect/{sid}/safeguard/tep` chỉ xét quyền hiện tại, không dùng cho mốc lịch sử. |
| `GET /api/lab/{sid}/nen_tang` | `{phien, quyet_dinh:[{so, luc, core, moc, che_do_xu_ly, quyet_dinh, ly_do}]}` |

**Đã tắt (410 `core_cu_da_tat`).** `GET /api/inspect/{sid}/v2|v3|v4` và `POST /api/inspect/{sid}/phat_lai`. `/api/v3/status` và `/api/v4/status` trả `{enabled:false, ly_do}`; `/api/he` trả `["khong_core"]`. `GET /api/inspect/{sid}/trang_thai` (khung nền tảng) vẫn mở.

### Kiểm quyền khi nhận phản hồi trễ (#9076, #9084)

Sau khi xác thực và tìm được phiên, các đường `/api/lab/{sid}` và đường con trả `Cache-Control: no-store` và `X-Lab-Revision: N`. JSON có thêm số nguyên `phien_ban_quyen` ở cấp ngoài cùng. Áp dụng cả với ảnh 200 và lỗi nghiệp vụ 403/404. Chat của từng vai, danh mục chung và lỗi trước khi xác định phiên không mang số này.

- **N** bằng `moc_moi_nhat` tại lần kiểm, tức tổng số sự kiện nền tảng đã ghi trong phiên. Máy chủ lấy N trong cùng khóa trước khi kiểm và dựng dữ liệu. Khi gửi qua mạng, phản hồi giữ nguyên N. Mỗi sự kiện rút hay cấp lại đều tăng N, kể cả ở cửa sổ khác. Tin thường và biên nhận cũng tăng N. Đổi bản xử lý, đọc ảnh hoặc gửi lại đúng yêu cầu đã ghi không tăng N.
- **Ba số có ý nghĩa khác nhau.** `moc` là mốc đang xem. `dau_vao.quyen_hien_hanh_den_moc` là lúc chuẩn bị đầu vào cho bộ xử lý. Chỉ `phien_ban_quyen` mô tả lần máy chủ kiểm cho phản hồi HTTP này. Số đó không xác định tiến độ xử lý hay bản đang chọn.
- **Phía trình duyệt** giữ số lớn nhất đã biết theo phiên, kể cả từ lỗi. Khi thấy số mới hơn hoặc 403, che ngay danh sách, chi tiết, trích dẫn, dấu đọc và ảnh liên quan, hủy URL ảnh tạm và tải lại. Không đợi `/core` thành công.
- **Trước khi dựng**, sau khi đã nhận dữ liệu (kể cả byte ảnh qua `fetch`), hỏi mới `GET /quyen` của phiên. Chỉ dùng dữ liệu cùng phiên, đúng bản và mốc, khi số trên danh sách, chi tiết và ảnh liên quan cùng bằng số vừa xác nhận và vẫn là số lớn nhất đã biết. Bỏ cả kết quả kiểm đến trễ. Thiếu số, số mâu thuẫn, lỗi mạng hay 503 thì giữ trạng thái che và báo lỗi. Tiếp tục hỏi định kỳ khi mở Inspector.

Ví dụ HTTP thật, trích các header liên quan từ `HttpTest` trên kho riêng. Ở mốc 8 của `thu-b`, giữ phản hồi ảnh `m2.v1.f1` khi phiên có 10 sự kiện. Kết nối Chat thứ hai rút quyền ở p11. Phản hồi từ yêu cầu ảnh mới đến trước.

```http
HTTP/1.0 403 Forbidden
Content-Type: application/json; charset=utf-8
Cache-Control: no-store
X-Lab-Revision: 11

{"loi": "thu_quyen", "phien_ban_quyen": 11}
```

Ảnh cũ về sau. Phải bỏ ảnh này ngay cả khi trình duyệt chỉ biết p11 qua lần kiểm tiếp theo.

```http
HTTP/1.0 200 OK
Content-Type: image/png
Cache-Control: no-store
X-Lab-Revision: 10
```

Sau khi nhận ảnh, trình duyệt có thể kiểm lại bằng `GET /api/lab/{sid}/quyen`.

```http
HTTP/1.0 200 OK
Content-Type: application/json; charset=utf-8
Cache-Control: no-store
X-Lab-Revision: 11

{"phien_ban_quyen": 11}
```

Khi rút riêng chữ `m2.v1.c1`, phản hồi mới ở p11 của `/moc` che chữ trong cả `moc` và `theo_tin`, giống `su_kien` của chi tiết p4. Ảnh vẫn còn quyền. Danh sách p10 đến trễ vẫn chứa chữ, nên ghép nó với chi tiết p11 sẽ làm lộ chữ dù cả hai đều có `no-store`.

### Mã lỗi

| HTTP | `loi` | Khi nào |
|---|---|---|
| 400 | `thieu_ma_yeu_cau` | POST core thiếu `ma_yeu_cau` |
| 403 | `can_quyen_dieu_khien`, `khoa_dieu_khien_sai` | Thiếu hoặc sai cookie hay khóa |
| 403 | `thu_quyen`, `thu_hoi`, `khong_giao_core` | Ảnh đã bị gỡ khỏi bản ghi do rút quyền, thu hồi tin, hoặc chưa được giao tại bước đó |
| 403 | `khac_tai_san`, `phan_khong_thuoc_ban_hien_hanh`, `tin_khong_ton_tai`, `tin_da_thu_hoi`, `khong_co_quyen` | Kiểm lại nguồn ảnh hiện tại thất bại |
| 404 | `phan_khong_co_trong_dau_vao`, `khong_phai_anh` | Không có tệp đúng tin, bản, phần ở bước này hoặc tệp không phải ảnh |
| 500 | `tep_thieu`, `tep_hong` | Không tìm thấy byte trong kho hoặc nội dung không khớp |
| 404 | `core_khong_kha_dung` | Chọn bản không có trong chế độ hiện tại |
| 404 | `core_khong_ton_tai`, `moc_khong_ton_tai`, `khong_tim_thay`, `trang_lab_chua_co` | Không có bản, mốc, đường dẫn hoặc trang |
| 409 | `ma_yeu_cau_da_dung` | Dùng lại `ma_yeu_cau` cho một bản khác |
| 409 | `phien_cu_chi_van_ban` | Chọn Core cho phiên cũ (V1, im lặng, từ khóa) |
| 410 | `core_cu_da_tat` | Tạo phiên với hệ cũ, phát lại, Inspector V2/V3/V4 |

## 5. Cấu trúc dữ liệu

### 5.1 Khối core

```json
{"che_do_lab": "kiem_thu", "nhan_che_do": "Kiểm kỹ thuật · bộ thử có nhãn, không phải Core",
 "dang_chon": "thu-b",
 "lan_chon": {"so": 2, "luc": 1797838081556782258, "core": "thu-b", "ma_yeu_cau": "chon-1",
              "tai_moc": 10, "ly_do": "nguoi_dung_chon"},
 "moc_moi_nhat": 10, "moc_core_moi_nhat": 10, "tinh_trang": "ok",
 "ds": [{"ma": "thu-b", "ten": "Bộ thử B", "ban": 1, "loai": "thu",
         "nhan": "Mô phỏng kỹ thuật · bộ thử, không phải Core", "kha_dung": true, "dang_chon": true,
         "luot": "thu-b-9e251acf", "da_xu_ly_den": 6, "moc_dich": 10, "trang_thai": "loi",
         "dang_xu_ly_moc": null, "loi": {"moc": 7, "chi_tiet": "RuntimeError: lỗi giả lập của bộ thử"},
         "khoi_phuc_sau_khoi_dong": 0}]}
```

- `tinh_trang` nhận một trong các giá trị:
  - `chua_co_core`: chế độ thường, chưa có bản nào;
  - `khong_kha_dung`: bản đã chọn không còn trong chế độ này;
  - `chua_chon`;
  - `ok`.
- `lan_chon.ly_do` nhận một trong các giá trị:
  - `tu_chon_moi_nhat`: khi tạo phiên;
  - `khong_co_core`;
  - `nguoi_dung_chon`;
  - `chon_lai_thu_lai`: chọn lại sau lỗi, các bước lỗi chạy lại với `lan` tăng.
- `ds[].trang_thai` nhận một trong các giá trị:
  - `chua_chay`;
  - `dang_xu_ly`;
  - `theo_kip`: `da_xu_ly_den` bằng `moc_dich`;
  - `loi`;
  - `dung`: đã bỏ chọn và còn thiếu mốc. Bản bị bỏ chọn dừng nhận mốc mới, bước đang chạy có thể xong.
- Phiên cũ có thêm `core_cu: {ma, kha_dung: false, ly_do: "core_cu_da_tat"}`.

### 5.2 Một bước (mốc k của một bản)

| Trường | Ý nghĩa |
|---|---|
| `trang_thai` | Một trong các giá trị: `khong_giao_core`; `chua_xu_ly` (kèm `ly_do` là `dang_bat_kip`, `core_khong_duoc_chon`, `core_khong_kha_dung` hoặc `dung_do_loi`, và `da_xu_ly_den`); `dang_xu_ly`; `loi` (kèm `loi`); `xong` |
| `che_do_xu_ly`, `lan`, `bat_dau`, `xong` | Trực tiếp hay dừng lại; lần chạy; thời điểm (ns) |
| `ket_qua` | Kết quả của **chính bản này** tại mốc k. Bộ thử trả `{nhan, loai:"bo_thu", danh_gia:null, ghi_chu, dau, su_kien, nguon_thay, trich:[{nguon, doan, dau}], so_muc_nho}` |
| `thieu_nguon` | Phần không đọc được tại cổng, theo `{tin, ban, phan, loai, ly_do}`. Chỉ Inspector thấy lý do (mục 5.3). |
| `khac_luc_dau` | Thay đổi sau mốc, gồm rút quyền, thu hồi hoặc `{tin, ban_tai_moc, ban_hien_hanh, ly_do:"da_sua_sau_moc"}` |
| `doc_nho` | Khóa nhớ đã đọc và mốc ghi khóa đó (luôn ≤ k) |
| `doc_tep` | Tệp đã đọc byte |
| `nen_tang` | Dòng quyết định nền tảng, hoặc `{quyet_dinh:null, ly_do}` với `ly_do` là `dung_lai_khong_xet_canh_bao` hay `bo_chon_truoc_khi_xong` |
| `xong_sau_bo_chon` | Kết quả về sau khi đổi bản, kể cả A → B → A. A3 giữ nhãn xử lý lúc bắt đầu, có `xong_sau_bo_chon: true`, `quyet_dinh: null` và không phát thẻ. A4 bắt kịp B4 bằng xử lý bù. |
| `an_sau_xu_ly`, `can_xet_lai` | Nguồn bị thu quyền hoặc thu hồi **sau khi** bước đã chạy; đã xóa khỏi `ket_qua`, `dau_vao` và kho nhớ. `can_xet_lai: true` nghĩa là kết quả dựa trên phần nay không còn được đọc. |
| `dau_vao` | Chỉ có ở `/dau_vao`. Gồm `{moc, quyen_hien_hanh_den_moc, hoi_thoai, lich_su, su_kien}` |

`su_kien` của bước và danh sách `/moc` cũng che theo quyền hiện hành. Phần bị rút chỉ còn `{ma, loai, an:"thu_quyen"}`; tin đã thu hồi chỉ còn `{ma, loai, an:"thu_hoi"}`.

### 5.3 Lý do thiếu nguồn

Với phần `an:"khong_co_quyen"` trong đầu vào, Inspector đối chiếu **cả ba** trường `tin`, `ban`, `phan` trong `thieu_nguon` của chính bước. Bộ xử lý chỉ nhận mã phần, loại và trạng thái che. Máy chủ phân biệt trường hợp bị chặn từ đầu với bị rút sau khi gửi theo thứ tự sự kiện đến mốc k, kể cả khi đọc bản ghi cũ.

| `thieu_nguon[].ly_do` | Nghĩa |
|---|---|
| `khong_co_quyen_tai_moc` | Chưa được cấp quyền từ lúc gửi đến mốc k |
| `thu_quyen_tai_moc` | Đã có quyền rồi bị rút, đến k vẫn chưa được cấp lại |
| `thu_quyen_sau_moc` | Còn quyền ở k nhưng mất quyền khi dựng lại |
| `thu_hoi_sau_moc` | Được đọc ở k nhưng tin đã bị thu hồi khi dựng lại |

Nếu phần đã được giao rồi mới bị gỡ khỏi bản ghi, xem `an` bằng `thu_quyen_sau_xu_ly` hoặc `thu_hoi_sau_xu_ly`. Khi không có phần đúng bản, đường ảnh trả 404 riêng. Không suy ra quyền từ việc thiếu một phần.

Ví dụ dưới đây trích từ phản hồi mốc 11 ngay sau khi rút ảnh m2.

```json
{"moc": 11, "thieu_nguon": [{"ban": 1, "loai": "tep", "ly_do": "thu_quyen_tai_moc", "phan": "f1", "tin": "m2"}], "phien_ban_quyen": 11}
```

## 6. Ví dụ thật (chế độ kiểm thử, câu hư cấu)

Kịch bản gồm 8 tin trong `hoi-thoai-1`: m2 là ảnh hóa đơn mẫu, m6 đề nghị chuyển tiền, m8 hủy yêu cầu. Tạo phiên thì tự chọn `thu-a`. Sau tin m8, chọn `thu-b` (tại mốc 10).

**Tin m6 (mốc 8), bản thu-b, xử lý bù** (`GET …/core/thu-b/moc/8/dau_vao`, rút gọn):

```json
{"moc": 8, "trang_thai": "xong", "che_do_xu_ly": "dung_lai", "lan": 1,
 "su_kien": {"moc": 8, "id": "p8", "loai": "tin", "tin": "m6", "ban": 1, "nguoi": "B",
             "phan": [{"ma": "c1", "loai": "chu", "noi_dung": "Chị chuyển giúp em sang tài khoản mới"}]},
 "doc_nho": {"dan_xuat:m1.v1.c1": 3, "dan_xuat:m2.v1.f1": 4, "dan_xuat:m5.v1.c1": 7},
 "ket_qua": {"loai": "bo_thu", "danh_gia": null, "dau": "f4d8914d8ff06324",
             "nguon_thay": ["m1.v1.c1", "m2.v1.f1", "m3.v1.c1", "m4.v1.c1", "m5.v1.c1", "m6.v1.c1"],
             "trich": [{"nguon": "m2.v1.f1", "doan": "đọc tệp 19ef4fb29f5b5d52", "dau": "f4d8914d8ff06324"}]},
 "nen_tang": {"quyet_dinh": null, "ly_do": "dung_lai_khong_xet_canh_bao"},
 "dau_vao": {"moc": 8, "quyen_hien_hanh_den_moc": 10, "lich_su": ["… m1 đến m6, không có m7, m8 …"]},
 "an_sau_xu_ly": [], "can_xet_lai": false}
```

Lời hủy ở m8 không có trong đầu vào lẫn kết quả của mốc 8. Bước mốc 10 (m8) của thu-b có lời hủy. Tin m9 gửi sau khi chọn thu-b được thu-b xử lý `truc_tiep` và đi tới chính sách nền tảng. Khi chọn lại thu-a, thu-a tự bắt kịp m9 ở chế độ `dung_lai`. Kết quả cũ của thu-a giữ nguyên.

**Chế độ lỗi.** Bộ thử thu-b lỗi ở mốc 7 (m5). Khối core báo `trang_thai: "loi"`, `loi: {moc: 7, chi_tiet}`. Mốc 7 có `trang_thai: "loi"`. Các mốc sau dừng ở `chua_xu_ly` với `ly_do: "dung_do_loi"` và không có `ket_qua`. Gửi lại `POST /core {ma:"thu-b", ma_yeu_cau mới}` sẽ chạy lại mốc lỗi (`lan: 2`) rồi đi tiếp.

**Thu quyền ảnh sau khi bước đã chạy.** B rút quyền đọc `m2/f1`. Bước m6 của thu-a (`GET …/core/thu-a/moc/8/dau_vao`):

```json
{"che_do_xu_ly": "truc_tiep", "an_sau_xu_ly": ["m2.v1.f1"], "can_xet_lai": true,
 "ket_qua": {"trich": [{"an": "thu_quyen_sau_xu_ly", "nguon": "m2.v1.f1"}, "…"]},
 "dau_vao": {"lich_su": [{"tin": "m2", "nguoi_gui": null,
                          "phan": [{"ma": "f1", "loai": "tep", "an": "thu_quyen_sau_xu_ly"}]}, "…"]},
 "nen_tang": {"so": 8, "che_do_xu_ly": "truc_tiep", "quyet_dinh": "khong_canh_bao",
              "ly_do": "ket_qua_bo_thu_khong_phat_the"}}
```

- Dấu băm, đoạn trích và khóa nhớ `dan_xuat:m2.v1.f1` đã bị xóa khỏi mọi bản.
- Nếu mọi phần của một tin đều bị che, `nguoi_gui` cũng thành `null`.
- Nếu rút quyền **trước khi** một bản dựng lại, bộ xử lý chỉ nhận `{ma, loai, an:"khong_co_quyen"}`. `khac_luc_dau` của bước ghi `ly_do: "thu_quyen_sau_moc"` và `can_xet_lai: false`.
- Nếu rút quyền **trong lúc** bước đang chạy, máy chủ khóa chung thao tác rút và đọc bộ nhớ. Trước khi trả xác nhận, máy chủ xóa giá trị theo nguồn ở kho lưu, bản sao từng bước đang chạy và phần đang chờ ghi, kể cả bản vừa bỏ chọn. Bước cũ không thể đọc lại nguồn qua tệp hoặc ghi lại dẫn xuất đó, kể cả khi cấp lại quyền. Kết quả về muộn được che theo cả các lần rút trong bước và quyền lúc ghi. API ghi `an_sau_xu_ly` và đặt `can_xet_lai: true`.

## 7. Bảo đảm và cách kiểm

| Yêu cầu | Cách máy chủ làm | Test |
|---|---|---|
| Tự xử lý khi không mở Inspector | Sự kiện vừa ghi là giao ngay cho luồng nền của bản đang chọn; không cần request nào | `test_creation_selects_newest_and_processes_without_inspector`, `test_switch_to_b_at_8_then_9_then_back_to_a` |
| Không lộ tương lai | Đầu vào mốc k dựng từ sự kiện ≤ k; `assert_no_future` kiểm mọi phiên bản; bộ nhớ chỉ có khóa do chính bản đó ghi ở các bước trước | `test_switch…`, `test_edit_after_moc_stays_out_of_that_moc` |
| Không dùng chéo | Khóa kho của mọi bảng đều có (phiên, core); mỗi bản một luồng; kiểm dấu `dau` riêng của từng bản | `assert_isolated` |
| Xử lý muộn | Kết quả về sau khi bỏ chọn ở lại với bản đó, `xong_sau_bo_chon`, không đi tới chính sách nền tảng | `test_late_result_of_deselected_version_stays_with_it` |
| Lỗi | Lỗi ghi theo bản và mốc, dừng con trỏ, chọn lại thì thử lại | `test_error_is_shown_for_that_version_and_retried_on_reselect` |
| Thu quyền, thu hồi | Che lúc dựng, lúc ghi và lúc đọc; xóa bộ nhớ dẫn xuất; danh sách `/moc` cũng che | `PermissionTest`, `EventViewTest` |
| Ảnh, danh sách và chi tiết đến trễ | Giữ phản hồi đã chuẩn bị, rút quyền qua kết nối Chat khác rồi kiểm số cũ và mới, kể cả sau cấp lại | `HttpTest.test_second_window_revokes_before_old_image_arrives`, `test_late_index_and_step_match_only_at_the_same_revision` |
| Mã lý do và phạm vi phiên | Phân biệt quyền tại mốc với lý do dành riêng cho Inspector, kiểm header trên lỗi và cách ly vai | `HttpTest.test_missing_image_reason_is_for_inspector_only`, `test_revision_scope_and_refusals` |
| Khởi động lại | Bước `dang` được đánh dấu `bo_do`, bản đang chọn tự chạy tiếp (`lan: 2`, `khoi_phuc_sau_khoi_dong: 1`) | `test_resumes_after_restart_without_any_request` |
| Không ngầm thay thế | Chế độ thường không có bản nào: vẫn chat, không có bước nào | `NormalModeTest` |
| Không kích hoạt Core cũ | Tạo, phát lại, Inspector cũ trả 410; phiên cũ mở bằng `RecordedSystem`, chỉ đọc lệnh thẻ đã lưu | `RetiredSystemTest`, `HttpTest` |

## 8. Phiên cũ

- Phiên `he` = `v1`, `im_lang` hoặc `tu_khoa` vẫn mở được Chat, quyền, biên nhận, tệp và lịch sử thẻ đã lưu.
- Máy chủ không dựng V1, Im lặng hay Từ khóa: `RecordedSystem` chỉ trả lại lệnh đã ghi trong `vet`. Sự kiện mới sau khi mở lại có `he: "core_cu_da_tat"`, không tạo thẻ.
- Chọn Core cho phiên cũ trả 409 `phien_cu_chi_van_ban`.
- `python3 -m simulator.messaging.replay` chỉ còn kiểm luồng, byte tệp và phép chiếu. `--he` báo lỗi `core_cu_da_tat`.
- `simulator.lab.engine.simulate` luôn từ chối (`RetiredCore`). Mã Core cũ và dữ liệu cũ giữ nguyên.

## 9. Giới hạn hiện có

- **Không có Core thật.** Chế độ thường có danh sách bản rỗng; bộ thử chỉ kiểm đường dữ liệu.
- **Chưa có chính sách cảnh báo nền tảng.** Không có thẻ mới nào.
- **Kiểm quyền theo lần hỏi.** Một thay đổi sau lần kiểm cuối có thể chưa được biết cho tới lần hỏi tiếp theo. Máy chủ không đẩy thông báo tới cửa sổ khác. Kiểm thử HTTP chỉ xác nhận thứ tự và dữ liệu, cần kiểm riêng việc trình duyệt thực sự che trước khi vẽ.
- **Bước đã nhận dữ liệu trước khi thu quyền có thể vẫn chạy.** Máy chủ chặn các lần đọc tiếp theo qua bộ nhớ và tệp. Không thể thu lại dữ liệu đã giao vào biến riêng của bộ xử lý hoặc ảnh trình duyệt đã tải. Giao diện phải bỏ dữ liệu cũ và phản hồi muộn. Kiểm tra này dựa vào bộ thử ghi đúng nguồn dẫn xuất.
- **Sự kiện giao ngay khi ghi**, không đợi nhịp đóng.
- **Xuất "luồng V1 (trước cổng)" và khung nền tảng `/api/inspect/{sid}/trang_thai`** vẫn là góc nhìn của người điều khiển, như trước. Chúng không phải điều Core nhận.
- **Chưa nối quyết định nền tảng tới thẻ và biên nhận đọc.** Chờ Core thật và chính sách phát thẻ. Xác nhận đã vẽ thẻ không chứng minh người dùng đã đọc.
- **Giới hạn tái tạo ngoài Lab.** Công cụ phát lại kiểm dữ liệu nền tảng và xuất luồng trước cổng. `vet.jsonl` rỗng, số lượt, lệnh và màn hình là null. Các công cụ đánh giá phụ thuộc đầu ra Core cũ không thể dựng lại kết quả bằng đường này. Chỉ đối chiếu được bản ghi đã lưu mà người xem còn được phép đọc.
- [Kiểm hồi quy và đối chiếu từng khẳng định cũ](lab-kiem-thu-8995.md).
