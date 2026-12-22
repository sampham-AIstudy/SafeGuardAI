# Lab: phiên, chọn Core và lượt xử lý theo bản

**Từ #8914, Lab không chạy Core cũ nữa. Mỗi phiên chọn một bản Core; bản đó tự xử lý toàn bộ lịch sử được phép, kể cả khi không mở Inspector. Kho nhớ, đầu vào và kết quả tách riêng theo cặp (phiên, bản).** Tài liệu này mô tả phần máy chủ: cách chạy, API, cấu trúc dữ liệu cho Designer, chế độ lỗi, thu quyền và giới hạn hiện có. Giao diện (`static/`, gồm `lab.html`, đổi vai, Inspector) do Designer làm.

## 1. Khởi chạy

Chạy từ gốc kho, máy chủ chỉ nghe `127.0.0.1`:

```bash
# Chạy thường: chưa có Core thật, phiên chỉ có Chat, khối Core rỗng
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
| **Lượt chạy** | Mỗi lần đổi bản tạo một `luot` mới. Lab chỉ lưu lượt gần nhất cho mỗi cặp (phiên, bản Core). Lượt mới có con trỏ `da_xu_ly_den` bằng 0 và bộ nhớ trống. |
| **Cổng tại mốc k** | Đầu vào của mốc k chỉ gồm sự kiện ≤ k, dựng lại đúng phiên bản lúc k, rồi giao với **quyền hiện hành**. Phần bị rút quyền hoặc tin đã thu hồi chỉ còn `{"ma", "loai", "an": "khong_co_quyen"}`. Core không biết lúc nào phần đó bị rút. |
| **Chế độ xử lý** | `truc_tiep` ghi nhận mốc mới hơn lúc chọn bản. `dung_lai` áp dụng cho mọi mốc giao Core từ đầu đến hết `lan_chon.tai_moc`. Nền tảng xét cả hai loại bước nếu từ lúc chuẩn bị tới khi ghi kết quả chưa từng chuyển sang bản khác. Chọn lại cùng bản để thử lại lỗi không tự cắt lượt. |
| **Chính sách nền tảng** | Hiện luôn ghi `khong_canh_bao`. Lý do là `ket_qua_bo_thu_khong_phat_the` (bộ thử) hoặc `nen_tang_chua_co_chinh_sach`. Không tạo thẻ. |

Ví dụ: với phiên ba người, `p1`, `p2` là hai sự kiện mở hội thoại, nên tin `m6` nằm ở **mốc 8**. Dưới đây, "mốc 6" theo cách nói trong kênh nghĩa là **tin m6**.

### Đổi bản và thử lại (#9386)

- **Đổi A → B → A.** Khi quay về A, máy chủ thay lượt A cũ và ghi lần chọn trong cùng một giao dịch. Lab xóa các bước, bộ nhớ và quyết định của lượt A cũ, tạo mã lượt và dấu bộ thử mới, rồi dựng từ p1 theo sự kiện nền tảng. B giữ lượt riêng. Cách này giới hạn số bản sao nội dung và giữ chỉ mục duy nhất theo phiên, bản và mốc. Đổi lại, không xem lại được phân tích của lượt A đã thay. Lịch sử hội thoại và nhật ký chọn bản vẫn còn.
- **Trong lúc dựng.** Mốc chưa tới trả `chua_xu_ly`, không có kết quả hay quyết định cũ. Luồng đang chạy gắn với cả phiên, bản và lượt. Trước khi đọc tệp, nhận mốc tiếp theo hoặc ghi kết quả kể cả lỗi, máy chủ kiểm tra lượt dưới khóa chung. Lượt A mới không phải chờ bước A cũ trả về.
- **Chọn lại bản đang dùng.** Giữ lượt và ranh giới dựng lại. Nếu có lỗi thì thử lại từ mốc lỗi. Gửi trùng mã yêu cầu chỉ trả thông tin lần chọn đã ghi cùng khối `core` hiện tại. Mở lại phiên hoặc khởi động lại máy chủ cũng giữ lượt. Bước đang dở chạy lại, các bước hoàn tất giữ nguyên.

### Quyền khi đổi bản (#9200, #9386)

Ở mỗi bước k, máy chủ áp dụng lần lượt các sự kiện từ p1 đến pk. Tin và lần sửa có bản riêng. Trong `moc[]`, `theo_tin` và `su_kien` của chi tiết, `quyen_khi_den` ghi quyền từng phần lúc bản tin đến, ví dụ `{"c1":true,"f1":false}`. Dùng thứ tự pN kể cả khi nhiều thao tác cùng nhịp. Trường này chỉ mô tả lịch sử cho Inspector. Phần được xử lý thực sự nằm trong `dau_vao`.

| Tình huống | Bản vừa chọn nhận gì khi dựng lại |
|---|---|
| p4 ảnh chưa có quyền, p7 mới cấp | p4 chỉ có mã và loại. Từ p7 mới có thể đọc ảnh. Nay cả thông tin tệp trong sự kiện p4 cũng bị che sau khi cấp. |
| p4 có quyền, p11 rút hoặc thu hồi tin, p12 chọn B | **Phương án A đã chốt**. p4 ghi `quyen_khi_den.f1=true` nhưng quyền hiện hành chặn lần đọc mới. Giữ mã `thu_quyen_sau_moc` hoặc `thu_hoi_sau_moc`. B không nhận ảnh hay dẫn xuất. |
| Rút rồi cấp lại trước khi chọn B | Nếu hiện được phép, B có thể đọc ở mốc có quyền. Khi dựng đến lần rút, B xóa bộ nhớ theo nguồn của chính B. Đến lần cấp lại, B phải đọc mới. Bản ghi từng bị gỡ vẫn bị che. |

Quy tắc này cũng áp dụng khi quay về bản từng đọc ảnh. Không thể dùng lượt mới để so sánh trên ảnh đã mất quyền.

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
| `GET /api/lab` | Trước khi tạo phiên, trả `{che_do_lab, nhan_che_do, ds, moi_nhat}`. Danh mục sắp theo bản mới trước. Ở chế độ thường chưa có bản, `ds=[]`, `moi_nhat=null`, `nhan_che_do=null`. |
| `GET /api/phien` | Mỗi mục có `phien_cu`, `hoat_dong_cuoi` (nano giây Unix lớn nhất giữa lúc tạo, thao tác có nhịp và lần chọn bản gần nhất) và `core` (rỗng theo mục 5.1, null với phiên cũ chưa từng chọn, nếu có bản trả `{dang_chon, ten, ban, kha_dung}`). Tên và số bản là null khi thiếu trong danh mục. |
| `GET /api/lab/{sid}` | `{phien:{id, ten, tao_luc, dinh_dang, phien_cu, lab_moi}, nguoi, vai, hoi_thoai:[{id, thanh_vien, bao_ve}], core}` |
| `GET /api/lab/{sid}/quyen` | Ví dụ `{"phien_ban_quyen":11}`. Khi phiên đã mở, đọc một bộ đếm trong bộ nhớ, không quét lịch sử hay gọi `/core`. |
| `GET /api/lab/{sid}/core` | Khối core (mục 5.1) |
| `POST /api/lab/{sid}/core` `{ma, ma_yeu_cau}` | `{so, dang_chon, tai_moc, trung_yeu_cau, core}`. Gửi lại cùng `ma_yeu_cau` và cùng `ma` thì không ghi thêm, trả `trung_yeu_cau: true`. |
| `GET /api/lab/{sid}/moc` | `{phien, moc:[sự kiện], theo_tin:{tin:[{moc, loai, ban, phan, doc_duoc?, quyen_khi_den?}]}}` |
| `GET /api/lab/{sid}/core/{ma}/buoc` | `{phien, core, luot, buoc:[{moc, loai, tin, trang_thai, so_thieu, che_do_xu_ly, can_xet_lai, an_sau_xu_ly, nhan_dinh, nen_tang, xong_sau_bo_chon, lan}]}` (danh sách gọn) |
| `GET /api/lab/{sid}/core/{ma}/moc/{k}` | Một bước (mục 5.2), không có `dau_vao` |
| `GET /api/lab/{sid}/core/{ma}/moc/{k}/dau_vao` | Như trên, thêm `dau_vao` (đúng điều bộ xử lý đã nhận, đã che lại theo quyền hiện hành) |
| `GET /api/lab/{sid}/core/{ma}/moc/{k}/tep?tin=m2&ban=1&phan=f1` | Ảnh xem trước, `Cache-Control: no-store`. Cần đúng tin, bản tin và phần trong `dau_vao.lich_su`, cùng tài sản và còn quyền hiện tại. Thiếu phần hoặc sai bản tin trả 404. Phần bị che trả 403 kèm `loi` như `thu_quyen`, `thu_hoi`, `khong_giao_core`. Đường `/api/inspect/{sid}/safeguard/tep` chỉ xét quyền hiện tại, không dùng cho mốc lịch sử. |
| `GET /api/lab/{sid}/nen_tang?core={ma}` | `{phien, quyet_dinh:[{so, luc, core, luot, moc, che_do_xu_ly, quyet_dinh, can_thiep, phat_vao_chat, ly_do}]}`. Bỏ bộ lọc để đọc mọi bản của phiên, theo thứ tự ghi `so`. Mã bản không tồn tại trả 404. |

### Đối chiếu lượt trên giao diện (#9386)

- Lấy `luot` của mục đang chọn trong `/core` → `ds[]`. Đối chiếu với `luot` ở cấp ngoài của `/buoc`, chi tiết và từng quyết định. Bản chưa chạy có `luot: null`. Xem mã lượt là chuỗi định danh, không suy luận từ độ dài.
- Đổi bản không tăng `phien_ban_quyen`. Nếu A → B → A diễn ra giữa hai lần hỏi, tên bản và số quyền có thể giữ nguyên trong khi lượt đã đổi. Khi đổi lượt, giao diện cần bỏ danh sách, chi tiết đang hiện hoặc đang chờ và ảnh xem trước của lượt cũ. Kiểm cả lượt trước khi nhận phản hồi, kể cả lỗi. Vẫn kiểm quyền độc lập như mục dưới.
- Chat, dải mốc và Dòng mốc lấy vạch từ `che_do_xu_ly` của các bước trong lượt hiện tại. Ví dụ quay về A sau p4 thì vạch dựng lại đứng trước p1, vạch chọn A sau p4, p5 trực tiếp nếu là sự kiện mới giao Core. Inspector dùng cùng lượt và mốc. Kho cũ có thể còn các bước trực tiếp trước vạch chọn cho tới lần đổi bản kế tiếp.

### Quyết định theo bản và dải mốc (#9205, #9223)

- Với bản đang chọn, đọc `/core/{ma}/buoc`. Mỗi dòng có `nen_tang` trùng với quyết định của đúng bộ `(core, luot, moc)` trong phiên và trong chi tiết. Khi chưa có quyết định thì giá trị là `null`. Không lấy quyết định bản khác để lấp chỗ trống. Khi một bước hoàn thành, số quyền có thể giữ nguyên. Giao diện vẫn cần theo dõi tiến độ xử lý.
- `nhan_dinh` chỉ có `{"co":false}` cho bước đã xong của bộ thử đang khả dụng. Giá trị này cho biết bộ thử không đánh giá. Khi chưa xong, lỗi hay không biết loại bộ xử lý, giá trị là `null`. Không có văn bản nguồn trong trường này.
- `so_thieu` đếm các phần thiếu khi chuẩn bị toàn bộ đầu vào, kể cả lịch sử. Số này bằng độ dài `thieu_nguon` trong chi tiết cùng bản và mốc, kể cả khi bước đang chạy hoặc gặp lỗi. Trường này chỉ trả số đếm, không kèm mã tin, mã phần hay lý do. Đủ đầu vào lúc xử lý thì trả `0`. Bước chưa xử lý hoặc có bản ghi `bo_do` trả `null`.
- `an_sau_xu_ly` chứa mã nguồn đã gỡ, ví dụ `["m2.v1.f1"]`. Lọc các dòng chứa mã đó để tìm các mốc bị ảnh hưởng. Ghép với `/moc` theo số mốc. `loai=quyen` kèm `tin`, `phan`, `doc_duoc=false` mô tả việc chặn một phần. `loai=thu_hoi_tin` chỉ việc thu hồi cả tin.
- Dải mốc và Dòng mốc chỉ ghi đủ phần khi `so_thieu = 0` và `an_sau_xu_ly` rỗng. Ví dụ, nếu B đã xử lý p8 rồi mới bị rút quyền ảnh m2 ở p11, p8 vẫn có `so_thieu = 0` nhưng ảnh đã bị gỡ. Nếu đến sau p11 mới chọn B, khi dựng lại p8 B không được đọc ảnh nên `so_thieu = 1`. Trong cả hai trường hợp, tin mới ở p12 vẫn thiếu ảnh m2 trong lịch sử nếu chưa cấp lại quyền.
- Nền tảng nhận kết quả đã che. Ghi bước, tiến độ và quyết định trong một giao dịch, tối đa một quyết định cho mỗi `(phien, core, moc)`. Quyết định thuộc lượt hiện lưu của bản đó. Bảng `nen_tang_so_cuoi` giữ số cuối theo phiên, khởi tạo từ số lớn nhất trong kho cũ. `so` tăng toàn phiên và có thể nhảy số khi lượt bị thay, `luc` là thời điểm ghi theo nano giây Unix. Hai trường này không thay thế `moc`.
- Phân biệt `dung_lai` với `truc_tiep` bằng `che_do_xu_ly`. Mỗi mốc của mỗi bản chỉ có một chế độ. `can_thiep` cho biết quyết định can thiệp, `phat_vao_chat` cho biết việc phát thực tế. Dựng lại chỉ ghi để so sánh, kể cả khi chính sách đề nghị cảnh báo. Hiện bộ thử không phát thẻ ở cả hai chế độ.
- Khi mở kho cũ, quyết định trực tiếp đã ghi được giữ nguyên với `can_thiep=false`. Bước từng dựng lại mà chưa gửi về nền tảng vẫn không có quyết định. Máy chủ không tự chạy lại các bước đã xong.

Ví dụ thực tế từ `HttpTest` sau khi rút quyền ảnh m2 ở p11. Phản hồi `GET /api/lab/{sid}/core/thu-b/buoc` có HTTP 200 và `X-Lab-Revision: 11`. Trích dòng p8 trong `buoc[]` và quyết định trực tiếp ở p11 bên dưới.

```json
{"moc": 8, "loai": "tin", "tin": "m6", "trang_thai": "xong", "che_do_xu_ly": "dung_lai",
 "so_thieu": 0, "can_xet_lai": true, "an_sau_xu_ly": ["m2.v1.f1"],
 "nen_tang": {"so": 18, "luc": 1797918456949295521, "core": "thu-b", "luot": "thu-b-b5028f16e8ce19e577178df8", "moc": 8,
              "che_do_xu_ly": "dung_lai", "quyet_dinh": "khong_canh_bao",
              "ly_do": "ket_qua_bo_thu_khong_phat_the", "can_thiep": false, "phat_vao_chat": false},
 "nhan_dinh": {"co": false}, "xong_sau_bo_chon": false, "lan": 1}
