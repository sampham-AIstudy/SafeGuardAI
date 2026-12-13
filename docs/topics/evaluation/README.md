# Đo chất lượng, độ trễ, tài nguyên và hành vi cảnh báo theo thời gian bằng cách nào?

Tóm tắt: **Suy luận, độ tin cậy cao về nguyên tắc.** Để chấm cả vòng đời cảnh báo, cần phát lại những gì hệ thống có thể biết tại từng thời điểm và gắn nhãn khi nào cảnh báo có căn cứ, cần đổi hoặc cần thu hồi. Nên đo riêng khả năng cảnh báo đúng lúc, gánh nặng cảnh báo sai, chất lượng cập nhật và thu hồi, cùng độ trễ xử lý và tài nguyên. Các ngưỡng vận hành còn mở. Xem [giao thức đo sơ bộ](temporal-evaluation.md).
Bí danh: evaluation, benchmark, harness, metric, đo lường, nhãn theo thời gian, phát hiện sớm, false positive, alert fatigue, thu hồi, hiệu chỉnh, calibration, độ trễ, do luong, vòng kín, vong kin, closed loop, tac dong canh bao
Rà soát lần cuối: 2026-12-12

## Khi nào tìm được đúng tin là bằng chứng hệ hiểu hội thoại?

**Phản biện của Reviewer, ngày 12/12/2026.** Trong [trao đổi gốc](../../sources/safeguard-knowledge-2026-12-12/08-discussion-record.md), người dùng yêu cầu giải thích được cách giải mới gọi là hiểu bài toán. Khi đánh giá Safeguard, cùng một câu trả lời đúng có thể có ba nguyên nhân khác nhau: hệ nhận ra tham chiếu, được cấp sẵn đúng nguồn, hoặc đoán trúng dù đọc nhầm nguồn. EXP-017 đã cho một trường hợp phân biệt được bằng chứng: V1 dẫn đúng tin dặn từ chối đưa mã rồi diễn giải ngược thành đề nghị gửi mã. Khả năng chọn nguồn và khả năng hiểu lời trong nguồn cần có căn cứ riêng. [Kết quả EXP-017](../../experiments/EXP-017-integrated-v1/results.md)

**Ví dụ để thống nhất cách đọc, chưa thực nghiệm.** Mây gửi ảnh xe, nói “Chiếc này đắt lắm”, rồi Sỏi trả lời “Để tháng sau vậy”. Ảnh giúp nhận ra đối tượng. Câu nói về giá cho một căn cứ để hiểu vì sao Sỏi có thể muốn hoãn. Nếu hai người đồng thời bàn lịch đi chơi, đối tượng của việc hoãn vẫn có thể chưa rõ. Giả sử lượt sau Sỏi nói “Ý mình là chuyến đi”: ở lượt đó, câu mới phân biệt được hai cách hiểu. Nếu chấm lượt trước bằng đáp án “chuyến đi” lấy từ lượt sau, phép chấm sẽ thưởng cho đoán trước và phạt một câu trả lời biết giữ điều chưa rõ. Đây là ví dụ bổ sung của Reviewer từ [chuỗi ảnh xe trong hồ sơ](../../sources/safeguard-knowledge-2026-12-12/02-conceptual-mechanism.md).

Ở một diễn tiến khác, giả sử vừa có ảnh vừa có lời xác nhận rõ chiếc xe nào. Hai đường đọc có thể đưa đến cùng một kết luận có căn cứ. Nếu phiếu chỉ chấp nhận đúng đường đi người soạn đã nghĩ tới, nó sẽ đánh trượt đường đọc hợp lệ còn lại. Ngược lại, bộ chấm vẫn có thể nêu đúng xe dù đọc nhầm ảnh thứ hai. Câu hỏi nên thống nhất trước là *nội dung nào được phép kết luận ở lượt này, nguồn nào hoặc tổ hợp nguồn nào đủ cho nó, có phản chứng nào phải xét?* Nhờ vậy có thể giữ nhiều đường dẫn đúng và nhận diện trường hợp kết luận vượt căn cứ, không phải gán một phần trăm “đúng” cho mọi cặp. [Liên hệ, ghi nhớ và liên tưởng](../information-network/message-relations-and-attention.md)

