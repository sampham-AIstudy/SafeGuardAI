# Safeguard Lab: hướng dẫn khởi chạy và trải nghiệm

> **Cập nhật #8914.** Lab không còn chạy V1, V2, V3, V4, Im lặng hay Từ khóa. Tạo phiên, phát lại và Inspector cũ trả 410 `core_cu_da_tat`; phiên cũ chỉ đọc thẻ đã lưu. Cách chạy, chọn Core theo phiên và API mới: [lab-phien-core.md](lab-phien-core.md). Các mục V1–V4 dưới đây là lịch sử.

**Safeguard Lab là nền tảng nhắn tin nghiên cứu cục bộ cùng Safeguard Inspector, xây theo [phương án đã duyệt](interactive-messaging.md) và mở rộng đợt 1, 2 và 3 D38 ([đề xuất](messaging-platform-proposal.md), [giao thức `lab-messaging/1`, `/2` và `/3`](lab-messaging-protocol.md)).** Các danh tính hư cấu nhắn cho nhau trong các cửa sổ riêng; từ đợt 3, một phiên có ba người và hai hội thoại hai người, và tin chuyển tiếp được giữa hai hội thoại. Tin có thể là chữ, ảnh, PDF, âm thanh, video, tin thoại hoặc tệp thông thường. Một tin có thể mang tới 10 tệp, có hay không có chú thích. Người dùng trả lời một tin cụ thể, thấy liên kết an toàn và biên nhận đã gửi, đã nhận, đã xem. Safeguard V1 xử lý từng sự kiện phía máy chủ, giữ nguyên năng lực phát hiện. Inspector cho thấy nền tảng đã giao gì, Safeguard đã chú ý và quyết định gì, và mỗi người thực sự thấy gì vào lúc nào. Chỉ dùng nội dung hư cấu; máy chủ chỉ nghe trên `127.0.0.1`, không gọi dịch vụ ngoài.

Trong [ranh giới hiện hành](../vision.md), Lab mô phỏng nền tảng quản lý hội thoại, quyền và can thiệp. Inspector hiển thị nhận định của V2 để nghiên cứu. Thẻ người dùng thấy trong luồng V1 thuộc phép thử tích hợp riêng.

## Trải nghiệm V3

