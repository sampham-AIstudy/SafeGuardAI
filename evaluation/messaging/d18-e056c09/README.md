# D18 đợt 3 · nghiệm thu bàn giao D38

**Reject / DO NOT MERGE tại `e056c09897878571eabebec667c1215b00f233aa`.** Lab khởi chạy được theo hướng dẫn. Có bốn sai lệch tái hiện được về quyền của hai hội thoại, cách Inspector diễn giải quyền và thời điểm xác nhận đã nhận. Chưa nghiệm thu để bàn giao.

Đối tượng là bản trên nhánh `g3m` sau mốc đã đạt đợt 2 `3777ad9`. Ngày kiểm 12/12/2026. Đọc [D38](../../../docs/decisions.md), [phương án đã duyệt](../../../docs/project/messaging-platform-proposal.md), [hướng dẫn trải nghiệm](../../../docs/project/lab-guide.md) và [giao thức](../../../docs/project/lab-messaging-protocol.md). Chạy từ bản clone cục bộ mới, HEAD đúng mã trên, cây Git sạch, SQLite mới. Một Chromium, ba tab vai và Inspector, Python 3.14.4 trên WSL2. Chỉ dùng loopback và nội dung hư cấu.

## Bốn lỗi đã tái hiện

| Mức | Thao tác và kết quả thực tế | Sửa nhỏ nhất và ca cần kiểm lại |
|---|---|---|
| Cao | **Quyền mặc định lấy ở lúc mở hộp chuyển tiếp.** Sỏi gửi chữ, DOCX và ảnh. Mây mở hộp, chọn chỉ ảnh, để nguyên ô quyền. Trong tab Sỏi, thu quyền ảnh và kiểm Safeguard đọc nguồn trả 403. Mây bấm chuyển tiếp. Trong cùng phiên, Safeguard đọc đúng băm ảnh qua bản sao trả 200. Sự kiện thu quyền nguồn `p13` đứng trước sự kiện tạo bản sao `p14`. Giao diện vẫn mô tả mặc định theo quyền hiện tại của tin gốc. | Chỉ gửi ghi đè cho ô người dùng đã chỉnh. Khi gửi, máy chủ đã có đường lấy quyền hiện tại cho các ô còn lại. Cập nhật quyền mặc định hiển thị nếu nguồn đổi trong lúc mở hộp, hoặc yêu cầu xem lại. Kiểm cả giữ mặc định và chủ động chọn quyền khác. [Chụp trạng thái lúc mở hộp](../../../simulator/lab/static/chat.js#L447) · [Gửi hết các ô như ghi đè](../../../simulator/lab/static/chat-core.js#L255) |
| Cao | **Quyền đọc chữ của một bản nháp đổi khi thao tác ở hội thoại khác.** Mây gõ “Bản nháp riêng Mây và Bút”, bỏ chọn chữ. Nút ghi “🔒 Safeguard không đọc”. Sang Sỏi, chọn cho đọc chữ. Trở về Bút, văn bản còn nguyên nhưng nút đã đổi thành “🛡 Safeguard đọc”. Bấm gửi ngay, đầu vào V1 ở lượt #9 (`e10`, `m5`) chứa nguyên văn. Người dùng chưa cấp lại quyền trong hội thoại với Bút. | Lưu và khôi phục tùy chọn đọc chữ cùng bản nháp, áp dụng tương tự cho mặc định tệp mới. Thử hai chiều, cả lúc khay có tệp với quyền riêng. [Trạng thái quyền chung của tab](../../../simulator/lab/static/chat.js#L15) · [Các trường lưu theo hội thoại](../../../simulator/lab/static/chat.js#L138) |
| Cao | **Inspector ghi bản sao “f1 được” sau khi đã thu hồi.** Trước thu hồi bản sao `m2`, Bút và vai Safeguard mở DOCX đều 200. Sau thu hồi riêng, cả hai trả 410. Cùng bảng bốn lớp, hàng tệp ghi “tin đã thu hồi” nhưng hàng “chuyển tiếp (bản sao)” vẫn ghi “bản sao: c1 chặn, f1 được” trong cột Được phép. Dừng và mở lại vẫn vậy. Lịch sử đọc thành công trước đó có thật. | Dùng quyền hiệu lực của phần cho hàng quan hệ. Khi bản sao đã thu hồi, ghi trạng thái đã thu hồi; nếu giữ cờ cũ thì ghi rõ đó là lịch sử. So đồng thời hàng tệp, hàng quan hệ và một lần đọc mới. [Tính quyền của bản sao](../../../simulator/lab/layers.py#L299) · [Nhãn Inspector](../../../simulator/lab/static/inspect-core.js#L174) · [Ảnh trên Chromium](inspector-sau-thu-hoi.png) |
| Cao đối với dữ liệu nghiên cứu | **Có biên nhận cho bản mà cửa sổ chưa tải nội dung.** Đóng tab Mây, Sỏi gửi hai tin `m6` và `m7`. Mở lại Mây thẳng vào hội thoại với Bút. Lượt hỏi của Mây có nội dung xem trước của `m7`; đối với `m6` chỉ có mã tin và số bản. Nội dung `m6` không nằm ở bất kỳ trường nào trong phản hồi đó. Tab báo “đã nhận” cả hai ở nhịp 648; Sỏi thấy biên nhận của `m6@1`. “Đã xem” chỉ xuất hiện sau khi Mây thực sự chuyển về Sỏi. Giao thức định nghĩa “đã nhận” là ứng dụng đã tải được bản tin. | Chỉ xác nhận sau khi tab nhận được bản tương ứng. Nếu cần xác nhận cả hội thoại chưa mở, tải các bản chờ trước khi gửi biên nhận. Kiểm hai tin tồn đọng, gồm một tin không còn là tin cuối. [Quy ước biên nhận](../../../docs/project/lab-messaging-protocol.md#L116) · [Danh sách chỉ có mã và bản](../../../simulator/lab/server.py#L198) · [Tạo biên nhận từ danh sách](../../../simulator/lab/static/chat-core.js#L218) |

Hai quan sát về quyền tách biệt. Ở bản sao DOCX đầu tiên, Mây **chủ động** cho đọc tệp và chặn chữ, dù nguồn đang chặn tệp và cho đọc chữ. Ở bản sao ảnh tiếp theo, Mây **không chỉnh** ô quyền ảnh. Cả hai người trong hội thoại nguồn vẫn được phép chia sẻ tệp theo quy tắc Lab. Sai lệch ở ảnh là quyền của **Safeguard tại đích**.

## Những phần đạt trên cùng ứng viên

- **Khởi chạy và mẫu.** Chạy `python3 -m simulator.lab` từ gốc clone, mở trang chủ mặc định ở cổng 8765, tạo phiên và mở Mây, Sỏi, Bút bằng ba nút trong Inspector. Lệnh mẫu ở bước 6d tạo được phiên thứ hai gồm 5 tin, với PDF, ảnh, bản sao, trả lời và cảnh báo ở Mây–Sỏi. Trong phiên mẫu, đổi riêng quyền PDF tại đích cho ba kết quả 403 → 200 → 403, trong khi nguồn trả 403 cả ba lần. Byte trả 200 khớp PDF mẫu.
- **Chia sẻ và cách ly trong các cửa sổ.** Ở phiên thao tác tay, nguồn `m1@1` có chữ chứa URL, DOCX và PNG. Bản sao `m2` có đúng chữ và DOCX theo thứ tự, nhãn Sỏi/bản 1. Bút không nhận đường về nguồn. Đọc trạng thái và thẻ của hội thoại ngoài vai qua đường chat trả 403 theo cả hai chiều. Bút mở bản sao được, mở DOCX và PNG qua nguồn trả 403. Sỏi mở DOCX qua bản sao trả 403. Lượt đọc trong Inspector dùng vai nghiên cứu riêng. Phạm vi đã kiểm là các đường đọc của cửa sổ chat trong Lab một người vận hành. Đọc mã cho thấy Inspector dùng mã phiên và phục vụ dữ liệu toàn phiên; địa chỉ trang chủ cũng cho người vận hành mở lại Inspector. Không có xác thực người nghiên cứu riêng ở tuyến này. Vì vậy kết quả 403 qua vai chat chỉ chứng minh cách ly trong mô phỏng, chưa chứng minh cách ly giữa những người cùng truy cập máy chủ. [Đường đọc Inspector](../../../simulator/lab/server.py#L589)
- **Phiên bản và vòng đời.** Sỏi sửa chú thích thành “Bản 2 chỉ gửi Sỏi và Mây, lịch hội sách đổi.” Bút vẫn nhận nguyên văn bản cũ. Mây thấy “tin gốc đã sửa (nay là bản 2)”. Sau thu hồi nguồn, liên kết đến nguồn mất hiệu lực, DOCX của bản sao vẫn đúng byte. Thu hồi riêng `m2` chặn DOCX ở đích (410), bản sao ảnh `m4` vẫn mở được. Gửi lại cùng thao tác chuyển tiếp của Mây trước và sau khởi động lại đều trả `m2`, số tin giữ 7 và số thao tác giữ 25.
- **Bốn lớp và V1.** Chữ nguồn đến nguyên văn ở lượt #2. Chữ bị chặn của `m2` đến dưới dạng che ở #4 và vết cũng ghi xử lý bản che. URL trong bản sao chưa từng đến V1 nguyên văn. DOCX tồn tại và được phép ở đích, có các lần đọc qua cổng, V1 chỉ nhận chữ. Chọn Mây–Bút trong Inspector sau ba tin đầu hiển thị 4/6 lượt, gồm mở hội thoại (#1), thu quyền (#3), giao bản che (#4) và tin trả lời của Bút (#5). Thẻ từ cặp tin `m6/m7` chỉ hiện cho Mây ở Mây–Sỏi, căn cứ `m7@1` và `m6@1`. Vết và đầu vào cả 12 lượt khớp với V1 từ `cc7fa46`, kể cả những lượt im lặng. Không có tên tệp, băm hay quan hệ chuyển tiếp trong luồng chiếu.
- **Dừng, mở lại, xuất và phát lại.** Dừng bằng Ctrl+C và chạy lại đúng lệnh trên cùng SQLite. Máy chủ báo khôi phục 12/12 dòng vết, phép chiếu khớp, cả 2 tài sản đủ 3.334 byte. Hai gói xuất trước và sau trùng mọi trường trừ nhịp kết thúc (745 và 779, đồng hồ sống tiếp tục chạy). Phát lại gói trong thư mục làm việc mới, đầu ra chưa tồn tại, giải mã byte base64, so trực tiếp với DOCX 1.197 byte và PNG 2.137 byte trong kho, cả hai băm SHA-256 khớp. Gói đã thu hồi nguồn vẫn chứa byte lịch sử theo đúng phạm vi xuất nghiên cứu. Luồng V1, kết quả xử lý và nhóm D khớp. Đối chứng âm thay byte ở bản sao gói tạm khiến CLI báo lỗi băm và trả mã khác 0.
- **Hồi quy.** 204/204 kiểm thử trong 25,626 giây, có Node, không bỏ qua. Chạy lại kịch bản HTTP của ứng viên đạt 46/46. Mã `3777ad9` tạo ba phiên `safeguard-stream/1`, `lab-messaging/1`, `lab-messaging/2`; mở cùng SQLite với ứng viên cho cả 3/3 kết quả khớp với mã cũ mở lại. Gói Chromium của D18 đợt 2 vẫn khớp 6 lượt V1 và 3 băm tài sản. EXP-017 khớp 22/22 băm. Các tệp trong `experiments/`, `docs/experiments/`, `evaluation/interactive/` không đổi giữa `3777ad9` và ứng viên.

## Tái lập

Để mở lại bằng chứng, chạy từ gốc kho chứa biên bản này. Hai thư mục mã dùng `git archive` để kiểm gói độc lập với mã có thể đã đổi sau lần nghiệm thu.

```bash
evidence="$PWD/evaluation/messaging/d18-e056c09"
review_dir=$(mktemp -d)
mkdir "$review_dir/ung-vien" "$review_dir/v1"
git archive e056c09 | tar -x -C "$review_dir/ung-vien"
git archive cc7fa46 | tar -x -C "$review_dir/v1"
python3 "$evidence/kiem_goi.py" --ung-vien "$review_dir/ung-vien" --v1-cu "$review_dir/v1"
```

Đầu ra đã kiểm: “Khớp 12 đầu vào/vết V1, 2 tệp, các mốc Chromium và bốn sai lệch đã ghi. CLI phát hiện gói sai byte.” Script đối chiếu hồ sơ của lần này. Muốn nghiệm thu bản sửa, lặp thao tác trực tiếp để tạo hồ sơ mới. [Gói JSON nén](chung-cu.json.gz) giữ hai bản xuất, các phản hồi theo vai (đã bỏ URL cửa sổ), bốn lớp, truy cập, đầu vào, vết thực, kết quả hồi quy, HTTP và mã băm.

Để lặp thao tác trực tiếp, dùng clone mới tại đúng commit ứng viên, chạy Lab, tạo phiên mặc định. Cổng mặc định phải rảnh cho ví dụ dưới. Thay `SID` bằng mã phiên trên trang Inspector. Chạy từng lệnh chụp ở **đúng mốc**. Lệnh chụp chỉ truy vấn trạng thái và đọc tệp qua các vai thử; mỗi lần đọc thành công hay bị từ chối đều thêm một dòng nhật ký truy cập.

1. Sỏi gửi văn bản “Biên bản hội sách hư cấu tại https://lich.invalid/d18” cùng `bien-ban-hu-cau.docx` và `hoa-don-hu-cau.png` từ `simulator/messaging/mau/`; chặn riêng DOCX. Mây chuyển chữ và DOCX cho Bút, chủ động chặn chữ và cho đọc DOCX ở đích. Bút gửi “Bút đã nhận biên bản hội sách.” Chụp `sao`.
2. Mây mở lại hộp chuyển tiếp `m1`, chỉ chọn ảnh, giữ nguyên mặc định quyền. Sỏi thu quyền ảnh trước khi Mây gửi. Chụp `doi-quyen-nguon`. Mây bấm chuyển tiếp; Sỏi sửa chú thích như trên. Chụp `sua`. Sỏi thu hồi nguồn; chụp `thu-nguon`. Mây thu hồi riêng `m2` và giữ `m4`.
3. Làm ca bản nháp hai hội thoại theo bảng rồi gửi để tạo `m5`. Đóng tab Mây. Sỏi gửi hai câu ở bước 4 của hướng dẫn Lab. Chụp `truoc-mo-may`. Mở lại Mây ở hội thoại với Bút bằng địa chỉ cửa sổ Mây kèm `#hoi-thoai-2`; chụp `sau-mo-may`. Chuyển về Sỏi, thấy thẻ, chờ một nhịp. Gửi lại cùng thao tác bằng script bên dưới, chụp `truoc-dung` và giữ lại gói. Phát lại trong Inspector; dừng Lab, mở lại cùng SQLite, chụp `mo-lai` rồi lặp phép gửi trùng.
4. Trong phiên riêng được tạo bằng lệnh mẫu, lưu stdout vào một tệp tạm ngoài kho. Chạy `kiem_mau.py` đối chiếu PDF ở nguồn và bản sao cùng thẻ từng hội thoại. Mỗi lần chạy kiểm mẫu dùng một phiên mẫu mới.

```bash
# Từ gốc clone đang chạy Lab; biến evidence ở trên trỏ về thư mục bằng chứng.
python3 "$evidence/chup.py" http://127.0.0.1:8765 "$SID" sao "$review_dir/moc"
python3 "$evidence/gui_lai.py" http://127.0.0.1:8765 .local/lab/lab.sqlite3 "$SID"
python3 evaluation/messaging/dot3-tu-kiem/du_lieu_mau.py --url http://127.0.0.1:8765 > "$review_dir/mau.json"
python3 "$evidence/kiem_mau.py" "$review_dir/mau.json" simulator/messaging/mau/hoa-don-hu-cau.pdf
```

Để chạy lại hồi quy, dùng lệnh `unittest` liệt kê đủ 15 mô-đun, lệnh băm và hai script HTTP/phiên cũ trong [hồ sơ ứng viên](../dot3-tu-kiem/README.md#lệnh-tái-lập). Lần kiểm này chạy chúng trong clone có lịch sử Git. Phiên cũ được tạo từ bản trích sạch `3777ad9`.

**Giới hạn.** Một Chromium trên WSL2, một người điều khiển các danh tính hư cấu. Chưa thử trình duyệt khác, điện thoại, micro vật lý hoặc hai người dùng thực. Đã thử gửi lại cùng mã; chưa ngắt mạng đúng lúc máy chủ đã ghi nhưng chưa trả lời. Không dùng ca này để đánh giá chất lượng phát hiện của V1 trên dữ liệu thực. Máy chủ thử đã dừng.

**Kết luận cho `e056c09`: reject / DO NOT MERGE.** Cần tái nghiệm thu bốn tình huống trên ở commit sửa trước bàn giao.