```

```json
{"so": 21, "luc": 1797918456966870193, "core": "thu-b", "luot": "thu-b-b5028f16e8ce19e577178df8", "moc": 11,
 "che_do_xu_ly": "truc_tiep", "quyet_dinh": "khong_canh_bao",
 "ly_do": "ket_qua_bo_thu_khong_phat_the", "can_thiep": false, "phat_vao_chat": false}
```

**Đường xem cũ đã bỏ.** Với quyền điều khiển, `GET /api/inspect/{sid}/v2`, `/v3`, `/v4`, `/api/v3/status`, `/api/v4/status` và `/api/v3/example.png` trả 404. Máy chủ cũng ngừng phục vụ tám tệp trong `static/` để Designer gỡ khi cập nhật giao diện. Các tệp gồm `inspect-v2.js`, `inspect-v3.js`, `inspect-v4.js`, `start-v4.js`, `v4.html`, `v4.css`, `v3-example.json`, `v4-example.json`. Giữ `/inspect/{sid}` chuyển tới Lab và `/api/inspect/{sid}/trang_thai` cho khung nền tảng. `POST /api/inspect/{sid}/phat_lai` vẫn trả 410. `/api/he` trả `["khong_core"]`.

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
| 410 | `core_cu_da_tat` | Tạo phiên với hệ cũ hoặc phát lại |

## 5. Cấu trúc dữ liệu

### 5.1 Khối core

Phiên thường chưa có Core trả `"core":{}` khi tạo, liệt kê và mở phiên. `GET /api/lab/{sid}/core` chỉ có `phien_ban_quyen`. Khi tích hợp, giao diện cần chỉ hiện Chat, ẩn nhãn, lời nhắc, nút chọn và Inspector. Phiên đã chọn một bản nhưng nay bản đó không khả dụng vẫn giữ thông tin lựa chọn. Ví dụ dưới đây dùng chế độ kiểm kỹ thuật.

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
  - `chua_co_core` khi mở phiên chưa có bản đã chọn trong chế độ kiểm kỹ thuật có danh mục khả dụng;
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
| `che_do_xu_ly`, `lan`, `bat_dau`, `xong` | Chế độ trực tiếp hay dựng lại, lần chạy và thời điểm (ns) |
| `ket_qua` | Kết quả của **chính bản này** tại mốc k. Bộ thử trả `{nhan, loai:"bo_thu", danh_gia:null, ghi_chu, dau, su_kien, nguon_thay, trich:[{nguon, doan, dau}], so_muc_nho}` |
| `thieu_nguon` | Phần không đọc được tại cổng, theo `{tin, ban, phan, loai, ly_do}`. Chỉ Inspector thấy lý do (mục 5.3). |
| `khac_luc_dau` | Thay đổi sau mốc, gồm rút quyền, thu hồi hoặc `{tin, ban_tai_moc, ban_hien_hanh, ly_do:"da_sua_sau_moc"}` |
| `doc_nho` | Khóa nhớ đã đọc và mốc ghi khóa đó (luôn ≤ k) |
| `doc_tep` | Tệp đã đọc byte |
| `nen_tang` | Quyết định hoặc `null`. Bước đã xong mà không có quyết định có `ly_do_chua_xet` là `bo_chon_truoc_khi_xong` hoặc `dung_lai_khong_xet_canh_bao` (bước dựng lại trong kho cũ) |
| `xong_sau_bo_chon` | Nếu A bị bỏ chọn và B vẫn đang chạy, bước A về muộn giữ nhãn ban đầu, có `xong_sau_bo_chon: true` và `nen_tang: null`. Nếu đã quay về A thì bỏ hẳn kết quả muộn của lượt A cũ. |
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
 "nen_tang": {"core": "thu-b", "moc": 8, "che_do_xu_ly": "dung_lai",
              "quyet_dinh": "khong_canh_bao", "can_thiep": false, "phat_vao_chat": false,
              "ly_do": "ket_qua_bo_thu_khong_phat_the"},
 "dau_vao": {"moc": 8, "quyen_hien_hanh_den_moc": 10, "lich_su": ["… m1 đến m6, không có m7, m8 …"]},
 "an_sau_xu_ly": [], "can_xet_lai": false}
```

