# Sessions: môi trường mô phỏng trong Lab

Sessions mô phỏng nền tảng nhắn tin trên máy cá nhân, chỉ dùng nội dung hư cấu. **Messages** tạo tình huống, trên màn hình ghi là "Chat". **Inspector** cho thấy Core đã nhận gì, trả gì và dựa vào đâu. Phần đo năng lực của Lab nằm ở [Evaluations](../evaluation/README.md).

Ứng dụng tên Safeguard Lab hiện chỉ chứa Sessions, nên "Lab" trong các bước dưới đây là ứng dụng này. Hiện chưa có Core nào khả dụng, nên Lab chỉ kiểm được đường giao dữ liệu và hiển thị, chưa kết luận được gì về chất lượng nhận định. Phần mở lại bên dưới dành cho bản `57cda2f`. Các mục từ “Chạy Lab mới” mô tả mã hiện tại.

## Mở lại Lab đang dùng

Dùng phần này để thấy lại các phiên cũ. Gõ `127.0.0.1:8782` vào thanh địa chỉ trước. Nếu trang hiện ra thì Lab vẫn đang chạy, không cần làm gì thêm.

Nếu không mở được, từ gốc kho chạy:

```bash
cd .local/lab-thu-m18/4d522e1
python3 -B -m simulator.lab --port 8782 --db ../lab.sqlite3
```

- Bản này là `4d522e1`, chế độ thường, chạy bằng Python của máy (đã dùng 3.14) từ một bản mã xuất riêng. Sửa mã trong kho không làm nó đổi.
- Nếu trang báo cần quyền điều khiển, mở đường dẫn điều khiển in trong cửa sổ máy chủ. Lab đang chạy nền thì đường dẫn nằm trong những dòng đầu của `.local/lab-thu-m18/may-chu.log`. Không gửi đường dẫn này cho ai.
- Lỡ chạy lệnh này khi Lab đang mở thì không sao: máy chủ thứ hai báo lý do rồi thoát, không ghi gì.
- **Không chạy lại bản cũ `57cda2f` trên kho này khi Lab đang mở.** Bản cũ không có khóa chống mở trùng nên vẫn ghi được vào kho. Bản sao kho trước khi chuyển nằm ở `.local/lab-thu-m18/sao-luu-2026-12-25`.

## Chạy Lab mới

Dùng phần này để thử mã hiện tại. Cần Pixi trên Linux x86-64 hoặc WSL. Từ gốc kho, chọn một trong hai lệnh dưới đây. Lần đầu, Pixi tự dựng môi trường riêng `lab` theo `pixi.lock`. Giữ `-e lab` để chạy đúng môi trường đó.

```bash
# Chế độ thường
pixi run --locked -e lab lab

# Kiểm kỹ thuật với kho phiên riêng
pixi run --locked -e lab lab --db .local/lab-kt/lab.sqlite3 --kiem-thu
```

- **Mỗi tệp `--db` là một kho phiên riêng.** Mở bằng tệp khác thì không thấy phiên cũ, nhưng phiên cũ không mất. Mặc định là `.local/lab/lab.sqlite3`, khác kho của Lab đang dùng ở trên.
- Cổng mặc định là 8765. Đổi bằng `--port`. Nếu cổng bận, máy chủ tự chọn cổng khác.
- Mở đường dẫn điều khiển in trong cửa sổ máy chủ một lần trên mỗi trình duyệt. Không chia sẻ đường dẫn này.
- Dừng: Ctrl+C. Phiên được lưu trong tệp `--db`, chạy lại với cùng tệp để tiếp tục.
- **Một kho chỉ một máy chủ.** Chạy thêm máy chủ trên cùng tệp `--db`, kể cả qua đường dẫn khác trỏ tới tệp đó, thì máy chủ sau báo lý do rồi thoát, không ghi gì. Dùng Lab đang chạy, hoặc bấm Ctrl+C ở cửa sổ đó, hoặc chọn `--db` khác. Máy chủ bị tắt đột ngột thì lần sau vẫn mở được, không phải xóa tệp nào. Bản cũ như `57cda2f` không dùng khóa này. Chưa thử trên ổ Windows gắn vào WSL (`/mnt/c`).
- `--kiem-thu` thêm hai bộ thử có nhãn để kiểm kỹ thuật. Chúng không phải Core và kết quả không nói gì về chất lượng nhận định.

