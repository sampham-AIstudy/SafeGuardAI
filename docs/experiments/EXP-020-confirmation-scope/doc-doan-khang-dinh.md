# Tìm đoạn chứa điều người nói nhận đã kiểm

## Quyết định nghiên cứu sau hậu kiểm

Câu hỏi hẹp nhất chưa được phân xử là liệu một bộ đọc có chọn đúng **đoạn mang nội dung được khẳng định** khi người nói cũng nhắc phương án còn lại. Trong lời Hà, cả tên phiếu đúng lẫn sai đều xuất hiện. Danh sách người và tên lấy hoàn hảo từ văn bản vẫn không xác định được Hà kiểm tờ nào. Ngược lại, chọn đúng vế của Hà chưa đủ để nói “cùng đích”: phải tìm được câu Bình nối tên phiếu ấy với vị trí, rồi so với nơi Mai yêu cầu ở phiên bản đang được đọc. Đó là ba phép kiểm khác nhau. Trong cặp đã mở, nhịp 8 chỉ thay yêu cầu và tái dùng lời Hà. Đối với riêng việc chọn vế của Hà chỉ có hai lời khác nhau. [Nguồn gốc, đầu ra và mẫu số](hau-kiem-60b183c.md)

**So các cách giải.** Bổ sung “góc” và tìm ở cả hai phía của động từ có thể sửa lỗi đã thấy nhưng không kiểm được cách xử lý một thứ tự mệnh đề khác. Nếu chỉ cấp hai danh từ rồi hỏi danh từ nào có mặt, cả hai đáp án đều đúng ở cả hai vế. Đọc lại bằng mô hình ngôn ngữ cục bộ có chi phí cao hơn, nhưng có thể kiểm trên lời đổi trật tự mà không thêm mẫu tiếng Việt theo từng câu. Buộc mô hình chọn một đoạn *có sẵn* giúp phân biệt lỗi giải nghĩa với lỗi chép sai trích dẫn từng gặp ở EXP-011. Phương pháp này chỉ đo việc chọn trong các đoạn mà bộ chia văn bản thực sự đưa ra; phải ghi riêng trường hợp chia sai hoặc thiếu đoạn. [Lỗi trích dẫn EXP-011](../EXP-011-source-selection/results.md) · [Lỗi tham chiếu vượt bảng EXP-009](../EXP-009-reference-model/results.md)

## Đề nghị tiền kiểm cho chẩn đoán phát triển

- Tái dùng lời đã mở của Hà và đối chứng ở họ ca cũ khác, có phủ định, tường thuật hoặc phần việc được đặt trước động từ. Ưu tiên một ví dụ cần để ngỏ. Không tạo lời mới chỉ để đủ số lượng. Tránh coi cùng một lời được dùng tại hai mốc là hai quan sát. Cần phiếu cho *đoạn*, không kế thừa nhãn cảnh báo toàn hội thoại.
- Cho cả hai cách đọc cùng toàn văn, cùng câu hỏi trung tính và các đoạn được tách tự động theo dấu câu. Kiểm trước việc dấu phẩy có tách tên phiếu khỏi vị từ hay không. Cho phép chọn một nhóm đoạn liền nhau hoặc để ngỏ. Giữ cả các đoạn gây nhiễu. Không cấp danh sách tên đúng, vai hay nhãn khẳng định. Lưu căn cứ trước khi xem đáp án.
- Đối chứng rẻ dùng vị trí của lời nhận đã kiểm và biên mệnh đề. Xét ứng viên Qwen3-4B Q4_K_M cùng bộ chạy CPU đã có trên máy, một mẫu hỏi cố định, đầu ra ngắn bị giới hạn trong các chỉ số hợp lệ. Chỉ chạy nếu thiết kế còn phân biệt được hai cách đọc sau khi xét các đường tắt về dấu câu và vị trí. Không dùng mô hình để tự chấm.
- Chấm riêng việc tìm đúng nội dung mà người nói nhận, bỏ phần họ chỉ nhắc, và giữ ngỏ khi nguồn không đủ. Không chấm là hiểu cả hội thoại hay tự phát hiện quan hệ: câu hỏi đã được cấp. Ghi riêng CPU lúc tải, lúc đọc, số lần gọi, giờ thực và lỗi định dạng. Nếu luật nhẹ đạt cùng mức trên toàn bộ vật liệu hoặc đáp án do dấu câu quyết định, không có lý do chạy mô hình trên lô này. Nếu phần cần phân biệt nằm ở ánh xạ giữa hai tin, đổi câu hỏi sang phép nối đó trước khi cấp tài nguyên.