Lời hủy ở m8 không có trong đầu vào lẫn kết quả của mốc 8. Bước mốc 10 (m8) của thu-b có lời hủy. Tin m9 gửi sau khi chọn thu-b được thu-b xử lý `truc_tiep` và đi tới chính sách nền tảng. Khi quay về thu-a, thu-a chạy lượt mới từ p1 đến cả m9 ở chế độ `dung_lai`. Mọi kết quả của thu-a lúc này đều mang dấu của lượt mới.

**Chế độ lỗi.** Bộ thử thu-b lỗi ở mốc 7 (m5). Khối core báo `trang_thai: "loi"`, `loi: {moc: 7, chi_tiet}`. Mốc 7 có `trang_thai: "loi"`. Các mốc sau dừng ở `chua_xu_ly` với `ly_do: "dung_do_loi"` và không có `ket_qua`. Gửi lại `POST /core {ma:"thu-b", ma_yeu_cau mới}` sẽ chạy lại mốc lỗi (`lan: 2`) rồi đi tiếp.

**Thu quyền ảnh sau khi bước đã chạy.** B rút quyền đọc `m2/f1`. Bước m6 của thu-a (`GET …/core/thu-a/moc/8/dau_vao`):

```json
{"che_do_xu_ly": "truc_tiep", "an_sau_xu_ly": ["m2.v1.f1"], "can_xet_lai": true,
 "ket_qua": {"trich": [{"an": "thu_quyen_sau_xu_ly", "nguon": "m2.v1.f1"}, "…"]},
 "dau_vao": {"lich_su": [{"tin": "m2", "nguoi_gui": null,
                          "phan": [{"ma": "f1", "loai": "tep", "an": "thu_quyen_sau_xu_ly"}]}, "…"]},
 "nen_tang": {"so": 8, "core": "thu-a", "moc": 8, "che_do_xu_ly": "truc_tiep",
              "quyet_dinh": "khong_canh_bao", "can_thiep": false, "phat_vao_chat": false,
              "ly_do": "ket_qua_bo_thu_khong_phat_the"}}
```

