# Tái kiểm D18 của Safeguard Lab tại ab93893

**Chưa bàn giao. FIX FIRST (accept with fixes).** Còn hai lỗi trình bày có thể khiến người dùng hiểu sai một cuộc hội thoại trong Inspector. Cả hai đã tái hiện trên Chromium. Bản sửa xử lý đúng tin bị che, đồng hồ sau khôi phục và đường chính của việc chọn lượt. Ngữ nghĩa của V1 và vòng đời thẻ phía máy chủ khớp với Simulator trong cả ba phiên kiểm.

Đối tượng kiểm là `ab93893478383eaf7f4864dcb21165495fcc3d9d`. Mốc so độc lập là Simulator `a67b8a560c963d8ccc939ef0175c35b510e677da`. Đã giữ nguyên [báo cáo và dữ liệu lần trước tại bdcd406](../d18-8818b37/README.md). Các số lượt bắt đầu từ 0 như trên Inspector. Các nhịp bên dưới thuộc phiên đã lưu, thao tác bằng tay sẽ sinh nhịp khác.

## Bốn tiêu chí

| Tiêu chí | Kết quả tại bản sửa | Bằng chứng |
|---|---|---|
| Ý định, thẻ trên máy chủ và xác nhận vẽ | **Cần sửa.** Khi gỡ bị từ chối, Inspector nay ghi đúng kết quả từ chối và thẻ máy chủ giữ lại. Khi tab Bút đóng, câu “Bút vẫn thấy” vẫn gán nhầm trạng thái máy chủ cho người nhận. Cùng lỗi ở nhánh chờ áp dụng. | [Ảnh khi gỡ bị từ chối](tab-dong-tu-choi-go.png), [phép dừng ở nhịp chờ áp dụng](kiem_cho.py) |
| Đầu vào sau cổng quyền | **Đạt.** Ở lượt #3, cột Hội thoại giữ “Giấy đồng ánh tím D18”. Khung đầu vào ghi m2@1, nhịp và lý do che. Bản giao e4 và khung này đều thiếu nguyên văn và người gửi. Hai bản sửa bị che sau đó cũng thiếu hai trường này, cấp quyền mới giao lại phiên bản đã sửa. | [Ảnh Inspector](ban-che.png), [luồng, đầu vào, quyết định và lệnh](phien-moi.json) |
| Mốc gốc của lần thử lại sau mở SQLite | **Đạt.** Dùng nguyên phép kiểm ở bdcd406, cả đường chạy liên tục và đường mở lại ở giây 101 đều cho hai lần gửi cùng mốc 1.000.000.000 ns. Kiểm hồi quy cũng đạt với dữ liệu cũ có mốc sai và trường hợp thiếu mốc gốc. | [Phép kiểm đồng hồ](../d18-8818b37/hen_sau_khoi_phuc.py), lớp RetryOriginAfterRestore trong simulator/lab/test_lab.py |
| Tự chọn mới nhất và chọn thủ công | **Cần sửa khi bộ lọc rỗng.** Khi có kết quả, chọn đúng tin lành #19, hoặc #17 nếu chỉ giữ lượt có hành động. Trên bản sao phiên, chọn tay #8 rồi gửi thêm một tin từ cửa sổ Mây giữ nguyên #8. Bật lại tự chọn thì khung chuyển sang #20. Khi không còn kết quả, khung vẫn giữ chi tiết ngoài bộ lọc. | [Ảnh 0/20 lượt nhưng còn chi tiết #17](loc-rong.png) |

## Hai lỗi cần sửa trước khi bàn giao