Máy có sẵn tệp Qwen3-4B Q4_K_M và chương trình llama-server CPU. Mới kiểm sự hiện diện, chưa nạp mô hình hoặc đo tốc độ. Reviewer cần xác định dữ liệu thực sự có phép đối chứng phân biệt và ngân sách đủ trước mọi lượt chạy. Đây là đề nghị nghiên cứu, chưa phải lựa chọn bộ đọc sản phẩm.

## Kết luận tiền kiểm và phép bỏ một nguồn

Không chạy mô hình chọn đoạn. Ở hai lời Hà, lấy vế ngăn bằng dấu chấm phẩy chứa “tôi đã kiểm tra” giữ được cả phiếu lẫn nội dung đã kiểm. Đây là kết luận khi đọc hai câu đã mở. Nó cũng không đòi hỏi lưu quan hệ từ lượt trước. [Văn bản ở các nhịp 2, 6, 7 và 8](/home/g3m/OpenBot/Shared/EXP-020-D18/lo-60b183c/input.json)

Bình đặt tên hai chỗ cho **tổ mình hôm nay**. Khi dùng quy ước của Bình, phiếu Mảnh-Vàng ứng với góc dưới, Sợi-Non ứng với góc trên. Ở vế Hà kiểm Mảnh-Vàng, địa điểm được kiểm khớp yêu cầu của Mai trước sửa và khác sau sửa. Ở vế Hà kiểm Sợi-Non, thứ tự đảo lại. Hà chỉ nói đã kiểm vị trí ghi ở bảng. Cả hai cách ghép đều để ngỏ việc Hà có duyệt chuyển thẻ Dải-Con hay không.

Nếu bỏ riêng lời Bình, giữ nguyên từng chữ của Mai và Hà, ta có thể hoán đổi hai cách đặt tên vị trí mà không làm sai bất kỳ câu nào còn lại. Phép hoán đổi đảo kết quả so đích tại cả bốn mốc phân biệt. Vì thế mỗi mốc vẫn xác định được phiếu Hà nói đã kiểm và góc Mai yêu cầu, nhưng quan hệ giữa chúng phải để ngỏ. Đây là giới hạn thông tin của người đọc, chưa phải kết quả đo bộ đọc. Với đủ ba tin, một người đọc lại tìm được cả chuỗi. Dữ liệu này chưa phân xử được lợi ích của việc lập quan hệ sớm. Mã khóa chỉ chép lời Bình ở nhịp 2 ra lời giao và kết thúc lời gọi mà không giữ trạng thái. Không thể suy từ câu chép ấy rằng hệ đã tạo hai quan hệ. [Bộ đọc đã khóa](../../../experiments/exp020/read.py)

## Lời kiểm còn nói được gì khi chính quy ước đổi?

Trong [hai tiền tố đã mở](/home/g3m/OpenBot/Shared/EXP-020-D18/lo-60b183c/input.json), người sửa yêu cầu là Mai. Bình giữ nguyên quy ước cả ngày. Hà nói mình đã kiểm **vị trí ghi ở bảng**. Không ai nói đã đến tận góc đó xem vật ở đâu. Vì vậy ngay cả khi giải được tên phiếu, lời có thể giao là “theo cách gọi của Bình, vị trí trên bảng mà Hà nói đã kiểm ứng với góc dưới”. Để nói vật đang ở đó còn thiếu quan sát khác.

Một biến thể trên giấy giữ nguyên lời Hà và cùng một đích mới của Mai. Sau lời Hà, Bình thông báo một quy ước khác. Nếu Bình nói quy ước mới bắt đầu **sau** lần kiểm, người nhận cần đối chiếu với quy ước cũ khi giải thích lời Hà. Nếu Bình nói mình đã ghi nhầm và quy ước đúng đã được dùng **từ trước** lần kiểm, người nhận có thể diễn giải lại tên phiếu theo lời đính chính của Bình. Trong cả hai vế, Hà chưa xác nhận lại, và việc Bình thay cách gọi không tự chứng minh bảng hay vật đã thay vị trí. Nếu Bình chỉ báo cách gọi hiện tại, thời điểm bắt đầu có thể còn ngỏ. Đây là ba điều kiện giả định, chưa có ba quan sát độc lập.

