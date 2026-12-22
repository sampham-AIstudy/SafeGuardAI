# Giao thức nhắn tin của Lab

Định dạng hiện tại là `lab-messaging/3`. Xem [phần mở rộng hội thoại và chuyển tiếp](#đợt-3-lab-messaging3) cùng các quy tắc kế thừa bên dưới. [Hợp đồng phiên và Core](lab-phien-core.md) quy định đầu vào, cách hiển thị và cách từ chối truy cập hiện nay.

- Phiên mới giao toàn bộ nội dung theo mốc. Không còn thao tác cấp hay rút quyền đọc từng phần trong giao diện. Sau thu hồi, Core nhận nội dung và tình trạng thu hồi, Chat giấu nội dung. Thẻ đang hiện không tự biến mất.
- Mô tả quyền chi tiết, bốn lớp Inspector và phép chiếu chữ bên dưới giải thích dữ liệu lịch sử và khả năng tương thích. Không áp lại cách chặn cũ cho tin mới. Không phục hồi nội dung từng bị ẩn trong kho cũ.
- `chieu-v1/1` là định dạng chiếu để đọc lịch sử. Không dùng nó làm đầu vào mặc định của Core đa phương thức.

## Nền định dạng và tương thích phiên cũ


## Tin và phần

Một tin có các phiên bản `ban` 1, 2, … Mỗi phiên bản là danh sách **phần** theo thứ tự hiển thị:

| Phần | Trường | Ghi chú |
|---|---|---|
| Chữ người gửi viết | `ma: "c1"`, `loai: "chu"`, `noi_dung` | Tối đa 2.000 ký tự, không rỗng. Mỗi tin có tối đa một phần chữ, luôn mã `c1`, kể cả khi bị bỏ rồi viết lại. |
| Tệp | `ma: "f1"`, `loai: "tep"`, `tai_san`, `ten`, `kieu`, `dang`, `kich_thuoc` | `tai_san` là SHA-256 của byte. `kieu` là kiểu nhận ra từ byte, không lấy theo khai báo của trình duyệt. `dang`: `anh` (PNG, JPEG, GIF, WebP), `pdf`, `tep` (mọi định dạng khác). |

Tin phải có ít nhất một phần. Đợt 1 nhận tối đa một tệp trong một tin. Giao thức đã cho phép nhiều tệp (`f1`, `f2`, …) để đợt 2 không phải đổi định dạng. Khi hiển thị, phần tệp đứng trước, chú thích đứng sau.

Sửa tin chỉ đổi phần chữ, đúng như ứng dụng nhắn tin thường gặp. Bản sửa mang đầy đủ danh sách phần mới; tệp giữ nguyên mã và tài sản. Nếu tin có tệp, chú thích được để trống, tức bỏ phần `c1`. Bản sửa phải khác bản trước.

## Sự kiện

Mọi sự kiện có `id` (`p1`, `p2`, … theo thứ tự ghi), `loai`, `hoi_thoai`, `gio_phat`, `gio_giao` và `nguoi` (tác nhân, `null` với thao tác của Inspector). Trong Lab, `gio_giao = gio_phat` là nhịp đang mở lúc máy chủ nhận thao tác.

| `loai` | Trường riêng |
|---|---|
| `mo_hoi_thoai` | `thanh_vien`, `bao_ve`, `ten`, `danh_ba` (như `safeguard-stream/1`) |
| `tin` | `tin`, `ban: 1`, `nguoi_gui`, `phan` |
| `sua` | `tin`, `ban > 1` liên tiếp, `nguoi_gui` (phải là người gửi bản 1), `phan` |
| `thu_hoi_tin` | `tin`, `nguoi_gui` |
| `quyen` | `tin`, `phan` (mã phần), `doc_duoc`: Safeguard được tiếp cận phần đó hay không |
| `kha_nang` | `cho_go`: nền tảng có cho Safeguard gỡ thẻ không |

Thứ tự trong tệp là thứ tự xảy ra. `quyen` có thể đứng ngay trước `tin` cùng nhịp, khi người gửi bỏ quyền trước lúc gửi. Mặc định mọi phần đều được phép.

Tệp xuất có dạng `{"schema": "lab-messaging/1", "hu_cau": true, "ket_thuc", "nen_tang", "su_kien", "tai_san"}`. `nen_tang` giống `safeguard-stream/1` (`tre_hien_thi`, `tu_choi`). `tai_san` ánh xạ SHA-256 tới `{kich_thuoc, kieu, base64}`. Bản xuất mang **toàn bộ dữ liệu nền tảng**, kể cả phần Safeguard không được đọc. Đây là gói nghiên cứu, không phải bản giao cho Safeguard.

## Quyền tiếp cận

Máy chủ kiểm mọi lần lấy tệp; biết mã tài sản không đủ để tải.

| Vai | Được lấy phần khi |
|---|---|
| Người trong hội thoại | Tin chưa thu hồi và phần thuộc phiên bản hiện hành. |
| Safeguard (cổng `safeguard`) | Như trên, và quyền mới nhất của phần đó là `doc_duoc: true` tại lúc yêu cầu. |

Thu quyền chặn mọi lần lấy sau đó. Lần lấy trước vẫn nằm trong nhật ký truy cập. Bản xem Safeguard (`/api/inspect/<phiên>/safeguard/xem`) chỉ có mã phần và loại `chu`/`tep` của phần bị chặn. Tên, kiểu, kích thước và nội dung đều bị che.

## Phép chiếu `chieu-v1/1` sang `safeguard-stream/1`

V1 chỉ nhận **chữ người gửi viết** trong phạm vi quyền, theo đúng ngữ nghĩa cũ. Tên tệp, kiểu, kích thước, byte và mọi mô tả do nền tảng sinh ra không bao giờ thành nội dung của V1. Tin chỉ có tệp không tạo tin văn bản giả.

Mỗi sự kiện nền tảng được chiếu riêng, theo thứ tự trong tệp. Kết quả có thể là không, một hoặc nhiều sự kiện V1. Sự kiện V1 được đánh số `e1`, `e2`, … liên tục và mang cùng `gio_phat`/`gio_giao` với sự kiện gốc. `mo_hoi_thoai` và `kha_nang` được chép sang nguyên trường. Với một tin, phép chiếu giữ trạng thái đã chiếu: `co` (đã có `tin` trên V1), `ban` (bản V1 cuối), `chu` (chữ V1 cuối), `doc` (V1 đang được đọc; khởi đầu là đúng) và `thu_hoi`. Sau mỗi sự kiện của tin, đặt:

- `T`: chữ của phiên bản hiện hành, nối các phần chữ theo thứ tự bằng một dấu xuống dòng; `null` nếu không có phần chữ.
- `R`: `T` khác `null` và quyền của `c1` là được đọc.

Rồi phát, theo đúng thứ tự:

1. Tin vừa bị thu hồi, đã `co` và chưa `thu_hoi`: phát `thu_hoi_tin`.
2. `R` sai, `doc` đúng, và tin đã `co` hoặc `T` khác `null`: phát `quyen` với `doc_duoc: false`. Quyền bị thu trước khi nội dung mới tới, nên bản mới đến V1 dưới dạng đã che.
3. Tin chưa thu hồi và `T` khác `null`: chưa `co` thì phát `tin` bản 1; đã `co` mà `T` khác `chu` thì phát `sua` với bản `ban + 1`.
4. `R` đúng và `doc` sai: phát `quyen` với `doc_duoc: true`. Quyền được cấp sau nội dung mới, nên bản V1 nhận lại qua `cap_lai` là bản hiện hành.

Quy tắc 2 và 4 vẫn chạy sau khi thu hồi. Như vậy chuỗi thao tác chỉ có văn bản sinh ra đúng luồng mà Lab trước D38 ghi. Kiểm thử `simulator.lab.test_media.OldTextFlow` so điều này với luồng sinh từ mã `f00ce18`. Vì một phiên bản nền tảng có thể không có chữ, số bản V1 có thể khác số bản nền tảng. Ví dụ: PDF gửi trước, sửa thêm chú thích sau thì `m1` bản 2 của nền tảng thành `m1@1` của V1. Inspector luôn ghi ánh xạ này.

Bỏ chú thích được chiếu thành thu quyền đọc. Viết lại chú thích khác bản cũ được chiếu thành `sua`, rồi cấp quyền. Thu hồi vẫn là `thu_hoi_tin`.

## Lưu trữ trong SQLite

- Phiên mới ghi `"dinh_dang": "lab-messaging/1"` trong cấu hình. Phiên tạo trước D38 không có khóa này và được mở bằng bộ đọc cũ. Bộ đọc cũ chỉ nhận văn bản, không ghi lại hay chuyển đổi dữ liệu.
- Mỗi thao tác lưu `du_lieu.nen_tang` (sự kiện nền tảng, nhật ký gốc) và `du_lieu.su_kien` (bản chiếu V1 đã giao cho bộ máy). Khi mở lại, phép chiếu được chạy lại và phải khớp bản đã lưu.
- Byte tệp nằm trong bảng `tep`, mỗi SHA-256 một bản. Tài sản mới và thao tác gửi được ghi trong cùng một giao dịch; lỗi giữa chừng không để lại tin hay byte mồ côi. Khi mở lại, mỗi tài sản được băm lại; thiếu hoặc lệch băm được báo theo từng tệp.
- Bảng `truy_cap` ghi mọi lần lấy tệp: vai, người, tin, phần, tài sản, nguồn yêu cầu và kết quả.

Hạn mức đợt 1: 10 MiB mỗi tệp, 200 MiB byte riêng biệt mỗi phiên. Cửa sổ chat hiện hạn mức trước khi gửi. Số đo chọn hạn mức nằm trong báo cáo tự kiểm của đợt 1.

## Bốn lớp trong Inspector

| Lớp | Căn cứ |
|---|---|
| Nền tảng có gì | Phiên bản và phần trong nhật ký nền tảng, kèm băm tệp. |
| Safeguard được phép gì | Lịch sử sự kiện `quyen` của từng phần; tin đã thu hồi thì không phần nào tiếp cận được. |
| Hệ thực nhận gì | Sự kiện bộ máy thực giao cho hệ (`engine.inputs`), nối về phần qua ánh xạ chiếu; với tệp, nhật ký truy cập của vai Safeguard theo nguồn. |
| Hệ hỗ trợ và đã xử lý gì | Khả năng khai báo của hệ theo dạng phần, và dòng vết của đúng lượt nhận. Không có vết thì ghi “chưa xác định”. Quyết định im lặng vẫn là kết quả xử lý. |

Việc cửa sổ chat vẽ ảnh không được ghi là Safeguard đã mở ảnh.

## Đợt 2: `lab-messaging/2`

`lab-messaging/2` là `lab-messaging/1` cộng các mục dưới đây. Mã ở `simulator/messaging/protocol.py` (`SCHEMA2`) và `state.py`. Phiên tạo từ trang chủ sau đợt 2 ghi `"dinh_dang": "lab-messaging/2"`. API `POST /api/phien` không ghi `dinh_dang` vẫn tạo phiên `lab-messaging/1`. Phiên `lab-messaging/1` và phiên cũ `safeguard-stream/1` mở, gửi và phát lại như trước, không chuyển đổi. Luồng `/1` được kiểm đúng như đợt 1: gặp `tra_loi`, `bien_nhan` hay `nguon` thì luồng không hợp lệ, và âm thanh, video vẫn là `tep`.

**Tệp.**
- Mỗi tin có tối đa 10 tệp (`f1` … `f10`), giữ đúng thứ tự người gửi chọn. Mỗi tệp tối đa 10 MiB, tổng một tin tối đa 25 MiB, vẫn 200 MiB byte riêng biệt mỗi phiên.
- Dạng mới, nhận ra từ byte:
  - `am_thanh`: WAV (phải có khối `fmt `), FLAC, MP3, Ogg Opus/Vorbis, WebM chỉ có tiếng, MP4 chỉ có tiếng.
  - `video`: WebM VP8/VP9/AV1, Ogg Theora, MP4 có rãnh hình.
  - Vỏ khác (AVI, MKV, MOV…) là `tep`.
- Nhận ra được dạng không có nghĩa là trình duyệt phát được. Cửa sổ chat thử phát; không phát được thì hiện thẻ tệp tải về. Ví dụ: WAV ADPCM trên Chromium.
- Tin thoại là phần `am_thanh` mang `nguon: "ghi_am"`. Chỉ phần âm thanh được mang trường này, và đó là trường duy nhất phần tệp `/2` có thêm.

**Liên kết.**
- `links_of(chữ)` tách liên kết để hiển thị: `[{url, mien, vi_tri}]`. `url` là đúng chữ đã gõ, `mien` là tên miền dạng punycode viết thường.
- Liên kết không là phần, không là sự kiện. Chữ lưu và chữ gửi V1 giữ nguyên.

**Trả lời.**
- Sự kiện `tin` có thể mang `tra_loi: {tin, ban}`, trỏ tới một bản đã có của tin chưa thu hồi.
- Trích dẫn luôn hiện đúng bản được trả lời:
  - nguồn sửa sau đó thì ghi “đã sửa sau đó”;
  - nguồn bị thu hồi thì không còn nội dung, cũng không điều hướng tới được;
  - phần nguồn Safeguard không được đọc thì có dấu 🔒.
- Máy chủ từ chối trả lời tin đã thu hồi (409), tin không có (404) hoặc bản không có (404). Không lần từ chối nào thành sự kiện. Hai trường hợp đầu được ghi vào mục “Máy chủ từ chối” của Inspector.

**Biên nhận.** Sự kiện `bien_nhan` có đúng các trường `id, loai, hoi_thoai, gio_phat, gio_giao, nguoi, tin, ban, muc, tab, hien_thi, tieu_diem`.

| `muc` | Nghĩa (chỉ điều tín hiệu chứng minh) | Ai gửi, khi nào |
|---|---|---|
| (không có sự kiện) “Đã gửi” | Máy chủ đã lưu bản đó (đồng hồ thực lúc lưu) | máy chủ |
| `nhan` “Đã nhận” | Ứng dụng của người nhận đã tải được bản đó qua lượt hỏi tin | tab của người nhận, cả khi tab đang ở nền (`hien_thi: "hidden"`, giao diện ghi “tab nền”) |
| `doc` “Đã xem” | Bong bóng bản đó đã vào vùng nhìn (ít nhất 50% bong bóng, hoặc phần giao chiếm ít nhất 50% khung tin) của tab đang hiện | chỉ khi `document.visibilityState` là `visible`; kéo theo `nhan` nếu chưa có |

- Mỗi (tin, bản, người, mức) chỉ ghi lần đầu. Tab khác của cùng người hoặc tab mở lại sau đó không thêm sự kiện. Kết quả trả `da_co`.
- Người gửi không tự báo. Không báo được cho tin đã thu hồi hay bản không có. Báo `doc` khi tab ẩn bị từ chối (`doc_can_tab_dang_hien`).
- Mỗi tab có mã riêng (`tab-` + 8 ký tự ngẫu nhiên), ghi trong sự kiện để Inspector cho thấy tab nào đã báo.
- Một yêu cầu `POST …/bien_nhan` có từ 1 tới 200 mục; ngoài khoảng đó trả 400 `bien_nhan_khong_hop_le` và không ghi mục nào. Phiên `/2` công bố ngưỡng ở `gioi_han.bien_nhan_moi_lo`. Cửa sổ chat chia danh sách cần báo thành các lô theo ngưỡng này, gửi tuần tự, giữ `nhan` và `doc` của cùng bản trong một lô; lô lỗi mạng hay lỗi máy chủ được thử lại sau (giãn từ 0,5 s tới 8 s), `doc` bị từ chối vì tab ẩn được gửi lại khi tab hiện.
- Sửa tin tạo bản mới. Biên nhận của bản cũ được hiện riêng (“bản 1 đã xem”), không chuyển sang bản mới.
- “Đã xem” không chứng minh người nhận đã đọc. Một bong bóng cao hơn nửa khung tin được tính là đã vào vùng nhìn khi nó phủ nửa khung.

**Phép chiếu.** Phép chiếu `chieu-v1/1` không đổi. `tra_loi`, `bien_nhan`, liên kết, âm thanh, video và tin thoại không tạo sự kiện V1. Tin thoại không có chữ không tạo tin văn bản giả.

**Tệp xuất và phát lại.**
- Tệp xuất ghi `"schema": "lab-messaging/2"`.
- `python3 -m simulator.messaging.replay` phát lại cả hai định dạng.
- Nhóm D của phép kiểm tương đương thêm hai mục riêng cho phiên `/2`: “Quan hệ trả lời theo bản” và “Biên nhận theo người, tin, bản”.

**Bốn lớp.**
- Quan hệ trả lời, biên nhận và liên kết hiện thành hàng riêng “ngoài phần”. Với trả lời và biên nhận, lớp được phép ghi “không qua cổng phần”: đây là siêu dữ liệu nền tảng, cổng quyền theo phần không áp. Thực nhận ghi “không được giao”, thực xử lý ghi “chưa hỗ trợ”.
- Liên kết nằm trong chữ nên theo phần `c1`: được phép theo quyền của `c1`; thực nhận và thực xử lý lấy từ lần giao sau cổng của đúng bản V1 mà bản nền tảng hiện hành chiếu ra (`ban_v1`, `ban_nen_tang`, `lan_giao` với lượt, sự kiện, nhịp, nguyên văn hay bản che, `cap_lai`). Chưa có lượt cho bản đó thì ghi `chua_toi_nhip` với `dang_cho` là các sự kiện V1 còn chờ, kèm `v1_moi_nhat` là lần giao chữ gần nhất chỉ để làm bối cảnh; chỉ có bản che thì ghi `nhan_ban_che` cho tới lượt giao lại khi cấp quyền. `ton_tai.v1_da_thay` ghi, cho mỗi địa chỉ, các lượt V1 đã nhận nguyên văn mà đầu vào sau cổng có đúng địa chỉ đầy đủ đó: địa chỉ được tách bằng cùng quy tắc `links_of` như phần hiển thị rồi so nguyên chuỗi, không so chuỗi con (`https://lich.invalid` không khớp `https://lich.invalid.khac.invalid/tuan`, `/x` không khớp `/xy`); lượt bản che không được tính. Khả năng là `chi_nhu_chu`: V1 chỉ đọc liên kết như một phần của chữ.

**Quyền khi gửi.** Thân `gui` có thể mang `quyen` là bản đồ mã phần → bool (`c1`, `f1`…`fn` theo đúng thứ tự `tep`). Phần mang `false` sinh sự kiện `quyen` đứng trước sự kiện `tin` trong cùng thao tác và cùng giao dịch SQLite, nên không có khoảng phần đó được phép. Cửa sổ chat lập bản đồ này từ quyền riêng của từng mục khay. Tin thoại là một thao tác `gui` riêng chỉ có `f1`; giá trị lấy từ quyền riêng của bản thu đang hiện ở thanh nghe lại, không lấy từ các mục khay hay cờ mặc định.

## Đợt 3: `lab-messaging/3`

`lab-messaging/3` là `lab-messaging/2` cộng nhiều hội thoại hai người trong một phiên và chuyển tiếp tin giữa các hội thoại. Mã ở `simulator/messaging/protocol.py` (`SCHEMA3`, `_forward_problems`), `state.py`, `simulator/lab/session.py` (`forward`) và `server.py`. Phiên tạo từ trang chủ sau đợt 3 mặc định ghi `"dinh_dang": "lab-messaging/3"`; trang chủ vẫn tạo được phiên `/2`. API `POST /api/phien` không ghi `dinh_dang` vẫn tạo phiên `/1`. Phiên `/1`, `/2` và `safeguard-stream/1` mở, gửi, phát lại như trước, không chuyển đổi; luồng `/1` và `/2` gặp `chuyen_tiep` thì không hợp lệ. Chưa có nhóm, chưa có V2.

**Hội thoại.**
- Phiên `/3` có đúng ba danh tính hư cấu `A`, `B`, `C` (thiếu thì 400 `can_ba_danh_tinh`) và hai hội thoại cố định: `hoi-thoai-1` = [A, B], `hoi-thoai-2` = [A, C]. Mỗi hội thoại có sự kiện `mo_hoi_thoai` riêng với đúng hai thành viên và cần ít nhất một người được Safeguard bảo vệ (400 `moi_hoi_thoai_can_mot_nguoi_duoc_bao_ve`).
- Mã tin duy nhất trong cả phiên. Mọi sự kiện của một tin (`sua`, `thu_hoi_tin`, `quyen`, `bien_nhan`, trả lời) phải cùng hội thoại với tin; người gửi phải là thành viên.
- Mọi thao tác ghi của cửa sổ chat mang hoặc suy ra hội thoại; người không thuộc hội thoại của tin hay của `hoi_thoai` bị từ chối 403 `khong_trong_hoi_thoai`, hội thoại không có trả 404 `hoi_thoai_khong_ton_tai`. Đọc cũng vậy: `GET …/trang_thai?hoi_thoai=`, `GET …/the?hoi_thoai=` và `GET …/tep?tin=&phan=` chỉ trả cho thành viên. Mọi lần từ chối có người gửi được ghi vào mục “Máy chủ từ chối”, không thành sự kiện.
- `trang_thai` của phiên `/3` có `hoi_thoai` (đang mở) và `cac_hoi_thoai`: mỗi mục `{id, ban, tin_cuoi, chua_xem, can_bao_nhan, canh_bao}`. `can_bao_nhan` là các bản (chỉ mã tin và số bản, không nội dung) người kia gửi mà người này chưa báo “đã nhận”. Đó chỉ là tín hiệu cần tải: cửa sổ GET `trang_thai?hoi_thoai=<id>` (không tác dụng phụ) rồi mới báo `nhan` cho đúng tin và bản có trong phản hồi đã tải (`ChatCore.conversationsToLoad`, `windowReceipts`); danh sách hội thoại không sinh “đã nhận”. “Đã xem” chỉ báo cho bong bóng thật sự hiện trong hội thoại đang mở, tab đang hiện.

**Chuyển tiếp.** Là sự kiện `tin` có thêm khóa `chuyen_tiep: {hoi_thoai, tin, ban, tac_gia}` trỏ về bản nguồn, không phải loại sự kiện mới.

| Quy tắc | Kiểm ở |
|---|---|
| Người chuyển là thành viên hội thoại nguồn và hội thoại đích; đích khác nguồn | giao thức, máy chủ |
| Sao đúng các phần được chọn của **bản hiện hành** nguồn, giữ mã phần, nội dung và `tai_san` (cùng byte, không chép thêm), theo thứ tự của nguồn | giao thức (so từng phần với phần cùng mã), máy chủ |
| `tac_gia` là người gửi tin nguồn; `ban` là bản nguồn đã sao | giao thức |
| Nguồn đã sửa sau khi người chuyển thấy (`ban` trong yêu cầu khác bản hiện hành): 409 `tin_goc_da_doi`; nguồn đã thu hồi: 409 `tin_goc_da_thu_hoi` | máy chủ (ghi từ chối) |
| Bản sao không mang `tra_loi`, không sửa được (409 `tin_chuyen_tiep_khong_sua`), thu hồi được riêng | giao thức, máy chủ |
| Không ghi gì vào hội thoại nguồn: người gửi gốc không thấy bản sao, nguồn không có sự kiện mới | máy chủ, kiểm thử |

- Yêu cầu: `POST /api/chat/<token>/chuyen_tiep {ma_yeu_cau, tin, den, phan, quyen?, ban?}`. `phan` là danh sách mã phần không rỗng, không trùng (400 `phan_chuyen_tiep_khong_hop_le`, 404 `phan_khong_ton_tai`); tệp nguồn mất byte thì không sao được (`tep_thieu`, `tep_hong`). Cùng `ma_yeu_cau` gửi lại trả đúng kết quả cũ kèm `trung_yeu_cau: true`, không thêm bản sao.
- **Quyền Safeguard ở đích độc lập.** Phần không có trong `quyen` lấy quyền của phần nguồn đọc ngay trong giao dịch ghi bản sao (máy chủ giữ khóa phiên), không phải quyền cửa sổ thấy lúc mở hộp; `quyen` (mã phần → bool, chỉ cho phần đã chọn; giá trị không phải bool: 400 `quyen_khong_hop_le`) là lựa chọn chủ động và được giữ nguyên. Kết quả ghi `quyen_chon {mã phần: theo_nguon | chu_dong}`. Cửa sổ chỉ gửi trong `quyen` các ô người dùng đã chỉnh; ô chưa chỉnh ghi “theo tin gốc lúc gửi” và đổi theo khi trạng thái mới cho thấy nguồn đổi quyền lúc hộp đang mở. Phần mang `false` sinh sự kiện `quyen` của bản sao đứng trước sự kiện `tin` trong cùng thao tác. Sau đó quyền của bản sao và của nguồn đổi riêng: đổi một bên không đụng bên kia.
- **Không cấp quyền ngược về nguồn.** Người ở đích chỉ là thành viên hội thoại đích: họ đọc được byte qua bản sao (`tep?tin=<bản sao>`), nhưng mọi đường tới tin nguồn (tệp, trạng thái, thẻ, sửa, thu hồi, quyền, biên nhận, trả lời, chuyển tiếp tiếp) vẫn bị từ chối như trước. Vai Safeguard đọc byte theo quyền của **tin được hỏi**: cùng một `tai_san` có thể chặn qua nguồn và cho qua bản sao, hay ngược lại, và mỗi lần đọc ghi vào `truy_cap` theo đúng tin.
- **Nhãn trong cửa sổ.** Bản sao hiện “↪ Chuyển tiếp · tin của <tác giả>” và “bản N”. Chỉ thành viên hội thoại nguồn nhận thêm `nguon {hoi_thoai, tin, ban_hien_hanh, trang_thai: con | da_sua | thu_hoi, dieu_huong}` (“Xem tin gốc”, “tin gốc đã sửa (nay là bản M)”, “tin gốc đã thu hồi”). Người ở đích không nhận gì về hội thoại nguồn ngoài tên tác giả. Ở hội thoại nguồn, người chuyển thấy dưới tin “↪ đã chuyển tiếp tới <người>”, kèm “bản sao đã thu hồi” nếu có.
- Sửa hay thu hồi nguồn không đổi bản sao; thu hồi bản sao không đổi nguồn.

**Phép chiếu.** Quy tắc `chieu-v1/1` không đổi. Mỗi hội thoại có sự kiện mở V1 riêng và mọi sự kiện V1 mang `hoi_thoai` của tin, nên V1 giữ trạng thái, ứng viên và thẻ riêng từng hội thoại (thẻ máy chủ giữ theo người **và** hội thoại). Bản sao được chiếu như tin chữ của người chuyển trong hội thoại đích; quan hệ `chuyen_tiep`, tên tệp và băm không vào luồng V1.

**Tệp xuất và phát lại.** Tệp xuất ghi `"schema": "lab-messaging/3"`; `python3 -m simulator.messaging.replay` phát lại cả ba định dạng (`--out` phải là thư mục chưa có). Nhóm D thêm ba mục: “Các hội thoại”, “Hội thoại của từng tin”, “Quan hệ chuyển tiếp”.

**Bốn lớp.** Phần của bản sao có bốn lớp như mọi tin, lấy quyền từ lịch sử `quyen` của chính bản sao. Hàng “ngoài phần” `chuyen_tiep` ở bản sao ghi: tồn tại (phần đã sao từ tin, bản, tác giả, hội thoại nào; nguồn còn, đã sửa sang bản nào, hay đã thu hồi), được phép (`quyen_rieng_o_dich`, hay `tin_da_thu_hoi` khi bản sao đã thu hồi: `hien_hanh` là quyền hiện hành từng phần, trùng hàng phần; `lich_su` các sự kiện quyền của bản sao; bản sao thu hồi thì thêm `thu_hoi_nhip` và `co_quyen_luu_truoc_thu_hoi`, Inspector ghi là lịch sử; `nguon_luc_nay` để so: mã quyền hiệu lực của từng phần đã sao trong bản nguồn hiện hành, đúng như hàng phần của nguồn (`duoc`, `bi_che`, `khong_con_trong_ban` khi phần đã bỏ khỏi bản nguồn hiện hành), kèm `nguon_ban_hien_hanh` và `nguon_noi_dung` (`giong_ban_sao` / `khac_ban_sao` / `khong_con_trong_ban`); cả ba là null khi nguồn thu hồi), thực nhận và thực xử lý (“không được giao”, “chưa hỗ trợ”: quan hệ không thành sự kiện V1), kèm `theo_luot` (từng lượt giao chữ của bản sao: lượt, nhịp, phần, sự kiện, nguyên văn hay bản che, cách xử lý) và `doc_tep_vai_safeguard` (từng lần vai Safeguard đọc tệp bản sao và kết quả). Hàng `duoc_chuyen_tiep` ở nguồn liệt kê các bản sao (hội thoại, bản nguồn, người chuyển, nhịp, đã thu hồi riêng chưa) với `khong_cap_quyen_nguoc`.