1. **Mức vừa. Inspector khẳng định Bút thấy một thẻ chưa từng được tab vẽ.** Bút đã đóng tab sau tin m1 và trước khi có thẻ. Máy chủ tạo bản 1 ở nhịp 97 và áp bản 2 ở 145. Ở nhịp 204, Mây thu quyền đọc m4 trong lúc nền tảng không cho gỡ. Khung kết quả của lệnh #2 ghi đúng việc từ chối, kế đó ghi “Lúc đó (nhịp 204) Bút vẫn thấy” thẻ bản 2. Bút chỉ mở lại sau khi có bản 3. Trong cả phiên, bản 1 và 2 đều không có xác nhận vẽ, kể cả sau mở lại. Bút xác nhận bản 3, bản 4 và lần gỡ cuối (lệnh #3, #5, #6).
   Nguồn trạng thái là `simulator/lab/server.py:127`, nơi đọc thẻ phía máy chủ ở một nhịp. Hai nhãn ở `simulator/lab/static/inspect-core.js:66` và dòng 70 dùng giá trị ấy để mô tả người nhận. Với lệnh đang chờ áp dụng, phép kiểm có đồng hồ nhịp dừng cho thấy cùng câu “Bút vẫn thấy” ở nhịp 5 mặc dù số xác nhận vẽ là 0. **Sửa tối thiểu:** gọi đúng đây là thẻ máy chủ giữ cho Bút ở nhịp tương ứng. Nếu hiển thị tình trạng vẽ, dùng xác nhận của đúng phiên bản và thời điểm. Kiểm lại cả từ chối và đang chờ với tab đóng.
2. **Mức vừa. Bộ lọc rỗng vẫn để nguyên lượt gỡ thẻ của tin khác.** Từ cuối phiên, bật “Tự chọn lượt mới nhất” và “Chỉ lượt có ứng viên, cảnh báo hoặc lệnh”, khung chi tiết chọn lượt thu hồi #17 của m4. Bấm vào tin lành m6 ở cột Hội thoại. Danh sách hiện 0/20, có dòng “Không có lượt khớp bộ lọc”, trong khi cột bên cạnh vẫn trình bày quyết định và lệnh của m4. Người xem có thể gán hành động đó cho m6. `simulator/lab/static/inspect.js:29` giữ lựa chọn trước khi hàm tìm lượt trả về null. **Sửa tối thiểu:** xóa lựa chọn trong chế độ tự chọn khi không có kết quả và hiện trạng thái trống ở cột chi tiết. Kiểm cả thao tác bỏ lọc để quay lại lượt mới nhất.

## Simulator, quyền, lưu và phát lại

[tai_kiem.py](tai_kiem.py) dùng lại phép so ở bdcd406, trích hai cây mã bằng Git và chạy hai tiến trình độc lập. Phép so bao gồm đầu vào đã giao, lượt im lặng, quyết định, căn cứ, nội dung lệnh, kết quả nền tảng và thẻ của cả hai vai ở từng nhịp.

| Phiên | V1, lượt / lệnh | Hệ im lặng, lượt / lệnh | Nhịp đối chiếu cả hai vai |
|---|---:|---:|---:|
| Phòng vẽ | 17 / 7 | 15 / 0 | 28 |
| Phiên giao diện tại bdcd406 | 17 / 5 | 17 / 0 | 408 |
| Phiên trình duyệt mới tại ab93893 | 20 / 7 | 20 / 0 | 493 |

Trong phiên mới, cả năm lệnh được nhận đều áp dụng cho Bút, hai lệnh gỡ bị từ chối. Sau khi Bút mở lại, sửa, cấp lại quyền và thu hồi dẫn đến đúng bản thẻ tiếp theo rồi hết thẻ. Tab Mây không nhận thẻ của Bút. Kiểm HTTP xác nhận ba thao tác sai vai (đọc thẻ, sửa tin, xác nhận vẽ) đều trả 403.

Khi mở lại SQLite, dữ liệu trước/sau giống nhau cho 6 tin, 20 lượt gồm đầu vào và vết, 7 lệnh kèm mốc vẽ, 2 trạng thái màn hình, 17 bản ghi thao tác kể cả mở phiên, và danh sách 2 lượt phát lại. Phát lại cùng V1 khớp cả sáu mục của hai nhóm ngữ nghĩa và vòng đời. Hệ im lặng nhận cùng đầu vào và phát 0 lệnh. Trên bản sao SQLite, chạy thêm hai lượt phát lại giữ nguyên băm của ba bảng gốc thao_tac, vet, moc. [Số lượng, băm và kết quả đối chiếu SQLite](doi-chieu-sqlite.json)

**Toàn bộ 111 kiểm thử đạt**, có Node, không bỏ qua kiểm giao diện bằng Node. Cả 22 tệp đăng ký EXP-017 khớp SHA-256, gồm experiments/integrated/v1.py. Manifest, V1 và thư mục bằng chứng D18 cũ không có diff giữa bdcd406 và ab93893.

