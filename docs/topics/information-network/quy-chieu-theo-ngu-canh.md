# Khi một câu có thể chỉ hai vật trong cùng ảnh

**Kết quả phân tích ngày 13/12/2026, trong phạm vi D39.** Một liên hệ giữa hai tin có thể xác định đúng ảnh mà vẫn để ngỏ người nói đang chỉ vật nào. Bài này mô tả một cơ chế ứng viên từ tín hiệu ban đầu tới lúc sửa cách hiểu. Vết dưới đây là suy luận trên giấy, chưa phải kết quả chạy Safeguard.

## Thông tin nào làm thay đổi đáp án?

Trong hai hội thoại hư cấu, giữ nguyên ảnh có hai xe và câu cuối “Chiếc này đắt quá”. Chỉ đổi câu ở giữa từ “Nhìn chiếc đỏ nhé” sang “Nhìn chiếc xanh nhé”. Bộ chấm chỉ thấy ảnh và câu cuối nhận cùng đầu vào ở hai trường hợp, nên không thể dùng màu vừa được nhắc để đổi lựa chọn. Cách chấm từng cặp vẫn dùng được nếu một phía mang ngữ cảnh thích hợp hoặc một bước sau phối hợp được ba lượt. Nếu câu giữa là “Nhìn cả hai chiếc nhé”, cả hai cách quy chiếu vẫn mở. Điều đó khác với lời khẳng định rằng cả hai chiếc đều đắt.

## Một cơ chế đã có và giới hạn của bằng chứng