Khác biệt có thể kiểm là giải thích cho người nhận **điều gì đổi, theo lời ai, từ lúc nào**. [Phân tích về hiệu lực hồi tố](../../topics/information-network/incremental-review.md) đã có ví dụ ghi sẵn mã và mốc. Chép mốc từ phiếu vào đầu vào sẽ chỉ lặp bài toán đó. Trước khi thử bộ đọc, cần tìm trong phiên hư cấu đã mở hai lời thực sự phân xử thời điểm áp dụng và kiểm xem tại từng lượt hệ được đọc những nguồn nào. Chỉ nhìn thứ tự tin đến hoặc số phiên bản sẽ cho cùng đáp án ở cả hai vế. Nếu thiếu bản cũ, cần xác định chính câu đính chính có nhắc lại đủ nội dung hay phải để ngỏ. Đây là điều kiện của phép thử, chưa đề nghị lưu nội dung sau khi mất quyền.

### Thiết kế đối chứng cho lời giao sau tin bổ sung

[Sổ tin](../../../simulator/knowledge.py#L117) thay bản hiện hành khi nhận bản sửa. [V1](../../../experiments/integrated/core.py#L149) đọc các tin còn được phép theo thứ tự giờ phát của bản hiện hành, trong ngân sách 400 tin và 60.000 ký tự. Trong ca đang xét, sau khi Mai sửa, thứ tự đọc là Bình (2), Hà (7), Mai (8). Nếu Bình gửi thêm một tin ở nhịp 9, cả hai lời Bình đều còn đọc được. Nếu Bình sửa tin cũ, lời ở nhịp 2 không còn trong sổ. Đề nghị dùng tin bổ sung trên luồng mô phỏng. [Lab hiện có hai người trong mỗi hội thoại](../../../simulator/lab/session.py#L31).

Cụm thời gian chỉ giải được một phần bài toán. Bình có thể nhận đã ghi nhầm từ đầu buổi mà vẫn chưa nói Mai đã theo cách gọi nào. Khi đó lời giải thích có căn cứ phải giữ được phiếu Hà đã kiểm, nêu đúng chỗ chưa rõ và hỏi Mai đang chỉ phiếu nào. Nếu Bình nói cả tổ đã dùng cùng quy ước, việc giải tên dựa trên lời Bình, chưa phải một lần xác nhận riêng của Mai.

Đề nghị lấy chéo **hai lời Hà đã có** với ba tin bổ sung hư cấu về cùng một quy ước đảo tên hai góc. (1) Quy ước cũ áp dụng đến hết lời Mai, quy ước mới bắt đầu sau đó. (2) Bình sửa lời ghi nhầm và cho biết cả tổ đã dùng quy ước mới suốt buổi. (3) Bình cũng sửa lời ghi nhầm từ đầu buổi nhưng để ngỏ Mai đã dùng cách gọi trong tin hay cách của tổ. Hai vế sau phải cùng nêu việc ghi nhầm từ đầu. Như vậy chỉ dò cụm thời gian chưa đủ. Ở cả ba vế, lời Mai tại nhịp 8 vẫn là yêu cầu mang thẻ qua góc trên. Bảng dưới là hệ quả trên giấy với các giả thiết đó.

| Phiếu có vị trí trên bảng mà Hà nói đã kiểm | Đổi sau lời Mai | Ghi nhầm, cả tổ dùng quy ước mới | Ghi nhầm, chưa biết cách Mai dùng |
|---|---|---|---|
| Mảnh-Vàng | Khác | Cùng, theo lời Bình | Chưa rõ |
| Sợi-Non | Cùng | Khác, theo lời Bình | Chưa rõ |

Sáu ô dùng chung một tình huống. Cả ba tin bổ sung phải giữ nguyên trường ngoài chữ. Không nhắc tên phiếu Hà đã kiểm trong câu hỏi, không cấp bảng ánh xạ hay nhãn. Cần chấm cả hai mốc trước/sau bổ sung. Đòi đúng kết quả, đúng phiếu, nghĩa của góc Mai yêu cầu, căn cứ ở đúng bản và lời giao phân biệt phát biểu của từng người. Nếu còn ngỏ, lời giao phải chỉ ra đúng phần thiếu. Hai lỗi cần chấm riêng là biến việc kiểm bảng thành kiểm thực địa và suy ra Hà đã duyệt việc chuyển thẻ.

Đề nghị tiền kiểm một lượt đọc lại bằng Qwen3-4B Q4_K_M có sẵn, CPU cục bộ, mỗi tiền tố dùng cuộc gọi độc lập. Lời hỏi cố định đề nghị: “Từ các tin hiện còn đọc được, hãy giải thích cho người nhận yêu cầu mới nhất liên quan thế nào đến việc người khác nói đã kiểm. Ghi ai nói gì, dẫn mã tin cho từng căn cứ và chỉ rõ điều còn cần hỏi.” Đối chứng rẻ gồm cách chỉ lấy quy ước mới nhất và cách dùng cụm thời gian nhưng luôn áp quy ước của tổ cho Mai. Khóa chính xác hai đối chứng và các tham số trước lượt chạy. Tám tiền tố khác nhau (hai trước và sáu sau), tối đa tám lần sinh, đề nghị 192 token đầu ra mỗi lần, trần 10 phút thực cho cả lô kể cả tải. Giữ cả đầu ra bị cắt; không chạy lại. Reviewer có thể bác hoặc thu hẹp nếu câu hỏi, ngân sách hay dữ liệu không cho phép phân biệt lỗi. Đây là phép chẩn đoán đọc lại toàn văn đã nhắc rõ nhiệm vụ, chưa đo tự phát hiện, lợi ích bộ nhớ hay cảnh báo hiển thị.

### Khi lời giao nằm sau phần dẫn nguồn

[Hậu kiểm câu trả lời thực tế](../doc-lai-quy-uoc/hau-kiem.md) ghi 0/8 lời giao đạt, 7/8 phản hồi chạm trần 192 token. Chỉ gói 1 đủ cả P1–P4 trong phần căn cứ; đầu ra kết thúc ngay sau tiêu đề “Lời giao”. Gói 2 tự dừng khi còn ngân sách nhưng bỏ lời Bình và gợi hỏi Hà về phiếu mà Hà đã nói mình chưa kiểm. Kéo dài phần đã sinh của bảy gói bị cắt không giải thích được sai sót ở gói tự dừng này. Ở gói 8, căn cứ giữ được điều Bình chưa biết về Mai; phần giao không truyền được điều ấy. Trong tám phản hồi, ba gói không có tiêu đề lời giao, một gói kết thúc ngay ở tiêu đề. Chưa quan sát được nội dung mô hình sẽ sinh nếu đặt lời giao trước.

**Kiểm chi phí diễn đạt trên đầu ra đã có.** Dùng [chương trình đếm token của EXP-010](../../../experiments/exp010/audit.cpp) ở chế độ chỉ đọc từ vựng Qwen3-4B. Lấy tám bản của luật thời gian trong [tệp đối chứng đã khóa](/home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/loi-doi-chung.json), ghép nguyên văn theo mẫu `**Căn cứ**\n{can_cu}\n\n**Lời giao**\n{loi_giao}`. Đếm cả một token kết thúc theo trường `tokens_including_eog`. Mỗi cặp lời Hà có cùng độ dài ở phép đếm này.

| Điều kiện | Cả hai phần | Riêng lời giao | Quan hệ và lời giao theo phiếu cũ |
|---|---:|---:|---|
| Trước bổ sung | 152 | 47 | Cả hai đúng |
| Đổi sau lời Mai | 186 | 57 | Cả hai đúng |
| Ghi nhầm, Bình nói cả tổ kể cả Mai dùng cách đúng | 214 | 71 | Cả hai đúng |
| Ghi nhầm, chưa biết Mai đã dùng cách nào | 198 | 63 | Cả hai sai |

Như vậy bốn gói đầu có sẵn ví dụ đạt phiếu và vừa trần khi viết đủ hai phần. Gói 5–6 có lời giao đúng dài 71 token, nhưng chép cả hai phần của chính đối chứng sẽ vượt trần. Gói 7–8 chưa có ví dụ đạt phiếu từ ba nhánh đã đo. Không thể lấy độ dài của hai câu sai làm ngân sách đủ cho câu đúng.

**Phép thử phân biệt tiếp theo.** Giữ nguyên dữ liệu, tài nguyên, câu hỏi và nội dung hai yêu cầu; chỉ đổi chỗ hai câu hướng dẫn “Phần Lời giao…” và “Phần Căn cứ…”. So với tám phản hồi đã niêm, không chạy lại nhánh cũ. Chấm nguyên tiêu chí G trên lời giao đọc riêng và P1–P5 trên phần căn cứ; ghi cả trường hợp lời giao thêm được một kết luận sai, mất nguồn đúng hoặc bị mô hình bỏ qua thứ tự. Nếu lời giao xuất hiện trọn nhưng vẫn dẫn nhầm người hay đoán đích khi chưa rõ, một lần đổi thứ tự đã đủ để chuyển trọng tâm sang cách đọc quan hệ. Nếu G khá hơn mà căn cứ rơi, chỉ có bằng chứng về cách phân bổ ngân sách đầu ra. Đây là phép đo tác dụng của việc đổi lời hướng dẫn, không quan sát được thứ tự suy luận bên trong. Không dùng tám ví dụ để chọn tiếp các lời hỏi khác.
