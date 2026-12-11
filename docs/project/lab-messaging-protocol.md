# Giao thức nền tảng `lab-messaging/1` và phép chiếu `chieu-v1/1` (D38, đợt 1)

Đặc tả này chốt định dạng sự kiện của nền tảng nhắn tin, quy tắc quyền, cách lưu tệp và cách chiếu sang luồng `safeguard-stream/1` cho V1. Mã thực hiện nằm ở `simulator/messaging/`; Lab trực tiếp và Simulator dùng cùng mã đó. Phạm vi là đợt 1 của [phương án D38](messaging-platform-proposal.md): một hội thoại hai người, văn bản, ảnh, PDF và tệp thông thường, sửa, thu hồi, quyền theo phần. Trả lời, chuyển tiếp, biên nhận, âm thanh, video và nhiều tệp trong một tin thuộc các đợt sau.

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
