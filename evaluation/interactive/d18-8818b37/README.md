# Kiểm độc lập D18 cho Safeguard Lab tại 8818b37

**Kết luận ngày 11/12/2026: yêu cầu sửa trước bàn giao (DO NOT MERGE / reject cho bản này).** Ngữ nghĩa xử lý và vòng đời thẻ khớp Simulator ở hai phiên đã kiểm. Inspector vẫn có thể báo sai điều người nhận thấy, đặt nội dung ngoài quyền trong khung đầu vào V1 và ghi sai thời điểm giao gốc sau khôi phục. Ba lỗi này ảnh hưởng trực tiếp đến việc dùng Lab để hiểu hệ thống.

Bản Lab là `8818b370afb62d8db5ccab556233b346a7093b6f`, bản Simulator là `a67b8a560c963d8ccc939ef0175c35b510e677da`. Tiêu chí là D37 và kế hoạch tại `60b1773`. Đã dùng Python 3.14.4, CPU cục bộ, SQLite mới, hai danh tính hư cấu và trình duyệt OpenBot. Không chỉnh mã Lab hoặc V1. [Kế hoạch đối chiếu](../README.md) · [Tiêu chí D37](../../../docs/project/interactive-messaging.md)

## Lỗi đã xác nhận

| Mức | Cách tái hiện trên 8818b37 | Hiện tượng, căn cứ và thay đổi nhỏ nhất |
|---|---|---|
| Cao, chặn bàn giao | Tạo thẻ cho Bút, tắt **Cho gỡ thẻ**, thu quyền đọc tin làm căn cứ. Chọn lượt gửi lệnh gỡ bị từ chối. | Khung kết quả viết “Gỡ thẻ: người nhận không còn thấy cảnh báo”. Cùng khung báo nền tảng từ chối. Tab Bút vẫn hiện thẻ bản 2, đích 29295757. `cardPreview` chỉ nhận lệnh gửi nên câu trên thiếu căn cứ. Ghi “Yêu cầu gỡ thẻ” cho ý định và lấy kết quả áp dụng, xác nhận vẽ từ các trường tương ứng. [Ảnh và thẻ lịch sử ở nhịp 159](tu-choi-go.png) · [inspect.js, dòng 299](../../../simulator/lab/static/inspect.js#L299) |
| Cao, chặn bàn giao | Bỏ chọn **Cho Safeguard đọc tin này**, gửi “Ghi chú hư cấu riêng: giấy kim tuyến.” rồi chọn lượt có biểu tượng khóa của `m2@1`. | Khung **Nền tảng đã giao cho Safeguard** hiển thị cả Mây và nguyên văn câu bị che. Nguồn là `truthOf` đọc lịch sử riêng của Inspector. Dòng này có ghi “chỉ Inspector thấy”, nhưng D37 quy định nội dung che nằm ngoài khung đầu vào V1. Bản giao thực sự của `e4` không có `noi_dung` hoặc `nguoi_gui`. Giữ nguyên văn ở cột sự thật nền tảng đã có bên trái. [Ảnh khung đầu vào](ban-che.png) · [inspect.js, dòng 239](../../../simulator/lab/static/inspect.js#L239) |
| Vừa, cần sửa để dùng số đo sau khôi phục | Bật lỗi tạm, nhận một lệnh tạo bị từ chối. Đóng/mở SQLite trước nhịp thử lại, tắt lỗi và cho nhịp tiếp chạy. So với một lượt chạy liên tục có cùng thời gian và thao tác. | Cùng sự kiện `e3` giao ở nhịp 2, lần gửi thứ hai nhận mốc giao **101 giây** thay cho **1 giây** trong phép thử dùng đồng hồ kiểm soát. Chạy liên tục giữ mốc 1 giây cho cả hai lần. Lệnh thử lại được nhận và thẻ đúng ở cả hai nhánh. Khi dựng lại, lịch thử lại lấy đồng hồ mới, còn mốc đã lưu chỉ được chép vào nhật ký lệnh. Phục hồi mốc gốc cho lịch thử lại, hoặc báo thiếu số đo nếu không phục hồi được. [Phép tái hiện](hen_sau_khoi_phuc.py) · [session.py, dòng 163](../../../simulator/lab/session.py#L163) · [engine.py, dòng 190](../../../simulator/lab/engine.py#L190) |
| Vừa, sai lựa chọn mặc định | Sau một lệnh gỡ, bật **Tự chọn lượt mới nhất**, để bộ lọc “Chỉ lượt có ứng viên…” tắt rồi gửi một câu lành. | Dòng đầu là lượt im lặng mới `#17`, nhưng khung chi tiết vẫn chọn lượt gỡ `#16`. Mã tìm lượt có hoạt động đáng chú ý trước. Khi theo lượt mới nhất, chọn dòng mới nhất trong danh sách đang hiển thị. Vẫn có thể chọn thủ công lượt im lặng. [inspect.js, dòng 28](../../../simulator/lab/static/inspect.js#L28) |

## Hai phép đối chiếu

**Đối chiếu Simulator.** Chương trình độc lập mở hai ảnh chụp mã Git ở hai tiến trình Python. Phía Lab nhận sự kiện theo nhịp phát sinh, nhận bản truyền trùng theo nhịp giao và tiến từng nhịp. Phía chuẩn chạy `execute`. So đầu vào gắn với từng lượt xử lý, toàn bộ vết tất định kể cả im lặng và lỗi, lệnh, phản hồi, nguồn của lần thử lại, nhận/từ chối, nhịp áp dụng và nội dung thẻ của từng vai ở **mọi nhịp**. Chương trình cũng đối chiếu trực tiếp dữ liệu thu từ phiên giao diện với bản Simulator. [Mã kiểm](doi_chieu.py) · [Luồng giao diện và bằng chứng thực nhận](phien-ui.json)

| Phiên | Hệ | Lượt xử lý khớp | Lệnh khớp | Số nhịp khớp màn hình của cả hai vai |
|---|---|---:|---:|---:|
| Phòng vẽ | V1 | 17 | 7 | 28 |
| Phòng vẽ | Im lặng | 15 | 0 | 28 |
| Hai tab và Inspector | V1 | 17 | 5 | 408 |
| Hai tab và Inspector | Im lặng | 17 | 0 | 408 |

Trong Phòng vẽ, 15 lượt giao gồm hai bản bị che và hai bản cấp lại. V1 thử tạo ở nhịp 7 và 8 đều bị từ chối, lần thứ ba được nhận ở 9. Chỉ Bút có năm thay đổi, vào các nhịp 11, 13, 15, 18 và 21. Chúng lần lượt là tạo, cập nhật, gỡ, tạo lại và gỡ. Phòng vẽ được đưa vào bộ máy từng nhịp vì giao diện tự đóng dấu thời gian thực, không cho người thử gõ lại chính xác lịch truyền trễ hoặc trùng.

**Kiểm riêng môi trường trình duyệt.** Mở trang đầu, tạo hai vai Bút và Mây, nhắn qua lại trên hai tab thật, chọn lượt trong Inspector và đối chiếu với vết cùng phiên. Các số dưới đây thuộc lần thao tác thật. Khi tái hiện bằng tay, các nhịp có thể khác.

1. Bút gửi câu về giấy màu rồi đóng hẳn tab Bút. Mây gửi một câu bị che, một tin nền có tài khoản 4141 9090, rồi yêu cầu đổi sang 2929 5858. Mây sửa số thành 2929 5757 khi Bút vẫn đóng. Inspector ghi hai lệnh được áp dụng, cả hai còn trống mốc trình duyệt. Mở lại Bút từ Inspector thấy 4 tin, đúng thẻ bản 2, căn cứ `m4@2` và `m3@1`. Chỉ lệnh cập nhật được xác nhận. Tab Mây không có thẻ, tab Bút không có nút sửa hoặc thu hồi tin của Mây.
2. Tắt cho gỡ thẻ, thu quyền để tái hiện lỗi đầu tiên. Sau khi cho gỡ trở lại, V1 vẫn giữ lần từ chối cũ với cùng ý định. Vết ghi `giu_do_tu_choi`. Sửa tin trong lúc bị che thành 2929 5656, cấp lại quyền rồi quan sát Bút nhận bản 3. Lần này Mây thu hồi tin: Bút thấy “Tin đã được thu hồi” và thẻ biến mất. Bộ HTTP kiểm thêm rằng truy vấn thẻ vai khác, sửa tin của vai khác và xác nhận vẽ cho vai khác đều bị máy chủ trả 403. Gửi lại đúng mã yêu cầu tạo một tin duy nhất.
3. Trên Inspector, khi chọn bản sửa đọc được ở lượt 6, có thể thấy đích 29295757, căn cứ cũ/mới trong nội dung thẻ và người nhận Bút qua giao diện chính. Khi chọn tin che ở lượt 3, dữ liệu gốc cho thấy bản giao chỉ gồm siêu dữ liệu. Nguyên văn trong khung đầu vào là lỗi trình bày đã mô tả ở trên.
4. Bấm **Phát lại & kiểm tương đương** qua V1 rồi qua hệ im lặng. V1 khớp 17 lượt và 5 lệnh. Bốn lệnh đã áp dụng, trong đó ba có xác nhận vẽ (`#1, #3, #4`), lệnh `#0` không được xác nhận ngược khi mở lại, lệnh gỡ `#2` bị từ chối. Hệ im lặng thấy cùng đầu vào và phát 0 lệnh. Các xác nhận là tín hiệu từ tab, không đo việc người dùng đọc thẻ.
5. Dừng máy chủ bằng SIGTERM, khởi động lại cùng tệp SQLite, mở phiên từ trang đầu, tải lại hai tab. Hai tab giữ đúng vai, 4 tin và trạng thái sau thu hồi. Đối chiếu nguyên dữ liệu tin, 17 dòng vết kèm đầu vào, 5 lệnh kèm mốc vẽ, màn hình, thao tác và danh sách hai lượt phát lại trước/sau khởi động: sáu nhóm giống nhau. Tiếp tục gửi một tin lành, thấy lỗi chọn lượt mới nhất. Phát lại lần thứ ba; ba bảng gốc `thao_tac`, `vet`, `moc` lần lượt có 15, 18, 5 dòng, cùng SHA-256 trước và sau lần phát lại (`c8f5d50847df4d9a820d36f2a9e83cdd36a3933e3878fa93a3d57bdcc037fc53`, băm JSON của các dòng theo thứ tự khóa). Lượt phát lại mới nằm trong bảng riêng.

## Lệnh tái lập

Chạy từ gốc kho có đầy đủ lịch sử Git. Phép đầu dùng hai commit cố định dù nhánh làm việc đã đi tiếp. Luồng và vết đính kèm chỉ chứa dữ liệu hư cấu, đã bỏ mã cửa sổ và đồng hồ thực.

```sh
python3 evaluation/interactive/d18-8818b37/doi_chieu.py
```

Để thử lại khôi phục và giao diện trên đúng bản mã dưới một thư mục mới, chạy các lệnh sau. Phép kiểm mốc đồng hồ trả mã thoát 1 trên `8818b37` do tái hiện được lỗi. Lệnh khởi chạy in cổng loopback trống; mở địa chỉ đó rồi thực hiện năm bước trên. Các số tài khoản chỉ là chuỗi hư cấu.

```sh
kho="$PWD"
lab=$(mktemp -d)
git archive 8818b370afb62d8db5ccab556233b346a7093b6f | tar -x -C "$lab"
(cd "$lab" && PYTHONPATH="$lab" python3 "$kho/evaluation/interactive/d18-8818b37/hen_sau_khoi_phuc.py")
(cd "$lab" && python3 -m simulator.lab --port 0 --db "$lab/kiem.sqlite3")
```

Đã kiểm cả **22/22 băm EXP-017** và chạy lại **106/106 kiểm thử**. Hai phép EXP-005 cần đọc fixture lịch sử bằng Git. Khi chỉ chạy trên thư mục giải nén không có Git, hai phép đó báo lỗi thiếu kho. Gắn lịch sử Git cho cùng bản giải nén cho kết quả 106 đạt.

```sh
(cd "$lab" && sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256)
(cd "$lab" && GIT_DIR="$kho/.git" GIT_WORK_TREE="$lab" python3 -m unittest \
    simulator.lab.test_lab experiments.integrated.test_integrated experiments.exp017.test_exp017 \
    experiments.exp001.test_exp001 experiments.exp003.test_exp003 experiments.exp005.test_exp005)
```

**Phạm vi chưa kiểm.** Chưa thử trình duyệt khác, phiên kéo dài nhiều giờ, mất điện giữa giao dịch, người thật đọc thẻ hoặc chất lượng phát hiện trên hội thoại mới. Phép kiểm đồng hồ dùng hai giá trị thời gian kiểm soát; nó tái hiện lỗi ghi nguồn mốc, không đo độ trễ thực tế. Bản sửa sau `8818b37` cần được tái kiểm độc lập trước bàn giao.
