# Giao thức nhắn tin của Sessions

Định dạng hiện tại là `lab-messaging/3`. Xem [phần mở rộng hội thoại và chuyển tiếp](#đợt-3-lab-messaging3) cùng các quy tắc kế thừa bên dưới. [Hợp đồng phiên và Core](session-contract.md) quy định đầu vào, cách hiển thị và cách từ chối truy cập hiện nay.

- Phiên mới giao toàn bộ nội dung theo mốc. Không còn thao tác cấp hay rút quyền đọc từng phần trong giao diện. Sau thu hồi, Core nhận nội dung và tình trạng thu hồi, Chat giấu nội dung. Thẻ đang hiện không tự biến mất.
- Nhật ký cũ và phép chiếu chữ giải thích dữ liệu lịch sử. Không áp lại cách chặn cũ cho tin mới. Không phục hồi phần từng bị ẩn.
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

Mỗi sự kiện có `id` (`p1`, `p2`, … theo thứ tự ghi), `loai`, `hoi_thoai`, `gio_phat`, `gio_giao` và `nguoi`. Mốc giao cho Core được xác định theo [hợp đồng phiên](session-contract.md).

| `loai` | Trường riêng |
|---|---|
| `mo_hoi_thoai` | `thanh_vien`, `bao_ve`, `ten`, `danh_ba` (như `safeguard-stream/1`) |
| `tin` | `tin`, `ban: 1`, `nguoi_gui`, `phan` |
| `sua` | `tin`, `ban > 1` liên tiếp, `nguoi_gui` (phải là người gửi bản 1), `phan` |
| `thu_hoi_tin` | `tin`, `nguoi_gui` |
| `quyen` (chỉ đọc lịch sử) | `tin`, `phan` (mã phần), `doc_duoc` |
| `kha_nang` | `cho_go`: nền tảng có cho Safeguard gỡ thẻ không |

Thứ tự trong tệp là thứ tự xảy ra. Trong lịch sử cũ, `quyen` có thể đứng ngay trước `tin` cùng nhịp. Không sắp xếp lại các sự kiện đó.

Trong phiên đời đầu, tệp xuất có dạng `{"schema": "lab-messaging/1", "hu_cau": true, "ket_thuc", "nen_tang", "su_kien", "tai_san"}`. `nen_tang` giống `safeguard-stream/1` (`tre_hien_thi`, `tu_choi`). `tai_san` ánh xạ SHA-256 tới `{kich_thuoc, kieu, base64}`. Bản xuất mang **toàn bộ dữ liệu nền tảng**, kể cả phần Safeguard không được đọc. Đây là gói nghiên cứu, không phải bản giao cho Safeguard.

## Quyền tiếp cận

Máy chủ kiểm mọi lần lấy tệp; biết mã tài sản không đủ để tải.

| Vai | Được lấy phần khi |
|---|---|
| Người trong hội thoại | Tin chưa thu hồi và phần thuộc phiên bản hiện hành. |
| Core | Mọi phần của tin mới khi đến mốc. Nội dung đã thu hồi theo cơ chế mới vẫn còn cho Core, kèm dấu thu hồi. Với lịch sử quyền cũ, tuân theo cả giới hạn tại mốc và trạng thái cuối của nhật ký. |

Chat không cấp lại tệp đã thu hồi. Lệnh đổi quyền đọc bị từ chối với 410. Khi gửi, sửa hay chuyển tiếp, máy chủ từ chối các trường chỉnh quyền với 400 `quyen_doc_da_bo`. Xem [hợp đồng Chat](session-contract.md#hợp-đồng-chat-cho-giao-diện-9409).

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

Quy tắc 2 và 4 vẫn chạy sau khi thu hồi. Như vậy chuỗi thao tác chỉ có văn bản sinh ra đúng luồng mà Lab trước D38 ghi. Vì một phiên bản nền tảng có thể không có chữ, số bản V1 có thể khác số bản nền tảng. Ví dụ: PDF gửi trước, sửa thêm chú thích sau thì `m1` bản 2 của nền tảng thành `m1@1` của V1.

Trong phép chiếu lịch sử, bỏ chú thích được chiếu thành thu quyền đọc. Viết lại chú thích khác bản cũ được chiếu thành `sua`, rồi cấp quyền. Thu hồi vẫn là `thu_hoi_tin`.

## Lưu trữ trong SQLite

- Đọc theo `dinh_dang` của phiên. Phiên chữ trước D38 không có khóa này và dùng bộ đọc cũ, không chuyển đổi.
- Mỗi thao tác lưu `du_lieu.nen_tang` (sự kiện nền tảng, nhật ký gốc) và `du_lieu.su_kien` (bản chiếu V1 đã giao cho bộ máy). Khi mở lại, phép chiếu được chạy lại và phải khớp bản đã lưu.
- Byte tệp nằm trong bảng `tep`, mỗi SHA-256 một bản. Tài sản mới và thao tác gửi được ghi trong cùng một giao dịch; lỗi giữa chừng không để lại tin hay byte mồ côi. Khi mở lại, mỗi tài sản được băm lại; thiếu hoặc lệch băm được báo theo từng tệp.
- Bảng `truy_cap` ghi mọi lần lấy tệp: vai, người, tin, phần, tài sản, nguồn yêu cầu và kết quả.

Xem [giới hạn số tệp, dung lượng và cách gửi](README.md#tạo-tình-huống-bằng-messages).

## Phân biệt dữ liệu có sẵn và dữ liệu đã dùng

| Lớp | Căn cứ |
|---|---|
| Nền tảng có gì | Phiên bản và phần trong nhật ký nền tảng, kèm băm tệp. |
| Safeguard được phép gì | Các phần được giao ở mốc đang xét, kể cả trạng thái thu hồi. Kiểm riêng lịch sử `quyen` ở phiên cũ. |
| Hệ thực nhận gì | Đối chiếu đầu vào từng mốc của đúng bản Core với tin, phần và bản nguồn. |
| Hệ hỗ trợ và đã xử lý gì | Khả năng khai báo của hệ theo dạng phần, và dòng vết của đúng lượt nhận. Không có vết thì ghi “chưa xác định”. Quyết định im lặng vẫn là kết quả xử lý. |

Việc cửa sổ chat vẽ ảnh không được ghi là Safeguard đã mở ảnh.

## Đợt 2: `lab-messaging/2`

`lab-messaging/2` mở rộng `lab-messaging/1` với các mục dưới đây. Luồng `/1` không chấp nhận `tra_loi`, `bien_nhan` hay `nguon`. Âm thanh và video trong `/1` vẫn là `tep`.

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
| `nhan` “Đã nhận” | Ứng dụng của người nhận đã tải được bản đó qua lượt hỏi tin | Khung Chat của vai đang hiện trong trang phiên. Cửa sổ Chat riêng có thể báo nhận ở nền (`hien_thi: "hidden"`). |
| `doc` “Đã xem” | Bong bóng bản đó đã vào vùng nhìn (ít nhất 50% bong bóng, hoặc phần giao chiếm ít nhất 50% khung tin) của tab đang hiện | chỉ khi `document.visibilityState` là `visible`; kéo theo `nhan` nếu chưa có |

- Trang phiên tạo khung cho từng vai. Khung ẩn hỏi trạng thái khoảng hai giây một lần để đếm tin, không gửi biên nhận hay báo đã hiện thẻ. Với phiên ba người, cộng `chua_xem` của các cuộc. Với hai người, đếm bản đến còn hiện và chưa có `doc` trong `da_bao`.
- Mỗi (tin, bản, người, mức) chỉ ghi lần đầu. Tab khác của cùng người hoặc tab mở lại sau đó không thêm sự kiện. Kết quả trả `da_co`.
- Người gửi không tự báo. Không báo được cho tin đã thu hồi hay bản không có. Báo `doc` khi tab ẩn bị từ chối (`doc_can_tab_dang_hien`).
- Mã tab trong lịch sử phân biệt nơi phát biên nhận.
- Một yêu cầu `POST …/bien_nhan` có từ 1 tới 200 mục; ngoài khoảng đó trả 400 `bien_nhan_khong_hop_le` và không ghi mục nào. Phiên `/2` công bố ngưỡng ở `gioi_han.bien_nhan_moi_lo`. Cửa sổ chat chia danh sách cần báo thành các lô theo ngưỡng này, gửi tuần tự, giữ `nhan` và `doc` của cùng bản trong một lô; lô lỗi mạng hay lỗi máy chủ được thử lại sau (giãn từ 0,5 s tới 8 s), `doc` bị từ chối vì tab ẩn được gửi lại khi tab hiện.
- Sửa tin tạo bản mới. Biên nhận của bản cũ được hiện riêng (“bản 1 đã xem”), không chuyển sang bản mới.
- “Đã xem” không chứng minh người nhận đã đọc. Một bong bóng cao hơn nửa khung tin được tính là đã vào vùng nhìn khi nó phủ nửa khung.

**Phép chiếu.** Phép chiếu `chieu-v1/1` không đổi. `tra_loi`, `bien_nhan`, liên kết, âm thanh, video và tin thoại không tạo sự kiện V1. Tin thoại không có chữ không tạo tin văn bản giả.

**Tệp xuất và phát lại.**
- Tệp xuất ghi `"schema": "lab-messaging/2"`.
- `python3 -m simulator.messaging.replay LUONG.json` kiểm tệp xuất, byte và phép chiếu. Lệnh không chạy Core.
- Khi kiểm phiên `/2`, đối chiếu quan hệ trả lời theo phiên bản và biên nhận theo người, tin, bản.

**Giới hạn suy luận.** Quan hệ trả lời và biên nhận là siêu dữ liệu. Không coi một URL trong tin là bằng chứng hệ đã mở trang.

## Đợt 3: `lab-messaging/3`

`lab-messaging/3` mở rộng `lab-messaging/2` với nhiều hội thoại hai người trong cùng phiên. Luồng `/1` và `/2` không nhận `chuyen_tiep`. Các phiên cũ giữ nguyên định dạng.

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

- Yêu cầu: `POST /api/chat/<token>/chuyen_tiep {ma_yeu_cau, tin, den, phan, ban?}`. `phan` là danh sách mã phần không rỗng, không trùng (400 `phan_chuyen_tiep_khong_hop_le`, 404 `phan_khong_ton_tai`); tệp nguồn mất byte thì không sao được (`tep_thieu`, `tep_hong`). Cùng `ma_yeu_cau` gửi lại trả đúng kết quả cũ kèm `trung_yeu_cau: true`, không thêm bản sao.
- Nếu một phần cần chuyển bị chặn theo lịch sử cũ, từ chối cả thao tác. Bản sao đã lưu có lịch sử riêng.
- **Không cấp quyền ngược về nguồn.** Người ở đích chỉ là thành viên hội thoại đích: họ đọc được byte qua bản sao (`tep?tin=<bản sao>`), nhưng mọi đường tới tin nguồn (tệp, trạng thái, thẻ, sửa, thu hồi, quyền, biên nhận, trả lời, chuyển tiếp tiếp) vẫn bị từ chối như trước. Vai Safeguard đọc byte theo quyền của **tin được hỏi**: cùng một `tai_san` có thể chặn qua nguồn và cho qua bản sao, hay ngược lại, và mỗi lần đọc ghi vào `truy_cap` theo đúng tin.
- **Nhãn trong cửa sổ.** Bản sao hiện “↪ Chuyển tiếp · tin của <tác giả>” và “bản N”. Chỉ thành viên hội thoại nguồn nhận thêm `nguon {hoi_thoai, tin, ban_hien_hanh, trang_thai: con | da_sua | thu_hoi, dieu_huong}` (“Xem tin gốc”, “tin gốc đã sửa (nay là bản M)”, “tin gốc đã thu hồi”). Người ở đích không nhận gì về hội thoại nguồn ngoài tên tác giả. Ở hội thoại nguồn, người chuyển thấy dưới tin “↪ đã chuyển tiếp tới <người>”, kèm “bản sao đã thu hồi” nếu có.
- Sửa hay thu hồi nguồn không đổi bản sao; thu hồi bản sao không đổi nguồn.

**Phép chiếu lịch sử.** Mỗi hội thoại có sự kiện mở riêng và mỗi sự kiện mang `hoi_thoai`. Không dùng trạng thái của hội thoại khác để diễn giải thẻ.

**Tệp xuất.** Tệp xuất ghi `"schema": "lab-messaging/3"`. Phát lại kỹ thuật kiểm dữ liệu và phép chiếu, không chạy lại hệ cũ.