## Dùng ở chế độ thường

1. Tạo phiên hai hoặc ba người ở Danh sách phiên.
2. Chọn tên ở thanh trên để đóng vai. “Vai cần bảo vệ” cho biết lựa chọn khi tạo phiên. Khi chưa có Core hoặc chỉ có bộ thử, Chat trong trang phiên ghi thêm “chưa có Core”. Khi Core gặp lỗi hoặc mất kết nối, nhãn chỉ ghi “Vai cần bảo vệ”, không hiện khiên.
3. Phiên ba người có hai cuộc riêng. Vai A chọn nhắn với B hoặc C và có thể chuyển tiếp giữa hai cuộc. Ở màn hình nhỏ, hàng “Nhắn với” dùng để đổi cuộc. Chuyển tiếp cần phiên ba người.
4. Chat hỗ trợ ảnh, tệp, tin thoại, trả lời, sửa, thu hồi và xem trước đường dẫn. Trang xem trước là trang của Lab, không mở trang thật. Khi thu hồi, hai vai mất nội dung trong Chat nhưng Safeguard vẫn giữ nội dung kèm dấu thu hồi.

**Khi mất kết nối.** Giữ nguyên trang và nội dung đang nhập, đợi máy chủ hoạt động lại rồi bấm lại thao tác vừa làm. Dùng **Tải lại danh sách** nếu danh sách chưa hiện, **Kiểm tra lại** nếu vừa chọn tệp, hoặc **Thử lại** nếu bảng giờ chưa tải được. Nếu đang chỉnh giờ, bấm **Lưu** lại. Khi chưa nhận được xác nhận, bấm lại với cùng nội dung trong cùng biểu mẫu hoặc hộp đang mở sẽ dùng lại mã yêu cầu để tránh tạo trùng phiên hoặc tin chuyển tiếp. Đổi nội dung, đóng hộp rồi mở lại hay tải lại trang có thể bắt đầu yêu cầu mới.

**Khi Lab không lưu được.** Lab chỉ báo đã gửi hay đã lưu khi dữ liệu đã chốt xuống tệp kho. Kho từ chối ghi thì thao tác gửi, sửa, thu hồi, tạo phiên hoặc mở tệp báo lỗi và không giữ lại gì dở dang. Trang phiên và Danh sách phiên ghi phiên nào đang gặp lỗi. Cửa sổ Chat mở riêng chỉ báo lỗi ở thao tác vừa làm.

- **Ổ đĩa đầy:** giải phóng chỗ trống và tạm ngừng nhắn. Đồng hồ phiên đứng chờ, Lab thử lại mỗi giây rồi tự chạy tiếp. Bản Core hoặc bộ thử đang chọn cũng tự chạy bù các tin còn thiếu. Không cần tắt mở lại. Trong lúc ổ đầy, tệp đính kèm có thể không mở được vì Lab phải ghi nhật ký truy cập trước.
- **Kho từ chối ghi vì lý do khác:** Lab cũng tự thử lại, các phiên khác vẫn chạy.
- **Đồng hồ hoặc phân tích dừng vì lỗi không phải do ghi:** trang phiên nói rõ, chi tiết ở cửa sổ máy chủ. Đồng hồ chạy lại sau khi tắt rồi mở lại máy chủ. Phân tích không tự thử lại.

**Khi dữ liệu lưu bị lệch.** Nếu kho bị sửa từ bên ngoài và Lab phát hiện được, phiên đó báo đã lệch và Core không phân tích tiếp. Lab không tự sửa hay xóa gì. Phiên vẫn mở xem được, phiên khác chạy bình thường. Nếu lịch sử bị thiếu hoặc lẫn sự kiện thì không nhắn thêm được. Để làm tiếp, tạo phiên mới hoặc mở lại từ một tệp đã lưu từ trước khi lệch. Tệp lưu từ phiên đang lệch mang nội dung đang lưu, có thể đã bị sửa, nên đừng dùng nó để chữa. Riêng tệp đính kèm bị đổi: Lab không giao nội dung đó cho Core; gửi lại đúng tệp gốc vào phiên thì Lab ghi lại nội dung đúng và phân tích tiếp.