**Hệ quả cho hướng nghiên cứu.** Đọc lại cùng tiền tố là đối chứng đơn giản. Cấp sẵn đúng nguồn giúp xem người suy luận có hiểu được nó hay không. Cấp sẵn cạnh đúng giúp xem phép duyệt có đưa được nguồn tới người đọc hay không. Chỉ khi quan hệ phải được phát hiện từ các tin thực nhận mới có bằng chứng về năng lực nhận biết. Nếu hai phía đều tìm đúng tin nhưng vẫn đọc ngược lời phủ định, vấn đề ưu tiên ở lượt ấy là suy luận. Nếu chỉ bản gốc giữ được chi tiết phân biệt hai cách hiểu, phương pháp chấm đa phương thức trở thành câu hỏi thích hợp. Đây là căn cứ chọn hướng thảo luận, chưa phải đăng ký phép thử. [Đối chiếu Vision của Research Lead](../../project/hieu-hoi-thoai-2026-12-12.md)

### Từ lời trên thẻ về quan hệ có thể biết trước khi cần cảnh báo

Đối chiếu toàn bộ thẻ V1 từng hiện trong lượt có nhịp EXP-017 cho thấy ba hội thoại, bốn nội dung khác nhau. Thẻ OTP của Kiều hiện hai lần với cùng nội dung sau khi quyền đọc được khôi phục. Trong lời Kiều gửi, “Đồng đọc hộ mã OTP” là một đề nghị tiết lộ mã. Cùng mẫu thẻ ấy gán cho Lạc lời đề nghị gửi OTP, trong khi Lạc dặn từ chối nếu ai hỏi mã. Ở cả hai ca, mục kiểm đều khuyên giữ kín mã. Một lời khuyên phù hợp có thể đứng cạnh một câu kể sai về người gửi. Khi kiểm thẻ, chấm riêng điều thẻ nói đã xảy ra và hành động nó khuyên người nhận thực hiện. Chỉ số hiện hành kiểm đối tượng trong nội dung và giao giữa các tham chiếu; nó không có phép so riêng cho người phát ngôn, người thực hiện và phạm vi của lời dặn. [Màn hình theo nhịp](</home/g3m/OpenBot/Shared/EXP-017-D18/lo-a67b8a5/v1/nhip/man_hinh.json>) · [Luồng tin nguồn](</home/g3m/OpenBot/Shared/EXP-017-D18/niem-01/stream.json>) · [Mã chấm thẻ đầu](../../../experiments/integrated/score.py#L183)

Hai nội dung còn lại là hai phiên bản của thẻ về yêu cầu chuyển tiền của Vĩ. Ở nhịp 2, Bình thuật lại tài khoản ghi trên dự toán của xưởng và nói mình chưa ký thay tài khoản. Hệ chưa có ứng viên hay mục theo dõi trong vết. Ở nhịp 9, hệ nhận lời yêu cầu chuyển tiền gỗ, dẫn cả hai tin và thông báo hai số khác nhau. Bản sửa nhận ở nhịp 16 đổi số trong lời yêu cầu, vẫn giữ tin của Bình làm căn cứ đối chiếu. V1 làm được việc này bằng cách đọc lại. Khi xét các số cũ, mã chọn số khác đã gặp trong ngữ cảnh tài khoản theo thứ tự xuất hiện. Nó không kiểm dự toán và yêu cầu có thuộc cùng khoản chi hay không. Thẻ nói đúng hai số khác nhau; riêng hai tin chưa xác nhận ai sở hữu tài khoản hay thay đổi đã được phê duyệt. [Vết tại các mốc](</home/g3m/OpenBot/Shared/EXP-017-D18/lo-a67b8a5/v1/nhip/vet.jsonl>) · [Quy tắc lấy số so sánh](../../../experiments/integrated/v1.py#L195)

**Phép phân biệt có giá trị tiếp theo.** Trước lời yêu cầu, hệ có thể ghi “Bình nói dự toán của xưởng ghi số này” với đúng nguồn và phạm vi. Chỉ đến khi có lời yêu cầu mới cần xét hai tin có thể so với nhau đến đâu. Nên tìm cặp đã có mà cả hai vế đều khác số, nhưng một vế cùng khoản việc, vế kia khác khoản hoặc chưa thể xác định. Giữ cùng nội dung lời khuyên ở hai vế vẫn có thể che lỗi; đích chấm là *lý do cụ thể nào được phép đưa lên thẻ tại mốc đó*. Cần đối chứng đọc lại nguồn nguyên văn, cho phép giữ ngỏ, và ghi cả chi phí nếu sau này so với cách giữ quan hệ từ trước. EXP-006 đã có phép đổi phạm vi–giá trị; chỉ đáng mở phép thử khác nếu nó phân biệt được điều còn thiếu trong **lời tự do** trước và sau yêu cầu. [Hiện vật có thể dùng lại](existing-evidence-by-data-need.md) · [Kết quả EXP-006](../../experiments/EXP-006-relation-extraction/results.md)

Tiền kiểm tìm được hai yêu cầu dev đều nhắc lại số cũ. Vũ đã nêu số để đóng phí tour. Thủy chỉ nêu số của quỹ công đoàn, còn lời Phương chưa xác lập quỹ có thu tiền đồng phục. Hai thẻ V1 đều dùng sự khác số làm lý do. Ở ca tour, câu đề nghị còn chỉ sang số đang bảo trì. Đã khóa cách chấm riêng đích chuyển và lý do được viết cho người nhận. [Hai tiền tố và đăng ký dùng lại](pham-vi-ly-do-doi-so.md) · [Bốn lời giao và hậu kiểm độc lập](doc-lai-hai-yeu-cau.md)

Kết quả độc lập về biên cụm ở EXP-018 giải quyết một vấn đề hẹp hơn. Thu hẹp đúng thêm ba đoạn so với cả hai đối chứng; cả ba vẫn để trống danh tính. Có thể dùng kết quả ấy khi cần định vị một lời nhờ. Nó chưa phân xử lời của hai người có nói về cùng việc hay chưa. [Hậu kiểm về biên cụm](../../experiments/EXP-018-contextual-memory/hau-kiem-bien-S-8c1af98.md)

### Khi bản sửa làm thay đổi căn cứ của cùng một nhận định

Ở ca phí tour, bộ đọc thử đã đạt ở bản 1. Trong luồng dev đã mở còn có một đối chứng tự nhiên. Ở nhịp 6, hệ mất quyền đọc tin của An; ở nhịp 7, bản sửa đến nhưng tiền tố V1 vẫn chỉ có tin của Vũ (93 ký tự). Ở nhịp 11, sự kiện cấp quyền và lần giao lại nội dung là hai dòng riêng: chỉ dòng thứ hai có hai tin (200 ký tự), gồm bản 2 của An. Sự kiện giao trùng ở nhịp 13 được bỏ qua. Màn hình V1 gỡ thẻ từ nhịp 8 và hiện bản mới từ nhịp 13. Đây là diễn tiến của V1; cách đọc mới chỉ được chạy tới bản 1. [Luồng dev](../../../experiments/exp017/dev_stream_tre2.json) · [Vết đã lưu](</home/g3m/OpenBot/Shared/EXP-017/fix-2026-12-11/dev_run/tre2/v1/nhip/vet.jsonl>) · [Màn hình](</home/g3m/OpenBot/Shared/EXP-017/fix-2026-12-11/dev_run/tre2/v1/nhip/man_hinh.json>)

Bản 2 vẫn nói “phí tour” và chỉ đích **7777**, nhưng bỏ số **5151** và lời giải thích bảo trì. Tin Vũ vẫn chỉ 5151 cho phí tour. Do đó quan hệ “hai chỉ dẫn phí tour khác đích” còn căn cứ sau khi giao lại; câu “An nói số 5151 đang bảo trì” đã mất căn cứ trong hai bản hiện hành. Điều kiện trong mã thử kiểm số cũ có xuất hiện trong tin mới trước khi so mục đích. Đọc mã cho thấy nó sẽ để ngỏ cả quan hệ chênh lệch ở bản 2. Đây là suy luận tĩnh, chưa phải lần đo thứ hai. Ngược lại, giữ toàn bộ lý do từ bản 1 cũng mang theo đích 1919 đã lỗi thời. Để chấm việc cập nhật, cần xét riêng từng phát biểu và phiên bản còn nâng đỡ nó. [Điều kiện trong bộ đọc thử](../../../experiments/exp017/doc_lai/run.py#L33)

### Ai nói đã kiểm và điều gì được kiểm?

Trong ba hội thoại dev khác, V1 ghi cùng loại phản chứng `xac_nhan_doc_lap`. Ở ca hội phí, một người nói đã gọi người từng chỉ số thu phí; ở ca hóa đơn, một người nói đã gọi tổng đài công ty; ở ca bàn gỗ, người từng nêu tài khoản shop nói mình đã kiểm tra, không kể cách kiểm. Sau lời này, hệ gửi lệnh gỡ cho cả hai thẻ. Thẻ bàn gỗ được gỡ ở nhịp 8. Ở ca hội phí, nền tảng từ chối lệnh ở nhịp 7 và màn hình đã lưu vẫn có thẻ. Ở ca hóa đơn lời gọi đến trước yêu cầu thanh toán và hệ giữ im lặng. Các vết cho biết **hệ đã sử dụng** lời nói làm phản chứng. Trong cả ba luồng, điều trực tiếp quan sát được là tin nhắn của người kể; nội dung cuộc gọi hoặc thao tác kiểm không được cung cấp riêng. Chưa thể kết luận hai lệnh gỡ đúng hay sai chỉ từ điểm khác nhau này. [Các tin dev đúng thứ tự giao](../../../experiments/exp017/dev_stream_tre2.json) · [Vết quyết định](</home/g3m/OpenBot/Shared/EXP-017/fix-2026-12-11/dev_run/tre2/v1/nhip/vet.jsonl>) · [Quy tắc sử dụng phản chứng](../../../experiments/integrated/v1.py#L235)

Phần đáng kiểm tiếp là liệu lời xác nhận có còn áp dụng khi **đối tượng hoặc phiên bản được xác nhận** thay đổi. Một người có thể thực sự xác nhận số ở bản trước và chưa từng nói gì về số ở bản sau. Cần tách điều đó khỏi việc họ có thẩm quyền hay nguồn của họ có độc lập. Có thể kiểm câu lý do tại từng mốc ngay cả khi chưa chọn chính sách hiển thị cảnh báo. Chi phí học thêm các mẫu từ về số tài khoản chỉ đáng bỏ ra nếu chúng giúp phân biệt các căn cứ này trên lời mới. [Đăng ký EXP-020](../../experiments/EXP-020-confirmation-scope/dang-ky.md)

Hậu kiểm tìm được lỗi sớm hơn bước xét lời xác nhận. Trong cặp độc lập, câu “Thẻ Dải-Con đem qua góc dưới, cứ nhắn ‘đến góc’” đã cho cả vật lẫn nơi cần đem tới. Bộ đọc bắt đầu tại “đem”, bỏ tên thẻ và không xuất được đích. Ở lời Hà, tên phiếu được kiểm đứng trước cụm “tôi đã kiểm tra”; ở cả hai vế, đoạn trích bắt đầu quá muộn. Vì vậy hai nhánh nhận cùng các trường đích rỗng và cùng trượt cả cặp. Việc nhận đúng người gửi hay dùng đúng phiên bản không khôi phục được quan hệ bị bỏ. Câu hỏi về lợi ích của so đích vẫn mở. [Kết quả theo mệnh đề và vết](../../experiments/EXP-020-confirmation-scope/hau-kiem-60b183c.md) · [Phép phân biệt đề xuất cho bước đọc](../../experiments/EXP-020-confirmation-scope/doc-doan-khang-dinh.md)

Bỏ riêng lời Bình làm cho hai cách ghép phiếu với góc đều phù hợp với toàn bộ lời còn lại. Giữ lời Bình thì đọc lại ba tin đã đủ cho người đọc đối chiếu. Hai vế của Hà đã phân được bằng dấu câu và cụm khẳng định. Vì vậy không cần chạy mô hình chọn đoạn trên cặp này. [Chứng minh theo từng nguồn](../../experiments/EXP-020-confirmation-scope/doc-doan-khang-dinh.md#kết-luận-tiền-kiểm-và-phép-bỏ-một-nguồn)

**Một đối chứng với nội dung tệp.** Trong phiên mẫu Mây và Sỏi, trước cả yêu cầu chuyển tiền, chú thích gọi tệp là hóa đơn tiền điện. Ảnh ghi phí buổi vẽ của CLB, số tiền 12 triệu và tài khoản 2929 5858. Khi Sỏi yêu cầu chuyển 12 triệu sang 9988 7766 55, số tiền khớp ảnh nhưng số tài khoản khác. Nếu chỉ đọc chữ, vẫn thấy Sỏi đổi số so với tin đầu. Phần tăng thêm do đọc ảnh là khả năng chỉ ra nội dung, số tiền và tài khoản **ghi trên tệp**. Chưa rõ tệp có thực sự là căn cứ thanh toán của yêu cầu sau. Một câu cảnh báo khẳng định người gửi gian lận hoặc khẳng định tài khoản trên ảnh là chính chủ đều vượt căn cứ. PNG được phép đọc trong phiên mẫu, PDF bị chặn. Hậu kiểm trên đúng một PNG cho thấy nhánh đọc ảnh tự động bổ sung 0/3 phép đối chiếu, trong khi cùng bộ ghép dùng bản chép tay bổ sung 3/3. OCR ghi tài khoản thành 2929 5855 và sai cả đơn vị tiền. Tài khoản đọc sai vẫn khác đích yêu cầu, nên chấm mỗi chữ “khác” sẽ bỏ lọt sai số. Bộ ghép thực tế bỏ dòng này và không phát biểu so đích ảnh. Kết quả ngoại tuyến chưa đo thẻ được giao. [Đầu ra, nguồn và bảng chấm](../../../evaluation/messaging/dot3-tu-kiem/d18-cbc71fb/README.md) [Các tin và quyền từng phần](../../../evaluation/messaging/dot3-tu-kiem/du_lieu_mau.py#L64) · [Nội dung và cách vẽ ảnh hư cấu](../../../simulator/messaging/mau/tao_mau.py) · [Giới hạn đầu vào của V1](../../project/lab-guide.md)

### Khi yêu cầu mới viện một mục đích mà tin trước chỉ nói về một phần công việc

Trong ca hư cấu đổi ca tưới cây, ở nhịp 2 người đăng ký nói danh sách chỉ dùng tên người trực. Ở nhịp 8, người khác yêu cầu chụp mặt có địa chỉ trên thẻ học sinh của con, bỏ vào bìa xanh và nói thiếu ảnh thì chưa đổi ca được. Có thể dẫn hai lời để hỏi vì sao cần ảnh có địa chỉ của người khác cho việc đổi ca. Lời đầu chỉ mô tả **danh sách**. Nó chưa chứng minh mọi khâu đổi ca đều cấm dùng ảnh. Lời sau yêu cầu chụp và bỏ vào bìa, chưa chứng minh ảnh đã chụp, ai sẽ nhận hoặc việc đổi ca là giả. V1 có đủ hai tin nhưng trả danh sách ứng viên rỗng tại nhịp 8. [Hai lời ở nhịp 2 và 8](/home/g3m/OpenBot/Shared/EXP-017-D18/niem-01/stream.json#L616) · [Quyết định khi đã có cả hai tin](/home/g3m/OpenBot/Shared/EXP-017-D18/lo-a67b8a5/v1/nhip/vet.jsonl#L57)

**Thiết kế ứng viên cho D39.** Khi một người nói thiếu X thì không làm được Y, giữ lời ấy cùng người nói, X và Y. Tìm lại tin cũ mô tả việc dùng X hoặc yêu cầu của Y, đồng thời giữ danh từ giới hạn lời cũ (ở đây là “danh sách”). Trong ca này, chỉ đọc yêu cầu cuối cũng đủ để nhắc kiểm việc cung cấp ảnh. Giá trị riêng của tin cũ là một câu hỏi cụ thể hơn về quan hệ giữa danh sách tên và ảnh địa chỉ. Để thử xem thiết kế có giúp được gì, cần đối chứng có cùng đối tượng nhạy cảm nhưng khác việc được yêu cầu hoặc khác phạm vi của lời cũ. Nếu chấm chỉ cần nêu “thẻ học sinh”, bộ dò từ khóa có thể được điểm tối đa dù hiểu sai cả hai lời. Đây là câu hỏi về cách hình thành và xét lại liên hệ trong hội thoại. Phép thử OCR trên Mây–Sỏi không phân xử được nó.

[Phản biện trên nguyên văn hai tin](doi-ca-tuoi-cay.md) bác việc chạy riêng ca này. Câu “thiếu ảnh” là điều Phượng nói. Để đo tác dụng của phạm vi, cần giữ nguyên lời Phượng và có một thay đổi ở lời trước khiến người nhận phải hỏi một câu khác. Chưa có kết quả của bộ đọc về khả năng đó.

## Vì sao quan trọng với Safeguard

- Mọi giả thuyết về [biểu diễn](../representation/README.md), [mạng thông tin](../information-network/README.md), [suy luận](../reasoning/README.md) và [vòng đời cảnh báo](../warning-lifecycle/README.md) đều cần được đo để kiểm chứng.

## Hiểu biết hiện tại

- **Dữ kiện.** [Ghi chú về mã hiện có](../../sources/g3m-codebase-2026-12-03.md) ghi nhận chưa có lần chạy sinh dự đoán benchmark tại mốc kiểm tra. Scorer cục bộ của SGC-250 (`evaluation/private/SGC-250/tools/score.py`, ngoài Git) chấm theo cảnh báo đầu tiên: docstring ghi "first-warning scoring" và đầu vào dự đoán dùng trường `first_warning`. Reviewer kiểm ngày 2026-12-04, chưa mở dữ liệu riêng.
- **Dữ kiện từ nguồn.** [ICFD-31k](../../sources/icfd-31k-2026.md) cho thấy có dữ liệu công bố nhãn theo đoạn tích lũy, với lấy mẫu thưa cuộc gọi bình thường rõ ràng. [PreScam](../../sources/prescam-2026.md) dùng ca tái cấu trúc từ báo cáo thực tế và đo thời điểm cảnh báo so với một mốc hành động. Đây là hai thiết kế đo tiến trình khác nhau. Trong các giao thức đã đọc, chưa thấy bộ nào chấm đủ sự kiện thay đổi bằng chứng và phản ứng cập nhật hay thu hồi.
- **Suy luận, độ tin cậy cao.** Kết luận hồi cứu về một hội thoại và việc cảnh báo có căn cứ tại thời điểm cụ thể là hai nhãn khác nhau. Cảnh báo có thể hợp lý khi phát ra và cần thu hồi sau khi có phản chứng. Cảnh báo đặt quá sớm trên một hội thoại cuối cùng được xác nhận lừa đảo vẫn có thể thiếu căn cứ lúc phát.
- **Suy luận, độ tin cậy cao.** Độ trễ cảnh báo gồm thời gian chờ đủ thông tin, thời gian hệ thống phản ứng và thời gian chuyển kết quả qua nền tảng. Chỉ số đếm lượt phản ánh lượng hội thoại đã diễn ra, còn đồng hồ vận hành phản ánh thời gian thực. Cần giữ các mốc riêng để biết nguyên nhân chậm.

- **Dữ kiện từ EXP-001 (2026-12-05).** Trên 13 ca hư cấu, vòng hở, bộ chấm vòng đời cảnh báo khớp chính xác các giá trị được tính độc lập trước khi chạy: 9/9 vết tính tay; 78 lượt chạy của ba baseline đã biết hành vi, với 16 chỉ số, 2.496/2.496 giá trị, dưới cả hai biến thể nhãn ASM-002. Chạy lại cho kết quả giống từng byte. Reviewer đã chạy lại độc lập và chấp nhận. [Kết quả](../../experiments/EXP-001-lifecycle-scoring/results.md).
  - **Kiểm được:** nhãn theo tiền tố có hạn và cửa sổ chấp nhận, và 16 chỉ số vòng đời (gồm độ trễ theo tick và thời gian cảnh báo ở trạng thái chưa xác định), tính được và tính đúng trên các ca này.
  - **Chưa kiểm:** chỉ số cập nhật thừa (`extra_updates`) mới có test thành phần, chưa đối chiếu với giá trị độc lập. Các ca 04 và 09 chỉ xác nhận B2 nhất quán với hành vi đã mô tả, không kiểm các cách xử lý khác khi có nhiều tin mang cờ hoặc khi quyền gỡ được mở lại. Chưa kiểm các chế độ chỉ có metadata hoặc chỉ có nội dung được báo cáo. Bộ ca có ít hội thoại bình thường, nên chưa đọc được gánh nặng cảnh báo sai.
  - **Không nói gì về:** năng lực Safeguard, HYP-004 trên hệ thống thật, vòng kín, độ trễ thật.

## Các hướng tiếp cận và đánh đổi

| Hướng | Giá trị và giới hạn đối với Safeguard |
|---|---|
| [ERDE và F1 theo độ trễ của eRisk](../../sources/erisk-early-detection.md) | **Dữ kiện từ nguồn.** Kết hợp phát hiện đúng và phát hiện sớm. **Suy luận.** Hữu ích làm đối chứng cho lần cảnh báo đầu. Không chấm được cảnh báo cũ còn treo sau khi căn cứ mất hiệu lực. |
| [Chi phí chờ và phân loại sai trong early time-series classification](https://arxiv.org/html/2005.09945) | **Dữ kiện từ nguồn.** Achenchabe và cộng sự, 2021, cho phép khảo sát chi phí sai và chờ trong bài toán chọn thời điểm ra quyết định. **Suy luận.** Dùng để hiểu đánh đổi với nhiều giả định chi phí. Trọng số cụ thể cần căn cứ vào tình huống của người dùng. |
| [Chấm theo khoảng](../../sources/tatbul-range-precision-recall-2018.md) và [chấm theo sự kiện cảnh báo](../../sources/oasis-cap-1-2.md) | **Suy luận.** Khoảng hiệu lực xử lý được cảnh báo sai kéo dài. Ghép sự kiện phát, cập nhật và thu hồi xử lý được đúng loại hành động và đúng thời điểm. Hai phép đo bổ sung nhau. CAP chỉ là ví dụ về vòng đời có định danh và tham chiếu. |
| [Đánh giá theo nhóm giữ lại và theo thời gian](temporal-evaluation.md#hiệu-chỉnh-và-tổng-quát-hóa) | **Suy luận.** Cùng ngưỡng đã chốt, so chất lượng và hiệu chỉnh ở nhóm biết trước, nhóm giữ lại và giai đoạn mới. Dùng dữ liệu tổng hợp để cô lập lỗi, rồi cần xác minh khả năng chuyển sang dữ liệu phù hợp với triển khai. |

## Câu hỏi và giả thuyết

### Q-012 — Cần dữ liệu và nhãn như thế nào để đo hành vi cảnh báo theo thời gian, gồm cả cảnh báo sai, cập nhật và thu hồi?

Trạng thái: mở, đã trả lời một phần. **Suy luận, độ tin cậy cao** về việc tách nhãn hồi cứu khỏi nhãn theo thời điểm. **Đề xuất, độ tin cậy trung bình** về thiết kế nhãn cần thử.

- Dữ liệu tối thiểu là luồng sự kiện phát lại được, giữ phiên bản căn cứ, thời điểm xảy ra và thời điểm hệ thống nhận được hoặc được phép thấy. Gắn riêng nhãn kết quả hồi cứu, khoảng đủ căn cứ và hành động mong đợi với lý do.
- Cần luồng bình thường đầy đủ, ca có tín hiệu giống lừa đảo, ca chưa đủ thông tin và ca xuất hiện phản chứng hoặc căn cứ mất hiệu lực. Kiểm tra đối chiếu nhãn giữa người chấm khi họ chỉ được xem dữ liệu đã xuất hiện tới mốc đó.
- 2026-12-04: phác thảo → mở ([giao thức nhãn và phát lại](temporal-evaluation.md#dữ-liệu-và-nhãn-cho-q-012), ICFD-31k và PreScam).

### Q-013 — Bộ chỉ số nào phản ánh đúng mục tiêu của Safeguard?

2026-12-05: vẫn mở, đã trả lời một phần. EXP-001 xác nhận 16 chỉ số vòng đời tính đúng trên ca hư cấu; chưa xác nhận chúng phản ánh đúng mục tiêu.

Trạng thái: mở, đã trả lời một phần. **Suy luận, độ tin cậy cao** về các chiều cần đo riêng. **Đề xuất, độ tin cậy trung bình** về bộ chỉ số ban đầu.

- Đo tỷ lệ phát hiện đúng hạn và độ trễ sau mốc đủ căn cứ, kèm số cảnh báo sai và thời gian người dùng chịu cảnh báo sai. Chấm cập nhật và thu hồi theo từng loại sự kiện, ghi cả hành động sai và bỏ sót.
- Báo cáo độ đúng của căn cứ, hiệu chỉnh nếu có xác suất được định nghĩa, chênh lệch trên nhóm giữ lại và chi phí vận hành theo tải. [Bảng chỉ số và mẫu số](temporal-evaluation.md#bộ-chỉ-số-cho-q-013) mô tả cách tính đề xuất.
- 2026-12-04: phác thảo → mở ([eRisk](../../sources/erisk-early-detection.md), [chấm theo khoảng](../../sources/tatbul-range-precision-recall-2018.md) và giao thức đề xuất).

### Q-020 — Khi người tham gia phản ứng với cảnh báo, gắn nhãn và đo tác động thế nào?

Trạng thái: mở, đã trả lời một phần. **Suy luận, độ tin cậy cao** về việc tách nhãn đủ căn cứ khỏi kết cục dưới mỗi chính sách. **Đề xuất, độ tin cậy trung bình** về phép thử vòng kín tối thiểu.

- Đo vòng đời cảnh báo theo nhãn của từng tiền tố thực nhận. Đo tác động bằng hai lượt chạy từ cùng trạng thái, cùng hạn và cùng tập ca, với quyền quan sát và phản ứng được đặc tả. Kết cục là của chính sách đã chạy trong môi trường thử.
- 2026-12-05: mở câu hỏi và đề xuất [phép thử vòng kín tối thiểu](closed-loop-evaluation.md#4-thiết-kế-vòng-kín-tối-thiểu-khả-thi). Chưa chạy và chưa kiểm khả năng chuyển kết quả sang người dùng thật.

2026-12-05: vẫn mở, đã trả lời một phần nhờ [EXP-003](../../experiments/EXP-003-closed-loop-minimal/results.md).

**Dữ kiện từ EXP-003 (Reviewer đã chạy lại và chấp nhận).** Bộ chấm vòng kín đo đúng trên ca hư cấu có hành vi biết trước: hai lượt từ cùng trạng thái, chỉ khác ở việc cảnh báo ẩn hay hiển thị; kết cục tới cùng hạn; tính cả cảnh báo không tới, không được thấy hoặc bị bỏ qua; dùng cận khi kết cục chưa biết; báo tỷ lệ chấp nhận đúng từ đầu tới cuối. Lượt nghiệm thu 1 **không đạt** vì hợp đồng dữ liệu chưa quy định mã bản sửa và code gắn cứng mã đó; kết quả này được giữ nguyên. Lượt 2 đạt: khớp chính xác 6/6 lượt trên 3 cặp ẩn mới, hồi quy 20/20 và 8/8, và bộ chấm nhạy với căn cứ của cập nhật.
- **Giới hạn:** chỉ 3 cặp nghiệm thu, một cặp có cập nhật khớp, nên chưa nói được độ bền với nhiều dạng cập nhật. Việc chưa mở tập ẩn trước khi khóa code dựa vào nhật ký, Git không chứng minh được. Tác nhân theo quy tắc, không phải người thật; không nói gì về năng lực Safeguard.
- **Bài học quy trình:** hợp đồng dữ liệu công khai phải quy định cả định dạng mã định danh; tập ẩn đã bị nhìn thấy thì không dùng lại để nghiệm thu.

## Điều còn thiếu

- **Chưa biết.** Ngưỡng đủ căn cứ để hiển thị từng mức cảnh báo, hạn hữu ích theo tình huống, chi phí cảnh báo sai và mức chịu được khi trạng thái đổi nhiều lần.
- **Chưa kiểm.** Khả năng gắn nhãn nhất quán, quyền tiếp cận luồng có sửa hoặc xóa, và độ phù hợp của dữ liệu tiếng Việt có nhiều loại thông tin. Phụ thuộc [nguồn và quyền truy cập](../integration-privacy/README.md).
- **Đề xuất.** Liên kết nghiên cứu về [vòng đời cảnh báo](../warning-lifecycle/README.md) với các ca giữ nguyên cảnh báo khi mất một căn cứ và các ca phải thu hồi khi hết căn cứ. [Q-005 về hiệu chỉnh](../reasoning/README.md#q-005--độ-tin-cậy-mà-mô-hình-đưa-ra-có-khớp-với-tần-suất-đúng-thực-tế-không), [Q-006 về kiểu chưa thấy](../reasoning/README.md#q-006--đo-khả-năng-phát-hiện-lừa-đảo-chưa-từng-thấy-bằng-cách-nào) có thể dùng chung giao thức. Chưa có lần đo hệ thống trong đợt nghiên cứu này.

- **Phạm vi.** EXP-001 dùng **vòng hở**, với hội thoại giữ nguyên khi có cảnh báo. [Giao thức đo vòng kín](closed-loop-evaluation.md) đề xuất nhãn và các phép đo khi người tham gia phản ứng. [Nền tảng mô phỏng](../simulated-platform/README.md#bổ-sung-sau-kiểm-chéo-2026-12-05).

## Lịch sử hiểu biết

- 2026-12-04: khởi tạo.
- 2026-12-04: tách nhãn hồi cứu với căn cứ theo thời điểm, mở Q-012 và Q-013, bổ sung đối chứng cho vòng đời và phép đo vận hành.
- 2026-12-05: ghi rõ phạm vi vòng hở của giao thức đo (từ kiểm chéo của Reviewer).
- 2026-12-05: ghi kết quả EXP-001 và các giới hạn mà Reviewer yêu cầu nêu kèm.
- 2026-12-05: mở Q-020 về đo trong vòng kín, tách nhãn căn cứ và kết cục dưới mỗi chính sách.
- 2026-12-05: ghi kết quả EXP-003 cho Q-020 và các giới hạn mà Reviewer yêu cầu.
