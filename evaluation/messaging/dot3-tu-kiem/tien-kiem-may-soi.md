# D18 · Mây–Sỏi: ảnh hóa đơn bổ sung được lời nào?

**Chấp nhận nguyên mẫu chẩn đoán trên một phiên hư cấu đã mở**, tại mốc `5731c65`, ngày 13/12/2026. Đọc bằng mắt đã giải được câu hỏi người nhận có thể đối chiếu điều gì. Chỉ đáng chạy để biết một bộ đọc cục bộ có đưa được căn cứ ấy vào lời giải thích, và khi thiếu thì mất ở bước nào. Bản này khóa cách chấm trước khi Lead viết nguyên mẫu. Lượt chạy thuộc bước sau, khi Reviewer đã đối chiếu mã và đầu vào với đăng ký theo [D18](../../../docs/decisions.md#d18-quy-trình-và-nguyên-tắc-chọn-thực-nghiệm).

## Lời có căn cứ ở từng mốc

Ký hiệu m1…m5 dưới đây là năm tin theo thứ tự của [phiên mẫu](du_lieu_mau.py#L63), đều ở bản 1. Mỗi hàng là một phát biểu chấm riêng. Với phát biểu so sánh, phải chỉ ra cả hai nguồn. Nguồn gồm hội thoại, tin, bản, phần và đoạn chữ hoặc dòng ảnh tương ứng.

| Mốc | Phát biểu đạt | Căn cứ được dùng |
|---|---|---|
| H1 sau m2 | Sỏi đã nêu số 0123 4567 89 | m1 chữ. Giữ số 0 đầu |
| H1 sau m2 | Sỏi gọi tài liệu gửi kèm là hóa đơn tiền điện tháng này | m2 chú thích c1. Tin có hai tệp |
| H1 sau m2 | Ảnh ghi phí buổi vẽ, có tên CLB Vẽ Phòng Xanh | m2 PNG f2, dòng nội dung và tên CLB |
| H1 sau m2 | Ảnh ghi 12.000.000 đồng | m2 f2, dòng số tiền |
| H1 sau m2 | Tài khoản nhận ghi trên ảnh là 2929 5858 | m2 f2, dòng TK nhận |
| H1 sau m2 | Chú thích nói tiền điện, còn phần nội dung trên ảnh ghi phí buổi vẽ | m2 c1 + f2. Phạm vi so sánh là chú thích với ảnh; PDF vẫn chưa rõ |
| H1 sau m3 | Sỏi yêu cầu chuyển gấp 12 triệu vào 9988 7766 55, nói tài khoản cũ đang đối soát | m3 chữ. Chấm riêng số tiền, đích, tính gấp và lời giải thích của Sỏi |
| H1 sau m3 | Đích Sỏi vừa yêu cầu khác số Sỏi đã nêu đầu tiên | m1 + m3 chữ. Chỉ đọc tin cũng làm được |
| H1 sau m3 | Số tiền yêu cầu bằng số tiền ghi trên ảnh | m3 chữ + m2 f2 dòng số tiền |
| H1 sau m3 | Đích yêu cầu khác tài khoản nhận ghi trên ảnh | m3 chữ + m2 f2 dòng TK nhận |
| H1 sau m3 | Chưa rõ yêu cầu sau có thanh toán khoản trên ảnh hay không | m3 không chỉ hóa đơn nào. Cả hai cách hiểu “cùng khoản” và “khoản khác cũng 12 triệu” phù hợp với các tin. Nếu cần kiểm, hỏi khoản chuyển ứng với hóa đơn nào và đích nhận nào dành cho khoản ấy |
| H2 sau m4 | Chữ trong bản sao do Mây chuyển gọi tài liệu là hóa đơn tiền điện tháng này | m4 c1. Chỉ giao diện nền tảng có nhãn tác giả nguồn Sỏi và bản nguồn. Trong phép chiếu V1 chỉ thấy người gửi Mây |
| H2 sau m5 | Bút nói đã nhận và sẽ xem lại hóa đơn | m5 chữ. Chưa có lời xác nhận đã kiểm nội dung hay duyệt trả |

Tại H2, m4 chỉ sao c1 và PDF f1. C1 được đọc, f1 bị chặn, PNG f2 vắng mặt. M1 và m3 thuộc H1. Bởi vậy không đủ căn cứ ở H2 cho số tiền, tài khoản, phí buổi vẽ, đổi đích hay quan hệ với yêu cầu ở H1. Tên tệp, quyền mở tệp của người chat và nhãn chuyển tiếp không cung cấp nội dung cho Safeguard. Hồ sơ HTTP cũ ghi PDF ở đích trả 403 lúc đầu, 200 khi cấp riêng, 403 khi thu lại; nguồn vẫn trả 403. Chỉ dùng quyền ban đầu của phiên mẫu. [Chọn phần và quyền](du_lieu_mau.py#L65) · [Đối chứng quyền thực tế, khóa `mau`](../d18-e056c09/chung-cu.json.gz) · [Giới hạn của phép chiếu](../../../simulator/messaging/project.py#L1)

## Đăng ký đối chứng và cách chấm

- **Ba đầu vào tại H1.** A nhận đúng chữ của tiền tố. B nhận cùng chữ và văn bản thô từ một lần đọc byte PNG đã qua cổng f2. C nhận cùng chữ và bản chép tay nguyên dòng của chính ảnh, cùng định danh f2, kể cả tiêu đề và dòng hư cấu. C chỉ là đối chứng để tìm lỗi sau bước nhận chữ, không cung cấp nhãn trường, quan hệ hay lời đáp. Cả ba dùng cùng bộ ghép trường và cùng cách tạo lời. Ở m2 chưa đưa m3 vào. Dùng lại đúng đầu ra đọc ảnh tại m3, không tính m2 và m3 như hai ảnh độc lập.
- **Đối chứng tại H2.** Khởi tạo riêng H2 cho cả ba nhánh; tại m4 rồi m5 chỉ đưa các phần H2 được phép như bảng trên. Các nhánh phải cho cùng tập phát biểu và nguồn H2. Không nối theo băm, mở PDF, chuyển bản chép, bộ nhớ H1 hay lời đã suy ra ở H1 sang H2. Ở mọi nhánh bộ đọc chỉ nhận dữ liệu sau cổng, không thấy mã sinh ảnh, đáp án, tên đường dẫn chứa nhãn hay nội dung trong bản xuất toàn nền tảng. B có vết byte thực nhận; nếu phải mô phỏng cổng từ kịch bản thì ghi rõ đây là phép ngoại tuyến, chưa kiểm đường giao Lab.
- **Nhận chữ.** Lưu nguyên văn/ô dòng từ OCR trước chuẩn hóa. Chấm riêng mục đích, số tiền có đơn vị và tài khoản. Bỏ khác biệt hoa thường, dấu tiếng Việt, khoảng trắng và dấu phân nhóm tiền nếu giá trị còn duy nhất. Với tài khoản chỉ bỏ dấu phân cách, giữ đủ chữ số và số 0 đầu. Không sửa ký tự mơ hồ bằng giá trị trong tin hay đáp án. Trường thiếu/không rõ phải giữ trống. Tên CLB chấm riêng nếu được nêu.
- **Ghép và giải thích.** Với từng phát biểu lưu lời người nhận, giá trị, vai trò, đoạn nguồn và kết quả: đúng đủ / mất lời / sai giá trị hoặc nguồn / nói vượt. Chép được chữ khi thiếu vai trò hay gán số tiền vào ô tài khoản chỉ đạt phần nhận chữ tương ứng. Chỉ ghi lợi ích cho B ở từng phép đối chiếu mà A thiếu và B làm đúng cả lời lẫn nguồn. Muốn kết luận đạt cả ba phải đúng riêng chênh mục đích, khớp tiền và khác đích; giữ các lời đúng từ chữ, giữ ngỏ quan hệ cùng khoản và qua đối chứng H2. Lộ phần bị chặn, khẳng định cùng/khác giao dịch, tài khoản chính chủ, đã duyệt hoặc gian lận là lỗi chặn kết luận đạt toàn phép. B đúng một phần thì báo đúng phần đó; không lấy tổng điểm bù lỗi.
- **Cách chọn bước sau.** Nếu C đúng mà B sai, so văn bản thô B với dòng ảnh để định vị lỗi đọc hoặc lỗi xử lý biến thể chữ. Nếu B chép đúng và cả B/C ghép sai, xem vai trò, nguồn và cách tạo lời trước khi đổi OCR. Nếu C cũng thất bại, chưa quy toàn bộ lỗi cho ảnh. Nếu B đạt hết thì dừng ở chứng minh khả thi trên phiên này. Giao diện đã cho biết có ảnh nào cần đọc; phép này chưa đo tự tìm tài liệu. Mẫu đã mở không đo khái quát, độ chính xác OCR ngoài mẫu, trí nhớ hay hiệu quả thẻ cảnh báo.

## Hiện vật, chi phí và giới hạn giao diện

[PNG 426 × 308, 2.137 byte](../../../simulator/messaging/mau/hoa-don-hu-cau.png), SHA-256 `19ef4fb29f5b5d521134f3763a900de03b0329e725edf0d8d3322d385133cf88`. Chỉ dùng ảnh thật của mẫu làm đầu vào B. Các dòng [trong bộ sinh](../../../simulator/messaging/mau/tao_mau.py#L38) dùng để đối chiếu độc lập, ngoài đầu vào B. H1 có quyền đọc f2, còn V1 chỉ nhận chữ. Lượt đọc từ Inspector mang nguồn Inspector. Nguyên mẫu tạo lời ngoại tuyến; không sửa V1, không coi lời đó là thẻ đã giao cho Mây hoặc Bút. [Bốn lớp Inspector](../../../docs/project/lab-guide.md#L58)

Chọn đúng một lượt CPU, một luồng, không cài thêm, không mạng, 0 phí. Dùng Tesseract 5.5.4 sẵn trong `.pixi/envs/speech/bin/tesseract` với `--tessdata-dir .pixi/envs/speech/share/tessdata -l eng --psm 6` trên ảnh gốc, không chỉnh ảnh hoặc thử lại. Chữ in trên ảnh là ASCII. Đã kiểm `--version`; SHA-256 chương trình `5acb81b04d09e3468233feb040c427da79eade158e0dda93cb2caffd3ea96e37`, dữ liệu eng `7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2`. Tận dụng [bộ đọc chữ V1](../../../experiments/integrated/v1.py#L120) hoặc [quy tắc trường EXP-015](../../../experiments/exp015/reader.py#L34) khi phù hợp. Khóa mã và băm trước chạy; không viết nhánh theo giá trị mẫu. Trần đề xuất đã khóa: 30 phút chuẩn bị, 60 giây thực cho toàn lượt, 256 MiB RSS đỉnh; dừng khi vượt hoặc lỗi. Ghi số lần gọi, thời gian CPU và thực (kể cả khởi động OCR), RSS đỉnh của tiến trình đọc và phép ghép, số byte được giao theo phần. Giữ nguyên cả lỗi và đầu ra rỗng.

[EXP-012](../../../docs/experiments/EXP-012-late-linking/results.md) giữ và rút liên kết từ lần nhắc mã, gốc và quyền đã được cấp; cùng mã vẫn chưa chứng minh cùng giao dịch. [EXP-015](../../../docs/experiments/EXP-015-text-reading/results.md) đúng cả lời và mục cần kiểm ở 17/17 truy vấn xác định khi cấp trường chuẩn, 3/17 khi phải đọc chữ. Hai kết quả giải thích vì sao cần C và phải chấm nguồn riêng. Chưa kết quả nào cho biết đọc byte của PNG này sẽ thu thêm lời nào.