Lab **chưa phát hiện được** các thay đổi sau:

- Sửa khớp cả hai nơi lưu của một tin mà chưa bản Core nào đọc.
- Sửa giờ gửi, tên tệp đính kèm, hoặc tên người và dấu “được bảo vệ” trong bảng phiên.
- Sửa bộ nhớ hoặc kết quả của Core.
- Bỏ dấu cho biết tin đã thu hồi được giữ lại.
- Sửa lịch sử trong lúc máy chủ đang chạy: khởi động lại máy chủ mới phát hiện. Riêng tệp đính kèm được kiểm mỗi khi Core hoặc Chat đọc.

Tệp đính kèm mất hẳn dữ liệu thì báo lỗi ở đúng tệp đó, phiên không bị coi là lệch.

**Khi máy chủ không trả lời.** Lab chờ có giới hạn rồi báo “Máy chủ không trả lời kịp.”: kiểm tệp và mở tệp 20 giây cộng 1 giây mỗi MiB, lấy bảng giờ 30 giây, lưu 60 giây, **Tin tiếp** 15 giây. Phần trả lời đang tải về được chờ thêm theo cỡ. Bấm lại thao tác vừa làm, Lab không tạo trùng phiên hay bước. Bước kiểm tệp và bảng giờ có nút thử lại cả khi máy chủ gặp lỗi (mã 500).

**Tin chưa xem.** Số bên cạnh tên một vai khác cộng các tin đến chưa xem trong mọi cuộc của vai đó. Trên chín tin, nút ghi “9+”. Đổi vai khi đang thu âm sẽ dừng thu. Quay lại vai cũ để nghe thử, gửi hoặc hủy.

**Nháp.** Nếu trình duyệt cho lưu trong thẻ, tải lại vẫn giữ chữ, tin đang trả lời và ô đang sửa, tách riêng theo phiên, vai và cuộc. Tệp chỉ còn tên để chọn lại. Tin thoại phải thu lại. Chat không tự gửi nháp. Nếu tải lại khi chưa nhận được xác nhận, bấm gửi lại với đúng nội dung và tệp cũ sẽ dùng lại mã yêu cầu để tránh gửi hai lần. Khi gửi thành công, nháp đã gửi được xóa. Đóng thẻ có thể mất nháp.

Nếu máy chủ đã lưu tin nhưng phản hồi bị mất và tin đó đã bị thu hồi, lần bấm Gửi lại đầu tiên giữ nguyên nháp và báo tin trước đã thu hồi. Chỉ khi bấm Gửi thêm lần nữa, Chat mới tạo tin mới.

Với tin thoại, nếu vẫn ở màn hình nghe lại, bạn có thể nghe bản ghi sau khi Chat báo tin trước đã thu hồi. Bấm **Gửi tin thoại** thêm lần nữa để gửi bản ghi thành một tin mới. Tải lại trang vẫn làm mất bản ghi.

**Bàn phím.** Nếu có tin đến khi đang mở trình đơn ⋯, bấm Esc để quay về nút ⋯. Dùng nút “Tin mới” để trở về cuối danh sách.

Giới hạn: 2.000 ký tự và 10 tệp mỗi tin; 10 MiB mỗi tệp, 25 MiB mỗi tin, 200 MiB mỗi phiên. Phiên dạng cũ nhất chỉ nhận 1 tệp mỗi tin.

"Đã gửi" là máy chủ đã lưu. "Đã nhận" là ứng dụng người nhận đã báo nhận. Khung của vai đang ẩn có thể đếm tin nhưng không báo nhận hay xem. "Đã xem" là bong bóng đã vào vùng nhìn, không chắc người đó đã đọc.

## Lưu và trình diễn một cuộc trò chuyện

