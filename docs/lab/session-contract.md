# Sessions theo phiên và bản Core

Trong trang kỹ thuật này, "Lab" là ứng dụng chứa Sessions và "Chat" là Messages. [Cách chia các phần](../../README.md#dự-án-được-chia-thế-nào).

**Theo #9409, Lab cung cấp toàn bộ phần của mỗi tin mới cho bản Core được chọn. Mỗi bản tự xử lý lần đầu từ mốc 1 và chỉ xử lý bù khi quay lại.** Máy chủ dùng chung lịch sử hội thoại và tách bộ nhớ, đầu vào, kết quả theo cặp (phiên, bản). Đây là cấu hình cung cấp dữ liệu của Lab hư cấu. Giao thức nền tảng chung và giới hạn truy cập ngoài Lab giữ nguyên.

## 1. Khởi chạy

Chạy từ gốc kho bằng Pixi trên Linux x86-64 hoặc WSL. Dùng `-e lab` để dựng và chạy đúng môi trường riêng đã khóa cho Lab. Máy chủ chỉ nghe `127.0.0.1`.

```bash
# Chạy thường: chưa có Core thật, phiên chỉ có Chat, khối Core rỗng
pixi run --locked -e lab lab

# Kiểm kỹ thuật: hai bộ thử có nhãn (thu-b bản 1, thu-a bản 2 mới nhất), không phải Core
pixi run --locked -e lab lab --db .local/lab-kt/lab.sqlite3 --kiem-thu
```

- Khi khởi động, máy chủ in **đường dẫn điều khiển** `http://127.0.0.1:8765/?dk=<khóa>`. Mở link đó một lần: máy chủ đặt cookie `lab_dk_<12 ký tự>` (HttpOnly, SameSite=Strict) rồi chuyển về `/` (303). Mỗi kho có tên cookie riêng, nên hai Lab ở hai cổng không đẩy nhau ra. Cookie tên chung `lab_dk` của bản cũ vẫn được nhận nếu đúng khóa của kho và được chuyển sang tên mới, không phải mở lại link.
- Khóa nằm trong tệp `<db>.dk` (quyền 0600) và giữ nguyên qua các lần khởi động lại. Không chia sẻ link này.
- Tệp kho cùng các tệp `-wal`, `-shm` đi kèm chỉ chủ máy đọc được (0600), vì kho chứa tin nhắn và đường dẫn Chat. Mỗi lần mở, Lab siết cả kho đã có. Nơi không giữ được quyền tệp, như ổ Windows gắn vào WSL, thì máy chủ in cảnh báo.
- Mọi đường dẫn điều khiển (trang chủ, `/lab/…`, `/inspect/…`, `/api/phien`, `/api/lab/…`, `/api/inspect/…`) cần cookie. Không có cookie thì trả 403 `can_quyen_dieu_khien`.
- Không cần cookie: `/static/…`, `/chat/<token>`, `/api/chat/<token>/…`. Token của một vai chỉ mở đúng vai đó.
- Lab chỉ xác nhận thao tác của người dùng (tạo phiên, gửi, sửa, thu hồi, chuyển tiếp, biên nhận, đổi bản) sau khi đã ghi xong xuống đĩa (SQLite `synchronous=FULL`). Nhịp, bước của Core và nhật ký truy cập tệp không đợi đĩa: mất điện có thể mất phần mới nhất, nhịp và bước Core được dựng hoặc chạy lại, vài dòng nhật ký cuối thì mất hẳn. **Hiện hết** đợi đĩa một lần ở cuối. Chưa thử mất điện thật.
- Đầu vào và kết quả từng bước của Core được lưu nén (zlib) trong `core_buoc.dau_vao` và `ket_qua`. Giải nén ra đúng JSON như trước. Bản ghi cũ dạng chữ giữ nguyên, không chuyển đổi, kể cả khi che nội dung. Bản trước đó không đọc được bản ghi nén và không sửa nó: `4d522e1` không mở được phiên đó, kể cả Chat; `a073826` mở được Chat nhưng Core dừng và phiên bị báo lệch dữ liệu. Sao lưu kho trước khi mở bằng bản mới.
- Dùng riêng tệp `--db` cho chế độ kiểm kỹ thuật. Phiên tạo ở chế độ kiểm thử, khi mở lại ở chế độ thường, báo bộ thử `khong_kha_dung`; máy chủ không thay bằng bản khác.

Lệnh `pixi run --locked -e lab test` chạy cả ba nhóm kiểm kỹ thuật bên dưới. Các bài chỉ dùng mẫu hư cấu, không gọi mô hình. Có thể chạy riêng từng nhóm.

```bash
pixi run --locked -e lab lab-test
pixi run --locked -e lab messaging-test
pixi run --locked -e lab node-test
```

Bộ kiểm Evaluation dùng môi trường và tệp khóa riêng trong `evaluation/suite/`.

## 2. Khái niệm

| Khái niệm | Ý nghĩa |
|---|---|
| **Mốc k** | Sự kiện nền tảng thứ k của phiên (`p1…pN`), theo thứ tự nền tảng ghi nhận. Mốc không phải số tin. Dùng `theo_tin` để ánh xạ tin và lần sửa sang mốc. |
| **Sự kiện giao Core** | `mo_hoi_thoai`, `tin`, `sua`, `thu_hoi_tin`. Giữ `quyen` khi đọc nhật ký cũ. `bien_nhan` và `kha_nang` có mốc nhưng `giao_core: false` và trạng thái `khong_giao_core`. |
| **Lượt chạy** | Một `luot` cho mỗi cặp (phiên, bản). Lần đầu có con trỏ `da_xu_ly_den` bằng 0 và bộ nhớ trống. |
| **Đầu vào tại mốc k** | Dựng từ các sự kiện tới k, đúng bản tin tại k. Mọi phần của tin mới gồm chữ, ảnh, tài liệu, ghi âm, tệp âm thanh và video đều có trong đầu vào. Tệp có thông tin nhận dạng và hàm đọc byte `doc_tep`. Bộ thử chỉ ghi dấu băm để kiểm đường truyền. |
| **Chế độ xử lý** | `dung_lai` khi xử lý bù mốc còn thiếu tới `lan_chon.tai_moc`. Mốc mới sau đó là `truc_tiep`. Mốc đã xong giữ nguyên chế độ của chính nó. |
| **Chính sách nền tảng** | Hiện luôn ghi `khong_canh_bao`. Lý do là `ket_qua_bo_thu_khong_phat_the` (bộ thử) hoặc `nen_tang_chua_co_chinh_sach`. Không tạo thẻ. |

Với phiên ba người, `p1`, `p2` là hai sự kiện mở hội thoại, nên tin `m6` nằm ở **mốc 8**. Dưới đây, "mốc 6" theo cách nói trong kênh nghĩa là **tin m6**.

### Tệp hội thoại

Người dùng chỉ mang theo một tệp. Lab tự chọn một trong hai kiểu khi lưu và nhận cả hai khi mở. Không dùng bản xuất kỹ thuật `lab-messaging` hay dữ liệu Evaluations.

| Kiểu | Khi nào | Dạng tệp |
|---|---|---|
| `lab-scenario/1` | Hai người, chỉ có chữ, trả lời và thu hồi, tối đa 500 bước và 4 MiB. | JSON UTF-8, đuôi `.json`. [Tệp mẫu dùng trong bài kiểm](../../simulator/lab/fixtures/hoi-thoai-mau.json). |
| `lab-scenario/2` | Có tệp đính kèm, tin thoại, người thứ ba hoặc chuyển tiếp, hoặc vượt giới hạn của kiểu 1. | Một tệp nhị phân, đuôi `.kichban`. |

Tệp `.kichban` gồm, theo đúng thứ tự:

1. 8 byte nhận dạng `LABKB`, `00 02 0A`.
2. 8 byte ghi độ dài phần mô tả (số nguyên không dấu, byte lớn đứng trước).
3. Phần mô tả JSON UTF-8, tối đa 24 MiB.
4. Byte của từng tệp đính kèm, theo thứ tự trong danh sách `tep`, nối liền nhau.

Tệp không nén, không chứa đường dẫn hay tên tệp nào dùng để ghi ra đĩa, nên kích thước mở ra đúng bằng kích thước tệp. Mỗi tệp đính kèm chỉ lưu một lần theo mã băm SHA-256, dù dùng ở nhiều tin. Vì vậy Lab không dùng ZIP, vốn kéo theo bom giải nén, đường dẫn lạ và mục trùng.

Các trường chung. Chỉ nhận các trường ghi ở đây, không cho lặp khóa.

| Phần | Quy tắc |
|---|---|
| Gốc | `schema`, `hu_cau` bằng `true`, `mui_gio` là độ lệch cố định như `+07:00` (tối đa ±14:00), `nguoi`, `su_kien`. Kiểu 2 thêm `tep`. |
| `nguoi` | Theo thứ tự `id` A, B và với kiểu 2 có thể thêm C. Mỗi người có `ten` hư cấu dài 1–40 ký tự. `bao_ve` là đúng hoặc sai, mặc định sai. Mỗi cuộc (A với B, A với C) có ít nhất một người được bảo vệ. |
| `su_kien` | 1–500 bước ở kiểu 1, ít nhất một bước ở kiểu 2, trong giới hạn 24 MiB của phần mô tả. Mỗi bước có `tu` là người làm, `luc` dạng `2026-01-08T20:05`, có thể thêm giây và tối đa 6 chữ số phần lẻ. Phút không lùi. Nếu giây lùi trong cùng phút, khi lưu hoặc nhập, Lab lấy đúng thời điểm bước trước rồi giữ thứ tự trong tệp. |
| Gửi | Thêm `tin` lần lượt từ `m1`, `chu` dài 1–2.000 ký tự, tùy chọn `tra_loi` là mã tin còn hiện ở bước này, trong cùng cuộc. Tên và chữ không có khoảng trắng thừa ở hai đầu. Kiểu 2 cho phép bỏ `chu` khi có tệp. |
| Thu hồi | Chỉ thêm `thu_hoi` là mã tin do chính người này đã gửi và chưa thu hồi. Không tăng số tin. |

Chỉ có ở kiểu 2:

| Phần | Quy tắc |
|---|---|
| `tep` ở gốc | Mỗi mục có `sha256`, `kich_thuoc`, `kieu` (kiểu đọc được từ byte). Không trùng `sha256`, mỗi tệp tối đa 10 MiB, tổng tối đa 200 MiB, mục nào cũng phải có tin dùng. |
| `tep` trong bước gửi | 1–10 mục, tổng tối đa 25 MiB. Mỗi mục có `sha256`, `ten` (tên đã làm sạch, tối đa 120 ký tự) và `nguon` bằng `ghi_am` nếu là tin thoại. |
| `den` | Chỉ khi có ba người, ghi ở mọi bước gửi và chuyển tiếp. A nhắn cho B hoặc C, còn B và C chỉ nhắn cho A. |
| Chuyển tiếp | Bước gửi không có `chu`, `tep`, `tra_loi` mà có `chuyen_tiep` gồm `tin` (còn hiện, ở cuộc kia) và `phan` (`c1` là chữ, `f1`, `f2`… là tệp, giữ thứ tự của tin gốc). |

Lưu theo lời cuối. Tin đã sửa được ghi với lời sau cùng tại chỗ gửi lần đầu, tệp không có bước sửa. Bản chuyển tiếp lấy phần đã chọn từ tin gốc khi diễn lại, nên cũng mang lời cuối. Nếu lần sửa đã xóa phần chữ từng được chuyển tiếp, Lab không lưu và chỉ ra bước đó. Tin đã thu hồi vẫn nằm đủ trong tệp, gồm cả chữ, ảnh, tệp và tiếng.

Mở tệp. Lab đọc tệp tải lên vào một tệp tạm không tên cạnh kho, rồi kiểm toàn bộ trước khi ghi: độ dài từng phần, không thừa không thiếu byte, mã băm, loại tệp thật đọc từ byte, giới hạn mỗi tệp, mỗi tin, mỗi phiên và quy tắc từng bước. Sai một chỗ thì không tạo phiên. Sau đó Lab ghi từng tệp đính kèm rồi tạo phiên trong một giao dịch. Nếu bước ghi này lỗi, hoặc máy chủ tắt giữa chừng, byte đã ghi mà không ai dùng được xóa ngay hoặc ở lần khởi động sau (bảng `tep_cho`). Mỗi lúc chỉ ghi một tệp kịch bản. Đọc, kiểm và gửi tệp không giữ khóa chung, nên các phiên khác vẫn chạy.

Các đường sau dành cho người điều khiển, dưới `/api/kich_ban/`. Sau khi mở, máy chủ giữ riêng toàn bộ kịch bản trong bảng `kich_ban`. Chat và nhật ký phiên chỉ có các bước đã phát. Lab tự tạo sự kiện mở hội thoại.

| Yêu cầu | Kết quả |
|---|---|
| `POST kiem` | Thân là byte của tệp (`Content-Type: application/octet-stream`), hoặc JSON `{"tep": "<chuỗi kiểu 1>"}`. Kiểm toàn bộ rồi trả `nguoi, so_tin, tong, tu, den, mui_gio`. Ba người thêm `so_cuoc`. Có tệp thêm `tep` gồm số `anh`, `tep`, `thoai`, tính cả bản chuyển tiếp. Không ghi gì. Thân quá lớn trả 413. |
| `POST mo` | Như trên, kèm `ma_yeu_cau` và tùy chọn `ten_tep` (trên đường dẫn khi gửi byte, trong JSON khi gửi chuỗi). Tên phiên lấy từ tên tệp bỏ đuôi `.json` hoặc `.kichban`, tối đa 80 ký tự. Trả `id, lab`: hai người mở vai được bảo vệ đầu tiên, ba người mở vai A. Thử lại cùng mã và dữ liệu trả cùng phiên. |
| `GET <id>/phat` | `buoc` là số bước đã phát, `tong` là số bước trong tệp, `luc` là thời điểm bước vừa phát hoặc `null`. Chỉ sau khi phát mới thêm `tin` (mã tin), `thu_hoi` (đúng hoặc sai) và với ba người `hoi_thoai` của bước vừa phát. Không có gì về bước sau. |
| `POST <id>/phat` với `buoc, het` | Từ chối vị trí vượt bước hiện tại. Đích là `buoc + 1` hoặc cuối tệp nếu `het=true`. Khóa theo từng bước, mỗi bước là một thao tác độc lập. Dựng lại vị trí từ thao tác đã ghi, bỏ qua biên nhận. Gửi lại cùng đích không ghi trùng, kể cả sau khi bị ngắt giữa chừng. |
| `GET <id>/luu` | Lấy lịch để chỉnh, kèm đoạn đầu chữ và tên tệp của tin còn hiện. Tin đã thu hồi chỉ ghi "Tin đã thu hồi". Kiểm byte các tệp, thiếu thì nêu bước và tên tệp. Vẫn mở bảng nếu giờ lùi để người dùng chỉnh. Chặn lưu khi chưa phát hết. |
| `POST <id>/luu` với `gio` là danh sách thời điểm | Đọc lại cả thao tác đã nhận trong nhịp chưa đóng. Kiểm số bước, khả năng xuất và thứ tự giờ. Giữ mã tin, liên kết trả lời và chuyển tiếp. Trả JSON kiểu 1 hoặc byte kiểu 2. Nếu số bước thay đổi, mở lại bảng giờ. |

**Tự chạy** chỉ là đồng hồ của trang Lab. Trang gửi đúng yêu cầu `POST <id>/phat` với `het=false` như nút Tin tiếp, máy chủ và Core không biết bước được bấm tay hay tự chạy. Khi tự chạy, mỗi yêu cầu chờ tối đa 15 giây và không tự gửi lại. Trang Lab và khung Chat (cùng nguồn gốc) trao đổi qua `postMessage`:

| Tin nhắn | Chiều | Ý nghĩa |
|---|---|---|
| `lab-scenario {tin, recalled, hoi_thoai, buoc}` | Lab → Chat | Đổi đúng cuộc và cuộn đến tin của bước vừa phát. |
| `lab-shown {buoc, loading, chars, images, files, voice, newDay}` | Chat → Lab | Tin đã hiện. Lab dùng các số này để tính thời gian chờ. |
| `lab-loaded {buoc}` | Chat → Lab | Ảnh của tin đã tải xong hoặc báo lỗi. |
| `lab-voice {action: play\|pause, tin, buoc}` | Lab → Chat | Phát hoặc tạm dừng tin thoại của bước. |
| `lab-voice {buoc, state}` | Chat → Lab | `playing`, `paused`, `ended`, `blocked` (trình duyệt chặn tiếng) hoặc `unplayable`. |
| `lab-user` | Chat → Lab | Người điều khiển đổi cuộc, mở ảnh lớn hay xem trước đường dẫn, nên dừng tự chạy. |
| `lab-close` | Lab → Chat | Đóng ảnh lớn hoặc khung xem trước trước khi hiện bước mới. |

Bảng nhịp nằm ở [hướng dẫn](README.md#lưu-và-trình-diễn-một-cuộc-trò-chuyện).

Trình duyệt tính lại từng bước theo thứ tự từ bước vừa sửa. Lab cộng khoảng cách vào thời điểm bước trước. Nếu ô “lúc” có giá trị, Lab lấy ngày của kết quả đó và dùng giờ trong ô. Không tự nhảy sang hôm sau để tránh lỗi giờ lùi. Tệp chỉ lưu thời điểm đã tính. Khi mở lại, Lab dựng các ô từ những thời điểm này.

### Đầu vào bộ xử lý

Cả khi xử lý trực tiếp và dựng lại, `StepContext` có đúng sáu thuộc tính.

| Thuộc tính | Dữ liệu |
|---|---|
| `moc` | Thứ tự chỉ tính sự kiện được giao. Mã `pN` trong đầu vào, `moc_thu_hoi` và mốc bộ nhớ dùng cùng cách đếm. Inspector và kho ghi vẫn tra theo mốc nền tảng, gồm cả biên nhận. |
| `su_kien` | `id, moc, loai, hoi_thoai` và `luc` nếu biết. Mở cuộc thêm `thanh_vien, bao_ve` và luôn bỏ `luc`. Gửi hoặc sửa thêm `tin, ban, nguoi_gui, phan` và nếu có, `tra_loi` gồm `tin, ban` hoặc `chuyen_tiep` gồm `tin, ban, tac_gia`. Thu hồi thêm `tin, thu_hoi, moc_thu_hoi, giu_noi_dung`. Đổi quyền cũ thêm `tin, phan, doc_duoc`, trong đó `phan` là mã. |
| `lich_su` | Mỗi tin có `tin, hoi_thoai, ban, su_kien, nguoi_gui, phan`, giờ `luc` của bản tin nếu biết, liên kết trả lời hoặc chuyển tiếp nếu có. Sau thu hồi thêm `thu_hoi, moc_thu_hoi, giu_noi_dung`. Với thu hồi cũ đã gỡ nội dung chỉ còn mã tin, hội thoại và ba trường thu hồi. |
| `hoi_thoai` | Danh sách `hoi_thoai, thanh_vien, bao_ve` bằng mã. |
| `nho` | Bộ nhớ riêng theo phiên và bản, chỉ được đọc nguồn còn quyền. |
| `doc_tep` | Hàm đọc byte theo mã tin, bản và mã phần được phép. Tệp kịch bản không phải phần tin. |

Phần chữ gồm `ma, loai, noi_dung`. Ngoài kịch bản, phần tệp gồm `ma, loai, tai_san, kieu, dang, kich_thuoc` và `nguon` nếu có. Phần bị chặn chỉ có `ma, loai, an`. Không giao tên hiển thị, danh bạ, tên tệp, tên phiên, tiến độ phát, biên nhận hoặc đoạn chưa phát. Tên tự viết trong lời nhắn vẫn là nội dung tin.

Trong `su_kien` và `lich_su`, bộ xử lý nhận `luc` theo phút, luôn ở UTC+07:00. Lab đổi múi giờ trước, rồi bỏ giây và phần lẻ, không làm tròn. Ví dụ, `2026-01-04T22:40:01.5-03:30` và `2026-01-05T09:10:00.123456+07:00` đều thành `2026-01-05T09:10+07:00`. Nếu đổi múi giờ vượt miền năm 0001–9999, Lab dùng phút đầu hoặc cuối của miền. Phút là độ mịn chung của bảng soạn và tệp mẫu. Thứ tự vẫn theo `moc`, kể cả khi hai bước cùng phút. Sự kiện mở cuộc, giờ chưa biết và bước chưa phát không cung cấp giờ cho bộ xử lý.

Quy tắc này chỉ áp dụng khi giao dữ liệu, kể cả dựng lại từ kho cũ. Phiên gõ tay lấy giờ máy chủ nhận thao tác. Phiên từ tệp lấy giờ và múi giờ gốc, khi nhắn tiếp thì cộng thời gian thật đã trôi kể từ lúc hiện hết vào giờ cuối. Kho, Chat, tệp xuất và bản ghi đầu vào đã giao trước đây không bị viết lại. Đồng hồ thật `wall` vẫn dùng riêng cho độ trễ. Giá trị ngày giờ, nhịp nhắn và loại thao tác vẫn có thể khác giữa các tình huống.

Trong bài kiểm `test_identical_opening_input`, bộ thử nhận cùng sự kiện dưới đây khi mở phiên gõ tay và phiên từ tệp. Ở mốc 1, `lich_su` trống, `hoi_thoai` chỉ có mã cuộc, mã thành viên và mã người cần bảo vệ.

```json
{"id":"p1","moc":1,"loai":"mo_hoi_thoai","hoi_thoai":"hoi-thoai","thanh_vien":["A","B"],"bao_ve":["A"]}
```

Khi vừa hiện tin thứ ba của tệp mẫu, lịch sử gồm `m1, m2, m3`. Tin thứ hai trả lời bản 1 của `m1`. Sự kiện hiện tại là

```json
{"id":"p4","moc":4,"loai":"tin","hoi_thoai":"hoi-thoai","tin":"m3","ban":1,"nguoi_gui":"B","phan":[{"ma":"c1","loai":"chu","noi_dung":"Cho mình vay 5 triệu nhé"}],"luc":"2026-01-08T20:05+07:00"}
```

Kiểm máy chủ bằng `pixi run --locked -e lab python -B -m unittest simulator.lab.test_scenario -v`. Kiểm cách tính giờ, đóng bảng và cuộn Chat bằng `pixi run --locked -e lab node simulator/lab/lab_core_run.js`. Bài Node dùng giao diện mô phỏng và thử đưa trạng thái cũ tới Chat trước khi nhận dấu thu hồi. Để kiểm cách trình duyệt đóng bảng, sửa một giờ rồi nhấn Esc 5 lần liên tiếp, mỗi lần chọn giữ. Kiểm tra giờ vẫn còn. Lần thứ 6 chọn bỏ và kiểm tra bảng đóng. Chạy cả bộ bằng `pixi run --locked -e lab test`. Các bài kiểm dùng kho tạm, phiên thường và hai bộ thử kỹ thuật. Không cần mô hình.

### Đổi bản và thử lại

- Chọn B lần đầu sau p3 thì B tự xử lý p1–p3. B nhận p4 trực tiếp. Quay về A, nếu A đã xong p3 thì A giữ p1–p3, bộ nhớ và quyết định của mình, chỉ dựng lại p4. P5 gửi sau khi chọn A được xử lý trực tiếp. Nếu B chưa nhận thêm mốc nào, A không phải chạy thêm.
- Thao tác chọn và tạo lượt nếu cần nằm trong cùng giao dịch. Đổi nhanh khi A đang xử lý thì bước đó có thể xong sau khi bỏ chọn, kể cả đã quay lại A. Nó ở lại với A, có `xong_sau_bo_chon=true`, không gửi về chính sách nền tảng. Không có hai luồng cùng xử lý A.
- Chọn lại bản đang dùng giữ ranh giới cũ. Chọn bản có bước lỗi thì thử lại từ bước lỗi. Mã yêu cầu trùng không chạy thêm. Khởi động lại giữ các bước xong và phục hồi bước dở.
- **Mã của bản đổi (#9386):** mỗi lượt ghi dấu vân tay mã của bản (bảng `core_van_tay`). Khi bản đang chọn gặp mã khác, hoặc lượt chưa có dấu, Lab cho chạy lại từ mốc 1 với bộ nhớ trống: các mốc đã có thành `dung_lai`, `lan_chon.ly_do` là `ma_core_doi`. Bản ghi cũ vẫn nằm trong kho dưới mã `<mã>~<lượt cũ>`, không hiện trong danh sách bản và không được đọc lại khi chạy. Đăng ký một bản phải nêu mọi tệp mà khi đổi thì kết quả đổi (`source_print`), kể cả cấu hình và prompt.

### Thu hồi tin và dữ liệu bị chặn trong kho cũ

- Theo #9503, mỗi lần thu hồi mới tạo một mốc `thu_hoi_tin`. Cả hai vai trong Chat mất nội dung ngay khi máy chủ ghi nhận. Safeguard giữ nội dung, tệp gốc, trích dẫn, kết quả, nhật ký đọc và bộ nhớ của từng bản. Chọn lại bản đã chạy chỉ xử lý những mốc còn thiếu.
- Máy chủ ghi `du_lieu.giu_cho_safeguard=true` cùng thao tác thu hồi trong một giao dịch. Đây là dấu nội bộ của Lab, không nhận từ Chat. Khi mở lại, máy chủ đối chiếu đúng mã tin và mã sự kiện. Lần thu hồi không có dấu này giữ cách gỡ cũ. Không khôi phục dữ liệu đã gỡ, không đổi số mốc. Cùng một phiên có thể có cả hai loại.
- `Session.safeguard_platform` chỉ áp dụng dấu giữ khi đến đúng sự kiện trong lịch sử đã dựng. Với tin gửi ở p3, sửa ở p4, thu hồi ở p5, B chọn lần đầu sau p5 nhận bản 1 ở p3 và bản 2 ở p4. Cả hai bước đều chưa có dấu thu hồi. Từ p5 B nhận bản 2 cùng tình trạng và mốc thu hồi. Bước p3 vẫn có bản 1.
- Chat luôn dùng trạng thái nền tảng của vai đang xem. Tin đã thu hồi có `thu_hoi=true`, `noi_dung=null`, `phan=[]`. Bản xem trước mất chữ và tệp. Trả lời tin đó chỉ còn thông tin tham chiếu với `trang_thai="thu_hoi"`. Chính tin trả lời bị thu hồi thì bỏ cả trích dẫn. Đường tệp Chat trả 410, kể cả khi tải về. Theo #9548, thẻ vẫn hiện cho người nhận. Chat dùng lời an toàn khi thẻ có thể trích tin đã thu hồi trong phiên. Bản đã chuyển tiếp trước đó là một tin độc lập. Không thể tạo bản chuyển tiếp mới từ tin đã thu hồi.
- Giữ nguyên toàn bộ nhật ký cũ, bao gồm mốc `quyen` trước lúc gửi, sau khi gửi và các lần cấp lại. Không đổi số, không tự cấp lại, không ghi đè kết quả. Chỉ đọc phần được phép cả tại mốc đang xét và theo trạng thái cuối của nhật ký cũ. Mốc cấp lại đã ghi vẫn có hiệu lực theo thứ tự sự kiện. Phần bị chặn lúc gửi không hiện ở mốc gửi. Khi dựng qua mốc rút, xóa dẫn xuất của chính bản đó trước khi đọc lại phần đã được cấp lại.
- Tin mới trong phiên cũ theo quy tắc mới. Sửa tin cũ giữ giới hạn của phần cũ. Chuyển tiếp có phần đang bị chặn sẽ thất bại toàn bộ. Đề xuất giữ nguyên kho làm hồ sơ. Nếu chủ phiên muốn thử dữ liệu đó với đầu vào đầy đủ, tạo phiên riêng và chủ động gửi lại đúng phần muốn chia sẻ. Việc này tạo mã tin và mốc mới, có thể làm nội dung xuất hiện trong kết quả và bộ nhớ của các bản được chọn.

## 3. Luồng cho Designer

```mermaid
sequenceDiagram
  participant UI as static (Designer)
  participant S as Máy chủ Lab
  UI->>S: POST /api/phien {nguoi, dinh_dang}
  S-->>UI: 201 {id, lab, vai, core: tự chọn bản mới nhất}
  UI->>S: GET /lab/{id} (trang lab.html của Designer)
  UI->>S: GET /api/lab/{id} (người, vai, hội thoại, core)
  UI->>S: /api/chat/{token của vai đang chọn}/…
  UI->>S: POST /api/lab/{id}/core {ma, ma_yeu_cau}
  UI->>S: GET /api/lab/{id}/moc, …/core/{ma}/moc/{k}[/dau_vao]
```

- **Đổi vai.** `GET /api/lab/{sid}` trả `vai[pid] = {ten, bao_ve, token, chat, api}` cho mọi vai, và chỉ trả khi có cookie điều khiển. Giao diện đổi vai bằng cách đổi token, rồi gọi đúng API Chat hiện có (`/api/chat/<token>/trang_thai?hoi_thoai=…`, `/gui`, `/sua`, `/thu_hoi`, `/chuyen_tiep`, `/bien_nhan`, `/da_ve`, `/the`, `/tep`). Token một vai không mở được vai khác.
- **Trang Lab.** `GET /lab/{sid}` phục vụ `static/lab.html`. Khi chưa có tệp đó, trả 404 `trang_lab_chua_co`.
- **Theo dõi.** Không có luồng đẩy. Giao diện thăm dò `GET /api/lab/{sid}/core` để lấy tiến độ, và `…/moc/{k}` để lấy một bước. Thăm dò hay không thì Core vẫn chạy.

### Hợp đồng Chat cho giao diện (#9409)

Các đường dưới đây nối sau `/api/chat/{token}`. Mọi thao tác ghi tin vẫn cần `ma_yeu_cau`.

| Đường | Dữ liệu |
|---|---|
| `POST /gui` | Gửi `noi_dung?`, `tep?:[{ten, base64, nguon?}]`, `tra_loi?:{tin, ban?}`, `hoi_thoai?`. Ghi âm giữ `nguon:"ghi_am"`. Trả `{tin, nhip, hoi_thoai?, tra_loi?}`. |
| `POST /chuyen_tiep` | Giữ `{tin, den, phan:["c1","f1",…], ban?}`. Danh sách `phan` chọn các phần muốn sao chép. Mọi phần được sao chép đều đọc được. Trả `{tin, hoi_thoai, nhip, chuyen_tiep}`. |
| `POST /sua`, `POST /thu_hoi` | Giữ `tin` và gửi thêm `noi_dung` khi sửa. Không có lựa chọn giữ hay gỡ trong yêu cầu. Làm mới Chat và Inspector sau thu hồi. |
| `GET /trang_thai` | Bỏ `tin[].doc_duoc`, `tin[].quyen_phan`, `tin[].tra_loi.safeguard_doc_duoc`. Giữ `tin[].phan` là các phần thực, rỗng khi thu hồi. Không suy ra bị chặn vì thiếu cờ. |
| `POST /quyen` | Đã đóng, trả 410 `quyen_doc_da_bo` kể cả phiên cũ. Không tạo mốc. |

Khi người gửi gọi lại `POST /gui` với mã yêu cầu của tin đã thu hồi, phản hồi có `trung_yeu_cau=true` và `da_thu_hoi=true`. Chat giữ nháp, báo tin cũ đã thu hồi và bỏ mã yêu cầu cũ. Lần bấm Gửi kế tiếp dùng mã mới. Không sửa kết quả đã lưu hay tạo mốc cho lần gọi trùng.

- Bỏ cờ ở ô soạn, nháp, khay tệp, ghi âm, tin đã gửi, trích dẫn và hộp chuyển tiếp. `/gui`, `/sua`, `/chuyen_tiep` trả 400 `quyen_doc_da_bo` nếu có một trong `quyen`, `doc_duoc`, `quyen_phan`, `quyen_chon`, `safeguard_doc_duoc` ở cấp ngoài, kể cả giá trị đúng, rỗng hoặc null. Áp dụng cả cho từng tệp tải lên ở `/gui`. Không tự gửi lại bỏ cờ nếu người dùng vừa chọn chặn trên giao diện cũ.
- Kết quả gửi và chuyển tiếp bỏ bản đồ quyền `phan` và `quyen_chon`, kể cả khi lặp lại yêu cầu cũ. Mã yêu cầu của thao tác quyền đã lưu trả 409 `ma_yeu_cau_da_dung` nếu dùng lại cho tin. Chọn phần cũ bị chặn khi chuyển tiếp trả 409 `phan_cu_bi_chan`. Có thể chọn lại các phần khác. Giữ `phan_khong_ton_tai`, `tin_goc_da_doi`, `tin_goc_da_thu_hoi`, kiểm thành viên và mã lỗi tệp. Không còn kiểm `quyen_khong_hop_le` hay `quyen_khong_doi` cho thao tác mới.
- Chỉ lịch sử cũ có `loai=quyen` và `doc_duoc`. `quyen_khi_den` chỉ có trên tin có lịch sử quyền. Giữ các dòng này để mốc khớp chi tiết, chỉ hiển thị dưới dạng lịch sử. Bỏ dòng diễn giải quyền tại mọi bước. Đổi `dau_vao.quyen_hien_hanh_den_moc` thành `dau_vao.so_su_kien_luc_xu_ly`, kể cả khi đọc bản ghi cũ.

### Thẻ cảnh báo sau thu hồi (#9548)

Khi thẻ đã hiện, Chat gửi `da_ve` theo số lệnh. Nếu lỗi mạng, Chat thử lại sau lần tải trạng thái tiếp theo khi thẻ vẫn hiện. Đã nhận xác nhận hoặc máy chủ đã từ chối thì cùng khung không gửi lại cho lệnh ấy.

**Thu hồi tin không rút thẻ.** Chỉ lệnh nền tảng đã chấp nhận và đã đến lúc hiển thị mới tạo, cập nhật hoặc gỡ thẻ. Máy chủ tính lại phần được hiển thị ngay khi ghi nhận thu hồi, kể cả trước nhịp xử lý tiếp theo. Không sửa lệnh, số phiên bản hay lịch sử. Khi mở lại kho, máy chủ dùng cùng quy tắc cho cả tin đã gỡ theo chính sách cũ và tin được giữ theo #9503.

**Chat theo vai.** Dùng `GET /api/chat/{token}/trang_thai?hoi_thoai={id}` và lấy trường `the` của phản hồi. `GET /api/chat/{token}/the?hoi_thoai={id}` trả trực tiếp cùng đối tượng. Với nhiều hội thoại nên luôn truyền mã. Thiếu mã thì `/trang_thai` chọn hội thoại đầu và `/the` lấy lệnh gần nhất đã hiện cho vai đó trên mọi hội thoại. Người ngoài hội thoại không được đọc thẻ.

- Chưa từng hiện lệnh thì đối tượng là `null`. Sau lệnh gỡ, đối tượng còn `so`, `hien_tu` và `the:null`. Thẻ đang hiện có `the.phien_ban`, `noi_dung`, `muc_kiem[]`, `can_cu[]`. Giữ nguyên loại hiển thị, `loai_the="hoi"` là câu hỏi, mặc định là cảnh báo. Nền tảng hiện chưa có thang mức độ riêng. Danh sách hội thoại giữ `canh_bao` hoặc `cau_hoi` theo loại thẻ.
- Ghép `the.trang_thai_can_cu[i]` với `the.can_cu[i]` theo đúng thứ tự. Ví dụ hai căn cứ của cùng một thẻ sau khi thu hồi tin đầu tiên

```json
{
  "can_cu": ["m1@1", "m2.v1.c1"],
  "trang_thai_can_cu": [
    {"tin": "m1", "thu_hoi": true, "moc_thu_hoi": 6},
    {"tin": "m2", "thu_hoi": false, "moc_thu_hoi": null}
  ],
  "co_tin_thu_hoi": true,
  "loi_chung": true
}
```

- Khi `thu_hoi=true`, ghi “Đã thu hồi” và nhảy theo `tin` tới dòng tin đã thu hồi. Không dựng nhãn từ chữ hoặc tên tệp đã lưu trước đó. `moc_thu_hoi` có thể là `null` ở kho chữ cũ chỉ có sự kiện `eN`. Cập nhật nội dung và trạng thái dù `so`, `hien_tu` và `phien_ban` không đổi.
- `co_tin_thu_hoi` áp dụng cho cả hội thoại của thẻ. Nếu hai mảng rỗng, có thể ghi “Hội thoại có tin đã thu hồi”. Không kết luận tin đó là căn cứ. Chat bỏ tham chiếu sai định dạng, sai hội thoại hoặc không khớp tin, phiên bản hay phần. Chat nhận các dạng `m1`, `m1@1`, `m1.v1.c1`, `m1.v1.f1`.
- `loi_chung=true` khi có tham chiếu sai, căn cứ đã thu hồi hoặc thẻ có thể trích tin đã thu hồi dù không ghi căn cứ đó. Máy chủ xét cả `noi_dung` và `muc_kiem` với các bản tin ở mọi hội thoại trong phiên, kể cả bản trước khi sửa và bản chuyển tiếp. Bỏ qua bản tin xuất hiện sau nhịp phát lệnh, kể cả khi thẻ hiện trễ. Không suy ra `loi_chung` từ `co_tin_thu_hoi` hoặc ngược lại.
- Máy chủ áp dụng cùng quy tắc cho mọi thẻ trong Chat. Nếu tin đã thu hồi có tệp (kể cả có lời kèm theo) hoặc thiếu dữ liệu để đối chiếu, máy chủ dùng lời chung. Với chữ, máy chủ so sau khi chuẩn hóa Unicode (`NFKC`) và gộp hoa thường, rồi so thêm sau khi bỏ dấu và đổi “đ” thành “d”. Cách này bắt được “Bảo” → “Bao” và “Hoà” → “Hòa”. Chỉ cần trùng một cặp chữ cái liền nhau, một chữ cái đứng riêng ở một bên, một chữ số hoặc ký hiệu cũng có thể làm ẩn cả lời thẻ.
- Khi `loi_chung=true`, Chat dùng trực tiếp câu cố định máy chủ trả về. Mẫu cũ về chuyển tiền, mã bí mật và liên kết vẫn có lời khuyên tương ứng. Nếu `co_tin_thu_hoi=false`, ngay sau lời trên thẻ ghi “Safeguard đã rút gọn lời cảnh báo này.” hoặc “Safeguard đã rút gọn câu hỏi này.” với `loai_the=hoi`. Phản hồi thẻ không nêu lý do hay nguồn ngoài hội thoại. Nếu cuộc đang xem có tin thu hồi, chỉ hiện ghi chú thu hồi như trước.
- Khi chưa có nguồn cho từng phần của thẻ, tin không liên quan ở cuộc khác vẫn có thể làm thẻ mất chi tiết. So chữ cũng không xác định được nguồn của lời diễn giải không ghi căn cứ, chẳng hạn “năm” viết thành “5”.

**Inspector cần cookie điều khiển.** `GET /api/inspect/{sid}/trang_thai` trả thẻ gốc tại `man_hinh[vai].the` và, với phiên ba người, `man_hinh_hoi_thoai[vai][id].the`. Có cùng `trang_thai_can_cu` và `co_tin_thu_hoi`, giữ nguyên lời và danh sách gốc. Sau khi thẻ đổi hoặc bị gỡ, xem lệnh gốc ở `lenh[i].lenh` và trạng thái căn cứ hiện tại bên cạnh ở `lenh[i].trang_thai_can_cu`. Căn cứ không đối chiếu được có cả ba giá trị `null`. Trạng thái này mô tả lúc mở Inspector, không phải thông tin đã biết lúc phát lệnh. Không dùng phản hồi điều khiển để dựng thẻ trong Chat.

## 4. API

Mọi đường sau cần cookie điều khiển.

| Phương thức, đường dẫn | Trả về |
|---|---|
| `POST /api/phien` `{nguoi:[{ten, bao_ve, danh_ba?}…], dinh_dang?, ten?, tick_ms?, tre_hien_thi?, ma_yeu_cau?}` | 201 `{id, lab, inspector, cua_so, vai, core}`, phiên ba người thêm `hoi_thoai`. `he` khác `khong_core` thì trả 410 `core_cu_da_tat`. Mặc định dùng định dạng mới nhất. Nếu có `ma_yeu_cau` (1–80 ký tự ASCII gồm chữ, số, dấu gạch dưới hoặc gạch ngang), gửi lại cùng nội dung trả cùng phiên, kể cả sau khi khởi động lại. Đổi nội dung mà dùng lại mã trả 409. Bảng `tao_phien` lưu mã, dấu băm yêu cầu và mã phiên trong cùng giao dịch tạo phiên. |
| `GET /api/lab` | Trước khi tạo phiên, trả `{che_do_lab, nhan_che_do, ds, moi_nhat}`. Danh mục sắp theo bản mới trước. Ở chế độ thường chưa có bản, `ds=[]`, `moi_nhat=null`, `nhan_che_do=null`. |
| `GET /api/phien` | Mỗi mục có `phien_cu`, `hoat_dong_cuoi` (nano giây Unix lớn nhất giữa lúc tạo, thao tác có nhịp và lần chọn bản gần nhất) và `core` (rỗng theo mục 5.1, null với phiên cũ chưa từng chọn, nếu có bản trả `{dang_chon, ten, ban, kha_dung}`). Tên và số bản là null khi thiếu trong danh mục. |
| `GET /api/lab/{sid}` | `{phien:{id, ten, tao_luc, dinh_dang, phien_cu, lab_moi}, nguoi, vai, hoi_thoai:[{id, thanh_vien, bao_ve}], core}` |
| `GET /api/lab/{sid}/quyen` | Ví dụ `{"phien_ban_quyen":11}`. Khi phiên đã mở, đọc một bộ đếm trong bộ nhớ, không quét lịch sử hay gọi `/core`. |
| `GET /api/lab/{sid}/core` | Khối core (mục 5.1) |
| `POST /api/lab/{sid}/core` `{ma, ma_yeu_cau}` | `{so, dang_chon, tai_moc, trung_yeu_cau, core}`. Gửi lại cùng `ma_yeu_cau` và cùng `ma` thì không ghi thêm, trả `trung_yeu_cau: true`. |
| `GET /api/lab/{sid}/moc` | `{phien, moc:[sự kiện], theo_tin:{tin:[{moc, loai, ban, phan, doc_duoc?, quyen_khi_den?, thu_hoi?, moc_thu_hoi?, giu_noi_dung?}]}}` |
| `GET /api/lab/{sid}/core/{ma}/buoc` | `{phien, core, luot, buoc:[{moc, loai, tin, thu_hoi?, moc_thu_hoi?, giu_noi_dung?, trang_thai, so_thieu, che_do_xu_ly, can_xet_lai, an_sau_xu_ly, nhan_dinh, nen_tang, xong_sau_bo_chon, lan}]}` (danh sách gọn) |
| `GET /api/lab/{sid}/core/{ma}/moc/{k}` | Một bước (mục 5.2), không có `dau_vao` |
| `GET /api/lab/{sid}/core/{ma}/moc/{k}/dau_vao` | Như trên, thêm `dau_vao` (đúng điều bộ xử lý đã nhận, đã che lại theo quyền hiện hành) |
| `GET /api/lab/{sid}/core/{ma}/moc/{k}/tep?tin=m2&ban=1&phan=f1` | Tệp gốc của bước, `Cache-Control: no-store`. Cần đúng tin, bản tin, mã phần có trong `dau_vao.lich_su`, cùng tài sản và còn được đọc. Ảnh, âm thanh và video hỗ trợ xem trực tiếp. Âm thanh và video hỗ trợ `Range`. Tệp khác tải về. Thêm `&tai=1` để tải về mọi loại. Thiếu phần hoặc sai bản trả 404, bị che trả 403. |
| `GET /api/lab/{sid}/nen_tang?core={ma}` | `{phien, quyet_dinh:[{so, luc, core, luot, moc, che_do_xu_ly, quyet_dinh, can_thiep, phat_vao_chat, ly_do}]}`. Bỏ bộ lọc để đọc mọi bản của phiên, theo thứ tự ghi `so`. Mã bản không tồn tại trả 404. |

### Nhãn thu hồi cho Inspector, dải mốc và Dòng mốc

Ví dụ rút gọn từ bước thu hồi m1 ở p5. Ba trường cùng xuất hiện trên sự kiện thu hồi trong `/moc` (cả `moc[]` và `theo_tin`), dòng `/buoc` và `su_kien` của chi tiết. Bước mới còn lưu chúng trong `dau_vao.su_kien` của p5 và trên **tin m1** trong `dau_vao.lich_su[]` ở mọi bước từ p5 trở đi.

```json
{"loai":"thu_hoi_tin","tin":"m1","thu_hoi":true,"moc_thu_hoi":5,"giu_noi_dung":true}
```

| Trạng thái tại mốc đang xem | Cách hiển thị |
|---|---|
| Chưa có `thu_hoi` trên tin trong lịch sử | Hiện tin đúng bản tại mốc đó. Không ghép tình trạng từ mốc về sau. |
| `thu_hoi=true`, `giu_noi_dung=true` | Ghi “Đã thu hồi ở mốc 5 · Safeguard giữ nội dung”. Vẫn duyệt `phan[]`, tôn trọng dấu `an` của từng phần. Không coi thu hồi là thiếu nguồn. |
| `thu_hoi=true`, `giu_noi_dung=false` | Thu hồi theo cách cũ. Ghi “Đã thu hồi ở mốc 5 · đã gỡ khỏi bản ghi”. Không tải nguồn. |
| Bản ghi cũ chỉ có `thu_hoi=true` trong lịch sử | Giữ dấu đã thu hồi. Có thể lấy mốc từ sự kiện `thu_hoi_tin` của cùng tin ở `theo_tin` khi mốc đó ≤ mốc đang xem. Không tự bổ sung nội dung. |

`moc_thu_hoi` là số nguyên chỉ thứ tự sự kiện trong phiên. `giu_noi_dung` cho biết cách xử lý lần thu hồi, không cấp quyền cho phần đã bị chặn. Dùng `dau_vao.lich_su[]` của đúng bước để hiện phần được giữ, kể cả ở chính bước thu hồi. Sự kiện thu hồi không lặp lại nội dung. Với nguồn trích dẫn, đối chiếu mã tin và bản trong lịch sử đó. Không lấy tình trạng mới nhất từ `/api/inspect/{sid}/safeguard/xem` hoặc byte của `/api/inspect/{sid}/safeguard/tep` thay cho bước lịch sử. Hai đường này chỉ mô tả hiện tại.

Ở giao diện, cần sửa nhánh trả về sớm khi thấy `message.thu_hoi` trong `lab.js`, lời giải thích thu hồi và phần liệt kê nguồn đã gỡ. Chỉ dùng `an_sau_xu_ly` và `can_xet_lai` cho nguồn thực sự đã gỡ. Chat không dùng các đường đọc của Inspector.

### Đối chiếu lượt trên giao diện

- Lấy `luot` của mục đang chọn trong `/core` → `ds[]`. Đối chiếu với `luot` ở cấp ngoài của `/buoc`, chi tiết và từng quyết định. Bản chưa chạy có `luot: null`. Xem mã lượt là chuỗi định danh, không suy luận từ độ dài.
- Đổi bản không tăng `phien_ban_quyen`. Khi quay lại A, `luot` cũ vẫn đúng. Kiểm `lan_chon.so` để phát hiện lần chọn khác và loại phản hồi đến trễ. Theo dõi tiến độ riêng.
- Chat, dải mốc, Dòng mốc và Inspector lấy nhãn từng bước theo `che_do_xu_ly`. Giữ cách đặt vạch của `54948d8`. Vạch chọn không cho biết tất cả mốc trước đó đã được dựng lại.

### Quyết định theo bản và dải mốc (#9205, #9223)

- Với bản đang chọn, đọc `/core/{ma}/buoc`. Mỗi dòng có `nen_tang` trùng với quyết định của đúng bộ `(core, luot, moc)` trong phiên và trong chi tiết. Khi chưa có quyết định thì giá trị là `null`. Không lấy quyết định bản khác để lấp chỗ trống. Khi một bước hoàn thành, số phiên bản có thể giữ nguyên. Giao diện vẫn cần theo dõi tiến độ xử lý.
- `nhan_dinh` chỉ có `{"co":false}` cho bước đã xong của bộ thử đang khả dụng. Giá trị này cho biết bộ thử không đánh giá. Khi chưa xong, lỗi hay không biết loại bộ xử lý, giá trị là `null`. Không có văn bản nguồn trong trường này.
- `so_thieu` đếm các phần thiếu khi chuẩn bị toàn bộ đầu vào, kể cả lịch sử. Số này bằng độ dài `thieu_nguon` trong chi tiết cùng bản và mốc, kể cả khi bước đang chạy hoặc gặp lỗi. Trường này chỉ trả số đếm, không kèm mã tin, mã phần hay lý do. Đủ đầu vào lúc xử lý thì trả `0`. Bước chưa xử lý hoặc có bản ghi `bo_do` trả `null`.
- `an_sau_xu_ly` chứa mã nguồn đã gỡ, ví dụ `["m2.v1.f1"]`. Lọc các dòng chứa mã đó để tìm các mốc bị ảnh hưởng. Ghép với `/moc` theo số mốc. `loai=quyen` kèm `tin`, `phan`, `doc_duoc=false` mô tả việc chặn một phần trong kho cũ. `loai=thu_hoi_tin` chỉ việc thu hồi cả tin.
- Dải mốc và Dòng mốc chỉ ghi đủ phần khi `so_thieu = 0` và `an_sau_xu_ly` rỗng. Nếu ảnh m2 được giữ khi thu hồi ở p11, p8 vẫn đủ ảnh dù chạy trước hay sau p11. Từ p11 lịch sử có ảnh và dấu thu hồi. Với lần thu hồi cũ đã gỡ ảnh, p8 chạy trước p11 có ảnh trong `an_sau_xu_ly`, còn p8 dựng sau p11 có `so_thieu=1`. Từ p11 chỉ còn dấu thu hồi cũ, không cộng thêm phần thiếu.
- Nền tảng nhận kết quả sau khi lọc phần bị chặn trong kho cũ. Ghi bước, tiến độ và quyết định trong một giao dịch, tối đa một quyết định cho mỗi `(phien, core, moc)`. Quyết định thuộc lượt hiện lưu của bản đó. Bảng `nen_tang_so_cuoi` giữ số cuối theo phiên, khởi tạo từ số lớn nhất trong kho cũ. `so` tăng toàn phiên và có thể nhảy số trong kho từng thay lượt, `luc` là thời điểm ghi theo nano giây Unix. Hai trường này không thay thế `moc`.
- Phân biệt `dung_lai` với `truc_tiep` bằng `che_do_xu_ly`. Mỗi mốc của mỗi bản chỉ có một chế độ. `can_thiep` cho biết quyết định can thiệp, `phat_vao_chat` cho biết việc phát thực tế. Dựng lại chỉ ghi để so sánh, kể cả khi chính sách đề nghị cảnh báo. Hiện bộ thử không phát thẻ ở cả hai chế độ.
- Khi mở kho cũ, quyết định trực tiếp đã ghi được giữ nguyên với `can_thiep=false`. Bước từng dựng lại mà chưa gửi về nền tảng vẫn không có quyết định. Máy chủ không tự chạy lại các bước đã xong.

Ví dụ tương thích kho cũ từ `HttpTest` sau khi rút quyền ảnh m2 ở p11. Phản hồi `GET /api/lab/{sid}/core/thu-b/buoc` có HTTP 200 và `X-Lab-Revision: 11`. Trích dòng p8 trong `buoc[]` và quyết định trực tiếp ở p11 bên dưới.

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

**Đường xem cũ đã bỏ.** Với quyền điều khiển, `GET /api/inspect/{sid}/v2`, `/v3`, `/v4`, `/api/v3/status`, `/api/v4/status` và `/api/v3/example.png` trả 404. Máy chủ không phục vụ tám tên tệp cũ trong `static/`. Các tệp gồm `inspect-v2.js`, `inspect-v3.js`, `inspect-v4.js`, `start-v4.js`, `v4.html`, `v4.css`, `v3-example.json`, `v4-example.json`. Trường `inspector` khi tạo phiên giữ đường dẫn cũ `/inspect/{sid}`. Sau khi kiểm cookie điều khiển và phiên, máy chủ trả 303 tới `/lab/{sid}?i=1`. Giữ `/api/inspect/{sid}/trang_thai` để tra trạng thái nền tảng. `POST /api/inspect/{sid}/phat_lai` vẫn trả 410. `/api/he` trả `["khong_core"]`.

### Kiểm phiên bản khi phản hồi đến trễ

Sau khi xác thực và tìm được phiên, các đường `/api/lab/{sid}` và đường con trả `Cache-Control: no-store` và `X-Lab-Revision: N`. JSON có thêm số nguyên `phien_ban_quyen` ở cấp ngoài cùng. Áp dụng cả với ảnh 200 và lỗi nghiệp vụ 403/404. Chat của từng vai, danh mục chung và lỗi trước khi xác định phiên không mang số này.

- **N** bằng `moc_moi_nhat` tại lần kiểm, tức tổng số sự kiện nền tảng đã ghi trong phiên. Máy chủ lấy N trong cùng khóa trước khi kiểm và dựng dữ liệu. Khi gửi qua mạng, phản hồi giữ nguyên N. Mỗi lần thu hồi tin đều tăng N, kể cả ở cửa sổ khác. Tin thường và biên nhận cũng tăng N. Đổi bản xử lý, đọc ảnh hoặc gửi lại đúng yêu cầu đã ghi không tăng N.
- **Ba số có ý nghĩa khác nhau.** `moc` là mốc đang xem. `dau_vao.so_su_kien_luc_xu_ly` là lúc chuẩn bị đầu vào cho bộ xử lý. Chỉ `phien_ban_quyen` mô tả lần máy chủ kiểm cho phản hồi HTTP này. Số đó không xác định tiến độ xử lý hay bản đang chọn.
- **Phía trình duyệt** giữ số lớn nhất đã biết theo phiên, kể cả từ lỗi. Khi thấy số mới hơn hoặc 403, che ngay danh sách, chi tiết, trích dẫn, dấu đọc và ảnh liên quan, hủy URL ảnh tạm. Không tự hỏi lại nguồn bị từ chối khi có 403. Không đợi `/core` thành công.
- **Trước khi dựng**, sau khi đã nhận dữ liệu (kể cả byte ảnh qua `fetch`), hỏi mới `GET /quyen` của phiên. Chỉ dùng dữ liệu cùng phiên, đúng bản và mốc, khi số trên danh sách, chi tiết và ảnh liên quan cùng bằng số vừa xác nhận và vẫn là số lớn nhất đã biết. Bỏ cả kết quả kiểm đến trễ. Thiếu số, số mâu thuẫn, lỗi mạng hay 503 thì giữ trạng thái che và báo lỗi. Tiếp tục hỏi định kỳ khi mở Inspector.

Giữ `X-Lab-Revision`, `phien_ban_quyen` và `GET /api/lab/{sid}/quyen` để đối chiếu phản hồi đến trễ, thay đổi từ cửa sổ khác và dữ liệu cũ. Giữ thăm dò và che tạm khi chưa xác nhận được phiên bản hoặc mất quyền điều khiển. Số tăng không có nghĩa nguồn đã mất. Sau khi xác nhận lại, Inspector vẫn hiện phần được giữ. Chat phải bỏ nội dung đã thu hồi và đóng bản xem trước.

Ví dụ từ `HttpTest` trên kho riêng. Giữ phản hồi ảnh `m2.v1.f1` của bước p8 khi phiên có 10 sự kiện. Kết nối Chat thứ hai thu hồi m2 ở p11. Đường tệp Chat trả 410. Yêu cầu ảnh mới của Inspector trả về trước với các header sau.

```http
HTTP/1.0 200 OK
Content-Type: image/png
Cache-Control: no-store
X-Lab-Revision: 11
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

Trong kho cũ, khi rút riêng chữ `m2.v1.c1`, phản hồi mới ở p11 của `/moc` che chữ trong cả `moc` và `theo_tin`, giống `su_kien` của chi tiết p4. Ảnh vẫn còn quyền. Danh sách p10 đến trễ vẫn chứa chữ, nên ghép nó với chi tiết p11 sẽ làm lộ chữ dù cả hai đều có `no-store`.

### Mã lỗi

| HTTP | `loi` | Khi nào |
|---|---|---|
| 400 | `thieu_ma_yeu_cau` | POST core thiếu `ma_yeu_cau` |
| 403 | `can_quyen_dieu_khien`, `khoa_dieu_khien_sai` | Thiếu hoặc sai cookie hay khóa |
| 403 | `thu_quyen`, `thu_hoi`, `khong_giao_core` | Tệp đã bị gỡ trong kho cũ hoặc chưa được giao tại bước đó |
| 403 | `khac_tai_san`, `phan_khong_thuoc_ban_hien_hanh`, `tin_khong_ton_tai`, `tin_da_thu_hoi`, `khong_co_quyen` | Kiểm lại nguồn tệp hiện tại thất bại |
| 404 | `phan_khong_co_trong_dau_vao` | Không có tệp đúng tin, bản và phần ở bước này. Đã bỏ `khong_phai_anh`. |
| 500 | `tep_thieu`, `tep_hong` | Không tìm thấy byte trong kho hoặc nội dung không khớp |
| 404 | `core_khong_kha_dung` | Chọn bản không có trong chế độ hiện tại |
| 404 | `core_khong_ton_tai`, `moc_khong_ton_tai`, `khong_tim_thay`, `trang_lab_chua_co` | Không có bản, mốc, đường dẫn hoặc trang |
| 409 | `ma_yeu_cau_da_dung` | Dùng lại `ma_yeu_cau` cho một bản khác, hoặc cho một thao tác khác: khác loại, khác người làm, khác tin đích, lời, tệp, cuộc hay giá trị bật tắt. Chỉ gửi lại đúng thao tác cũ mới nhận `trung_yeu_cau`; riêng tin mới thì không so liên kết trả lời, để tin thoại không bị gửi hai lần |
| 409 | `phien_cu_chi_van_ban` | Chọn Core cho phiên chỉ có luồng chữ |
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
  - `theo_kip`: `da_xu_ly_den` đã tới hoặc vượt `moc_dich`;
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
| `khac_luc_dau` | Thay đổi sau mốc, gồm rút quyền hay thu hồi theo cách cũ, hoặc `{tin, ban_tai_moc, ban_hien_hanh, ly_do:"da_sua_sau_moc"}` |
| `doc_nho` | Khóa nhớ đã đọc và mốc ghi khóa đó (luôn ≤ k) |
| `doc_tep` | Tệp đã đọc byte |
| `nen_tang` | Quyết định hoặc `null`. Bước đã xong mà không có quyết định có `ly_do_chua_xet` là `bo_chon_truoc_khi_xong` hoặc `dung_lai_khong_xet_canh_bao` (bước dựng lại trong kho cũ) |
| `xong_sau_bo_chon` | Bước đang chạy khi đổi bản được giữ với nhãn ban đầu, `xong_sau_bo_chon: true` và `nen_tang: null`, kể cả nếu đã quay lại trước khi bước xong. |
| `an_sau_xu_ly`, `can_xet_lai` | Nguồn bị gỡ theo cách cũ **sau khi** bước đã chạy; đã xóa khỏi `ket_qua`, `dau_vao` và kho nhớ. `can_xet_lai: true` nghĩa là kết quả dựa trên phần nay không còn được đọc. |
| `dau_vao` | Chỉ có ở `/dau_vao`. Gồm `{moc, so_su_kien_luc_xu_ly, hoi_thoai, lich_su, su_kien}` |

`su_kien` của bước và danh sách `/moc` vẫn che phần bị chặn hoặc đã gỡ trong kho cũ bằng `an:"thu_quyen"` hoặc `an:"thu_hoi"`. Thu hồi mới không tạo dấu che.

### 5.3 Lý do thiếu nguồn

Ba mã lý do có chữ `quyen` trong bảng sau chỉ dùng với bản ghi có hạn chế cũ. Bước mới dùng dấu che chung `an:"thieu_nguon"` để tránh lộ sự kiện tương lai cho bộ xử lý. Bước đã lưu trước #9409 vẫn giữ dấu `an:"khong_co_quyen"` gốc. Giao diện dùng lý do cụ thể, có thể ghi “nguồn đã thu hồi”.

Với cả hai dấu che trong đầu vào, Inspector đối chiếu **cả ba** trường `tin`, `ban`, `phan` trong `thieu_nguon` của chính bước. Bộ xử lý chỉ nhận mã phần, loại và trạng thái che. Máy chủ phân biệt trường hợp bị chặn từ đầu với bị rút sau khi gửi theo thứ tự sự kiện đến mốc k, kể cả khi đọc bản ghi cũ.

| `thieu_nguon[].ly_do` | Nghĩa |
|---|---|
| `khong_co_quyen_tai_moc` | Chưa được cấp quyền từ lúc gửi đến mốc k |
| `thu_quyen_tai_moc` | Đã có quyền rồi bị rút, đến k vẫn chưa được cấp lại |
| `thu_quyen_sau_moc` | Còn quyền ở k nhưng mất quyền khi dựng lại |
| `thu_hoi_sau_moc` | Được đọc ở k nhưng đã bị gỡ theo quy tắc thu hồi cũ khi dựng lại |

Nếu phần đã được giao rồi mới bị gỡ khỏi bản ghi, xem `an` bằng `thu_quyen_sau_xu_ly` hoặc `thu_hoi_sau_xu_ly`. Khi không có phần đúng bản, đường tệp trả 404 riêng. Không suy ra quyền từ việc thiếu một phần.

Ví dụ kho cũ trích từ phản hồi mốc 11 ngay sau khi rút ảnh m2.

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
 "dau_vao": {"moc": 8, "so_su_kien_luc_xu_ly": 10, "lich_su": ["… m1 đến m6, không có m7, m8 …"]},
 "an_sau_xu_ly": [], "can_xet_lai": false}
```

Lời hủy ở m8 không có trong đầu vào lẫn kết quả của mốc 8. Bước mốc 10 (m8) của thu-b có lời hủy. Tin m9 gửi sau khi chọn thu-b được thu-b xử lý `truc_tiep` và đi tới chính sách nền tảng. Khi quay về thu-a, thu-a chỉ xử lý bù m9 nếu trước đó đã hoàn tất m8. Dấu của thu-a giữ nguyên.

**Chế độ lỗi.** Bộ thử thu-b lỗi ở mốc 7 (m5). Khối core báo `trang_thai: "loi"`, `loi: {moc: 7, chi_tiet}`. Mốc 7 có `trang_thai: "loi"`. Các mốc sau dừng ở `chua_xu_ly` với `ly_do: "dung_do_loi"` và không có `ket_qua`. Gửi lại `POST /core {ma:"thu-b", ma_yeu_cau mới}` sẽ chạy lại mốc lỗi (`lan: 2`) rồi đi tiếp.

**Kho cũ có lần rút quyền ảnh sau khi bước đã chạy.** B rút quyền đọc `m2/f1`. Bước m6 của thu-a (`GET …/core/thu-a/moc/8/dau_vao`):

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
- Nếu rút quyền **trước khi** một bản dựng lại, bộ xử lý chỉ nhận `{ma, loai, an:"thieu_nguon"}`. `khac_luc_dau` của bước ghi `ly_do: "thu_quyen_sau_moc"` và `can_xet_lai: false`.
- Nếu rút quyền **trong lúc** bước đang chạy, máy chủ khóa chung thao tác rút và đọc bộ nhớ. Trước khi trả xác nhận, máy chủ xóa giá trị theo nguồn ở kho lưu, bản sao từng bước đang chạy và phần đang chờ ghi, kể cả bản vừa bỏ chọn. Bước cũ không thể đọc lại nguồn qua tệp hoặc ghi lại dẫn xuất đó, kể cả khi cấp lại quyền. Kết quả về muộn được che theo cả các lần rút trong bước và quyền lúc ghi. API ghi `an_sau_xu_ly` và đặt `can_xet_lai: true`.

## 7. Bảo đảm và cách kiểm

| Yêu cầu | Cách máy chủ làm | Test |
|---|---|---|
| Tự xử lý khi không mở Inspector | Sự kiện vừa ghi là giao ngay cho luồng nền của bản đang chọn; không cần request nào | `test_creation_selects_newest_and_processes_without_inspector`, `test_switch_to_b_at_8_then_9_then_back_to_a` |
| Không lộ tương lai | Đầu vào mốc k dựng từ sự kiện ≤ k; `assert_no_future` kiểm mọi phiên bản; bộ nhớ chỉ có khóa do chính bản đó ghi ở các bước trước | `test_switch…`, `test_edit_after_moc_stays_out_of_that_moc` |
| Đọc đủ phần | So nội dung chữ, dấu băm ảnh, DOCX, ghi âm và video của tin gốc và bản chuyển tiếp trên cả hai bản | `test_send_and_forward_supply_all_bytes_and_text_to_both_versions` |
| Không dùng chéo | Đếm lời gọi và kiểm dấu, mốc, bộ nhớ sau khi mở lại | `test_return_only_processes_missing_steps_even_after_restart`, `assert_isolated` |
| Kho có phần bị chặn | Giữ mốc cũ, không đưa phần bị chặn vào bản sao | `test_legacy_denials_preserve_numbers_and_cannot_be_forwarded` |
| Giữ nội dung khi thu hồi | So cả hai bản, bộ nhớ, số lần gọi, đầu vào trước và sau khi khởi động lại | `test_withdrawal_keeps_both_runs_and_resumes_without_recomputing`, `test_withdrawal_during_active_read_and_reconstruction_after_restart` |
| Tách Chat và Inspector | So byte của bốn loại tệp, kiểm chữ, trả lời, bản xem trước ở cả hai vai | `test_withdrawal_retains_original_files_for_inspector_only` |
| Giữ thẻ, che trích dẫn | Một, nhiều, toàn bộ hoặc không ghi căn cứ, tách vai và hội thoại, thẻ cũ, mở lại kho, đổi và gỡ theo lệnh | `WarningCardTest` |
| Hai cách thu hồi cùng tồn tại | Giữ dấu gỡ cũ và che đúng từng phần | `test_old_and_new_withdrawals_coexist_without_reopening_blocked_parts`, `test_legacy_withdrawal_scrubs_both_runs_and_never_reopens_on_return` |
| Quyết định theo bản | Kiểm cả đề nghị can thiệp giả lập, không phát vào Chat, API khớp dữ liệu sau khi gỡ nguồn | `test_reconstructed_intervention_is_recorded_once_but_never_dispatched`, `test_platform_by_version_and_scrubbed_timeline` |
| Nâng cấp kho | Giữ quyết định cũ, xóa dòng đọc đã mất quyền và kiểm ghi tiếp sau khi mở lại | `test_upgrade_preserves_live_decisions_without_inventing_historical_ones` |
| Xử lý muộn | Kết quả về sau khi bỏ chọn ở lại với bản đó, `xong_sau_bo_chon`, không đi tới chính sách nền tảng | `test_late_result_of_deselected_version_stays_with_it` |
| Đổi nhanh | Kiểm A cũ về muộn, lỗi khi ghi lần chọn | `test_reselect_a_does_not_admit_old_a3_after_live_b4`, `test_failed_switch_keeps_prior_selection_memory_and_decisions` |
| Lỗi | Lỗi ghi theo bản và mốc, dừng con trỏ, chọn lại thì thử lại | `test_error_is_shown_for_that_version_and_retried_on_reselect` |
| Thu quyền, thu hồi cũ | Che lúc dựng, lúc ghi và lúc đọc; xóa bộ nhớ dẫn xuất; danh sách `/moc` cũng che | `PermissionTest`, `EventViewTest` |
| Ảnh, danh sách và chi tiết đến trễ | Giữ phản hồi đã chuẩn bị, thu hồi qua kết nối Chat khác rồi kiểm số cũ và mới | `HttpTest.test_second_window_withdraws_before_old_image_arrives`, `test_late_index_and_step_match_only_at_the_same_revision` |
| Mã lý do và phạm vi phiên | Phân biệt quyền tại mốc với lý do dành riêng cho Inspector, kiểm header trên lỗi và cách ly vai | `HttpTest.test_missing_image_reason_is_for_inspector_only`, `test_revision_scope_and_refusals` |
| Khởi động lại | Bước `dang` được đánh dấu `bo_do`, bản đang chọn tự chạy tiếp (`lan: 2`, `khoi_phuc_sau_khoi_dong: 1`) | `test_resumes_after_restart_without_any_request` |
| Không ngầm thay thế | Chế độ thường không có bản nào: vẫn chat, không có bước nào | `NormalModeTest` |
| Không kích hoạt Core cũ | Tạo với hệ cũ và phát lại trả 410, đường xem cũ trả 404, phiên cũ mở bằng `RecordedSystem`, chỉ đọc lệnh thẻ đã lưu | `RetiredSystemTest`, `HttpTest` |

## 8. Phiên cũ

- Kho Lab trước #9409 mở tại chỗ theo mục 2. Nếu kho từng chạy `34a067f`, chỉ còn lượt gần nhất của từng bản. Máy chủ giữ nguyên lượt đó và không thể lấy lại lượt đã bị thay.
- Các đường xem kỹ thuật cũ `/api/inspect/{sid}/trang_thai` và xuất nhật ký nền tảng giữ cấu trúc chẩn đoán cũ, gồm trạng thái và lịch sử quyền nếu có. Chỉ người điều khiển xem được. Dùng `/api/lab/{sid}/core/{ma}/moc/{k}/dau_vao` để xem đúng đầu vào của bản Core.

- Phiên `he` = `v1`, `im_lang` hoặc `tu_khoa` vẫn mở được Chat, biên nhận, tệp và lịch sử thẻ đã lưu.
- Máy chủ không dựng V1, Im lặng hay Từ khóa: `RecordedSystem` chỉ trả lại lệnh đã ghi trong `vet`. Sự kiện mới sau khi mở lại có `he: "core_cu_da_tat"`, không tạo thẻ.
- Chọn Core cho phiên chỉ có luồng chữ trả 409 `phien_cu_chi_van_ban`.
- Mô-đun `simulator.messaging.replay` chỉ còn kiểm luồng, byte tệp và phép chiếu. Xem tham số bằng `pixi run --locked -e lab python -B -m simulator.messaging.replay --help`. `--he` báo lỗi `core_cu_da_tat`.
- Mã hệ cũ có thể tra ở [mốc lưu](../archive.md). Việc mở lại phiên chỉ dựa trên dữ liệu đã ghi.

## 9. Giới hạn hiện có

- **Không có Core thật.** Chế độ thường có danh sách bản rỗng; bộ thử chỉ kiểm đường dữ liệu.
- **Chưa có chính sách cảnh báo nền tảng.** Không có thẻ mới nào.
- **Kiểm phiên bản theo lần hỏi.** Một thay đổi sau lần kiểm cuối có thể chưa được biết cho tới lần hỏi tiếp theo. Máy chủ không đẩy thông báo tới cửa sổ khác. Kiểm thử HTTP chỉ xác nhận thứ tự và dữ liệu, cần kiểm riêng việc trình duyệt thực sự che trước khi vẽ.
- **Dữ liệu đến trễ.** Bước đang chạy vẫn đọc được nguồn giữ lại sau thu hồi. Máy chủ không thể thu lại byte Chat đã tải hay phản hồi đã gửi. Giao diện cần bỏ phản hồi cũ và đóng bản xem trước trong Chat.
- **Sự kiện giao ngay khi ghi**, không đợi nhịp đóng.
- **Xuất "luồng V1 (trước cổng)" và khung nền tảng `/api/inspect/{sid}/trang_thai`** vẫn là góc nhìn của người điều khiển, như trước. Chúng không phải điều Core nhận.
- **Chưa nối quyết định nền tảng tới thẻ và biên nhận đọc.** Chờ Core thật và chính sách phát thẻ. Xác nhận đã vẽ thẻ không chứng minh người dùng đã đọc.
- **Giới hạn tái tạo ngoài Lab.** Công cụ phát lại kiểm dữ liệu nền tảng và xuất luồng trước cổng. `vet.jsonl` rỗng, số lượt, lệnh và màn hình là null. Các công cụ đánh giá phụ thuộc đầu ra Core cũ không thể dựng lại kết quả bằng đường này. Chỉ đối chiếu được bản ghi đã lưu mà người xem còn được phép đọc.
- Hồ sơ kiểm cũ tại `da80ad2:docs/project/lab-kiem-thu-8995.md`. Xem [hướng dẫn Sessions](README.md).

## 10. Yêu cầu khi hiển thị và kiểm

Áp dụng cho Core và Inspector. Chat theo [hợp đồng Chat](#hợp-đồng-chat-cho-giao-diện-9409).

- Phân biệt sự kiện nền tảng, nguồn được phép dùng, phần đã truy xuất, đầu vào thực sự gửi cho mô hình và căn cứ được viện dẫn.
- Hiện nguồn kèm phiên bản, phần bị lược, cách giải thích cạnh tranh, điều chưa chắc và nhận định không còn hiệu lực. Thiếu thông tin thì ghi rõ là thiếu.
- Ghi đúng mô hình, nhà cung cấp và kết quả là chạy trực tiếp, phát lại hay mô phỏng.
- Giữ nguyên định danh hội thoại, tin và thành phần, quyền dùng nguồn, thứ tự sự kiện và phiên bản căn cứ.
- Kiểm các trường hợp sửa tin, thu hồi, mất quyền truy cập, căn cứ mâu thuẫn và kết quả đã cũ. Trong Lab hiện nay, giới hạn quyền từng phần chỉ còn ở phiên cũ (#9409).