Lovenia và cộng sự dùng DETR biểu diễn vật trong toàn cảnh, ghép các đầu ra với vật đã chú giải, rồi chấm từng vật theo biểu diễn của ba phát ngôn gần nhất bằng BERT hoặc GPT-2. Điểm học được ứng với nhiệm vụ nhận diện vật được nhắc. Trên phần devtest của SIMMC 2.1, DETR–GPT-2 đạt F1 60,10%, CLIP tinh chỉnh đạt 45,09%. So sánh này thay đổi nhiều yếu tố, nên chưa tách được đóng góp riêng của ngữ cảnh. Tác giả báo lỗi khi người nói đột ngột đổi vật và khi có nhiều vật phù hợp với cùng cách gọi. Khung vật và nhãn chuẩn tham gia bước ghép, nên hiệu quả tìm vật từ ảnh chat tùy ý còn mở. [Phương pháp, Bảng 2 và phân tích lỗi](https://arxiv.org/html/2302.14680v2) · [Mã ghép vật](https://github.com/holylovenia/multimodal-object-identification/blob/3e1b7b0b62bb19c0b51dda8f1d82c6914b9d933e/object_detection_prediction.py#L116-L147)

Lý thuyết Centering giải thích vì sao đối tượng đang là trọng tâm của một đoạn nói thường là ứng viên tự nhiên cho biểu thức quy chiếu kế tiếp. Áp dụng ý này sang ảnh là đề xuất của đội. Lỗi đổi vật trong nghiên cứu trên cho thấy cần cho chi tiết mới quyền mở lại tập ứng viên ngay cả khi một vật cũ đang nổi bật. [Grosz, Joshi và Weinstein, 1995](https://aclanthology.org/J95-2003/)

## Thiết kế ứng viên đi qua từng lượt

| Sự kiện nền tảng cho phép thấy | Phép xử lý đề xuất | Điều lưu lại hoặc còn bỏ ngỏ |
|---|---|---|
| Nhận ảnh A có hai xe | System 1 đề cử các vùng có thể được nhắc. | Memory giữ tham chiếu ảnh, phiên bản và các vùng đề cử. Bỏ sót vùng là một lỗi riêng. |
| “Nhìn cả hai chiếc nhé” | Attention đưa cả hai xe vào phạm vi đang xét. | Giữ căn cứ cho việc cả hai đang được bàn. Chưa có nhận định về giá. |
| “Chiếc này đắt quá” | Chấm từng vùng theo lời và ngữ cảnh. Nếu cả hai còn hợp lý, giữ hai cách gán lời nhận xét cho xe. | Lưu một phát ngôn, hai cách đọc và căn cứ của từng cách. Có thể để mở khi việc phân biệt chưa ảnh hưởng đến kết luận nào. |
| Vài lượt sau, cùng người nói viết “Lúc nãy mình nói chiếc đỏ” | Lời đính chính gợi lại nhận xét về giá. System 2 đối chiếu người nói, thời điểm, màu và hai vùng ảnh. Nếu có nhiều nhận xét phù hợp thì yêu cầu Attention tìm lại các lượt trung gian. | Nếu đủ căn cứ, ưu tiên xe đỏ từ lúc có lời đính chính. Giữ khả năng phát lại trạng thái chưa rõ ở lượt trước. |
| Người dùng sửa chú thích hoặc nền tảng thu hồi quyền đọc ảnh | Rà các nhận định dựa vào chính phần nguồn vừa đổi. Xét những đường hỗ trợ độc lập còn được phép dùng. | Lời đính chính có thể còn cho biết người nói dùng từ “đỏ”, dù việc kiểm vùng ảnh tương ứng đã mất căn cứ trực quan. |

Chuỗi liên hệ có ích theo hai chiều. Từ lời đính chính, hệ lần về phát ngôn có cách đọc chưa rõ rồi mở đúng ảnh. Từ ảnh hoặc chú thích vừa đổi, hệ tìm những cách đọc đang phụ thuộc vào phần đó. Hai đường phục vụ hai câu hỏi khác nhau. Một cạnh “liên quan” vô hướng có thể dẫn về tin cần đọc, nhưng tự nó không quyết định nhận định nào cần sửa. Sự kiện trả lời do nền tảng cung cấp cũng chỉ xác định tin đích. [Vòng đời nguồn trong Lab](message-graph-engineering.md) · [Phát hiện liên hệ muộn](late-linking.md)

## Điều có thể đổi lựa chọn

Với hội thoại ngắn, đọc lại phần lịch sử được phép xem rồi dựng quan hệ khi cần là phương án đối chiếu có sức nặng. Nó tránh giữ lâu một diễn giải sai, nhưng phải làm lại việc tìm đối tượng. Lưu các ứng viên và căn cứ có thể giúp khi quay lại chuyện cũ hoặc sửa tin, với chi phí cập nhật và nguy cơ bỏ quên đối tượng nằm ngoài danh sách. Dynamic Graph và Clef-omni đều có thể tham gia nếu cung cấp được dữ kiện cần ở bước tương ứng. Chưa có căn cứ để chọn cách lưu hoặc bộ chấm chính thức.

Nếu cần phân biệt các phương án, trước hết xét ba lỗi riêng: vật đúng có được đề cử không, lời nói có được gắn đúng hoặc để mở khi đủ ứng viên không, và lời đính chính có sửa đúng nhận định không. So cả trường hợp cần giữ trọng tâm cũ lẫn trường hợp cần rời nó. Ở V1, chọn được nguồn và hiểu đúng hành động đã cho kết quả khác nhau; EXP-017 là mốc đối chiếu hiện có, không đo quy chiếu chữ–ảnh. Hiệu quả tiếng Việt, âm thanh, hội thoại dài và chi phí duy trì quan hệ vẫn chưa được đo. [Bằng chứng V1](../../experiments/EXP-017-integrated-v1/results.md)

## Khi việc đang bàn bị ngắt quãng

Ở lượt “Lúc nãy mình nói chiếc đỏ”, ví dụ đã cho sẵn dấu hiệu quay lại. Khó hơn là hiểu một câu trả lời ngắn sau khi hai người vừa xen sang việc khác. Giả sử An hỏi “Có giữ xe đỏ đến mai không?”, rồi hỏi thêm “Mang mũ bảo hiểm được chứ?”. Bình trả lời “Mũ thì được”. Câu kế của Bình quyết định phần nào của lịch sử đáng đọc lại.

| Lời tiếp theo của Bình, mỗi hàng là một diễn tiến riêng | Căn cứ có tại lượt đó | Cách đọc ứng viên |
|---|---|---|
| “Còn chiếc đỏ thì mình giữ đến trưa.” | “Chiếc đỏ”, “giữ” và hạn giờ khớp câu hỏi còn bỏ ngỏ. | Quay về đúng việc giữ xe, cập nhật thời hạn. |
| “Mũ thì mình giữ đến trưa.” | Cùng động từ “giữ”, nhưng “mũ” chỉ đích danh đối tượng mới. | Gắn hạn giờ với mũ. Chuyện giữ xe vẫn mở. |
| “Giữ đến trưa nhé.” | “Giữ” khớp việc giữ xe, còn mũ là vật vừa được nhắc và cũng có thể giữ. | Ưu tiên có điều kiện theo ngữ cảnh. Giữ hai cách đọc nếu hệ quả phụ thuộc vật nào được giữ. |

Đây là phân tích trên giấy. Cấu trúc đoạn hội thoại có thể gợi lại việc bị xen ngang khi đoạn phụ kết thúc. Một cơ chế khác dành chỗ cho ít thông tin đang hoạt động, rồi gọi lại nội dung cũ theo tín hiệu trong câu mới. Walker đưa ra những dự đoán khác nhau về ảnh hưởng của độ dài đoạn xen ngang; Grosz và Gordon phản biện rằng các ví dụ ngôn ngữ còn có cách giải thích theo cấu trúc. Tài liệu chưa phân xử kiến trúc cho Safeguard. [Grosz và Sidner](https://aclanthology.org/J86-3001/) · [Walker](https://aclanthology.org/J96-2005/) · [Phản biện của Grosz và Gordon](https://aclanthology.org/J99-4006/)

**Hệ quả cho ứng viên.** Ngoài vật vừa nhắc, Memory có thể giữ câu hỏi còn mở cùng người hỏi, hành động và căn cứ. Attention dùng cả câu hỏi ấy lẫn vật đang nổi bật để đề cử cách đọc; một danh từ rõ trong tin mới có thể đảo thứ tự. System 2 kiểm điều kiện mà từng cách đọc kéo theo, chẳng hạn chỉ được coi là đã hẹn giữ xe khi đủ căn cứ gắn lời hẹn với xe. Khi phát lại lịch sử, cùng các ứng viên có thể được dựng lại trực tiếp từ tin gốc. Chỉ thấy đúng đáp án ở hàng đầu chưa đủ để quyết định nên duy trì thêm trạng thái. Hai hàng sau cho thấy cái giá của việc luôn ưu tiên chuyện dở dang hoặc luôn chọn vật gần nhất.

## Khi cách đọc sai vẫn khớp

Phản ví dụ từ phản biện độc lập làm hẹp đề xuất ở trên. An đã chốt lịch đàn thứ Ba lúc sáu giờ, sau đó nói sẽ hỏi xem có dời được sân cầu lông thứ Năm hay không. An viết tiếp “Dời sang bảy giờ nhé”. Lời đề nghị hoàn toàn hợp với việc sân đang bỏ dở. Tuy vậy, ở lượt sau An có thể làm rõ “Ý mình là buổi đàn”. Một bộ đọc chỉ tìm thêm khi gặp mâu thuẫn sẽ không có lý do mở lại lịch đàn. Với cùng tiền tố, kể cả đọc hết cũng chưa đủ để biết chắc An định đổi buổi nào.

**Điều chỉnh cơ chế.** Khi tin đến, tách hành động quan sát được (An đề nghị dời giờ) khỏi đối tượng suy ra (buổi nào) và khỏi kết quả (đã thống nhất đổi lịch hay chưa). Dùng việc còn mở để xếp ưu tiên. Nếu có tin đích được trả lời, xét nó độc lập với độ khớp của ứng viên đứng đầu. Khi nguồn còn có thể đọc, kiểm người nói, sự kiện và đối tượng trong đó. Nếu nguồn bàn hai lịch, bị thu hồi hoặc chưa được cấp quyền, đánh dấu chỗ thiếu. Khi không có dấu hiệu phân biệt, vẫn lưu được đề nghị lúc bảy giờ với đối tượng chưa xác định. Tin sau có thể sửa cách gắn đối tượng mà không biến lời đề nghị trước đó thành bằng chứng cả hai bên đã đồng ý.

**Phép đối chiếu trên giấy.** Giữ chữ và thứ tự, lần lượt cho lượt ba trả lời tin về đàn, trả lời tin về sân, hoặc không gắn tin đích. Ở hai nhánh đầu thứ tự ưu tiên có lý do để đảo nếu tin đích chỉ bàn một lịch. Nhánh cuối vẫn có cơ sở nghiêng về sân. Chấm trước lời làm rõ, ghi riêng các lịch lọt vào danh sách, lịch được ưu tiên và việc hệ có ghi chắc lịch đã đổi hay không. Một kết quả “sân” giống nhau có thể do đọc đúng ngữ cảnh hoặc chỉ do luôn chọn tin gần nhất. Phép đổi tin đích giúp phân biệt hai cơ chế; chưa đo chất lượng hay chi phí.

**Biên quan sát đã kiểm.** Giao thức của Lab giữ mã tin và phiên bản được trả lời. Kiểm thử hiện có xác nhận tham chiếu vẫn chỉ tới bản 2 sau khi nguồn bị thu hồi. Phép chiếu V1 bỏ quan hệ trả lời. Do đó chỉ đổi tin đích sẽ không cung cấp cho V1 thông tin để đảo cách hiểu; khi đánh giá phải ghi rõ mỗi cách đọc được thấy gì. Đây là kết quả kiểm giao thức, chưa phải phép thử suy luận của Safeguard. [Giao thức Lab](../../project/lab-messaging-protocol.md) · [Kiểm thử nguồn thu hồi](../../../simulator/messaging/test_dot2.py) · [Giới hạn phép chiếu V1](message-graph-engineering.md)

## Khi nào tin sau thực sự làm rõ một vai?

EXP-018 cấp sẵn đúng tin nguồn S. Câu hỏi hẹp hơn truy hồi: lời kể cho phép nhận ra người nhờ và người được nhờ đến đâu, và tin Q sau đó có giúp xác định người còn chưa rõ không? Trong 20 hội thoại tiếng Việt hư cấu, ba cách đọc lại, giữ đoạn chữ và bỏ đoạn đều đạt 26/40 ô vai tại Q. Con số này gộp cả những vai đã rõ ở S lẫn những vai đúng ra phải tiếp tục để ngỏ. [Hậu kiểm và đối chiếu từng cặp](../../experiments/EXP-018-contextual-memory/hau-kiem-6760c72.md)

**Mười một danh tính chỉ trở nên xác định khi Q đến.** Đối chiếu phiếu trước và sau theo cùng ca và ô với trường lỗi đầu tiên trong bảng chấm cho thấy hai cơ hội cải thiện khác nhau.

| Bản đọc S trước khi có Q | Q làm rõ bằng cách nào | Kết quả cập nhật trên danh tính mới |
|---|---|---|
| Tìm được hai đoạn biểu thị vai | Nhắc nguyên cụm | Bỏ sót cả 6/6. Dấu trả lời đúng và cụm cũ còn nguyên vẫn chưa đủ cho bộ cập nhật hiểu lời giải thích. |
| Tìm được hai đoạn biểu thị vai | Nói thẳng người được nhờ | Điền đúng 1/1, kể cả khi bỏ đoạn. |
| Bỏ cả mệnh đề | Nhắc nguyên cụm ở 3 ca, diễn đạt lại ở 1 ca | Bỏ sót 4/4. Bước cập nhật dừng ngay vì thiếu mệnh đề. |

Cách kiểm lại bảng: ghép phiếu và điểm bằng mã ca, giữ ô có ID trống ở S và có ID ở Q, rồi đếm theo trạng thái mệnh đề, loại lời Q và lỗi đầu tiên. [Phiếu theo hai mốc](/home/g3m/OpenBot/Shared/EXP-018-D18/lo-6760c72/gold.json) · [Điểm từng ô vai](/home/g3m/OpenBot/Shared/EXP-018-D18/lo-6760c72/scores.json)

**Hệ quả cho thiết kế đang nghiên cứu.** Việc một cách gọi được lặp nguyên chữ, việc người kể xác nhận nó chỉ ai, và việc nó giữ vai gì ở S là ba quan hệ khác nhau. Một cơ chế đáng so sánh có thể đề cử hai đoạn giống nhau rồi kiểm riêng câu khẳng định, đích trả lời và vai. Hai nửa cặp 5 giữ nguyên lời giải thích nhưng đổi tin đích là đối chứng sẵn có: một cơ chế luôn im lặng cũng đạt nửa nhắm nhầm tin. Một kiểm tra có giá trị phải làm đúng cả hai nửa. Với ca S chưa có mệnh đề, cần kiểm khả năng giữ phần vai đã nhận ra dù vai còn lại chứa mô tả ngoài từ điển. Chưa có số đo cho hai đề xuất này. Có thể dùng lại lô đã mở để chẩn đoán công khai; điểm sau khi đã nhìn lô chỉ mang ý nghĩa phát triển. Phép thử hiện tại chưa phân xử chi phí hay giá trị duy trì mạng liên hệ.

### Sáu lần bỏ sót nói gì về lời giải thích?

Trong sáu ca có đúng đoạn tại S nhưng trượt ở Q, cả sáu dùng cùng phần nối “trong tin mình đang trả lời là” sau cụm đặt trong ngoặc kép. Hai cách mở câu là “Mình muốn nói rõ” và “Ý mình khi viết”. Quy tắc đã khóa tìm đại từ ngay trước “là” hoặc trước một phần chỉ tin rất ngắn. Dấu đóng ngoặc kép ngắt mẫu ngay sau đại từ; ngay cả khi bỏ dấu này, phần chỉ tin dài vẫn không khớp. Đây là đối chiếu văn bản với mã, không phải sáu bằng chứng độc lập rằng việc nhận biết lời giải thích nói chung là khó. Mở rộng mẫu để khớp đúng một khuôn sẽ trả lời câu hỏi hẹp về lỗi giao diện giữa cách viết và bộ đọc. [Đầu vào đã mở](/home/g3m/OpenBot/Shared/EXP-018-D18/lo-6760c72/input.json) · [Bộ cập nhật đã khóa](../../../experiments/exp018/run.py#L71)

Một vấn đề rộng hơn đã thấy ngay trong dữ liệu phát triển của dự án. Trong EXP-015, “Đính chính: không phải 500k mà là 700k” thay một giá trị trước đó, đồng thời người nói nhắc lại tài khoản. Trong EXP-017, người gửi bảo đã “ghi nhầm trong hợp đồng” khi đưa một tài khoản nhận tiền. Cả hai đều là lời của người gửi; riêng việc họ nêu giá trị mới chưa xác minh được giá trị đó với bên độc lập. Với đại từ ở EXP-018, phiếu chỉ hỏi *người kể dùng cách gọi ấy để chỉ ai*. Phải xác định rõ đang cập nhật cách hiểu lời kể, một giá trị người nói đã sửa, hay một sự kiện đã được kiểm chứng. Nếu lưu cả ba dưới cùng dạng “đã xác nhận”, lời sửa có thể xóa nhầm căn cứ trái chiều. Đây là yêu cầu phân biệt ở mức khái niệm; hai ví dụ nằm ngoài mẫu số của EXP-018. [Lời đính chính trên dev](../../../experiments/exp015/dev_packages.json#L2162) · [Lời người gửi trong dev V1](../../../experiments/exp017/dev_stream.json#L1867)

## Khi đối tượng của câu sau là cả một nhận định

Trong EXP-019, mỗi cặp dùng cùng nguồn và cùng tên ở cả hai vế. Luật nhẹ đạt một trong hai cặp; bộ cũ không đạt cặp nào. Khác biệt duy nhất là luật mới giữ ngỏ khi người kể chỉ chép lời đoán về Hoài. Ở vế dương cả hai cùng điền đúng, nhưng đoạn làm căn cứ chỉ là “cậu ấy là Hoài”, vốn cũng xuất hiện ở vế âm. Với Trí, hệ nhận ra “Mình xác nhận” nhưng không điền được người được nhờ. Cả hai nhánh chỉ điền đúng một trong hai danh tính thực sự được xác nhận. [Phán quyết và vết từng vế](../../experiments/EXP-019-clarification/hau-kiem-6ef6a18.md)

**Đối tượng cần tìm lại.** Ở ca Trí, câu đầu của Q giới thiệu cách một người khác ghép “bạn ấy” với Trí. Tại đó, hệ có thể giữ cách ghép làm ứng viên; người kể chưa nhận cách ghép là ý mình. Câu kế nói người khác đã hiểu đúng *cách mình gọi*, hoặc hỏi ai có thể xác nhận *cách ghép này*. Cụm được nhắc lại là nhận định “bạn ấy chỉ Trí”. Dẫn đúng Q, nhận ra Trí là tên và nhận ra từ “xác nhận” vẫn bỏ ngỏ việc lời xác nhận đang hướng đến nhận định nào. Hai câu nằm trong cùng một tin; việc tách chúng để phân tích không biến chúng thành hai lượt nền tảng. [Bốn văn bản Q và S tương ứng](/home/g3m/OpenBot/Shared/EXP-019-D18/lo-6ef6a18/input.json)

**Hai ý có thể dùng từ tài nguyên sẵn có.** PARC 3.0 đánh dấu riêng đoạn chỉ nguồn phát biểu, dấu hiệu quy lời và nội dung được quy cho nguồn, trong văn bản báo chí. CommitmentBank lại đặt câu hỏi có mục tiêu: sau khi đọc ngữ cảnh và câu đang xét, người đọc cho rằng tác giả chắc đến đâu về một nội dung cụ thể, kể cả khi nội dung nằm trong câu hỏi hoặc dưới phủ định. Đội có thể dùng hai cách đặt câu hỏi này trên tin hư cấu tiếng Việt đã có. Chưa có phép đo sự chuyển giao ngôn ngữ hay miền. [PARC 3.0, §3.1](https://aclanthology.org/L16-1619.pdf) · [Các trường và thang đánh giá của CommitmentBank](https://github.com/mcdm/CommitmentBank)

**Ứng viên thiết kế trên giấy.** Khi đọc Q, giữ một cách ghép được đề xuất kèm đoạn chứa cách ghép, người được quy lời nếu biết, và bản S mà lời giải thích nhắm tới. Khi gặp lời xác nhận, hỏi người nói đứng ra nhận *cách ghép nào*, dựa vào cụm chỉ lại và phạm vi mệnh đề. Trong vế dương về Trí, “hiểu đúng cách mình gọi” hướng về cách ghép ở câu liền trước. Người kể đứng ra nhận cách dùng từ của mình. Trong vế hỏi, họ vẫn đề cập đúng cách ghép đó nhưng yêu cầu người khác đánh giá. Trên vết mong muốn, cả hai vế đều có thể đề cử cùng ứng viên; chỉ vế đầu có đoạn cho phép dùng nó để điền vai. Ở ca Hoài cũng cần giữ cả phần trích và câu sau xác định ai nhận lời đó. Chấm riêng đoạn chứa nhận định, đoạn thể hiện lập trường, quan hệ giữa chúng và vai trong S. Một điểm “đúng người” không kiểm được ba mắt nối này.

**Ranh giới của suy luận.** Nếu có hai cách ghép được đề xuất và câu sau chỉ nói “mình xác nhận cách ghép đó”, ưu tiên đề xuất gần nhất có thể hợp lý nhưng chưa luôn đủ để loại đề xuất kia. Cũng cần phân biệt “tôi xác nhận đã nghe họ nói như vậy” với “tôi xác nhận họ hiểu đúng”: đối tượng được nhận ở câu đầu là việc phát ngôn đã xảy ra. Một cờ xác nhận cấp tin làm hai câu này trùng nhau. Đây là phản ví dụ trên giấy; EXP-019 chỉ có một ô mở, cùng một người kể và một tên ứng viên. Không dùng bốn vế đã mở để tuyên bố một cách đọc mới khái quát được. Phương án đọc lại nguyên văn S và Q khi cần vẫn có thể dựng cùng những quan hệ này; chưa có bằng chứng cần duy trì thêm trạng thái lâu dài.

## Khi một vai có thể đọc được ngay từ lời nhờ

Đối chiếu riêng tin đầu S trong 20 ca đã mở của EXP-018 cho thấy hai câu hỏi khác nhau. Ta có thể chỉ đúng cụm nào là người nhờ hoặc người được nhờ, ngay cả khi chưa biết người đó là ai. Phiếu tại S có 22 vai có danh tính và 18 vai cần để ngỏ. Bản đọc gốc đúng 36/40 danh tính nhưng chỉ giữ đúng đoạn chữ ở 28/40 vai. Có 16 văn bản S khác nhau. Đếm theo ca là để đối chiếu lần chạy gốc; những câu lặp không bổ sung bằng chứng về cách diễn đạt mới. [Đầu vào](/home/g3m/OpenBot/Shared/EXP-018-D18/lo-6760c72/input.json) · [Phiếu S và vị trí đoạn](/home/g3m/OpenBot/Shared/EXP-018-D18/lo-6760c72/gold.json) · [Vết tại S](/home/g3m/OpenBot/Shared/EXP-018-D18/lo-6760c72/out.json)

| Sáu ca bộ đọc trả cả hai đoạn rỗng | S khác nhau | Vai biết được ngay | Cụm có sẵn trong danh mục nhưng bị bỏ theo |
|---|---:|---:|---|
| Loan nhờ người đi xe đạp, hai ca cùng nguyên văn | 1 | 2 lần Loan | Loan |
| Hai cách gọi chưa rõ danh tính đổi vị trí quanh “nhờ” | 2 | 0 | cậu ấy |
| Có một người được nhắc trong phần dẫn trước lời nhờ | 2 | 2 lần, Yến hoặc Tâm | Yến hoặc Tâm |

Mỗi ca mất hai đoạn, nhưng chỉ bốn trong mười hai vai mất một danh tính đã có căn cứ. Tám vai kia vẫn đúng điểm danh tính khi bộ đọc trả rỗng. Nếu chỉ khôi phục đúng cụm **đã có trong danh mục** ở một bên của “nhờ” trong cả sáu ca, mức trần trên chính lô này là 34/40 đoạn và 40/40 danh tính, với giả thiết giữ nguyên các ô khác. Đây là phép đếm từ phiếu, chưa phải kết quả của bộ đọc mới. Sáu đoạn còn lại đòi xác định ranh giới của cụm lạ. Cụm “bạn đi chiếc xe đạp sơn đỏ” còn chứa động từ “đi”; cắt ở động từ đầu tiên sau “nhờ” sẽ làm mất phần phân biệt người được nhờ.

Có một đối chứng ngay trong dữ liệu. Trong hai tin đảo vai quanh “nhờ”, cụm “người đó” nằm ở đoạn “Trong hai người đó,” trước dấu phẩy. Bộ đọc quét cả tin có thể đề cử cụm quen này cho một vai rồi vẫn được điểm danh tính vì cả hai vai đều chưa rõ người. Phiếu vị trí phân biệt được lỗi. Trong cặp có phần dẫn “đang bận”, còn có người được nhắc nhưng không tham gia lời nhờ ở vị trí ấy. Vì bộ đọc cũ đòi khớp cả hai bên cùng lúc, có thể kiểm giả thuyết hẹp hơn trước khi đưa bộ phân tích cú pháp vào: giữ một bên có căn cứ, cho phép bên kia chưa có đoạn, và kiểm có kéo nhầm cụm từ phần dẫn hay đảo vai ở câu bị động hay không. [Mã đọc tại S](../../../experiments/exp018/run.py) · [Kết quả hậu kiểm ban đầu](../../experiments/EXP-018-contextual-memory/hau-kiem-6760c72.md)

Mở lại câu hỏi về lời xác nhận ở tin sau khi có cặp hư cấu được phép dùng mà cùng một cách ghép dẫn đến hai lập trường phân biệt được. Lượt rà hiện chỉ thấy những mẩu tiếng Việt khác tình huống. Trong lúc đó dữ liệu S có thể phân biệt trực tiếp giữ đúng vai, bỏ sót đoạn và gán người ngoài mệnh đề. [Khả năng tái dùng các bộ hội thoại](../../sources/dialogue-clarification-corpora.md)