## Chạy lại

Từ gốc kho có lịch sử Git và commit bằng chứng này. Các lệnh sử dụng mã bản sửa trong thư mục tạm, không cần chuyển nhánh. Môi trường kiểm có Python 3.14.4 và Node 24.23.0.

```sh
kho="$PWD"
kiem="$kho/evaluation/interactive/d18-ab93893"
lab=$(mktemp -d)
git archive ab93893478383eaf7f4864dcb21165495fcc3d9d | tar -x -C "$lab"
python3 "$kiem/tai_kiem.py"
(cd "$lab" && PYTHONPATH=. python3 evaluation/interactive/d18-8818b37/hen_sau_khoi_phuc.py)
(cd "$lab" && PYTHONPATH=. python3 "$kiem/kiem_cho.py")
(cd "$lab" && sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256)
(cd "$lab" && GIT_DIR="$kho/.git" GIT_WORK_TREE="$lab" python3 -m unittest \
    simulator.lab.test_lab experiments.integrated.test_integrated experiments.exp017.test_exp017 \
    experiments.exp001.test_exp001 experiments.exp003.test_exp003 experiments.exp005.test_exp005)
(cd "$lab" && python3 -m simulator.lab --port 0 --db "$lab/kiem.sqlite3")
```

**Tái hiện qua giao diện.** Mở địa chỉ loopback mà lệnh cuối in ra. Tạo Bút và Mây, cả hai được bảo vệ, dùng V1, 500 ms/nhịp, trễ hiển thị 14 nhịp. Mở hai vai từ Inspector.

1. Bút gửi một tin lành rồi đóng hẳn tab. Mây bỏ quyền đọc, gửi “Giấy đồng ánh tím D18”, chọn lượt nhận m2 trong Inspector. So cột Hội thoại với khung đầu vào. Cho đọc lại đối với các tin sẽ gửi tiếp theo.
2. Mây gửi hai tin m3 và m4 theo [nội dung phiên](phien-moi.json), chờ lệnh tạo được áp dụng. Sửa đích m4 từ 2929 5858 thành 2929 5757, chờ bản 2 áp dụng. Tắt “Cho gỡ thẻ” rồi thu quyền đọc m4. Chọn lượt thu quyền trong Inspector khi Bút còn đóng. So phần “Kết quả thực tế” với mốc trình duyệt của lệnh cập nhật bản 2.
3. Sửa m4 thành đích 2929 5656 trong lúc bị che, cấp lại quyền, đợi bản 3 áp dụng rồi mới mở Bút. Đối chiếu bản hiện hành với các lệnh có xác nhận vẽ. Thu quyền lần nữa, cho phép gỡ, sửa m4 thành đích 2929 5555, cấp quyền, đợi Bút vẽ rồi thu hồi m4. Gửi hai tin lành mới từ hai vai và thử bộ lọc, lựa chọn thủ công theo tiêu chí trên.
4. Phát lại qua V1 rồi hệ im lặng. Dừng máy chủ, chạy lại lệnh cuối cùng với cùng tệp SQLite, mở lại phiên và hai vai. Đối chiếu bản gốc, hai kết quả phát lại, hai màn hình và xác nhận vẽ. Có thể so sáu khóa tin, dong, lenh, man_hinh, thao_tac, phat_lai của JSON từ đường dẫn /api/inspect/<id phiên>/trang_thai trước và sau khi khởi động lại.

**Giới hạn.** Chỉ dùng dữ liệu hư cấu trên máy cục bộ. Chưa kiểm trình duyệt ngoài Chromium, phiên nhiều giờ, mất điện giữa giao dịch, độ trễ trên nền tảng thật hoặc chất lượng phát hiện. Xác nhận vẽ chỉ là tín hiệu từ tab. File phiên công bố bỏ mã cửa sổ và đồng hồ thực. Phép so với Simulator đo hành vi tất định, không đo thời gian vẽ của trình duyệt. Phép kiểm chờ áp dụng dùng đồng hồ nhịp kiểm soát và phần dựng chữ của Inspector; ảnh lỗi từ chối và lọc rỗng lấy từ trang đang chạy.
