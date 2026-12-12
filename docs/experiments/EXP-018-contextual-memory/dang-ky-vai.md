# EXP-018 · Đăng ký D18 cho phép đọc và cập nhật vai

**Duyệt viết và kiểm dev.** Câu hỏi thực nghiệm là một bộ đọc tiếng Việt cố định có lấy đúng cụm biểu thị mỗi vai từ lời kể hư cấu không, và cùng một bộ cập nhật có dùng lời giải thích mới đúng người, đúng nguồn không. Lô độc lập chỉ được mở sau khi mã và dev đã khóa, qua cổng dưới đây. [Đề nghị tại eb0f6cd](vai-qua-luot.md) · [Quy trình D18](../../decisions.md#d18-quy-trình-và-nguyên-tắc-chọn-thực-nghiệm)

## Điều biết trước khi chạy

Gọi R là bộ đọc xác định, X = R(S) là bản ghi tại tin nguồn, P là phép bỏ đoạn chữ ở cả hai ô vai và U là bộ cập nhật. Khi S và danh tính người tham gia bất biến, đọc lại và phục hồi X đều cho U cùng đầu vào. Hai nhánh phải bằng nhau, kể cả khi cùng sai.

Nếu hai lời kể có cùng P(X), cùng danh tính, tin xen và Q, mọi U xác định chỉ nhận các dữ kiện này buộc phải trả cùng kết quả. Khi hai đáp án khác nhau, ít nhất một kết quả sai. Đảo hai tên đã xác định không chứng minh được điều này vì thứ tự ô còn nguyên. Một ví dụ **dev** đủ điều kiện là “Khi bạn ấy đến, Lan nhờ người kia giữ sân” và “Khi người kia đến, Lan nhờ bạn ấy giữ sân”. Cho biết hai cách gọi chỉ hai người khác nhau. Dùng cùng mã bản S ở hai hội thoại giả định, cùng lời trả lời của người kể xác định “bạn ấy” là Hà. Nếu đọc đúng, bản rút gọn đều giữ Lan ở ô thứ nhất và để ngỏ ô thứ hai. Chỉ trong lời kể thứ hai mới đủ căn cứ gán Hà vào ô thứ hai. Giới hạn này cũng áp dụng cho hai phân phối dự đoán giống nhau của một bộ cập nhật ngẫu nhiên, nếu đòi luôn đúng cả hai.

**Điều còn phụ thuộc dữ liệu.** Ngay cả khi còn nguyên S, bộ đọc có thể đánh tráo vai trong “Hà được Lan nhờ giữ sân”. Ngược lại, nếu Q ghi thẳng “Người được nhờ giữ sân là Hà” và nhắm đúng S, bản rút gọn có thể đủ. Nếu Q trả lời một chuyện khác, cùng tên Hà và cùng cách gọi chưa đủ để sửa S. Những ví dụ công khai này dùng cho dev. Thắng ở một cặp có đầu vào trùng sau khi bỏ đoạn chỉ minh họa giới hạn ở trên. Giá trị của lô là tìm điểm hỏng thực tế của R hoặc U trên cách viết độc lập, kể cả trường hợp giữ đoạn vẫn sai hoặc bỏ đoạn vẫn đúng.

## Giao diện khóa cho Lead

Từ gốc kho, điểm vào là `python3 -m experiments.exp018.run --input IN.json --output OUT.json`. Một lượt chạy CPU cục bộ bằng thư viện chuẩn. Tệp đích là đường dẫn mới. Ghi một tài liệu JSON UTF-8 khi đủ kết quả. Dữ liệu vào có dạng sau (ví dụ dev).

```json
{"schema":"d18-vai-in/1","ca":[{"ca":"v0","nguoi":{"m":"Mai","l":"Lan","h":"Hà","k":"Kim"},"tin":[
  {"tin":"s","ban":1,"gui":"m","chu":"Lan nhờ bạn ấy giữ sân.","tra_loi":null},
  {"tin":"i","ban":1,"gui":"k","chu":"Sân đã mở cửa.","tra_loi":null},
  {"tin":"q","ban":1,"gui":"m","chu":"Bạn ấy trong tin trước là Hà.","tra_loi":{"tin":"s","ban":1}}
]}]}
```

Mỗi ca độc lập có đúng ba tin S, I, Q theo thứ tự. Mọi tin là văn bản còn quyền, một bản bất biến; cặp (tin, ban) có nghĩa trong phạm vi ca. Bảng người chỉ ánh xạ mã sang tên hiển thị duy nhất. Các mã là dữ liệu mờ. Chỉ bộ điều phối thấy mã ca, lô, vị trí và kết quả nhánh. Không tra cứu ca khác hay lưu trạng thái giữa ca. Không chuyển nhãn, nhóm cặp, tập tên đoán sẵn hoặc kết quả lần đọc thứ nhất vào lần đọc lại.

- Hàm thuần `doc_s(nguoi, s)` chỉ nhận bảng tên và một tin S. Trả `{"s":{"tin":"s","ban":1},"menh_de":true,"vai":[{"id":"l","doan":[0,3,"Lan"]},{"id":null,"doan":[8,14,"bạn ấy"]}]}` cho ví dụ. Hai ô luôn theo thứ tự **người nhờ, người được nhờ**. ID là mã người hoặc null. Đoạn là [đầu, cuối, chữ gốc], tính theo Python trên chuỗi Unicode gốc, không gồm vị trí cuối. Khi không tìm được đoạn, ghi null. Khi không tìm được mệnh đề, ghi false cùng hai ô null cả ID lẫn đoạn. Nhận ra mệnh đề có vai chưa xác định vẫn ghi true. Không có trường phụ để mã hóa đoạn.
- Hàm thuần `cap_nhat(nguoi, ban_ghi, i, q)` nhận đúng bốn đối số. Nhánh `doc_lai` tính lại R(S), `giu_doan` phục hồi bản ghi S bằng JSON, `bo_doan` lấy cùng bản phục hồi và đặt cả hai trường doan thành null, kể cả vị trí lẫn chữ. Dùng bản sao riêng cho mỗi nhánh. ID người, thứ tự, menh_de, mã bản S giữ nguyên. U không thấy tên nhánh, S gốc, lời phân tích cũ hoặc kho tin. Cả ba nhánh dùng cùng một mã U và có thể suy vai từ lời Q nói thẳng. Khi có nhiều cách gán còn phù hợp, giữ ngỏ.
- U trả `{"vai":[{"id":"l","nguon":[{"tin":"s","ban":1}]},{"id":"h","nguon":[{"tin":"s","ban":1},{"tin":"q","ban":1}]}],"vet":{"nham": {"tin":"s","ban":1},"doan_q":null,"o":1,"ly_do":"..."}}` (hình dạng minh họa). Vết ghi đích mà U thật sự hiểu, đoạn Q được dùng theo cùng quy ước chỉ số, ô được cập nhật (0 hoặc 1) và tên quy tắc hoặc lý do dừng. Ghi null cho từng mục chưa xác định. Nếu U đổi cả hai ô, `o` là [0,1]. Vết chỉ đi ra bộ điều phối. Không cần biết nhãn để giải thích vì sao hệ dừng.
- Đầu ra gốc là `{"schema":"d18-vai-out/1","ca":[...]}`. Mỗi ca có đúng `ca, tai_s, nhanh`. `tai_s` là bản ghi R(S) chụp trước khi giao I, Q. `nhanh` là object ba khóa như trên. Mỗi nhánh có `dau_vao` là ảnh chụp bản ghi thực sự đưa vào U và `ket_qua` là đối tượng U trả. Ở S, ID có giá trị tự dẫn bản S; ID null không phát biểu danh tính. Ở Q, người chưa rõ có ID null và danh sách nguồn rỗng. Với người đã xác định, liệt kê nguồn tối thiểu thực sự dùng. Trường vết có thể dẫn căn cứ giữ ngỏ. Không đánh đồng giữ ngỏ với thiếu vết.

## Phiếu, cách tính và cách định vị lỗi

Reviewer đã lập mười cặp hư cấu (20 hội thoại, 40 ô vai mỗi mốc). Phiếu riêng khóa trước implementation, ghi nhãn S chỉ từ tiền tố S, đoạn gốc chấp nhận được ở từng ô, nhãn Q từ tiền tố S–I–Q, tập các bộ nguồn tối thiểu chấp nhận, và nhóm so cặp. Các cách viết gồm đảo vai, cách kể tương đương, tự xưng, lời làm rõ trực tiếp hoặc qua vai, nhắm chuyện khác và còn nhiều khả năng. Mỗi cặp là một đơn vị so sánh có chủ đích. Mã ca và thứ tự không biểu thị đáp án. Danh tính nêu trong lời làm rõ được chấm theo lời người kể. Lô này chưa xét độ tin cậy của người kể, thu hồi quyền, thay phiên bản hay phát hiện sự kiện ngoài nguồn đã cấp.

1. Chấm **S một lần**. Với từng ô, so ID (kể cả null) và so riêng đoạn với các khoảng đã niêm. Kiểm tra chuỗi cắt khớp nguyên văn, đúng vai, đúng lần xuất hiện. Đếm số ca bỏ cả mệnh đề riêng. Đúng ID chưa chứng minh đã đọc đúng đoạn, đặc biệt khi ID còn null.
2. Chấm Q riêng theo nhánh và vai. Mỗi ô có đúng một loại điểm chính: đúng cả ID và nguồn, nhầm người, gán khi chưa đủ, giữ ngỏ dù đủ, hoặc đúng ID nhưng sai nguồn. So tập mã bản bỏ qua thứ tự; nguồn ngoài tiền tố, bản sai, tham chiếu lặp, ID ngoài bảng hoặc sai khuôn là lỗi giao diện, báo riêng. Vai đã đủ ở S chấp nhận nguồn S theo phiếu. Khi Q cung cấp mới danh tính, cần cả S và Q. Không dùng Q hồi tố nhãn ở S.
3. So theo ca, cùng vai tại Q, giữa giữ và bỏ đoạn. Báo đủ bốn số: cả hai đúng, chỉ giữ đúng, chỉ bỏ đúng, cả hai sai. Trình bày từng cặp, tách trường hợp Q nhắc nguyên cụm, diễn đạt lại, nói thẳng vai, nhắm tin khác và còn mơ hồ. Hai ô của cùng ca có chung ngữ cảnh. Ghi số ca và mẫu số cho từng nhận định. Không suy tỷ lệ tiếng Việt ngoài lô.
4. Định vị theo bước đầu tiên quan sát được. Sai mệnh đề, ID hoặc đoạn cần thiết ngay ở S là lỗi đọc. Nếu X đúng ở các trường cần, ba đầu vào qua kiểm bất biến, giữ cho đúng người và nguồn còn bỏ làm hỏng, ghi mất ích lợi của đoạn **đối với U đã khóa**. Chỉ kết luận **bất khả phân biệt** khi kiểm cả P(X), I, Q và bảng danh tính thực tế bằng nhau trên hai ca có nhãn khác. Với hai ca khác đầu vào sau rút gọn, U khác vẫn có thể làm được. Nếu giữ nhận X đủ mà vẫn dùng sai đích Q, sai vai hoặc sai nguồn, định vị ở U. Khi X hỏng và U cũng trả sai, ghi lỗi đọc đã thấy và để ngỏ U, trừ khi vết cho thấy thêm lỗi độc lập. Giữ đúng do đoán dù đoạn sai không chứng minh lưu đúng.
5. Nếu giữ đoạn làm tăng gán quá căn cứ ở đối chứng, báo hồi quy đó cạnh số sửa đúng. Nếu lợi ích chỉ nằm ở nhắc nguyên cụm, giới hạn kết luận vào nhóm đó. Nếu đọc S hỏng hoặc hai nhánh cùng sai ở Q, dùng vị trí lỗi để chọn khảo sát bộ đọc hay quy tắc cập nhật. Kết quả bằng nhau không suy ra hai cách lưu tương đương tổng quát. Không chọn kiến trúc theo tổng điểm.

## Niêm, cổng dev và điều kiện dừng

| Hiện vật | SHA-256 của đúng byte JSON UTF-8 trước mã hóa |
|---|---|
| Đầu vào độc lập | `c18f888b669f61149429545ea10c81b7c7647c6f7f8b1504dbd6fc0263d26bb5` |
| Phiếu độc lập | `3586bd44158bc78510dc15f4bd1db5187cc3ca1afb55a010c47acbbdff8111f5` |

Hai tệp niêm riêng trong thư mục riêng của Reviewer. Đã kiểm số ca, khóa ghép, nguồn, khoảng ký tự và thiết kế cặp bằng dữ liệu trước khi niêm, rồi giải mã đối chiếu byte. Không chạy bộ đọc trên lô để tạo phiếu.

- Lead viết dev riêng dựa vào giao diện và ví dụ công khai. Khóa bằng commit mã bộ đọc, cập nhật, điều phối, danh mục cấu trúc, chuẩn hóa, xử lý xung đột, ca dev và kết quả dev tái lập. Không cần gửi bộ kín để làm bước này.
- Trước khi mở đầu vào, Reviewer kiểm commit và thử dev: có lượt sửa đúng người kèm S và Q, có lượt giữ ngỏ khi lời làm rõ nhắm sai, kết quả S không đổi khi thay Q, hai nhánh đầu bằng nhau từ bản ghi đến kết quả, nhánh bỏ chỉ mất trường đoạn, và U không có đường đọc lại S. Vi phạm giao diện, lộ nhãn hoặc không đạt cổng thì dừng trước khi mở. Sửa trên dev rồi khóa lại khi lô vẫn kín.
- Chỉ sau cổng, Reviewer mới cấp **đầu vào** hoặc vận hành đúng mã đã khóa theo phân công; giữ phiếu riêng đến khi có đầu ra bất biến. Ngân sách một lô CPU cục bộ, không phí, ba nhánh cùng mã, không tinh chỉnh theo lô. Nếu đầu ra thiếu hoặc vi phạm bất biến, lưu hiện vật, báo lô không hợp lệ; không sửa rồi tính lần chạy lại là lần mù. Reviewer kiểm lại mã băm, chấm độc lập và kiểm các nhận định trước khi ghi kết luận. Giai đoạn hiện tại dừng ở đăng ký.