1. **Chuẩn bị.** Tạo phiên hai hoặc ba người (mặc định ba), đặt tên hư cấu. Mỗi cuộc cần ít nhất một người được bảo vệ. Đổi vai để nhắn chữ, gửi ảnh, tệp, tin thoại, trả lời, chuyển tiếp và thu hồi. Phiên cũ có lưu ô “Danh bạ” vẫn dùng được. Ở Danh sách phiên, phiên mở từ tệp ghi thêm “Diễn từ tệp · bước X/Y” để không nhầm với bản soạn.
2. **Lưu thành tệp.** Bảng liệt kê mọi bước theo thời gian, chung cho cả hai cuộc. Với ba người, chấm tên ở đầu dòng là vai B hoặc C của cuộc đó, và “bước trước” là dòng ngay phía trên, có thể thuộc cuộc kia. Tin có tệp ghi loại tệp, tin đã thu hồi chỉ ghi “Tin đã thu hồi”. Nhập ngày/tháng/năm và giờ 24 giờ ở bước đầu. Gõ `5/1/2026` và `9:10` hoặc `05/01/2026` và `09:10` đều được. Từ bước 2, nhập khoảng cách bằng phút, giờ hoặc ngày. Giữ nguyên mọi ô để giữ đúng giờ lúc nhắn.
   - **Để trống ô “lúc”** nếu chỉ muốn cộng khoảng cách. Nếu bước trước đổi từ 09:12 thành 09:17, bước cách 1 phút sẽ chuyển từ 09:13 thành 09:18.
   - **Điền ô “lúc”** để giữ giờ trên ngày vừa tính. Ví dụ, từ 05/01/2026 lúc 09:12, chọn **3 ngày** và gõ **20:05**. Dòng kết quả ghi **Thứ Năm, 08/01/2026 · 20:05 · 3 ngày sau bước trước**. Đổi 09:12 thành 09:17 vẫn giữ 20:05. Nếu ngày đầu chuyển sang 06/01, bước này chuyển sang 09/01, vẫn lúc 20:05.
   - **Khi mở lại tệp**, Lab chỉ biết thời điểm từng bước. Khoảng dưới 24 giờ hiện bằng phút hoặc giờ, ô “lúc” để trống. Ví dụ, từ 23:50 đến 00:10 hôm sau vẫn cách 20 phút khi bạn đổi giờ bắt đầu. Muốn giữ một giờ cụ thể, hãy điền lại ô “lúc”. Từ 24 giờ trở lên, Lab điền số ngày theo lịch và chỉ điền ô “lúc” nếu giờ khác bước trước.
3. **Kiểm tra rồi bấm Lưu.** Nếu một bước sớm hơn bước trước, Lab báo chênh lệch ngay tại bước đó và chờ bạn sửa rồi mới lưu. Hai bước cùng phút giữ thứ tự trong tệp. Nhấn Esc hoặc **Hủy** khi đã chỉnh, rồi chọn **Hủy** trong câu hỏi “Bỏ các giờ vừa chỉnh?” để giữ thay đổi và tiếp tục sửa. Lab gợi ý tên tệp từ tên phiên và thay ký tự không dùng được. Đặt tên không tiết lộ đoạn kết. Giờ mới chỉ nằm trong tệp. Muốn chỉnh tiếp, mở tệp ấy, bấm **Hiện hết** rồi **Lưu thành tệp**. Phiên hai người chỉ có chữ, tối đa 500 bước và 4 MiB, lưu thành tệp `.json`. Phiên dài hơn, có tệp đính kèm, tin thoại hoặc người thứ ba thì Lab lưu thành một tệp `.kichban`. Bạn chỉ cần mang theo đúng một tệp đó.
4. **Mở từ tệp.** Ở Danh sách phiên, chọn tệp `.json` hoặc `.kichban`. Kiểm tra tên tệp, tên người, vai cần bảo vệ, số tin, số cuộc, số bước, số ảnh, tệp, tin thoại và khoảng ngày giờ. Bản tóm tắt không hiện nội dung tin. Tệp sai, bị cắt hoặc thiếu ảnh thì Lab nêu lỗi và không tạo phiên. Bấm **Mở phiên** để tạo phiên ở bước 0 với tên lấy từ tên tệp. Trong lúc Lab đang mở phiên, Esc và nút **Hủy** tạm thời không đóng bảng.
5. **Trình diễn.** Bấm **Tin tiếp** (hoặc Enter khi đang chọn nút) để hiện từng bước, **Hiện hết** để chạy nốt. Chat cuộn đến tin vừa hiện hoặc vừa thu hồi. Ở bước thu hồi, tin còn nguyên chữ thêm 1 giây sau khi cuộn tới rồi mới gỡ. Giờ ở tin và ở danh sách cuộc là giờ trong truyện, khác ngày với bước mới nhất thì danh sách ghi ngày. Dấu “Đã xem” không kèm giờ, tin thoại chỉ ghi “Tin thoại”. Vạch “hôm sau” và “3 ngày sau” tính theo ngày lịch. Tải lại trang hoặc khởi động lại máy chủ với cùng kho phiên rồi mở lại đúng phiên để tiếp tục. Chọn lại tệp từ trang đầu sẽ tạo phiên mới.
   - **Ba người.** Phiên mở ở vai A. Nếu vai đang xem có trong cuộc của bước mới thì Lab giữ vai và chuyển sang cuộc đó. Nếu không, Lab chuyển sang vai A và ở lại vai A. Khi màn hình đổi, Lab báo 4 giây: “Cuộc giữa Mây và Bút”, hoặc “Đang xem vai Mây · cuộc với Bút” khi đổi cả vai. Thanh dưới ghi tên cuộc của bước mới nhất.
