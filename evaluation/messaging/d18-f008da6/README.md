# D18 · nghiệm thu đợt 3 và bàn giao theo D38

**Accept / OK TO MERGE tại `f008da627f9c2fb7f5da4b8f32e7fd645ea04b37`.** Inspector báo đúng chú thích nào còn ở bản nguồn hiện hành và Safeguard được đọc gì. Bản sao giữ nội dung, quyền và lịch sử riêng. Đủ điều kiện bàn giao cả ba đợt để dùng trong Lab cục bộ với dữ liệu hư cấu. Không còn lỗi đã xác nhận cần sửa trước bàn giao trong phạm vi D38.

Kiểm ngày 12/12/2026 từ clone cục bộ sạch đúng commit, SQLite mới, qua trang chủ mặc định. So với `7ca12d7`, chỉ hai tệp mã chạy thay đổi, đều thuộc Inspector. Một tệp dựng quan hệ giữa nguồn và bản sao, tệp kia hiển thị quan hệ. `f008da6` bổ sung tài liệu và hồ sơ tự kiểm sau phần sửa `f9f93ad`. [Mã dựng bốn lớp](../../../simulator/lab/layers.py#L281) · [Mã hiển thị](../../../simulator/lab/static/inspect-core.js#L181) · [Quyết định D38](../../../docs/decisions.md#d38-triển-khai-ba-đợt-mở-rộng-messaging-platform-và-nghiệm-thu-độc-lập-sau-từng-đợt)

## Cách dùng đã xác nhận

Từ gốc kho chạy lệnh sau. Mở địa chỉ mà chương trình in ra, mặc định là http://127.0.0.1:8765/.

```bash
python3 -m simulator.lab
```

Để có sẵn đoạn chat và tệp mẫu, chạy lệnh dưới ở cửa sổ dòng lệnh thứ hai. Từ trang chủ mở Inspector của phiên mẫu, rồi dùng ba nút “Mở cửa sổ” để vào vai Mây, Sỏi và Bút. Mây chuyển được giữa hai hội thoại. “Bốn lớp chi tiết” cho xem thông tin tồn tại, quyền, dữ liệu thực nhận và kết quả xử lý. Dừng Lab bằng Ctrl+C rồi chạy lại cùng lệnh, cùng thư mục để mở phiên đã lưu. [Hướng dẫn sử dụng](../../../docs/project/lab-guide.md)

```bash
python3 evaluation/messaging/dot3-tu-kiem/du_lieu_mau.py --url http://127.0.0.1:8765
```

## Vòng đời chú thích kiểm trên Chromium

Lệnh mẫu tạo `m2@1` của Sỏi gồm chú thích, PDF và ảnh. Bản sao `m4@1` của Mây gửi Bút chỉ có chú thích và PDF. Mở ba cửa sổ qua Inspector. Từ menu ⋯ của bản sao, Mây cho Safeguard đọc riêng PDF. Từ menu ⋯ của tin nguồn, Sỏi thực hiện các bước dưới. Ở mỗi mốc lấy trạng thái hai cửa sổ, hàng nguồn, hàng bản sao và đầu vào/vết của chính phiên. Đối chiếu với sự kiện trong gói xuất. [Mười mốc quan sát](phien.json.gz)

| Mốc | Tin nguồn trong cửa sổ Sỏi | Quyền chữ nguồn ghi ở hàng bản sao |
|---|---|---|
| 01 | Bản 1 có chú thích gốc | Được, cùng nội dung |
| 02 | Sỏi bỏ chú thích, bản 2 chỉ còn PDF và ảnh | Không còn trong bản 2 |
| 03 | Bản 3 thêm “Phiếu hội sách hư cấu, đã dời sang chiều.” | Được, nội dung khác bản sao |
| 04 | Sỏi bỏ chọn quyền chữ của bản 3 | Chặn, nội dung khác bản sao |
| 05 và 06 | Bỏ chú thích lần hai tạo bản 4. Dừng, chạy lại và mở phiên từ trang chủ | Không còn trong bản 4 ở cả hai mốc |
| 06b | Bản 5 thêm “Ghi chú hư cấu lần cuối: hẹn ngày mai.” khi cờ chữ nguồn còn bị chặn | Chặn, nội dung khác bản sao |
| 06c | Sỏi cấp lại quyền chữ của bản 5 | Được, nội dung khác bản sao |
| 07 và 08 | Sỏi thu hồi nguồn. Dừng và mở lại lần hai | Nguồn không còn phần nào được giao ở cả hai mốc |

Cả mười mốc đều khớp hàng phần nguồn. Bút luôn thấy bản 1 với chú thích “Hóa đơn tiền điện tháng này đây chị.”, nhãn Sỏi và đúng PDF. Sau khi Mây cấp riêng quyền PDF ở đích, Safeguard đọc PDF qua nguồn trả 403 và qua bản sao trả 200. Sau thu hồi nguồn, hai đường đọc lần lượt trả 410 và 200 với cùng băm PDF ở đích. [Ảnh Inspector tại bản 3](nguon-ban-3.png)

Lịch sử V1 cũng phân biệt các phiên bản. Lượt 5 nhận và xử lý đúng chữ gốc của bản sao ở Mây–Bút. Chú thích nguồn bản 5 khi còn bị chặn đến lượt 12 dưới dạng che. Chỉ sau cấp lại, lượt 14 nhận nguyên văn phần chữ đó ở Mây–Sỏi. Cả hai lượt cùng mã sự kiện V1 nhưng có nhịp giao khác nhau. Hàng nguồn liệt kê đúng từng lượt, còn hàng bản sao vẫn chỉ có lượt 5. PDF có trong kho và mở được qua quyền ở đích. Vết V1 không có xử lý byte PDF.

## Bảo toàn và điều kiện bàn giao

- **Hai đợt trước.** Đợt 1 đã đạt tại `2aef998`, đợt 2 tại `3777ad9`. Các sửa đổi sau biên bản `7ca12d7` không đổi máy chủ chat, lưu trữ, giao thức, phép chiếu, V1 hay trình phát lại. Bốn ca Chromium đã đạt ở `79c3da5` tiếp tục áp dụng cho đường gửi, quyền bản nháp và biên nhận. Phần Inspector thay đổi được kiểm trực tiếp ở trên. Cả bộ hồi quy của ba đợt được chạy lại. [Đợt 1](../d18-2aef998/README.md) · [Đợt 2](../d18-3777ad9/README.md) · [Bốn ca đợt 3](../d18-79c3da5/README.md)
- **Khởi động lại và phát lại phiên mới.** Hai lần mở lại dựng đúng 12/12 rồi 16/16 dòng vết. Cả hai đều tìm đủ hai tệp, tổng 2.854 byte. Hai bản xuất trước và sau lần mở lại cuối trùng mọi trường ngoài nhịp kết thúc. Phát lại qua Inspector khớp 30 sự kiện nền tảng, các biên nhận, quan hệ, lệnh và trạng thái cảnh báo. Chạy CLI trong thư mục rỗng, so byte PDF/PNG với mẫu trong kho, so từng đầu vào, vết và quyết định của cả 16 lượt với V1 tại `cc7fa46`. Khi so với vết trực tiếp, loại số đo thời gian/tài nguyên như phép kiểm trước. So hai vết phát lại nguyên vẹn.
- **Hồi quy.** 213/213 kiểm thử của 17 mô-đun trong 29,542 giây, không bỏ qua. Kiểm JavaScript bằng Node đạt. 46/46 ca HTTP đạt, gồm cấp quyền riêng, chuyển nội dung hỗn hợp, gửi lặp, sửa/thu hồi độc lập và cách ly qua các đường đọc của vai chat. Ba định dạng phiên do `3777ad9` tạo mở lại khớp 3/3. Cả 22/22 băm EXP-017 khớp. Chạy lại bộ đối chiếu của hai hồ sơ `79c3da5` và `e056c09` bằng mã ứng viên, khớp lần lượt 17 và 12 lượt V1 cùng tệp của từng gói. Việc đọc lại gói cũ chỉ kiểm tương thích. Phiên Chromium mới là căn cứ xác nhận lỗi Inspector đã sửa.
- **Giới hạn.** Một người dùng một Chromium trên WSL2, ba danh tính hư cấu. Không lặp bằng tay mọi thao tác của hai đợt trước. Chưa thử trình duyệt khác, điện thoại, micro vật lý, mất mạng sau khi máy chủ ghi nhưng chưa trả lời, hay xác thực/cách ly giữa những người cùng truy cập máy chủ. D18 lần này không đo chất lượng phát hiện trên dữ liệu thật. Máy chủ thử đã dừng.

## Tái lập kiểm chứng

Chạy từ gốc kho chứa biên bản. [Chương trình đối chiếu](kiem_phien.py) đọc gói bằng chứng, đối chiếu hai cửa sổ với hai hàng Inspector qua mười mốc, giải mã hai tệp và phát lại bằng mã chỉ định.

```bash
review_dir=$(mktemp -d)
mkdir "$review_dir/lab" "$review_dir/v1"
git archive f008da6 | tar -x -C "$review_dir/lab"
git archive cc7fa46 | tar -x -C "$review_dir/v1"
python3 evaluation/messaging/d18-f008da6/kiem_phien.py "$review_dir/lab" "$review_dir/v1"
```

Đầu ra đã xác nhận: “Khớp 10 mốc, 16 lượt V1, hai tệp và kết quả phát lại.” Để lặp trực tiếp dùng hai lệnh khởi chạy ở trên, mục “Sửa chú thích” để bỏ chữ, “Thêm chú thích” để thêm lại và ô “chữ” trong menu của Sỏi để đổi quyền. Mở lại “Bốn lớp chi tiết” của từng tin sau mỗi bước. Các lệnh chạy bộ hồi quy đầy đủ, băm và kiểm phiên cũ nằm trong [hướng dẫn Lab](../../../docs/project/lab-guide.md) và [hồ sơ bản sửa](../d18-79c3da5-sua/README.md).

**Kết luận D18 cho `f008da6`: accept / OK TO MERGE.**