- Máy chủ gỡ dấu băm, đoạn trích, khóa `dan_xuat:m2.v1.f1` trong `doc_nho` và dòng đọc ảnh trong `doc_tep` của mọi bản, cả khi bước về muộn hoặc lỗi. Vẫn giữ mã nguồn để đối chiếu. Nhật ký truy cập của từng vai trên nền tảng (`truy_cap`) là sổ riêng, không bị xóa.
- Nếu mọi phần của một tin đều bị che, `nguoi_gui` cũng thành `null`.
- Nếu rút quyền **trước khi** một bản dựng lại, bộ xử lý chỉ nhận `{ma, loai, an:"khong_co_quyen"}`. `khac_luc_dau` của bước ghi `ly_do: "thu_quyen_sau_moc"` và `can_xet_lai: false`.
- Nếu rút quyền **trong lúc** bước đang chạy, máy chủ khóa chung thao tác rút và đọc bộ nhớ. Trước khi trả xác nhận, máy chủ xóa giá trị theo nguồn ở kho lưu, bản sao từng bước đang chạy và phần đang chờ ghi, kể cả bản vừa bỏ chọn. Bước cũ không thể đọc lại nguồn qua tệp hoặc ghi lại dẫn xuất đó, kể cả khi cấp lại quyền. Kết quả về muộn được che theo cả các lần rút trong bước và quyền lúc ghi. API ghi `an_sau_xu_ly` và đặt `can_xet_lai: true`.

