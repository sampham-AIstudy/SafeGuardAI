# Tái kiểm D18 của Safeguard Lab tại dc7d10c

**FIX FIRST (accept with fixes). Chưa bàn giao.** Hai tình huống bị trả lại ở lần trước đã đạt. Còn một lỗi mức vừa trong bảng “Thẻ máy chủ giữ cho từng người theo thời điểm”. Khi một lệnh đang chờ áp dụng, bảng lấy thẻ hiện tại để điền cho một nhịp tương lai. Người dùng đọc cùng một hàng ở hai thời điểm sẽ thấy hai kết quả khác nhau.

Đối tượng kiểm là `dc7d10c227086d00ce1b25228f24677e531fdcef`, cha `3e27d16`. Phép so ngữ nghĩa dùng Simulator tại `a67b8a560c963d8ccc939ef0175c35b510e677da`. [Báo cáo lần trước](../d18-ab93893/README.md)

## Lỗi còn chặn, tái hiện trên Chromium

Trong lượt #5, Mây sửa đích chuyển tiền từ 29295858 thành 29295757. Tab Bút đã đóng. Máy chủ nhận lệnh cập nhật #1 ở nhịp 7, hẹn áp dụng ở nhịp 10. Ô “Kết quả thực tế” ghi đúng trạng thái chờ, thẻ bản 1 do lệnh #0 tạo và việc tab chưa xác nhận bản 1. Bảng thời điểm ngay bên dưới lại có các giá trị sau.

| Lúc đọc cùng lượt #5 | Hàng “Nhịp 10 (khi lệnh hiện)” cho Bút | Bằng chứng Chromium |
|---|---|---|
| Vừa xử lý xong nhịp 7 | Đích 29295858, lệnh #0, chưa có xác nhận vẽ. Nhịp 10 còn ở tương lai. | [Ảnh trước áp dụng](nhip-10-truoc-ap-dung.png) |
| Đã xử lý xong nhịp 12 | Đích 29295757, lệnh #1, chưa có xác nhận vẽ. Đây mới là kết quả đã ghi tại nhịp 10. | [Ảnh sau áp dụng](nhip-10-sau-ap-dung.png) |

**Nguyên nhân và sửa tối thiểu.** Ở `simulator/lab/static/inspect.js:341`, trang thêm hàng “khi lệnh hiện” ngay khi nền tảng nhận lệnh. Hàm `screenAt` ở dòng 317 chỉ xét các lệnh đã tới nhịp áp dụng, nên trả về thẻ cũ cho nhịp tương lai. Chỉ thêm hàng kết quả đó sau khi nhịp đã xử lý. Trong lúc chờ, ô kết quả hiện có đã cho biết lịch áp dụng. Kiểm hồi quy nên đọc cùng lượt trước và sau nhịp 10, yêu cầu bảng chỉ gắn thẻ với nhịp đã quan sát. Lỗi này nằm ở phần trình bày. Nhật ký máy chủ và Simulator đều ghi đúng bản 2 khi đến nhịp 10.

## Hai lỗi cũ và các tiêu chí bàn giao

| Tiêu chí | Kết quả kiểm độc lập |
|---|---|
| Tab đóng, lệnh chờ và từ chối | **Đạt ở ô kết quả lệnh.** Khi #1 chờ, Inspector ghi thẻ bản 1 ứng với #0, tab chưa xác nhận. Khi lệnh gỡ #2 bị từ chối ở nhịp 12, Inspector ghi máy chủ giữ bản 2 ứng với #1, chưa có xác nhận vẽ. [Mốc từ máy chủ](moc.json) |
| Mở lại tab bằng một phiên bản khác | **Đạt.** Trong khi tab đóng, máy chủ áp bản 3 rồi từ chối gỡ ở nhịp 18. Mở lại Bút thấy thẻ bản 3, đích 29295656 và căn cứ m3@3, m2@1. Chỉ #3 có mốc trình duyệt. Ô từ chối lần hai ghi tab chỉ báo vẽ **sau** thời điểm từ chối. Ô từ chối lần đầu vẫn ghi bản 2 chưa có xác nhận. |
| Bộ lọc rỗng, đổi lọc và khôi phục lựa chọn | **Đạt.** Tự chọn ở #12 (13/13), bật lọc có hành động thì về #11 (6/13), chọn thêm tin lành m4 thì 0/13 và cột chi tiết trống, bỏ lọc tin thì về #11. Chọn tay #7, lọc riêng m4 thì 1/13 và cột chi tiết báo lượt đã chọn ngoài bộ lọc. Bật thêm lọc hành động thì 0/13 và báo trống, bỏ lọc tin thì #7 hiện lại. [Ảnh khi lọc rỗng](loc-rong.png) |
| Quyền và đầu vào | **Đạt.** Ở lượt #2, giao diện chỉ hiện m1@1, nhịp và lý do che trong khung đầu vào. Nguyên văn và người gửi có ở cột Hội thoại. Hai bản giao bị che đều thiếu nội dung và người gửi. Bản m3@3 được giao lại khi cấp quyền. Kiểm HTTP trả 403 cho truy vấn thẻ, sửa tin và xác nhận vẽ sai vai. |
| Khôi phục SQLite và phát lại | **Đạt.** Đã bấm phát lại V1 và hệ im lặng trên Chromium. Sáu mục ngữ nghĩa và vòng đời đều khớp khi phát lại V1. Hệ im lặng nhận cùng 13 lượt, phát 0 lệnh. Dừng tiến trình rồi mở lại cùng SQLite giữ nguyên vai, 4 tin, 13 lượt, 5 lệnh kèm mốc, màn hình hai vai, thao tác và danh sách hai lượt phát lại. Ba bảng gốc có cùng băm trước/sau khởi động lại. Phép đồng hồ cũ cũng giữ đúng mốc 1 giây qua lần thử lại sau khôi phục ở giây 101. [Kết quả và băm SQLite](mo-lai.json) |
| V1 và EXP-017 | **Đạt.** Cả 113 kiểm thử chạy đạt, không bỏ qua. Cả 22 băm đăng ký khớp, gồm mã V1. Giữa 3e27d16 và dc7d10c, lịch sử bằng chứng, tệp đăng ký, mã V1, bộ máy Lab và phần lưu SQLite không đổi. |