6. **Tự chạy.** Bấm **Tự chạy** để Lab tự hiện các bước theo nhịp đọc, bấm **Tạm dừng** để dừng. Bấm lại thì bước kế tiếp hiện ngay. Tải lại trang thì luôn ở trạng thái dừng.
7. **Nhắn tiếp.** Ô gõ mở sau bước cuối. Trong lúc phát, Lab khóa nhắn tay để các tin mới không xen vào phần đã soạn. Hết kịch bản, có thể nhắn rồi lưu thành tệp mới.

**Nhịp tự chạy.** Giờ trong truyện không làm thời gian chờ dài thêm và không có nút chỉnh tốc độ. Lab đếm từ lúc Chat đã hiện tin và ảnh. Ảnh tải quá 5 giây thì đếm luôn.

| Bước | Thời gian chờ trước bước sau |
|---|---|
| Gửi tin | 2 giây, cộng 1 giây cho mỗi 15 ký tự |
| Mỗi ảnh | thêm 3 giây |
| Mỗi tệp khác | thêm 2 giây |
| Thu hồi | 4 giây, hoặc 5,5 giây khi phải cuộn tới tin |
| Vừa hiện vạch ngày mới | thêm 1,5 giây |
| Vừa đổi vai hoặc đổi cuộc | thêm 1,5 giây |
| Ít nhất, nhiều nhất | 3 giây, 20 giây |
| Tin thoại | đợi nghe hết rồi thêm 1 giây, hoặc theo bảng trên nếu lâu hơn |

**Lab tự dừng khi** bạn bấm Tạm dừng hoặc Hiện hết, đổi vai hay đổi cuộc, mở ảnh lớn hoặc xem trước đường dẫn, sang Dòng mốc, chuyển sang thẻ trình duyệt khác hoặc mất kết nối. Lab không tự chạy lại.

**Âm thanh.** Khi Tự chạy, tin thoại tự phát. Nếu trình duyệt chặn tiếng, Lab đợi và nhắc bạn bấm ▶ để nghe hoặc **Tin tiếp** để bỏ qua. Định dạng trình duyệt không phát được thì Chat hiện thẻ tệp và Lab chờ 5 giây. Đổi vai thì tiếng dừng. Tạm dừng khi tin thoại chưa nghe xong hay còn đang tải, chạy lại vẫn phát tin đó. Nên thử tiếng trên đúng máy sẽ trình diễn.

**Tin đã sửa được lưu theo lời sau cùng. Lần sửa không được diễn lại.** Lời cuối xuất hiện ngay lúc gửi lần đầu, kể cả khi có người trả lời trước lần sửa. Bản chuyển tiếp cũng mang lời cuối. Liên kết trả lời và bước thu hồi vẫn giữ nguyên. Nếu lần sửa đã xóa phần chữ từng được chuyển tiếp thì Lab không lưu, chỉ ra bước đó và cách gõ lại chữ. Tin gốc đã thu hồi thì không còn cách sửa.