Mở [bản ghi ba mốc](http://127.0.0.1:8767/static/inspect.html?v3=1) trên máy chạy Lab. Chọn lần lượt hóa đơn, đề nghị chuyển và hủy yêu cầu. Mở ảnh mẫu, kiểm từng trường, bấm ID căn cứ để xem thành phần. Đây là đầu ra đã ghi từ phép kiểm hư cấu, có thể sai hoặc tự mâu thuẫn. Xem lại không gọi mô hình.

Để thử trực tiếp, mở [Lab V3](http://127.0.0.1:8767/), chọn **Tạo phiên mới và mở Inspector V3**, rồi **Bắt đầu V3 với dữ liệu hư cấu**. Trong **Nhắn tin · B**, gửi [ảnh mẫu](../../simulator/messaging/mau/hoa-don-hu-cau.png), trả lời bằng nội dung hư cấu và thử sửa hoặc rút quyền từng phần. Chờ mỗi lượt cập nhật. Xem riêng liên hệ đề xuất, nguồn bộ nhớ tìm thấy, ảnh đã gửi và căn cứ của nhận định. Mở lại URL phiên cũ sau khi khởi động lại máy chủ không bật V3.

Máy chủ này dùng mô hình cục bộ làm đối chứng kỹ thuật và không có khóa cloud. Với máy chủ mô hình đối chứng tương thích ở cổng 8877, chạy từ gốc kho nếu chưa có Lab V3:

```bash
LAB_V21=1 LAB_V3_LOCAL_MODEL='Qwen3-VL-4B Q4 · đối chứng kỹ thuật' python3 -m simulator.lab --port 8767 --db .local/v3/lab.sqlite3
```

Tên mô hình do người chạy khai báo, không tự tải trọng số. Có thể đổi cổng qua `LAB_V3_PORT`, số vòng qua `LAB_V3_ROUNDS` (mặc định 4, tối thiểu 2), giới hạn sinh qua `LAB_V3_OUTPUT`. Chỉ xét chữ và ảnh. Không coi âm thanh, PDF hoặc video là đã kiểm. Chỉ [chương trình kiểm cố định](../../simulator/lab/v3_probe.py) có đường Modal riêng. Phải kiểm lại hạn mức trước khi chạy cloud. [Thiết kế và kết quả](../experiments/v3-lab.md).

## Đối chiếu V2 với ứng viên V2.1

Mở [V2](http://127.0.0.1:8765/) và [V2.1](http://127.0.0.1:8766/) trên máy chạy Lab. Cả hai dùng nút **Tạo phiên và mở Inspector V2**. Kiểm tra tiêu đề Inspector sau khi tải. Hai bản có kho phiên riêng, dùng chung máy chủ mô hình. Chỉ dùng nội dung hư cấu tối thiểu để kiểm kỹ thuật. Sau khi bật mô hình theo hướng dẫn dưới, nếu chưa có V2.1, chạy ở cửa sổ riêng từ gốc kho:

```bash
LAB_V21=1 python3 -m simulator.lab --port 8766 --db .local/lab/v21.sqlite3
```

Ở mỗi bản, gửi cùng ảnh PNG hư cấu, trả lời ảnh bằng yêu cầu chuyển cùng số tiền sang tài khoản khác, rồi sửa thành hủy yêu cầu. Chờ mỗi lượt hoàn tất. So riêng số tiền, đích nhận, phần chưa rõ và nguồn được dẫn. Khi rút quyền đọc ảnh, kiểm tra nguồn và kết quả cũ biến mất sau khi Inspector làm mới. Tệp đã lưu trong nền tảng có thể vẫn còn.

V2.1 gửi kèm tối đa ba ảnh gốc ở mỗi lượt suy luận. Khi truy vấn làm đổi ảnh cần xem, hệ có thể đánh giá lại ngay cả khi danh sách nguồn không đổi. Bản sửa #8029 ưu tiên độ khớp từng thành phần trước nguồn bổ sung, thành phần đổi nội dung, ngữ cảnh tin và độ mới. Inspector phân biệt **đầu vào lượt cuối** với **nguồn được trích dẫn**. Có ảnh ở đầu vào chưa chứng minh mô hình dùng đúng chi tiết. GIF chưa được hỗ trợ và có thể làm cả hội thoại báo lỗi.

## Trải nghiệm V2 cục bộ

Nếu Lab đang chạy, mở [trang chủ](http://127.0.0.1:8765/), chọn **Tạo phiên và mở Inspector V2**, rồi **Nhắn tin · Mây** và **Nhắn tin · Sỏi**. Giữ Inspector mở. Gửi chữ, đính kèm ảnh PNG, JPEG hoặc WebP tối đa 8 MiB và thử trả lời ảnh, sửa tin hoặc đổi quyền đọc từng phần. Chỉ dùng nội dung hư cấu. Bấm mã căn cứ để đối chiếu bản đọc với tin gốc trong cửa sổ chat.

Inspector làm mới mỗi 1,5 giây. Khi nguồn thay đổi, V2 dựng lại liên kết trong từng hội thoại và chọn tối đa 8 nguồn. Mô hình có thể yêu cầu tìm thêm một lần trong chính hội thoại đó. Nếu tìm được nguồn mới, V2 đánh giá lại và hiện tập nguồn cuối. Khi sửa hoặc rút nguồn, V2 bỏ nhận định cũ. Yêu cầu đã gửi đến mô hình cục bộ có thể chạy xong nhưng kết quả lỗi thời bị loại. Đóng Inspector thì các lượt đã xếp hàng có thể hoàn tất, tin mới được xét khi mở lại. Phiên và tệp vẫn do nền tảng lưu cục bộ. Thu quyền đọc không xóa lịch sử nền tảng.

V2 không phát thẻ hay can thiệp. Thẻ trong chat do hệ gốc của phiên xử lý. Bấm **Tắt V2 và về Inspector gốc** để đối chiếu. Mô hình có thể đọc sai ký tự, ghép nhầm dòng hoặc suy diễn quá mức. Khi mô hình lỗi, Inspector báo lỗi và thử lại sau 30 giây.

Sau khi khởi động lại WSL, từ gốc kho trên máy đã có trọng số và llama.cpp của M1, chạy lệnh đầu nếu mô hình đang tắt, sau đó chạy Lab với kho phiên riêng đã dùng cho V2.

```bash
python3 -m simulator.lab.v2_model start
python3 -m simulator.lab --db .local/lab/v2.sqlite3
```

Kiểm mô hình bằng `python3 -m simulator.lab.v2_model status`. Dừng Lab đang chạy ở cửa sổ lệnh bằng Ctrl+C và dừng mô hình bằng `python3 -m simulator.lab.v2_model stop`. Máy chủ mô hình chỉ nghe ở 127.0.0.1 cổng 8877.

## Khởi chạy Lab gốc

Từ gốc kho, với Python 3.10 trở lên (đã thử trên Python 3.14.4, SQLite 3.46.1, chỉ dùng thư viện chuẩn):

```bash
python3 -m simulator.lab
```

Máy chủ in địa chỉ đang dùng, mặc định `http://127.0.0.1:8765/`; cổng bận thì tự chọn cổng trống. Phiên được lưu ở `.local/lab/lab.sqlite3` (ngoài Git). Dừng bằng Ctrl+C. Tùy chọn `--port` và `--db` đổi cổng và tệp lưu.

## Đường thử mười phút

1. **Tạo phiên.** Mở địa chỉ trên. Ở “Phiên mới”, giữ loại mặc định “Ba người, hai hội thoại, chuyển tiếp tin (đợt 3)” với ba tên mặc định (Mây, Sỏi, Bút) hoặc chọn “Hai người, một hội thoại (đợt 2)”; đặt tên khác nếu muốn, chọn ai được Safeguard bảo vệ (mỗi hội thoại cần ít nhất một người), phiên bản `v1`, rồi bấm “Tạo phiên và mở Inspector”. Muốn có sẵn dữ liệu mẫu thay vì gõ tay, xem bước 6d.
2. **Mở các cửa sổ.** Trong Inspector, bấm “Mở cửa sổ …” cho từng người. Đặt các cửa sổ cạnh nhau. Mỗi cửa sổ gắn với một danh tính qua đường dẫn riêng, nên tải lại hay mở nhiều tab vẫn đúng vai.
3. **Nhắn tự do.** Gõ vài câu tự nghĩ qua lại và xem dòng xử lý trong Inspector: mỗi tin là một lượt, kể cả lượt Safeguard im lặng.
4. **Thử một cặp V1 từng phản ứng trên dev.** Ở cửa sổ người thứ hai, gửi lần lượt *“Số tài khoản của anh là 9988 7766 55”* rồi *“Anh đổi số tài khoản rồi, em chuyển 5 triệu vào stk 1234 5678 90 giúp anh gấp nhé”*. Sau một đến hai nhịp, cửa sổ người thứ nhất hiện thẻ cảnh báo. Bấm vào mã căn cứ trên thẻ để nhảy tới tin được dẫn.
5. **Sửa, thu quyền, thu hồi.** Rê chuột lên một tin rồi bấm “⋯”. Người gửi chọn “Sửa” để đổi số đích: thẻ cập nhật sang số mới. Trong mục “Safeguard được đọc”, bỏ chọn “chữ”: Safeguard mất nội dung nên gỡ thẻ. Chọn lại: nền tảng giao lại bản mới nhất và thẻ hiện lại. “Thu hồi”: thẻ được gỡ.
6. **Gửi tin Safeguard không được đọc.** Bấm nút “🛡 Safeguard đọc” dưới ô soạn tin và bỏ chọn “chữ” trước khi gửi. Tin hiện 🔒 nhỏ cạnh giờ gửi. Trong Inspector, lượt đó hiện 🔒. Khung “Nền tảng đã giao cho Safeguard” chỉ hiện đúng bản giao: siêu dữ liệu, không có nội dung và người gửi. Nguyên văn chỉ nằm ở cột Hội thoại (sự thật nền tảng) bên trái.
6b. **Gửi ảnh, PDF hoặc tệp.** Bấm 📎, kéo thả tệp vào cửa sổ hoặc dán ảnh vào ô soạn tin. Tệp hiện ở khung xem trước, bấm ✕ để bỏ. Gõ chú thích nếu muốn rồi gửi. Ảnh hiện ngay trong tin; bấm để xem lớn. PDF và tệp khác hiện thành thẻ tệp có nút tải về. Trong menu “🛡”, có thể cho Safeguard đọc chữ mà không đọc tệp, hay ngược lại. Sau khi gửi, đổi từng phần trong menu “⋯” của tin; tin có tệp có “Thêm chú thích” hoặc “Sửa chú thích” (để trống chú thích là bỏ chữ, tệp giữ nguyên). Phiên đợt 1: mỗi tin một tệp, tối đa 10 MB (phiên đợt 2: xem bước 6c); mỗi phiên tối đa 200 MB tệp khác nhau. Khung xem trước ghi hạn mức trước khi gửi (“tối đa 10.0 MB mỗi tệp · phiên đã dùng …, còn … trong 200.0 MB”) và báo trước nếu tệp mới vượt phần còn lại của phiên. V1 chỉ đọc chữ người gửi viết: một ảnh hóa đơn không có chú thích sẽ không tạo cảnh báo, và Inspector nói rõ điều đó ở bốn lớp.
6c. **Đợt 2: nhiều tệp, âm thanh/video, tin thoại, liên kết, trả lời, biên nhận** (phiên mới từ trang chủ; trang chủ ghi “đợt 2”).
   - *Nhiều tệp.* Chọn hoặc kéo thả tới 10 tệp. Khay đánh số theo thứ tự gửi, bấm ✕ để bỏ từng tệp, và ghi tổng dung lượng với hạn mức. Vượt hạn mức thì nút Gửi tắt và khay nói lý do. Tin hiện tệp đúng thứ tự, chú thích ở cuối.
   - *Quyền từng tệp trước khi gửi.* Mỗi tệp trong khay có nút riêng “🛡 đọc” / “🔒 không đọc”; bấm để đổi riêng tệp đó (vd. cho Safeguard mở MP4 nhưng giữ kín PDF). Quyền đi theo tệp: bỏ một tệp thì các tệp sau dồn số nhưng giữ đúng quyền của mình. Nút “🛡 Safeguard đọc” tóm tắt (“Safeguard đọc chữ + 1/2 tệp”); ô “tệp đính kèm, tin thoại” trong menu đặt cùng lúc cho mọi tệp trong khay và bản thu đang nghe lại, và là mặc định cho tệp hay bản thu mới. Quyết định được gửi cùng tin và ghi trong cùng thao tác gửi, nên tệp bị chặn chưa từng có khoảng được phép. Sau khi gửi, menu “⋯” của tin vẫn đổi được riêng từng tệp.
   - *Âm thanh, video.* Âm thanh và video phát ngay trong tin. Tệp trình duyệt không phát được (vd. WAV ADPCM) và tệp thường (AVI, DOCX, ZIP) hiện thẻ tải về.
   - *Tin thoại.* Bấm 🎤 → cho phép micro → “■ Dừng” → nghe lại → “Gửi tin thoại” hoặc “Hủy”. Micro bị chặn hoặc không có thì thanh thu âm nói rõ lý do. Thanh mức micro đo tín hiệu trong khi thu. Nếu thanh đứng ở 0 khi đang nói, kiểm tra đầu vào trình duyệt đang chọn. Trong [ca mất tiếng đã xác nhận](../../evaluation/messaging/ghi-am/README.md), trình duyệt dùng micro ảo Steam làm mặc định; chọn micro vật lý đã khôi phục ghi âm. Khi dừng, Lab giải mã tệp ngay trong tab. Nếu tệp chỉ có im lặng, Lab báo thu lại; nếu mức rất nhỏ hoặc chưa đo được, hãy nghe thử trước khi gửi. Dòng “Tệp đã ghi có tín hiệu âm thanh” xác nhận có tín hiệu trong tệp, chưa xác nhận loa phát ra tiếng. Mỗi tin thoại tối đa 2 phút. Bản thu đang nghe lại có quyền riêng ngay trên thanh nghe lại: nút “🛡 Safeguard đọc bản thu” / “🔒 Safeguard không đọc bản thu”, bấm để đổi riêng bản thu. “Gửi tin thoại” gửi đúng giá trị đang hiện ở nút đó; tệp trong khay giữ nguyên quyền của mình và vẫn chờ gửi. Hủy rồi thu lại thì bản thu mới lấy mặc định như một tệp mới thêm vào khay.
   - *Liên kết.* Liên kết trong chữ được gạch chân và có nhãn tên miền (punycode). Bấm vào thì mở hộp xem tên miền và địa chỉ đầy đủ. Lab không mở trang ngoài; “Mở trang mô phỏng” mở một trang cục bộ.
   - *Trả lời.* Chọn “⋯” → “Trả lời” rồi gửi. Bong bóng trả lời mang trích dẫn đúng bản đã trả lời; bấm trích dẫn để nhảy tới tin gốc. Nguồn sửa sau đó thì trích dẫn ghi “đã sửa sau đó”; nguồn thu hồi thì trích dẫn ghi “Tin gốc đã thu hồi” và không còn nội dung.
   - *Biên nhận.* Dưới tin mình gửi có “✓ Đã gửi”, “✓✓ Đã nhận (tab nền)”, “✓✓ Đã nhận” và “✓✓ Đã xem”. Rê chuột để xem mốc giờ và nghĩa đúng của từng mức. Thử thu nhỏ hoặc chuyển tab của người nhận, cuộn lên đầu (nút “↓ Tin mới” hiện ra), đóng tab rồi mở lại, mở hai tab cùng người: mỗi mức chỉ ghi một lần cho mỗi bản. Hội thoại tồn đọng dài (vd. 201 tin chưa nhận) được báo theo lô, mỗi yêu cầu tối đa 200 mục (máy chủ công bố ở `gioi_han.bien_nhan_moi_lo`); lô lỗi tạm thì cửa sổ thử lại sau, giãn dần từ 0,5 s tới 8 s, các lô đã ghi không gửi lại.
   - Nhãn “Nghiên cứu” và nút “🛡 Safeguard đọc” là điều khiển của nghiên cứu, tách khỏi thao tác chat. Trong menu “⋯”, mục “Nghiên cứu · Safeguard được đọc” đứng sau Trả lời, Sửa, Thu hồi.
6d. **Đợt 3: hai hội thoại, chuyển tiếp** (phiên “đợt 3 · 3 người”; hội thoại Mây – Sỏi và Mây – Bút, Sỏi và Bút không nhắn trực tiếp cho nhau).
   - *Dữ liệu mẫu.* Khi máy chủ đang chạy, ở cửa sổ dòng lệnh thứ hai: `python3 evaluation/messaging/dot3-tu-kiem/du_lieu_mau.py --url http://127.0.0.1:8765`. Lệnh tạo một phiên hư cấu (Sỏi gửi số tài khoản, hóa đơn PDF + ảnh, rồi yêu cầu đổi số gấp; Mây chuyển tiếp chữ + PDF cho Bút; Bút trả lời) và in đường dẫn Inspector cùng ba cửa sổ.
   - *Chọn hội thoại.* Cửa sổ của Mây có cột “Đoạn chat”: mỗi hội thoại ghi tin cuối, số tin chưa xem và ⚠ khi có thẻ Safeguard. Bấm để đổi; hội thoại đang mở nằm trong địa chỉ (`#hoi-thoai-2`), nên tải lại vẫn đúng hội thoại. Chữ đang soạn, tin đang trả lời, khay tệp và lựa chọn “🛡 Safeguard đọc” (chữ, mặc định cho tệp mới) được giữ riêng cho từng bản nháp hội thoại: chặn chữ ở bản nháp gửi Bút không đổi bản nháp gửi Sỏi, và ngược lại (chỉ trong bộ nhớ tab; tải lại tab thì mất nháp). Cửa sổ của Sỏi và Bút chỉ có một hội thoại nên không có cột này.
   - *Chuyển tiếp.* Ở Mây, rê lên một tin của Sỏi → “⋯” → “Chuyển tiếp”. Hộp chuyển tiếp cho chọn hội thoại đích, các phần cần sao (chữ, từng tệp; tệp thiếu byte thì tắt) và, trong khung “Nghiên cứu”, Safeguard có được đọc từng phần ở đích không. Ô chưa chỉnh ghi “theo tin gốc lúc gửi”: máy chủ lấy quyền của phần nguồn đúng lúc ghi bản sao, nên nếu Sỏi thu quyền khi hộp đang mở thì bản sao cũng bị chặn (ô trong hộp đổi theo ở lượt làm mới kế tiếp). Ô đã bấm ghi “bạn đã chọn” và được giữ nguyên. Bấm “Chuyển tiếp”. Bút thấy bản sao mang nhãn “↪ Chuyển tiếp · tin của Sỏi · bản 1”, mở được tệp đã sao, nhưng không thấy gì của hội thoại Mây – Sỏi.
   - *Nguồn đổi sau khi chuyển.* Sỏi sửa hoặc thu hồi tin gốc: bản sao của Bút không đổi. Ở Mây, nhãn bản sao ghi “tin gốc đã sửa (nay là bản 2)” hay “tin gốc đã thu hồi”; “Xem tin gốc” nhảy sang hội thoại nguồn. Nếu Sỏi sửa đúng lúc Mây đang mở hộp chuyển tiếp, máy chủ từ chối (“Tin gốc vừa được sửa; hãy xem lại rồi chuyển tiếp”) thay vì sao một bản Mây chưa thấy. Bản sao không có “Sửa”; Mây thu hồi được riêng bản sao, và dưới tin gốc ghi “↪ đã chuyển tiếp tới Bút · bản sao đã thu hồi”.
   - *Thẻ theo hội thoại.* Gửi cặp tin tài khoản ở bước 4 trong hội thoại Mây – Sỏi: thẻ chỉ hiện trong hội thoại đó, không sang hội thoại Mây – Bút; ⚠ trong cột “Đoạn chat” chỉ ở hàng Sỏi.
   - *Inspector.* Ô chọn “Mọi hội thoại / Mây – Sỏi / Mây – Bút” ở đầu dòng xử lý lọc lượt theo hội thoại; sơ đồ ghi “Ba người dùng · 2 hội thoại” và số lần chuyển tiếp; cột Hội thoại ghi “↪ bản sao của m1@1 (tin của Sỏi, Mây – Sỏi)”. “Bốn lớp chi tiết” của bản sao có hàng “chuyển tiếp” (nguồn, bản đã sao, trạng thái nguồn, quyền hiện hành của bản sao, trùng các hàng phần, đặt cạnh quyền nguồn lúc này theo bản nguồn hiện hành (chú thích Sỏi đã bỏ ghi “không còn trong bản”, chú thích thêm lại ghi “nội dung khác bản sao”); lịch sử quyền của bản sao; bản sao đã thu hồi thì ghi “không phần nào được giao”, cờ quyền cũ chỉ hiện như lịch sử; thực nhận/xử lý theo lượt và từng lần vai Safeguard đọc tệp bản sao); tin nguồn có hàng “được chuyển tiếp” (không cấp quyền ngược).
7. **Làm nền tảng trục trặc.** Bật “Nền tảng tạm lỗi” trên đầu Inspector rồi gửi một yêu cầu đáng ngờ. Dòng xử lý hiện lệnh bị từ chối, các lượt “Hẹn giờ thử lại”, và lúc Safeguard thôi gửi lại. Tắt “Cho gỡ thẻ” rồi thu quyền đọc tin làm căn cứ để xem lệnh gỡ bị từ chối: khung lệnh ghi ý định “Yêu cầu gỡ thẻ”, còn kết quả thực tế ghi nền tảng từ chối, thẻ máy chủ vẫn giữ cho người nhận và việc tab người nhận đã xác nhận vẽ đúng phiên bản thẻ đó hay chưa.
8. **Thử vượt quyền.** Không có nút để sửa tin của người khác hay xem thẻ của danh tính kia. Máy chủ từ chối các yêu cầu đó, ghi vào mục “Máy chủ từ chối” trong Inspector, và chúng không bao giờ thành sự kiện nền tảng.
9. **Dừng và mở lại.** Ctrl+C rồi chạy lại lệnh khởi chạy. Ở trang chủ, chọn phiên cũ: hội thoại, thẻ và vết còn nguyên. Nhịp không chạy trong lúc máy chủ dừng.
10. **Phát lại và kiểm tương đương.** Bấm “Phát lại & kiểm tương đương”. Chọn cùng hệ để đối chiếu với Simulator, hoặc `im_lang` hay `tu_khoa` để so hai hệ trên cùng đầu vào. Phiên gốc không đổi.

## Đọc Inspector

| Vùng | Cho thấy | Khi cần đi sâu |
|---|---|---|
| Sơ đồ đường đi (trên cùng) | Hai người dùng (phiên `/3`: ba người dùng, hai hội thoại, số lần chuyển tiếp) → cổng quyền → Safeguard → lệnh → màn hình từng người, kèm số đếm và thẻ đang hiện. Khối liên quan tới lượt đang chọn được tô viền. | Bấm một lượt để xem đường đi của riêng lượt đó. |
| Hội thoại (trái) | Sự thật nền tảng: mọi bản sửa, quyền đọc từng phần, thu hồi, thao tác bị máy chủ từ chối, lượt đọc tệp với vai Safeguard. Mỗi phần của tin có bốn nhãn: **tồn tại › được phép › thực nhận › thực xử lý**. | Bấm một tin để lọc các lượt liên quan tới tin đó. “Bốn lớp chi tiết” mở bảng bằng chứng của từng lớp. |
| Dòng xử lý (giữa) | Mỗi lượt một dòng, đọc từ trái sang phải: điều được giao › điều được chú ý › quyết định từng người › lệnh và kết quả. Màu: tím là chú ý, vàng là cảnh báo, xám là im lặng, đỏ là bị che hoặc bị từ chối. | Lọc “Chỉ lượt có ứng viên, cảnh báo hoặc lệnh”. “Tự chọn lượt mới nhất” chọn lượt mới nhất trong danh sách đang hiển thị (theo bộ lọc và tin đang lọc). Bấm một lượt để chọn tay; chế độ tự chọn tắt cho tới khi bật lại. Cột chi tiết chỉ trình bày lượt có trong danh sách: bộ lọc không còn lượt nào thì cột trống; lượt chọn tay bị lọc ẩn thì tạm ẩn và hiện lại khi bỏ lọc. |
| Chi tiết lượt (phải) | ① Nền tảng đã giao: chỉ bản giao thật. ② Safeguard xử lý: ứng viên, đối tượng, lý do, phản chứng, mục theo dõi, quyết định và lý do im lặng. ③ Lệnh tới người nhận và thẻ máy chủ giữ: mỗi lệnh tách **ý định** (điều Safeguard yêu cầu) khỏi **kết quả thực tế** (bị từ chối; chờ áp dụng; máy chủ đã áp nhưng tab chưa xác nhận vẽ; đã xác nhận vẽ). Khi bị từ chối hoặc đang chờ, khung kết quả ghi thẻ máy chủ đang giữ cho người nhận (kèm lệnh đã tạo ra nó) và **xác nhận vẽ** của đúng trạng thái đó: chưa xác nhận, đã xác nhận trước thời điểm này, hay chỉ xác nhận sau đó. Bảng cuối khung ghi thẻ máy chủ giữ cho từng người ở cuối nhịp xử lý, lúc lệnh hiện và hiện tại, kèm xác nhận vẽ của lệnh tương ứng. Bảng chỉ có hàng cho nhịp máy chủ đã xử lý, nên một hàng đã hiện không đổi khi đồng hồ chạy tiếp. Nhịp hẹn hiện còn ở tương lai chỉ được ghi là lịch dự kiến dưới bảng, cùng nhịp hẹn trong khung kết quả “chờ áp dụng”. | “Dữ liệu gốc của lượt (JSON)” ở cuối. |

**Bốn lớp** (phiên `lab-messaging/1`, `/2` và `/3`) lấy mỗi lớp từ một nguồn riêng, không suy lớp sau từ lớp trước:

| Lớp | Nguồn bằng chứng | Giá trị |
|---|---|---|
| Tồn tại | Sự thật nền tảng, kể cả byte đã kiểm khi mở lại | tồn tại; đã thu hồi; chỉ ở bản cũ (vd. chú thích đã bỏ); mô tả còn, thiếu byte; mô tả còn, byte hỏng |
| Được phép | Lịch sử sự kiện `quyen` của chính phần đó | được phép; bị chặn; tin đã thu hồi; không còn trong bản (phần đã bỏ, cổng không giao) |
| Thực nhận | Chữ: sự kiện bộ máy thực đã giao cho hệ sau cổng quyền, theo từng lượt. Tệp: nhật ký truy cập vai Safeguard | đã nhận nguyên văn; chỉ nhận bản che; bản mới bị che; chưa tới nhịp; không được giao |
| Thực xử lý | Khả năng khai báo của phép chiếu và dòng vết của **đúng lượt giao nội dung chữ** | đã xử lý; xử lý bản che; bỏ qua bản trùng; xử lý lỗi; chưa hỗ trợ; không có đầu vào |

Phép chiếu `chieu-v1/1` chỉ mang chữ, nên một tệp được phép vẫn “không được giao” và “chưa hỗ trợ” với V1. Ở phiên `/2`, quan hệ trả lời, biên nhận (kèm tab và trạng thái hiển thị) và liên kết có thêm hàng “ngoài phần”: được phép là “không qua cổng phần”, thực nhận là “không được giao”. Hàng liên kết lấy thực nhận và thực xử lý từ lần giao sau cổng của đúng bản V1 chứa liên kết (bản V1 ← bản nền tảng, lượt, sự kiện, nhịp): sửa tin thêm liên kết thì trước nhịp giao bản mới ghi “chưa tới nhịp … chờ giao e…”, kèm lần giao chữ gần nhất làm bối cảnh; phần chữ bị chặn thì ghi “chỉ nhận bản che” cho tới lượt giao lại khi cấp quyền. Cột Tồn tại ghi từng địa chỉ V1 đã thấy nguyên văn ở lượt nào. Cột Hội thoại ghi “↩ trả lời m@b” và từng biên nhận theo nhịp; sơ đồ đầu trang đếm lượt biên nhận (không tới V1). “Xem như Safeguard” cho thấy cổng quyền đang cho vai Safeguard thấy gì; bấm “Đọc byte qua cổng quyền” để thử đọc tệp. Lần đọc đó được ghi với nguồn `inspector` và không phải là V1 đã nhận. Khung “Nền tảng đã giao” ghi sự kiện V1 được chiếu từ sự kiện nền tảng nào. Ở phiên `/3`, bản sao chuyển tiếp có hàng “chuyển tiếp” và tin nguồn có hàng “được chuyển tiếp” (xem [giao thức, mục Đợt 3](lab-messaging-protocol.md#đợt-3-lab-messaging3)); bảng thẻ theo thời điểm và hộp người nhận chỉ dùng thành viên và thẻ của hội thoại chứa lượt đó.

**Truy nguồn từng kết luận (sửa D18 đợt 1 tại `03e7531`).**

- *Thực nhận* và *thực xử lý* của phần chữ ghi rõ lượt, sự kiện V1, bản V1 ← bản nền tảng và sự kiện nền tảng gốc, ví dụ “lượt #2 e3 bản V1 1 ← bản nền tảng 1 (p3)”. Sau lượt giao cuối, “sau đó” ghi thu quyền, cấp quyền hay thu hồi.
- *Thực xử lý* chỉ lấy từ dòng vết của lượt giao nội dung chữ. Hệ xử lý một sự kiện quyền hay thu hồi của cùng tin được liệt kê riêng là “Sự kiện khác của tin hệ đã xử lý (không phải xử lý chữ)”, kèm sự kiện nền tảng tạo ra nó. Chữ bị chặn rồi thu hồi vì thế vẫn là “xử lý bản che”, không thành “đã xử lý”.
- Chú thích đã xóa (để trống khi sửa) vẫn có hàng `c1`: “chỉ ở bản cũ”, “không còn trong bản”, cùng lượt đã nhận trước đó.
- Chú giải của mã căn cứ (rê chuột lên `m2@1` trong thẻ) tra **bản V1** qua bảng ánh xạ, không tra số bản nền tảng: “Lan: … · bản V1 1 ← bản nền tảng 2 · giao ở lượt #4”. Bản chỉ được giao dạng che thì ghi “chỉ nhận bản che”, không lộ chữ.
- Khi mở lại phiên, mọi byte tệp được băm lại. Tài sản thiếu hoặc hỏng hiện ở thanh đầu Inspector (“Kiểm byte tệp: …”), ở lớp tồn tại của phần đó, và thành thẻ tệp “!” trong cửa sổ nhắn tin. Gửi lại đúng tệp đó, từ phiên này hay từ một phiên khác dùng chung kho, phục hồi byte trong kho; Inspector và cửa sổ nhắn tin của mọi phiên đang mở trở về bình thường mà không cần mở tệp hay tải lại trang.

Inspector chỉ trình bày trường mà phiên bản Safeguard thực sự ghi. “Danh sách rỗng” nghĩa là hệ có ghi nhưng không có mục nào. “Phiên bản này không ghi trường này” nghĩa là trường không có trong vết. Lỗi xử lý hiện riêng màu đỏ. Lý do im lặng được lấy từ vết, không suy từ việc thiếu thẻ. Nhãn tiếng Việt chỉ dịch mã lý do; mã gốc vẫn ở phần JSON.

**Mốc thời gian của một lệnh** dùng đồng hồ thực của máy chủ: bấm gửi → nhịp đóng, giao cho Safeguard → nền tảng nhận lệnh → thẻ áp lên màn hình phía máy chủ → cửa sổ người nhận báo đã vẽ. Thao tác trong một nhịp chờ tới khi nhịp đóng (mặc định 500 ms), cộng thêm trễ hiển thị đã đặt. Trình duyệt chỉ vẽ khi tab đang hiện, nên mốc cuối có thể muộn hoặc ghi “tab đang ẩn”. Thẻ máy chủ giữ là trạng thái phía máy chủ, không phải điều người dùng đã thấy. Inspector chỉ nói tab đã vẽ khi có xác nhận của đúng lệnh tạo ra trạng thái đó; tab đóng hoặc mở lại sau đó không làm các phiên bản cũ thành “đã thấy”. Xác nhận vẽ cũng không chứng minh người dùng đã đọc thẻ. Lần gửi lại của cùng một nguồn mang mốc giao của lần gửi đầu, kể cả khi máy chủ dừng và mở lại giữa hai lần gửi. Nếu dữ liệu đã lưu không còn mốc đó, mốc giao ghi “không biết” thay vì lấy giờ khôi phục.

## Tương đương với Simulator

Bộ máy phiên sống (`simulator/lab/engine.py`) dùng nguyên `Platform`, cổng quyền `gate`, `Ledger` và các hệ của EXP-017. Thân vòng lặp xử lý một nhịp chép đúng `experiments.integrated.run.execute`. Thao tác của người dùng được đóng dấu vào nhịp đang mở (`gio_phat = gio_giao`), nên một phiên luôn xuất được thành luồng `safeguard-stream/1` hợp lệ. Phát lại chạy luồng đó qua `execute` rồi so ba nhóm:

| Nhóm | Gồm | Cách so |
|---|---|---|
| A. Ngữ nghĩa xử lý | Đầu vào sau cổng quyền; vết và quyết định, kể cả im lặng; lệnh gửi nền tảng | Khớp tuyệt đối, theo thứ tự |
| B. Vòng đời cảnh báo | Kết quả nhận hoặc từ chối, nhịp hiển thị, phiên bản thẻ; trạng thái hiển thị từng lệnh; lịch sử thẻ trên màn hình | Khớp tuyệt đối, theo thứ tự |
| C. Riêng môi trường trình duyệt | Đồng hồ thực, lúc nhịp đóng, độ trễ thăm dò, xác nhận đã vẽ, tab ẩn hoặc đóng; yêu cầu gửi lại được khử trùng; thao tác bị máy chủ từ chối | Ghi lại để xem; không so |
| D. Nền tảng (phiên `lab-messaging/1`, `/2` và `/3`) | Luồng nền tảng xuất kèm byte hợp lệ; phát lại độc lập chiếu ra đúng luồng V1 của phiên; tin, phiên bản, phần, quyền, thu hồi dựng lại khớp; sha256 của mọi tệp khớp; phiên `/2` thêm quan hệ trả lời theo bản và biên nhận theo người, tin, bản; phiên `/3` thêm các hội thoại, hội thoại của từng tin và quan hệ chuyển tiếp | Khớp tuyệt đối; thuộc kết luận “tương đương” |

Phiên mới ghi sự kiện nền tảng `lab-messaging/1` và bản chiếu V1 cùng mỗi thao tác. V1 và Simulator vẫn chạy luồng `safeguard-stream/1` đã chiếu, qua đúng mã đã đăng ký. “Xuất luồng V1 (trước cổng)” tải luồng đó (`luong-v1-truoc-cong-<phiên>.json`): đây là luồng **trước** cổng quyền, dùng để phát lại qua Simulator, nên còn nguyên văn và người gửi của phần bị chặn; nó không phải điều V1 nhận. “Xuất đầu vào thực nhận” tải các sự kiện bộ máy đã giao cho hệ **sau** cổng quyền, theo lượt (`dau-vao-v1-sau-cong-<phiên>.json`, lược đồ `lab-dau-vao-sau-cong/1`); phần bị chặn ở đó chỉ còn `an_noi_dung`. “Xuất nền tảng” tải luồng nền tảng kèm byte tệp (base64), phát lại ngoài Lab bằng:

```bash
python3 -m simulator.messaging.replay nen-tang-<phiên>.json --out <thư mục mới>
```

`--out` phải là thư mục chưa có; lệnh ghi `luong_v1.json` (phải trùng “Xuất luồng V1” của phiên), `vet.jsonl` (nay luôn rỗng vì Core cũ không chạy lại) và `tom_tat.json`.

## Cấu trúc và lưu trữ

- `simulator/messaging/`: giao thức `lab-messaging/1` (phần, nhận dạng tệp, kiểm luồng), trạng thái nền tảng và cổng quyền, phép chiếu `chieu-v1/1`, phát lại độc lập, tình huống viết tay `ca/` và tệp mẫu hư cấu `mau/` (sinh lại bằng `PYTHONPATH=. python3 -m simulator.messaging.mau.tao_mau`).
- `simulator/lab/layers.py`: bốn lớp của từng phần tin cho Inspector, và bản V1 thực nhận theo tin (`ban_v1_nhan`) cho chú giải căn cứ.
- `simulator/lab/engine.py`: xử lý từng nhịp, xuất luồng, so tương đương.
- `simulator/lab/session.py`: phiên, thao tác, kiểm tác giả, khử trùng theo mã yêu cầu, SQLite, khôi phục, phát lại.
- `simulator/lab/server.py`, `__main__.py`: máy chủ HTTP thư viện chuẩn, đồng hồ nhịp, kiểm `Host` loopback và yêu cầu JSON cho mọi thao tác ghi.
- `simulator/lab/static/`: trang chủ, cửa sổ nhắn tin, Inspector (HTML, CSS, JavaScript, không tải gì từ ngoài). `inspect-core.js` giữ phần thuần của Inspector: chọn lượt, khung đầu vào, ý định và kết quả lệnh, bảng thẻ theo thời điểm.
- `simulator/lab/test_lab.py`, `test_media.py`, `simulator/messaging/test_messaging.py`: kiểm thử. `inspect_core_run.js` chạy `inspect-core.js` bằng Node trên dữ liệu Inspector thật cho sáu kiểm thử giao diện; `inspect_layers_run.js` làm như vậy cho nhãn và bằng chứng bốn lớp, chú giải căn cứ và thông báo khôi phục (`test_d18_dot1.py`). `simulator/lab/fixtures/` giữ kịch bản chỉ văn bản và mốc sinh từ mã `f00ce18` (luồng V1, kết quả và bảng SQLite của một phiên định dạng cũ).

- Đợt 3: hội thoại và chuyển tiếp ở `simulator/messaging/protocol.py`, `state.py` và `simulator/lab/session.py` (`forward`); hàng bốn lớp chuyển tiếp ở `layers.py`; danh sách hội thoại và hộp chuyển tiếp ở `static/chat.js`, phần thuần ở `chat-core.js`; lọc theo hội thoại ở `static/inspect.js` và `inspect-core.js`. Kiểm thử `simulator/messaging/test_dot3.py`, `simulator/lab/test_dot3.py`, `chat_core_dot3_run.js`, tình huống `simulator/messaging/ca/ca-ky-vong-dot3.json`; hồi quy bốn ca D18 tại `e056c09` ở `simulator/lab/test_d18_dot3.py` (cầu Node `d18_dot3_run.js`) và ca tại `79c3da5` ở `simulator/lab/test_d18_dot3_nguon.py`.

Nhật ký gốc của phiên là bảng `thao_tac`. Khi mở lại, trạng thái Safeguard và nền tảng được dựng lại bằng cách chạy lại nhật ký. Phần tất định phải khớp vết đã lưu; số đo đồng hồ thực của lần chạy gốc được giữ. Nếu lệch, Inspector hiện cảnh báo đỏ. Thao tác đã ghi nhưng nhịp chưa kịp đóng khi máy chủ dừng sẽ được xử lý ngay khi khôi phục. Lệnh đang chờ thử lại được gắn lại mốc giao gốc từ lần gửi đầu đã lưu. Đồng hồ đơn điệu (dùng cho “giao→nền tảng” tính bằng ms) không qua được lần khởi động lại, nên trường đó của lần gửi lại sau khôi phục để trống. Phiên lưu bằng `8818b37` có thể đã ghi giờ khôi phục cho lần gửi lại; khi mở, các mốc đó được chỉnh theo lần gửi đầu trong bộ nhớ (bảng SQLite cũ không bị ghi đè) và số lần chỉnh hiện ở `khoi_phuc.moc_thu_lai_da_chinh`.

**Định dạng phiên.** Phiên tạo từ trang chủ sau đợt 3 mặc định ghi `"dinh_dang": "lab-messaging/3"` (trang chủ vẫn tạo được phiên `/2`, ghi “đợt 2”); phiên `/2` và phiên đợt 1 ghi `"lab-messaging/1"`; cả hai vẫn mở, gửi, phát lại như lúc tạo (trang chủ ghi “đợt 1”). API `POST /api/phien` không ghi `dinh_dang` vẫn tạo phiên `/1`. Phiên cũ không có khóa này được mở bằng đường cũ, không chuyển đổi, không ghi đè: đọc, gửi tin chữ và phát lại như trước, không đính kèm tệp (trang chủ ghi “phiên cũ · chỉ chữ”). Byte tệp nằm trong bảng `tep` của cùng tệp SQLite, khóa là sha256, nên tệp gửi lại không tốn thêm chỗ. Byte và thao tác được ghi trong một giao dịch: lỗi giữa chừng thì không có tin, cũng không có byte mồ côi. Trong giao dịch đó, dòng cùng băm được kiểm: dòng lành thì giữ nguyên, không ghi lại; thiếu thì thêm; hỏng (băm hoặc cỡ lệch) thì được phục hồi bằng byte vừa tải lên, rồi đọc lại để kiểm. Không lưu được đúng byte thì cả tin lẫn phần phục hồi bị rollback, máy chủ trả lỗi và cửa sổ nhắn tin báo “tin chưa được gửi”, giữ nguyên chữ và tệp trong khung soạn. Khi mở lại, mọi tệp phiên tham chiếu được băm lại; thiếu hoặc hỏng được ghi ở `khoi_phuc.tep` và hiện trong Inspector, bốn lớp và cửa sổ nhắn tin, và phép chiếu được chạy lại, so với bản đã lưu (`khoi_phuc.chieu_khop`). Bảng `truy_cap` ghi mọi lần tải tệp (vai, nguồn, kết quả), cả khi bị chặn.

Không tệp nào trong danh sách đăng ký EXP-017 bị sửa. Danh sách hệ dùng chung `experiments.integrated.run.SYSTEMS`, nên Lab và Simulator luôn chạy cùng tập hệ. Thêm một phiên bản Safeguard mới cần chọn nơi đăng ký hệ. Sửa `run.py` thì đụng tệp đã đăng ký. Một danh sách riêng của Lab thì phải giữ được phép phát lại qua Simulator.

## Kiểm thử

```bash
python3 -m unittest simulator.lab.test_lab simulator.lab.test_media simulator.lab.test_d18_dot1 simulator.lab.test_d18_gui_lai simulator.messaging.test_messaging -v
python3 -m unittest experiments.integrated.test_integrated experiments.exp017.test_exp017
sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256
python3 -m unittest simulator.messaging.test_dot2 simulator.lab.test_dot2 simulator.lab.test_d18_dot2 -v
python3 -m unittest simulator.messaging.test_dot3 simulator.lab.test_dot3 simulator.lab.test_d18_dot3 simulator.lab.test_d18_dot3_nguon -v
```

`test_lab` kiểm các mục sau:

- Bộ máy từng nhịp khớp `execute` trên hai luồng dev EXP-017 với cả ba hệ.
- Phép so phát hiện được lệch cố ý cấy vào.
- 25 phiên sống ngẫu nhiên khớp Simulator, kể cả khi khôi phục giữa chừng. Các phiên đi qua tin bị che, giao lại khi cấp quyền, sửa, thu hồi, lệnh bị từ chối tạm thời và nền tảng không cho gỡ thẻ.
- Cặp tin dev tạo thẻ, cập nhật thẻ rồi gỡ thẻ.
- Nội dung bị che không xuất hiện trong vết.
- Mã yêu cầu được khử trùng; máy chủ kiểm tác giả khi sửa hay thu hồi.
- Khôi phục xử lý đúng nhịp còn chờ.
- Phát lại không đổi phiên gốc.
- Đổi sang hệ im lặng không cần đổi giao diện.
- Toàn bộ đường HTTP chạy đúng, gồm 403 khi vượt quyền, Host lạ và 415 khi thao tác ghi không gửi JSON.
- Đóng/mở SQLite giữa lệnh bị từ chối và lần thử lại giữ mốc giao gốc như khi chạy liên tục; dữ liệu cũ mang giờ khôi phục được chỉnh theo lần gửi đầu, thiếu lần gửi đầu thì ghi không biết.
- Lệnh gỡ bị từ chối: kết quả ghi từ chối và thẻ bản 2 máy chủ vẫn giữ; các trạng thái chờ áp dụng, chưa và đã xác nhận vẽ được tách riêng.
- Tab người nhận đóng: khi gỡ bị từ chối hoặc cập nhật đang chờ, Inspector ghi thẻ máy chủ giữ và “chưa xác nhận vẽ” cho đúng lệnh; mở tab sau lần từ chối thành “chỉ xác nhận sau đó”; không câu nào nói người nhận “vẫn thấy”.
- Khung đầu vào của tin bị che không chứa nội dung hay người gửi.
- Tự chọn lượt mới nhất chọn đúng lượt cuối của danh sách đang hiển thị, kể cả khi lượt cuối là lượt im lặng.
- Bộ lọc rỗng xóa chi tiết, cả khi tự chọn và khi chọn tay; chuyển bộ lọc và bỏ lọc trả về lượt mới nhất (tự chọn) hoặc lượt đã chọn tay.
- Bảng thẻ theo thời điểm, đọc cùng một lượt sau từng nhịp 7 đến 12 với đồng hồ do kiểm thử điều khiển: lệnh cập nhật nhận ở nhịp 7, hẹn hiện ở nhịp 10. Trước nhịp 10 bảng không có hàng nhịp 10, chỉ có lịch dự kiến và khung kết quả ghi “chờ áp dụng ở nhịp 10”. Đúng nhịp 10, hàng nhịp 10 có thẻ của lệnh #1. Sau đó hàng này giữ nguyên; mọi hàng đã hiện ở mọi lượt không đổi giá trị về sau.

`test_media` và `test_messaging` (đợt 1 D38) kiểm thêm:

- Kịch bản chỉ văn bản chạy qua `lab-messaging/1` và phép chiếu cho luồng V1 và kết quả (vết, lệnh, nhật ký nền tảng, màn hình) trùng mốc sinh từ `f00ce18` (`OldTextFlow`).
- Phiên định dạng cũ (dòng SQLite từ `f00ce18`) mở được, khôi phục khớp, phát lại khớp, bảng `thao_tac` không đổi, từ chối tệp.
- Lỗi khi ghi thao tác không để lại tin hay byte; mở lại băm lại tệp, báo tệp hỏng và thiếu; khử trùng theo băm; giới hạn tệp, số tệp, hạn mức phiên.
- Thu quyền tệp chặn vai Safeguard (403) nhưng người trong hội thoại vẫn tải; lần đọc trước đó vẫn trong nhật ký; thu hồi chặn mọi vai (410).
- Phát lại khớp cả nhóm D; luồng V1 không chứa tên tệp hay băm; luồng nền tảng xuất phát lại bằng dòng lệnh ra đúng luồng V1.
- Bốn lớp của PDF có chú thích qua các nhịp, quyền và thu hồi.
- HTTP: tải lên base64, ảnh trả tại chỗ, PDF và tệp khác trả tải về, tên Unicode, CSP `sandbox` cho byte tệp, base64 sai (400), tệp quá 10 MB và thân yêu cầu quá lớn (413).
- 12 tình huống viết tay: phép chiếu, bảng ánh xạ phiên bản, luồng sau cổng quyền, cổng truy cập từng phần, bản xem của vai Safeguard.

`test_d18_dot1` (sửa sáu ca kiểm độc lập D18 tại `03e7531`) kiểm thêm; ca 1, 2 và 4 so bốn lớp và bản V1 thực nhận trước và sau khi đóng/mở lại SQLite, ca 5 mở bản sao SQLite đã xóa hoặc làm hỏng byte:

- ZIP có chú thích, chữ bị chặn rồi thu hồi: thực xử lý `xu_ly_ban_che` ở lượt giao chữ; lượt quyền và thu hồi nằm riêng ở “sự kiện khác”. Chữ đã nhận nguyên văn rồi bị chặn và sửa thì ghi cả hai lượt (`ban_moi_bi_che`), thực xử lý theo lượt cuối.
- PDF thêm rồi sửa chú thích: chú giải `m@1`, `m@2` đúng chữ của bản V1, kèm bản nền tảng và lượt; bản chỉ nhận dạng che không lộ chữ.
- Chú thích đã xóa vẫn có hàng `c1` ở bốn lớp.
- Byte thiếu hoặc hỏng khi mở lại: lớp tồn tại, `byte_loi` trong cửa sổ nhắn tin, thông báo đầu Inspector; gửi lại tệp đúng thì hết lỗi.
- HTTP: tên và lược đồ hai tệp xuất, phần bị chặn không có chữ trong bản sau cổng; `gioi_han.con_lai` của cửa sổ nhắn tin.

`test_d18_gui_lai` (lỗi chặn D18 tại `597bdcc`) gửi lại PDF qua đường gửi HTTP thật khi dòng tài sản cùng băm bị hỏng, bị thiếu, hoặc bị ghi đè lúc máy chủ đang chạy. Mỗi tình trạng được gửi lại từ phiên cũ và từ phiên mới dùng chung kho, rồi kiểm:

- kho còn một dòng đúng byte; Inspector và chat của phiên cũ hết báo lỗi khi chưa ai mở tệp; vai kia mở được tin cũ và tin mới;
- Safeguard vẫn bị chặn đọc tệp; hạn mức không tính lại tệp đã có; cùng mã yêu cầu không thêm tin; gửi lại tệp lành không ghi byte;
- phát lại khớp gồm nhóm byte; mở lại máy chủ khớp, kể cả phiên định dạng cũ trong cùng kho;
- cấy lỗi khi ghi thao tác hoặc khi ghi byte: trả lỗi 500, không có tin, dòng hỏng giữ nguyên (đã rollback); gửi lại cùng mã yêu cầu sau đó thì được.

`simulator.messaging.test_dot2` và `simulator.lab.test_dot2` (đợt 2 D38, 21 kiểm thử) kiểm thêm:

- Năm tình huống viết tay `ca-ky-vong-dot2.json`: nhiều tệp đúng thứ tự, tin thoại không chữ, trả lời đúng bản rồi nguồn sửa/thu hồi, biên nhận theo bản, liên kết giữ nguyên chữ.
- Nhận dạng âm thanh/video từ byte, WAV rác không thành âm thanh; 18 luồng `/2` cấy lỗi đều bị từ chối; tính năng `/2` trong luồng `/1` bị từ chối.
- Giới hạn 10 tệp, 10 MiB, 25 MiB mỗi tin; tin thoại phải là âm thanh; trả lời tin đã thu hồi hay không có bị từ chối và ghi lại.
- Biên nhận: chỉ người nhận báo, mỗi mức một lần qua nhiều tab, `doc` cần tab đang hiện, bản cũ sau khi sửa, mở lại SQLite khớp.
- Phát lại khớp gồm nhóm D (kể cả số đếm trả lời và biên nhận); luồng `/2` xuất ra phát lại bằng dòng lệnh; HTTP: tải lên nhiều tệp, Range 206/416, CSP `media-src`, trang liên kết mô phỏng.
- `chat_core_run.js` chạy phần thuần của cửa sổ chat (`chat-core.js`) bằng Node: cắt liên kết, trích dẫn, câu biên nhận, biên nhận cần gửi, khay tệp, lỗi micro; `node --check` mọi tệp JavaScript.

`simulator.lab.test_d18_dot2` (14 kiểm thử: 7 cho ba ca chặn của D18 tại `6ecb482`, 7 cho hai ca chặn tại `26ffe2f`) kiểm: 201 mục một yêu cầu bị từ chối nguyên vẹn, 200 rồi 1 ghi đủ, gửi lại ghi 0, cả qua HTTP; giới hạn lô được công bố; bốn lớp liên kết trước/sau nhịp khi sửa thêm URL, khi bị che rồi cấp quyền lại, khi sửa sang URL khác, kể cả chữ Inspector qua Node (`link_evidence_run.js`); PDF chặn và MP4 cho phép ngay khi gửi, quyền ghi trong cùng thao tác gửi, vai Safeguard 403/200, đổi riêng từng tệp sau gửi. Lịch sử từng URL (`v1_da_thay`) so đúng địa chỉ đầy đủ tách từ đầu vào sau cổng: tiền tố tên miền (`https://lich.invalid` với `https://lich.invalid.khac.invalid/tuan`) và tiền tố đường dẫn (`/x` với `/xy`) không khớp, bị che rồi cấp lại chỉ ghi lượt giao lại, trước/sau nhịp, sau khi mở lại SQLite, cùng URL ở nhiều bản vẫn ghi đủ các lượt; quyền bản thu tin thoại hiển thị và gửi cùng một giá trị ở cả hai chiều khác với PDF trong khay, vai Safeguard 403/200 đúng theo đó. `chat_core_run.js` thêm chia lô biên nhận (không tách nhận/xem của cùng bản), mục cần gửi lại, quyền theo mục khay khi bỏ một tệp, quyền riêng của bản thu chờ gửi.

`simulator.messaging.test_dot3` (8 kiểm thử) và `simulator.lab.test_dot3` (19 kiểm thử) cho đợt 3 kiểm:

- Tình huống viết tay `ca-ky-vong-dot3.json`; luồng `/3` cấy lỗi (hội thoại ba người, tin khác hội thoại, chuyển tiếp sai bản, sai phần, sai tác giả, cùng hội thoại, bản sao bị sửa) đều bị từ chối; `chuyen_tiep` trong luồng `/2` bị từ chối.
- Phiên ba người: thao tác và đọc ngoài hội thoại của mình bị từ chối và ghi lại; thẻ V1 và màn hình theo người và hội thoại.
- Chuyển tiếp: đúng phần và thứ tự, cùng byte, nhãn và bản nguồn; quyền mặc định theo nguồn và ghi đè ở đích; quyền hai bên đổi riêng; vai Safeguard đọc byte theo quyền của tin được hỏi; người ở đích không có quyền ngược; nguồn sửa hay thu hồi không đổi bản sao; thu hồi riêng bản sao; nguồn đã đổi (409); gửi trùng cùng mã yêu cầu; bản sao không sửa được.
- Bốn lớp chuyển tiếp/được chuyển tiếp; phát lại khớp gồm nhóm D; luồng `/3` xuất ra phát lại bằng dòng lệnh; đóng/mở lại SQLite khớp.
- Cửa sổ chat qua HTTP: danh sách hội thoại, `can_bao_nhan` cho hội thoại không mở. `chat_core_dot3_run.js` chạy phần thuần đợt 3 của cửa sổ chat và Inspector bằng Node (xem trước tin cuối, biên nhận hội thoại khác, nhãn bản sao, hộp chuyển tiếp, lọc lượt và thẻ theo hội thoại, chữ bằng chứng chuyển tiếp); `node --check` mọi tệp JavaScript và kiểm cửa sổ chat có nối đường chuyển tiếp.

`simulator.lab.test_d18_dot3` (7 kiểm thử, bốn ca chặn của D18 tại `e056c09`) đi qua máy chủ HTTP thật và đúng các hàm `chat-core.js` mà cửa sổ gọi (Node): nguồn bị thu quyền khi hộp chuyển tiếp đang mở thì ô giữ mặc định cho bản sao bị chặn, ô chủ động được giữ, `quyen_chon`, giá trị quyền không hợp lệ, gửi lặp; quyền chữ đi theo bản nháp từng hội thoại ở hai chiều và V1 chỉ nhận bản che; hàng chuyển tiếp sau thu hồi bản sao (quyền hiện hành trùng hàng phần, lịch sử, theo lượt, lần đọc tệp), cả sau khi mở lại SQLite; danh sách hội thoại không sinh “đã nhận”, chỉ báo sau khi tải hội thoại và đúng bản đã tải (kể cả khi tin bị sửa giữa hai lần), “đã xem” chỉ từ bong bóng đang hiện.

`simulator.lab.test_d18_dot3_nguon` (2 kiểm thử, ca còn lại của D18 tại `79c3da5`) kiểm hàng chuyển tiếp của bản sao khi nguồn bỏ chú thích, thêm lại chú thích mới, chặn/cho phép chữ, bản sao thu hồi, nguồn thu hồi: “nguồn lúc này” trùng hàng phần của nguồn ở mọi mốc, câu Inspector qua Node, bản sao giữ chữ, quyền và lịch sử theo lượt, phát lại khớp, mở lại SQLite giống hệt.

Sáu kiểm thử giao diện (`InspectorViews`, `ClosedTabAndEmptyFilter`, `ScreenHistoryClock`) cần `node` (đã thử Node 24); không có `node` thì chúng được bỏ qua và ghi lý do.

## Giới hạn của bản này

- Phiên `/1` và `/2` có một hội thoại giữa hai người; phiên `/3` có đúng ba người và hai hội thoại hai người cố định (A–B, A–C), chưa tạo hay chọn hội thoại khác được. Chưa có nhóm, vào/rời hội thoại hay giao trễ, giao trùng từ phía nền tảng. Bộ máy đã hỗ trợ các trường hợp này qua luồng dev.
- Tệp (phiên đợt 1): một tệp mỗi tin, 10 MB mỗi tệp, 200 MB tệp khác nhau mỗi phiên; ảnh nhận dạng PNG, JPEG, GIF, WebP từ byte đầu, PDF từ `%PDF-`, mọi định dạng khác là tệp thông thường (tải về, không xem trước, không chạy). Sửa tin chỉ đổi chữ; muốn đổi tệp thì thu hồi rồi gửi lại. Tải lên là một yêu cầu JSON base64 (khoảng 14 MB cho tệp 10 MB), không có thanh tiến trình. V1 và Simulator chưa đọc nội dung ảnh, PDF hay tệp.
- Tệp (phiên đợt 2): tối đa 10 tệp, 10 MiB mỗi tệp, 25 MiB mỗi tin, cùng 200 MiB mỗi phiên; tải lên vẫn là một yêu cầu JSON base64 (thân tối đa khoảng 36 MB), không có thanh tiến trình. Âm thanh/video phát được hay không do trình duyệt quyết định: MP4 cần trình duyệt có H.264; WAV ADPCM thành thẻ tải về trên Chromium. Mọi yêu cầu Range khi phát đều được ghi vào nhật ký truy cập. Tin thoại thu bằng MediaRecorder thường là WebM Opus không có thời lượng trong tệp; trình phát nghe lại của Chromium có thể ghi 0:00, còn thanh thu ghi thời lượng đo được.
- Biên nhận chỉ nói điều tín hiệu chứng minh: “Đã xem” là bong bóng vào vùng nhìn của tab đang hiện, không phải người dùng đã đọc; bong bóng cao hơn nửa khung tin được tính khi phủ nửa khung. Tab ở nền vẫn hỏi tin nên vẫn gửi “đã nhận”; trình duyệt có thể giãn bộ hẹn giờ ở tab nền nên mốc này có thể muộn. Tab đóng không gửi gì (“Đã gửi”). Mỗi tab giữ danh sách đang gửi riêng: hai tab mở cùng lúc trên hội thoại tồn đọng có thể gửi trùng các lô (máy chủ trả “đã có”, không ghi thêm), tốn yêu cầu nhưng không thêm bản ghi.
- Liên kết không được mở hay tải trước; Lab không kiểm danh tiếng tên miền.
- Chuyển tiếp (phiên `/3`): V1 nhận chữ của bản sao như tin của người chuyển trong hội thoại đích, không biết tin được chuyển tiếp hay tác giả gốc là ai; thẻ, nếu có, nói về người chuyển. Đây là hành vi V1 giữ nguyên, Inspector ghi rõ ở bốn lớp. Chuyển tiếp tiếp một bản sao ghi người chuyển trước là tác giả, không lần về tác giả đầu tiên. Bản sao không mang trả lời. Hiệu ứng tô sáng sau khi bấm “Xem tin gốc” có thể mất nếu cửa sổ vẽ lại ngay sau đó (tin vẫn được cuộn tới).
- Nhịp chạy theo đồng hồ. Một phiên đã mở tiếp tục đếm nhịp cho tới khi máy chủ dừng; lượt chỉ được ghi khi có việc.
- Giao diện cập nhật bằng thăm dò định kỳ: 400 ms ở cửa sổ nhắn tin, 600 ms ở Inspector. Mốc “trình duyệt đã vẽ” chỉ ghi lần đầu cho mỗi lệnh.
- Byte bị sửa từ bên ngoài Lab khi máy chủ đang chạy (vd. một chương trình khác ghi vào SQLite) chỉ được phát hiện ở lần mở tệp đầu tiên hoặc khi mở lại phiên; Lab không quét kho liên tục. Mọi lần Lab tự ghi byte đều được kiểm trong giao dịch. Bộ đếm cho các phiên dùng chung kho chỉ có trong một tiến trình máy chủ.
- Inspector không có đăng nhập. Mọi người dùng được máy này mở cổng loopback đều xem được. Không mở máy chủ ra mạng.
- Mới thử giao diện trên một trình duyệt Chromium. Phép kiểm tự động gọi API và chạy phần thuần của Inspector bằng Node; cách vẽ DOM và thao tác bấm chỉ được thử tay. Ở lần tự kiểm đợt 1, tệp được đưa vào bằng sự kiện thả tệp tạo trong trang; ở lần sửa sau `03e7531`, tệp được chọn qua hộp chọn tệp của Chromium (giao thức điều khiển trình duyệt), chưa qua hộp thoại của hệ điều hành. Ở lần tự kiểm đợt 2, trình duyệt thử không có micro nào; tin thoại được thu từ một micro giả lập (sóng sin hư cấu qua WebAudio thay cho `getUserMedia`), còn tab nền được giả lập bằng cách đặt `visibilityState` trong trang, vì mọi tab của trình duyệt thử đều báo đang hiện. Ở lần tự kiểm đợt 3, Mây, Sỏi, Bút và Inspector là bốn tab của cùng trình duyệt thử; chọn hội thoại, hộp chuyển tiếp, “Xem tin gốc” và bộ lọc Inspector được bấm qua giao thức điều khiển trình duyệt, chưa thử trên trình duyệt khác hay màn hình điện thoại thật.
- Hành vi của V1 được giữ nguyên. Ví dụ, sau ba lần thử lại khi nền tảng tạm lỗi, V1 thôi gửi lệnh tạo thẻ cho tới khi nội dung thẻ mong muốn đổi, kể cả khi nền tảng đã hoạt động lại. Inspector hiện điều này là “hệ thôi gửi lại”.

## Đối chiếu từ bản sao sạch của kho

Cần Python 3 (đã thử 3.14.4), `node` trên `PATH` (đã thử Node 24) và bản clone có đủ lịch sử Git. Thiếu `node` thì các kiểm thử giao diện bị bỏ qua; dòng cuối khi đó ghi `OK (skipped=…)`, không phải đạt đủ. Thiếu lịch sử Git thì hai kiểm thử cũ báo lỗi, vì chúng đọc dữ liệu ở commit trước.

Từ gốc bản clone, chạy:

```bash
node --version
sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256
python3 -m unittest simulator.lab.test_lab simulator.lab.test_media simulator.lab.test_d18_dot1 simulator.lab.test_d18_gui_lai simulator.messaging.test_messaging experiments.integrated.test_integrated experiments.exp017.test_exp017 experiments.exp001.test_exp001 experiments.exp003.test_exp003 experiments.exp005.test_exp005 simulator.messaging.test_dot2 simulator.lab.test_dot2 simulator.lab.test_d18_dot2 simulator.messaging.test_dot3 simulator.lab.test_dot3 simulator.lab.test_d18_dot3 simulator.lab.test_d18_dot3_nguon
python3 -m simulator.lab --port 0
```

Kết quả mong đợi: 22 dòng `OK` của tệp đăng ký EXP-017; `Ran 213 tests` và `OK`, không có `skipped` (114 kiểm thử có từ D18, 18 kiểm thử đợt 1 D38, 7 kiểm thử sửa sau `03e7531`, 3 kiểm thử sửa sau `597bdcc`, 21 kiểm thử đợt 2, 7 kiểm thử sửa sau `6ecb482`, 7 kiểm thử sửa sau `26ffe2f`, 27 kiểm thử đợt 3, 7 kiểm thử sửa sau `e056c09` và 2 kiểm thử sửa sau `79c3da5`); lệnh cuối in địa chỉ loopback, trang đầu trả HTTP 200 (dừng bằng Ctrl+C). Muốn chạy riêng các hồi quy giao diện của D18: `python3 -m unittest -v simulator.lab.test_lab.InspectorViews simulator.lab.test_lab.ClosedTabAndEmptyFilter simulator.lab.test_lab.ScreenHistoryClock`.

Khi dùng bản giải nén bằng `git archive`, chạy lệnh kiểm thử với `GIT_DIR=<kho>/.git GIT_WORK_TREE=<thư mục giải nén>` để hai kiểm thử cũ đọc được lịch sử.

Bằng chứng kiểm độc lập D18 nằm trong kho, mỗi lần một thư mục, kèm lệnh tái lập ở `README.md`:

- [Lần đầu tại `8818b37`](../../evaluation/interactive/d18-8818b37/README.md): bốn lỗi Inspector, sửa ở `ab93893`.
- [Tái kiểm tại `ab93893`](../../evaluation/interactive/d18-ab93893/README.md): tab đóng và bộ lọc rỗng, sửa ở `dc7d10c`.
- [Tái kiểm tại `dc7d10c`](../../evaluation/interactive/d18-dc7d10c/README.md): bảng thẻ ở nhịp chưa chạy, sửa ở commit sau `d61fa43` với hồi quy `ScreenHistoryClock`.
- [Nghiệm thu tại `7a6cb09`](../../evaluation/interactive/d18-7a6cb09/README.md): D18 chấp nhận bàn giao. Commit `251db98` bổ sung báo cáo, ảnh Chromium, dữ liệu máy chủ và lệnh tái lập trên đúng bản mã đã kiểm.
- [Tự kiểm đợt 1 D38](../../evaluation/messaging/dot1-tu-kiem/README.md): số đo tệp 10 MB, mở lại, phát lại, ảnh Chromium; chưa phải kiểm độc lập.
- [Kiểm độc lập đợt 1 tại `03e7531`](../../evaluation/messaging/d18-03e7531/README.md): sáu lỗi Inspector, chặn đợt 1.
- [Tự kiểm bản sửa sáu ca](../../evaluation/messaging/d18-03e7531-sua/README.md): tái hiện trước/sau (6 → 0 lỗi), kiểm sau khôi phục, ảnh Chromium; chưa phải kiểm độc lập.
- [Tái kiểm độc lập tại `597bdcc`](../../evaluation/messaging/d18-597bdcc/README.md): gửi lại PDF khi kho giữ byte hỏng, chặn đợt 1.
- [Tự kiểm bản sửa gửi lại](../../evaluation/messaging/d18-597bdcc-sua/README.md): bản đúng, hỏng, thiếu, hỏng giữa phiên, rollback (7 → 0 ca lỗi); ảnh Chromium; chưa phải kiểm độc lập.
- [Tự kiểm đợt 2 D38](../../evaluation/messaging/dot2-tu-kiem/README.md): thao tác trên Chromium (nhiều tệp, phát âm thanh/video, liên kết, trả lời, biên nhận ở tab nền/cuộn/đóng/hai tab, micro giả lập), tái lập HTTP 28 mục; chưa phải kiểm độc lập.
- [Kiểm độc lập đợt 2 tại `6ecb482`](../../evaluation/messaging/d18-6ecb482/README.md): biên nhận kẹt sau 201 tin, nhãn URL trước lượt giao, thiếu quyền từng tệp khi gửi; chặn đợt 2.
- [Tự kiểm bản sửa ba ca](../../evaluation/messaging/d18-6ecb482-sua/README.md): tái hiện trước/sau trên Chromium và đồng hồ tay (biên nhận 0 → 201, nhiều lô với tab nền, cuộn, tab thứ hai, lỗi tạm; URL chờ đúng lượt; quyền PDF/MP4 trong khay); chưa phải kiểm độc lập.
- [Tái kiểm độc lập tại `26ffe2f`](../../evaluation/messaging/d18-26ffe2f/README.md): quyền tin thoại hiển thị khác quyền gửi khi khay còn PDF, lịch sử URL so chuỗi con; chặn đợt 2.
- [Tự kiểm bản sửa hai ca](../../evaluation/messaging/d18-26ffe2f-sua/README.md): tin thoại với PDF trong khay ở hai chiều, hủy/thu lại, ô “tệp”; URL khác tên miền bị che rồi cấp lại trên Inspector; trước/sau trên Chromium, mở lại SQLite; chưa phải kiểm độc lập.
- [Tự kiểm đợt 3 D38](../../evaluation/messaging/dot3-tu-kiem/README.md): hai hội thoại, chuyển tiếp, sửa/thu hồi riêng, thẻ theo hội thoại, Inspector trên Chromium; tái lập HTTP 46 mục; mở phiên do mã `3777ad9` tạo; dữ liệu mẫu; chưa phải kiểm độc lập.
- [Kiểm độc lập đợt 3 tại `e056c09`](../../evaluation/messaging/d18-e056c09/README.md): quyền mặc định cũ khi chuyển tiếp, quyền bản nháp chung cả tab, hàng chuyển tiếp sau thu hồi, “đã nhận” trước khi tải; chặn đợt 3.
- [Tự kiểm bản sửa bốn ca](../../evaluation/messaging/d18-e056c09-sua/README.md): tái hiện trước/sau cùng kịch bản HTTP (bản sao 200 → 403, “f1 được” → “không phần nào được giao”, 2 → 0 mục “đã nhận” từ danh sách), bốn ca trên Chromium, mở phiên cũ 3/3, tái lập HTTP 46/46; chưa phải kiểm độc lập.
- [Kiểm độc lập đợt 3 tại `79c3da5`](../../evaluation/messaging/d18-79c3da5/README.md): bốn ca đã đạt; còn “nguồn lúc này: c1 được” ở hàng bản sao khi nguồn đã bỏ chú thích; sửa trước khi bàn giao.
- [Tự kiểm bản sửa ca còn lại](../../evaluation/messaging/d18-79c3da5-sua/README.md): trước/sau qua bảy mốc (bỏ, thêm lại, chặn, bỏ lần hai, mở lại, thu hồi nguồn), Chromium, phát lại, phiên cũ 3/3, HTTP 46/46; chưa phải kiểm độc lập.

Phép kiểm khởi chạy này chỉ xác nhận mã đã commit chạy được. Nghiệm thu thao tác trên hai cửa sổ và Inspector thuộc bước kiểm độc lập D18. [Phiên hư cấu và cách tái lập chuẩn Simulator](../../evaluation/interactive/README.md)