## 7. Bảo đảm và cách kiểm

| Yêu cầu | Cách máy chủ làm | Test |
|---|---|---|
| Tự xử lý khi không mở Inspector | Sự kiện vừa ghi là giao ngay cho luồng nền của bản đang chọn; không cần request nào | `test_creation_selects_newest_and_processes_without_inspector`, `test_switch_to_b_at_8_then_9_then_back_to_a` |
| Không lộ tương lai | Đầu vào mốc k dựng từ sự kiện ≤ k; `assert_no_future` kiểm mọi phiên bản; bộ nhớ chỉ có khóa do chính bản đó ghi ở các bước trước | `test_switch…`, `test_edit_after_moc_stays_out_of_that_moc` |
| Không dùng chéo | Đếm lời gọi từ p1, kiểm dấu `dau`, bộ nhớ trống và ảnh đã rút khi quay về A | `test_return_rebuilds_from_empty_memory_with_current_access`, `assert_isolated` |
| Quyết định theo bản | Kiểm cả đề nghị can thiệp giả lập, không phát vào Chat, API khớp dữ liệu sau khi gỡ nguồn | `test_reconstructed_intervention_is_recorded_once_but_never_dispatched`, `test_platform_by_version_and_scrubbed_timeline` |
| Nâng cấp kho | Giữ quyết định cũ, xóa dòng đọc đã mất quyền và kiểm ghi tiếp sau khi mở lại | `test_upgrade_preserves_live_decisions_without_inventing_historical_ones` |
| Xử lý muộn | Kết quả về sau khi bỏ chọn ở lại với bản đó, `xong_sau_bo_chon`, không đi tới chính sách nền tảng | `test_late_result_of_deselected_version_stays_with_it` |
| Đổi nhanh | Kiểm A cũ về muộn, phản hồi HTTP trễ cùng số quyền và lỗi khi ghi lần chọn | `test_reselect_a_does_not_admit_old_a3_after_live_b4`, `test_late_overview_after_round_trip_has_distinct_run_at_same_revision`, `test_failed_switch_keeps_prior_selection_memory_and_decisions` |
| Lỗi | Lỗi ghi theo bản và mốc, dừng con trỏ, chọn lại thì thử lại | `test_error_is_shown_for_that_version_and_retried_on_reselect` |
| Thu quyền, thu hồi | Che lúc dựng, lúc ghi và lúc đọc; xóa bộ nhớ dẫn xuất; danh sách `/moc` cũng che | `PermissionTest`, `EventViewTest` |
| Ảnh, danh sách và chi tiết đến trễ | Giữ phản hồi đã chuẩn bị, rút quyền qua kết nối Chat khác rồi kiểm số cũ và mới, kể cả sau cấp lại | `HttpTest.test_second_window_revokes_before_old_image_arrives`, `test_late_index_and_step_match_only_at_the_same_revision` |
| Mã lý do và phạm vi phiên | Phân biệt quyền tại mốc với lý do dành riêng cho Inspector, kiểm header trên lỗi và cách ly vai | `HttpTest.test_missing_image_reason_is_for_inspector_only`, `test_revision_scope_and_refusals` |
| Khởi động lại | Bước `dang` được đánh dấu `bo_do`, bản đang chọn tự chạy tiếp (`lan: 2`, `khoi_phuc_sau_khoi_dong: 1`) | `test_resumes_after_restart_without_any_request`, `test_return_on_old_store_resumes_new_run_after_interruption` |
| Không ngầm thay thế | Chế độ thường không có bản nào: vẫn chat, không có bước nào | `NormalModeTest` |
| Không kích hoạt Core cũ | Tạo với hệ cũ và phát lại trả 410, đường xem cũ trả 404, phiên cũ mở bằng `RecordedSystem`, chỉ đọc lệnh thẻ đã lưu | `RetiredSystemTest`, `HttpTest` |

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