**Tệp có cả chữ, ảnh, tệp và tiếng của tin đã thu hồi.** Bảng chỉnh giờ che phần đã thu hồi, nhưng khi diễn, người xem sẽ thấy phần đó từ bước gửi đến bước thu hồi. Ảnh và tiếng được lưu đúng bản gốc, có thể còn vị trí chụp hoặc giọng thật. Chỉ dùng tình huống và tệp hư cấu.

**Giới hạn.** Tệp `.json`: 1 đến 500 bước, tối đa 4 MiB. Tệp `.kichban` có tối đa 24 MiB cho lời nhắn, giờ và danh sách tệp, cộng thêm 200 MiB cho tệp đính kèm. Một tệp dùng nhiều lần chỉ tính một lần. Thu hồi không làm giảm dung lượng đã dùng. Lab từ chối lưu khi còn bước chưa phát, khi tệp trong kho đã mất hoặc hỏng, và với phiên cũ có quyền đọc không giữ được trong tệp.

Thử [tệp mẫu](../../simulator/lab/fixtures/hoi-thoai-mau.json) có 5 tin và 6 bước. Ở bước 4 còn thấy lời nhắn, bước 5 chỉ còn dấu thu hồi. Dòng **Chưa có Core phân tích** cho biết đây là buổi diễn lại cuộc trò chuyện. Xem [định dạng và dữ liệu từng bước](session-contract.md#tệp-hội-thoại).

## Phần chỉ hiện khi phiên có Core hoặc bộ thử

- **Tiến độ trong Chat** cho biết bộ thử đang chạy, đã chạy xong hay dừng vì lỗi. Bộ thử không đánh giá lừa đảo. Khi thấy tin mới ở cuộc khác, tin sửa hay tin thu hồi, Chat chờ danh sách mốc và tiến độ xử lý cùng xác nhận rồi mới báo xong. Đổi cuộc không xóa thay đổi đang chờ. Nếu chưa có thông tin hoặc mất kết nối, Chat ghi rõ chưa biết tiến độ. Cửa sổ Chat mở riêng không nhận tiến độ từ trang phiên.
- **Thanh trên cùng** hiện “Mất kết nối.” khi hai lần hỏi tiến độ liên tiếp đều thất bại. Khi nhận lại phản hồi, thanh hiển thị tiến độ vừa nhận hoặc “Chưa rõ đã kiểm tra đến đâu.” nếu vẫn còn thay đổi đang chờ xác nhận.
- **Dải mốc và Dòng mốc** cho thấy các lần nền tảng giao dữ liệu. Khi cửa sổ rộng tối đa 600 px, vào Dòng mốc để xem vì dải mốc trên Chat được ẩn.
- **Inspector:** ở từng mốc, phần đầu vào đã giao, nhận định trả về, quyết định của nền tảng và phần không còn xem được.
- **Thẻ cảnh báo trong Chat:** do nền tảng quyết định hiện. Nếu căn cứ bị thu hồi, thẻ ở nguyên chỗ và nói rõ căn cứ đã gỡ.

## Phiên cũ và quyền

- Phiên của hệ cũ hoặc bộ thử đã gỡ vẫn mở được, có một dòng nói rõ lý do, và vẫn nhắn tin được.
- Mất quyền điều khiển: vẫn nhắn tin được trong khung đang mở. Mở lại đường dẫn điều khiển để điều khiển tiếp.
- Đường dẫn cũ `/inspect/<phiên>` tự chuyển sang `/lab/<phiên>?i=1`.

## Quyết định đang có hiệu lực

- Safeguard đọc toàn bộ hội thoại. Lab không có bước cho phép hay cấm đọc (#9409). Phần từng bị chặn trong phiên cũ vẫn bị chặn.
- Bản Core chọn lần đầu tự phân tích từ đầu, không dùng kết quả của bản khác. Quay lại bản từng chạy thì giữ kết quả của chính nó, chỉ xử lý phần còn thiếu (#9409).
- Khi tin bị thu hồi, Safeguard giữ nội dung và ghi rõ tình trạng (#9503). Thẻ vẫn ở lại và phải bỏ phần trích nội dung đã thu hồi (#9548). Máy chủ so cả chữ có dấu và không dấu trên mọi thẻ. Chỉ cần trùng một cặp chữ cái liền nhau, thẻ có thể mất chi tiết dù tin ở cuộc khác trong phiên.
- Khi thẻ chuyển sang lời chung và cuộc đang xem không có tin thu hồi, Chat chỉ báo Safeguard đã rút gọn lời cảnh báo hoặc câu hỏi. Nếu cuộc đang xem có tin thu hồi, Chat giữ ghi chú thu hồi như trước. Mức cảnh báo không đổi.
- Kết quả dựng lại cho tin cũ được ghi riêng theo từng bản, không đẩy cảnh báo mới vào Chat (#9205).
- Giữ phông Inconsolata (#9386) và giao diện hiện tại.

Đây là phạm vi dữ liệu trong Lab mô phỏng. Không suy ra quyền dùng dữ liệu ngoài Sessions. [Định hướng Core](../core/direction.md) xét quan hệ trong từng hội thoại.

## Yêu cầu khi hiển thị và kiểm

Áp dụng cho Core và Inspector. Chat theo [hợp đồng phiên](session-contract.md).

- Phân biệt sự kiện nền tảng, nguồn được phép dùng, phần đã truy xuất, đầu vào thực sự gửi cho mô hình và căn cứ được viện dẫn.
- Hiện nguồn kèm phiên bản, phần bị lược, cách giải thích cạnh tranh, điều chưa chắc và nhận định không còn hiệu lực. Thiếu thông tin thì ghi rõ là thiếu.
- Ghi đúng mô hình, nhà cung cấp và kết quả là chạy trực tiếp, phát lại hay mô phỏng.
- Giữ nguyên định danh hội thoại, tin và thành phần, quyền dùng nguồn, thứ tự sự kiện và phiên bản căn cứ.
- Kiểm các trường hợp sửa tin, thu hồi, mất quyền truy cập, căn cứ mâu thuẫn và kết quả đã cũ. Trong Lab hiện nay, giới hạn quyền từng phần chỉ còn ở phiên cũ (#9409).

## Lỗi nhẹ và phần chưa kiểm

Lỗi phải sửa trước khi Core phát cảnh báo nằm ở [danh sách việc](../../TASKS.md). Các lỗi nhẹ còn lại:

- Phiên rất dài mở lại thì dải mốc đứng ở mốc 1.
- Mạng chậm thêm khoảng 350 ms thì nguồn trong Inspector đôi lúc bị ẩn, chậm hơn nữa có thể ẩn lâu.
- Trên điện thoại khó thấy mã tin để đối chiếu với dòng sửa tin.
- Chương trình khác giữ kho lâu thì mỗi thao tác của Lab có thể đứng 10 đến 25 giây, sau đó tự hồi.
- Vài kiểu hỏng kho hiếm gặp làm trang phiên hoặc lúc gửi hiện lỗi nguyên văn.
- Sau khi khởi động lại máy chủ, Danh sách phiên có thể chưa ghi một phiên đã lệch cho tới khi phiên đó được mở một lần.
- Tệp khóa điều khiển rỗng có sẵn với quyền rộng thì giữ nguyên quyền đó ([S5](../audit-2026-12-24.md#s5)).
- Tên phiên dài có thể làm nút bị rớt xuống hàng.

**Chưa kiểm:** Core và thẻ thật, Edge trên Windows, Safari, điện thoại thật, trình đọc màn hình, bộ gõ tiếng Việt thật, mất điện giữa lúc ghi, kho trên ổ mạng hoặc ổ Windows.

## Kiểm sau khi sửa

Chạy `pixi run --locked -e lab test` để kiểm Lab, nhắn tin và các hàm giao diện, rồi mở cả hai chế độ ở rộng 1440 và 375 px. Lệnh này không gồm [bộ kiểm của Evaluation](../../evaluation/suite/README.md). Trên máy này còn có bộ kiểm giao diện bằng trình duyệt ở `.local/lab-ui-checks/`, không có trong Git.

Chi tiết kỹ thuật: [hợp đồng phiên và Core](session-contract.md), [giao thức nhắn tin](messaging-protocol.md).