[Chương trình đối chiếu](doi_chieu.py) trích hai cây Git riêng. Nó kiểm đầu vào, vết gồm cả lượt im lặng, lệnh và thẻ của cả hai vai ở mọi nhịp. Ba phiên giao diện có đối chiếu thêm vết và lệnh đã ghi từ phiên thực. Tất cả các phép so sau đều khớp.

| Luồng dùng để so | V1, lượt / lệnh | Hệ im lặng, lượt / lệnh | Số nhịp so cho cả hai vai |
|---|---:|---:|---:|
| Phòng vẽ | 17 / 7 | 15 / 0 | 28 |
| Phiên giao diện từ bdcd406 | 17 / 5 | 17 / 0 | 408 |
| Phiên giao diện từ 3e27d16 | 20 / 7 | 20 / 0 | 493 |
| [Phiên kiểm lần này](phien.json) | 13 / 5 | 13 / 0 | 20 |

## Tái lập

Từ gốc kho có lịch sử Git, Python và Node. Lệnh cuối in địa chỉ cục bộ. Nó phục vụ nguyên trang và API của bản sửa. [Chương trình kiểm](phien_kiem.py) dùng các thao tác nhắn tin của Lab để tạo diễn biến cố định và chỉ tiến đồng hồ khi người thử nhấn Enter. Xác nhận vẽ do chính tab người nhận gửi.

```sh
kho="$PWD"
kiem="$kho/evaluation/interactive/d18-dc7d10c"
lab=$(mktemp -d)
git archive dc7d10c227086d00ce1b25228f24677e531fdcef | tar -x -C "$lab"
python3 "$kiem/doi_chieu.py"
(cd "$lab" && sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256)
(cd "$lab" && PYTHONPATH=. python3 evaluation/interactive/d18-8818b37/hen_sau_khoi_phuc.py)
(cd "$lab" && GIT_DIR="$kho/.git" GIT_WORK_TREE="$lab" python3 -m unittest \
    simulator.lab.test_lab experiments.integrated.test_integrated experiments.exp017.test_exp017 \
    experiments.exp001.test_exp001 experiments.exp003.test_exp003 experiments.exp005.test_exp005)
(cd "$lab" && PYTHONPATH=. python3 "$kiem/phien_kiem.py" "$lab/kiem.sqlite3")
```

1. Mở địa chỉ Inspector bằng Chromium. Bấm mở cửa sổ Bút rồi đóng hẳn tab đó trước khi nhấn Enter lần đầu.
2. Ở điểm dừng nhịp mở 8, để Inspector chọn #5. Đọc ô kết quả, kéo xuống bảng và lưu hàng “Nhịp 10”. Nhấn Enter. Đọc lệnh gỡ bị từ chối ở #7, sau đó bấm lại #5 và đối chiếu cùng hàng “Nhịp 10”.
3. Nhấn Enter tới điểm dừng nhịp mở 19. Bật tự chọn, đọc #11 trước khi mở tab Bút. Mở Bút từ Inspector, đối chiếu bản 3 ở tab với #11 (xác nhận đến sau) và #7 (vẫn chưa xác nhận bản 2). Trong JSON của Inspector, so mốc trinh_duyet của lệnh tạo ra thẻ với mốc nhan của lệnh bị từ chối. [Bốn ảnh chụp trạng thái API đã lược dữ liệu](moc.json)
4. Nhấn Enter để có tin lành m4. Làm các thao tác lọc ở bảng tiêu chí. Bấm “Phát lại & kiểm tương đương” một lần cho mỗi hệ. Nhấn Enter để dừng máy chủ. Chạy lại cùng lệnh cuối, cùng tệp SQLite, mở địa chỉ mới và so dữ liệu phiên. Các băm trong mo-lai.json dùng SHA-256 của JSON sắp khóa, UTF-8, dấu phân cách phẩy và hai chấm không kèm khoảng trắng. Băm của lần chạy khác có thể khác do mốc đồng hồ thực.

**Giới hạn.** Kiểm cục bộ trên Chromium, dùng danh tính và dữ liệu hư cấu. Các bước nhắn, sửa và đổi quyền của phiên mới được lập lịch bằng chương trình kiểm. Đóng/mở tab, đọc thẻ, chọn lượt, đổi bộ lọc và phát lại đi qua giao diện thật. Chưa kiểm trình duyệt khác, phiên nhiều giờ, mất điện giữa giao dịch, độ trễ thực hay chất lượng phát hiện. Xác nhận vẽ chỉ chứng minh tab báo đã vẽ.
