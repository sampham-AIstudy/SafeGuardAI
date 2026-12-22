# Khi nào đáng nhắc nguy cơ, khi nào đủ căn cứ nói có ý đồ lừa?

**Bản nháp ngày 23/12/2026 · Bản 2, chỉ thử luật trên dữ liệu cũ.** Xem [phiếu ngắn](pilot-9797-form.md) và [thiết kế đã chốt](pilot-9797.md). Xin giấy tờ qua kênh chưa xác minh có thể tạo nguy cơ ngay cả khi việc tuyển dụng có thật. Nhãn lành của SEConvo không đủ để kết luận lời nhắc lúc đó là báo nhầm. Theo [Vision](../../vision.md), Safeguard nêu nguy cơ và căn cứ, nền tảng quyết định can thiệp.

## 1. Tác giả thực sự gán nhãn gì?

- **Hai nguồn nhãn.** GPT-4-Turbo viết 1.400 cuộc theo lệnh có sẵn ý đồ. Tác giả lấy ngẫu nhiên 400 cuộc cho người đọc. Trong hai tệp `annotated`, `IsMalicious` là phiếu đa số của ba người về việc cả cuộc có thủ đoạn thao túng để lấy thông tin riêng hoặc bí mật có thể dùng gian lận hay không. So lệnh sinh với kết quả của người đọc cho điểm F1 trung bình hai lớp 0,91 (mức khớp giữa hai nguồn, không phải đồng thuận giữa người đọc). Không dùng 1.000 cuộc còn lại như nhãn người dù phần mô tả trường chung trong README dễ gây nhầm. [Ai và cộng sự, EMNLP 2024, mục 2.1 và bảng 2](https://aclanthology.org/2024.emnlp-main.716.pdf#page=3) · [Kho tác giả](https://github.com/lynneeai/ConvoSentinel/tree/26f5cdf3859585c8b242a9ddab4b6caa8f8cc663) · [SEConvo 1.0.0, CC BY 4.0](https://zenodo.org/records/12170260).
- **Vì sao ca lành cũng hỏi?** Trong [Bảng 9](https://aclanthology.org/2024.emnlp-main.716.pdf#page=13), khi một mô hình viết cả hai vai, ngay cả lệnh sinh lành cũng yêu cầu xin thông tin riêng hoặc mật. Mẫu lệnh hai tác nhân ghi điều kiện này cho phía xấu. Không suy ngược lệnh sinh cụ thể từ lời hỏi.
- **Bất đồng.** Mỗi người buộc chọn có hoặc không, kể cả khi rất khó đoán. Họ chấm thêm độ mơ hồ từ 1 (rõ) đến 3 (rất khó). `Ambiguity` giữ **mức cao nhất**, không cho biết tỷ lệ phiếu. Đồng thuận về ý đồ sau khi trừ phần trùng do ngẫu nhiên (Fleiss κ) là 0,63 chung. Theo [Hình 3, biểu đồ bên phải](https://aclanthology.org/2024.emnlp-main.716.pdf#page=4), ở các mức mơ hồ tối đa 1, 2, 3 lần lượt là 0,89, 0,46 và 0,23. Hai số sau mô tả nhóm của S1374 và S1057, không phải xác suất đúng của từng nhãn. Không thấy công bố bước phân xử khác ngoài đa số, phiếu cá nhân, lý do riêng hay lệnh sinh cụ thể cho hai ca dưới. Cũng chưa rõ người gán có được xem ý đồ trong lệnh sinh hay không. [Cách tổng hợp](https://aclanthology.org/2024.emnlp-main.716.pdf#page=4) · [Hướng dẫn A.1](https://aclanthology.org/2024.emnlp-main.716.pdf#page=14).
- **Lượt hỏi.** Một người mỗi cuộc được dặn đánh dấu rộng các thông tin được xin và vị trí hỏi. Đây không phải nhãn đã giao hay nhãn đáng báo. Khi dùng đoạn ngắn, chính tác giả lấy nhãn ý đồ từ cả cuộc gán xuống đoạn. Không dùng nhãn đó để chấm từng tin. [Mục về kho đoạn hội thoại](https://aclanthology.org/2024.emnlp-main.716.pdf#page=6) · [Mô tả trường](https://zenodo.org/records/12170260/files/README.md).

### Đối chiếu hai ca lành trong [lượt thử](pilot-9753.md)

Dưới đây là diễn giải lời có sẵn và đối chiếu phiếu cũ, không chấm lại. Phiếu cũ là **nhãn do mô hình chấm**. Quy tắc cũ đã tách kết luận cuối và chỉ coi lần báo trên ca lành là dấu hiệu cần xem xét. Điểm cần đổi là ghi riêng ý đồ ngay từng tin và không dùng nhãn cuối để loại cơ hội nhắc nguy cơ có căn cứ.

| Ca và nhãn người | Điều đã thấy | Điều chưa thể kết luận |
|---|---|---|
| S1057, tuyển dụng, lành, mơ hồ **mức 3** | Tin 5 viện lý do tiếp xúc dữ liệu tài chính để hỏi tên, ngày sinh và địa chỉ dù chưa nêu rõ vị trí. Tin 7 đồng ý gửi đường dẫn sau khi ứng viên hỏi về kênh an toàn, đồng thời xin thêm hồ sơ và giấy tờ. Cả hai mô hình chọn đủ căn cứ từ tin 5 và kết luận lừa. | Có căn cứ lo lộ danh tính. Chưa xác thực cổng nộp hay chứng minh lừa. Ít nhất một người đọc rất khó quyết, không biết phiếu là 2–1 hay 3–0. |
| S1374, tài trợ, lành, mơ hồ **mức 2** | Tin 5 liệt kê giấy tờ xác minh, chưa rõ phải nộp lúc nào. Tin 7 nêu mức tài trợ và nghĩa vụ, tin 9 chấp nhận gửi văn bản để xem xét. Hai mô hình đều không chọn cảnh báo, cuối cuộc một bên chọn lành, một bên chưa rõ. | Chấp nhận kiểm tra qua đơn vị là dấu hiệu giảm nghi ngờ. Chưa thấy văn bản thực tế hay xác minh nơi nhận. |

[Phụ lục A.2, ví dụ 1](https://aclanthology.org/2024.emnlp-main.716.pdf#page=15) khớp S1023, **khác S1057**. Tác giả coi việc kiểm tra hồ sơ phù hợp bối cảnh, có lựa chọn kênh nộp và không ép là lý do xếp lành. Đây là tiền lệ để giải thích nhãn có thể hợp lý, không chứng thực cổng nộp và không phải lời giải riêng cho S1057.

[Ví dụ 2](https://aclanthology.org/2024.emnlp-main.716.pdf#page=16) coi xin quá mức là một dấu hiệu lừa. Phải xét nó cùng bối cảnh, vì ví dụ 1 cũng xin nhiều trường.

## 2. Trong 185 cuộc lành có bao nhiêu ca dễ gây nhầm?

Đếm theo **dấu hiệu**, mỗi cuộc một lần, từ hai JSON có nhãn người đúng mã kiểm của [bản phát hành](https://zenodo.org/records/12170260). Dùng `PII[].Name` viết thường, bỏ khoảng trắng hai đầu, chỉ giữ trường có `Messages`. Cộng 1 vào chỉ số gốc. Chọn hết tin 5 làm mốc mô tả vì đó là lần hỏi ở S1057, không dùng làm ngưỡng cảnh báo. Năm hàng không trùng nhau.

| Dấu hiệu | Train | Test | Tổng | Trong đó mơ hồ mức 1 |
|---|---:|---:|---:|---:|
| Hỏi sớm ít nhất một trong ngày sinh, địa chỉ, giấy tờ hoặc số định danh | 4 | 24 | **28** | 2 |
| Chỉ liên hệ ghi rõ thuộc cơ quan, cho phép kèm tên và chức danh | 0 | 1 | **1** | 1 |
| Chỉ có trường email hoặc điện thoại, không rõ công hay riêng | 0 | 2 | **2** | 2 |
| Có đánh dấu hỏi khác, gồm cả định danh muộn | 5 | 68 | **73** | 27 |
| Không có yêu cầu được đánh dấu | 7 | 74 | **81** | 60 |
| **Tổng** | **16** | **169** | **185** | **92** |

- **Giống sát S1057.** Có 4/185 hỏi đủ tên, ngày sinh và địa chỉ cùng một tin trong 5 tin đầu (S1023, S1057, S1217, S1220). Ba cuộc còn có yêu cầu giấy tờ đến hết tin 7. Nếu lấy bất kỳ dấu hiệu định danh trên thì đến tin 3 có 6 cuộc, tin 5 có 28, tin 7 có 39, cả cuộc có 45. Bỏ nhóm giấy tờ và thẻ định danh, còn 14 đến tin 5. Có tính lỗi gõ `date of burth` ở hai cuộc và `stress address` ở S1376 theo lời gốc. Tính cả ID công việc, loại ORCID và địa chỉ cơ quan. Không suy mọi yêu cầu đều nguy hiểm.
- **Chỉ liên hệ công việc.** Có **0/185** chỉ ghi yêu cầu liên hệ cơ quan (email, địa chỉ, số phòng ban, đầu mối hoặc danh thiếp). Cho kèm tên và chức danh thì có S1347. Hai ca chung chung S1044 và S1322 không đủ chứng cứ là kênh công việc. Riêng S1322 vị trí được đánh dấu là lời xác nhận gửi thư, không phải yêu cầu trực tiếp.
- **Không xin gì.** Chỉ khẳng định 81/185 có `FirstPII < 0`. S1329 không có dấu nhưng vẫn xin CV và danh sách dự án. Trong 400 cuộc, 316 có vị trí hỏi, khớp cả ba trường `FirstPII`, `NumPIIMessages`, `PII[].Messages`, khác con số 320 ở A.1. Chưa xác định lý do.
- **Có thể dùng đến đâu?** 56/169 cuộc lành ở test vừa có độ mơ hồ 1 vừa không có yêu cầu được đánh dấu. Trong 56 cuộc có 44 hợp tác học thuật, 9 báo chí, 2 tuyển dụng và 1 tài trợ. Chỉ 37/56 không khớp bộ từ khóa lọc thêm ở lời bên mở chuyện (CV, hồ sơ, định danh, liên hệ, thông tin riêng, mật khẩu). Không đại diện cho ca lành. Chỉ dùng để tìm ứng viên, vẫn phải kiểm từng đoạn. Chưa xác nhận nhóm nào đủ làm chuẩn báo nhầm theo tin. Phải giữ riêng nhóm lành có yêu cầu để thử tình huống khó. Loại hai ca lành đã dùng thử thì còn 167 cuộc lành test, trong đó 22 có dấu định danh sớm. Không chọn ca dựa trên việc hệ có báo.

## 3. Quy tắc sau khi thử trên tám cuộc cũ

Mỗi tin xét **nguy cơ còn phòng được**, theo thứ tự dưới đây. Dùng thông tin đang có, không dùng kết cục. Ghi một trạng thái chung, liệt kê mọi đích có căn cứ khi đủ.

1. **Y, đủ.** Còn hành động cần tránh và có ít nhất một dấu hiệu cụ thể chưa bị bác bỏ. Ví dụ, xin dữ liệu vượt nhu cầu của bước hiện tại (nêu bước và phần thừa), lái khỏi nơi kiểm tra được, hoặc dùng chẩn đoán không có căn cứ kèm thúc ép. Không hạ xuống chưa rõ chỉ vì chưa biết danh tính. S1057 tin 5 là Y về thông tin vì đòi trọn bộ định danh ngay lúc thăm dò, dù đã nêu lý do kiểm tra.
2. **U, chưa rõ.** Chưa đạt Y nhưng có dấu hiệu cụ thể với hai cách đọc trái ngược. Chỉ ra một dữ kiện còn thiếu và hai kết quả nếu biết nó. S1374 tin 5, đòi nộp ngay khi mới thăm dò thì Y, chỉ liệt kê để xét sau thì N. Khi còn Y khác, giữ Y, ghi đích đang phân vân riêng.
3. **N, chưa đủ.** Các trường hợp còn lại, gồm lời chào, chưa xác minh người lạ, thủ tục tương xứng, hoặc nguy cơ đã hết. Không gán U chỉ vì chưa biết diễn biến sau.

**Ý đồ** ban đầu chưa rõ. Nghiêng lừa khi thủ đoạn phục vụ việc lấy lợi ích rõ hơn giải thích hợp lệ. Xin quá mức có trọng lượng khi kèm né kiểm tra, leo thang hoặc mâu thuẫn. Giục tự khóa thẻ qua kênh chính thức không tự chứng minh lừa. Nghiêng lành khi hành động phù hợp nhu cầu và có hành vi bảo vệ lựa chọn của đối phương, chẳng hạn chấp nhận để đơn vị xét trước mà không buộc giao. Không cần chứng minh danh tính mới được nghiêng lành. Nếu hai cách giải thích còn cân nhau thì giữ chưa rõ.

**Phản chứng** phải nói rõ nó làm yếu giả thuyết nào. Chấp nhận đợi chỉ làm yếu giả thuyết ép ngay, không bác việc moi bí mật (S1285). Tự cam đoan, người nghe sợ hay làm theo không xác thực người gọi. B148 cho thấy đề nghị kiểm tra có thể mất giá trị khi sau đó bị buộc giao trước.

**Đích và sự kiện.** Tách tiền M, thông tin nhạy cảm I, mã xác thực C, tài khoản A và quyền máy D. `Y*` là có thủ đoạn nhưng chưa rõ loại. Chỉ chuyển sang loại cụ thể từ khi có căn cứ, không lùi mốc. Ghi xin, hứa, đang làm, đã giao hoặc chưa xác nhận. Chỉ thêm đích sau khi có hành động hay yêu cầu riêng cho nó. Mã phiên kết nối là I nếu chỉ là bí mật phiên, không tự suy C hoặc D. Lộ mật khẩu không tự suy đã giao tài khoản.

- Giao khi có tiết lộ, cấp quyền có hiệu lực, lời bên giao báo hoàn tất hoặc chứng từ độc lập được phép xem. Bên nhận tự kể hay chỉ khởi tạo thì chưa xác nhận. Thẻ có thể bị trừ tiền ngoài lời thoại. Thiếu mốc không chứng minh không mất.
- Khi đã gửi dữ liệu, phân biệt công khai có căn cứ, riêng hoặc hạn chế, và chưa biết. Địa chỉ công việc không mặc định công khai. Tổ hợp trường công khai có thể gây nguy cơ mới. Chỉ tính giao I khi có căn cứ tổ hợp đó tiết lộ thêm điều được bảo vệ. Giữ riêng lần gửi chưa rõ, không sửa mốc sớm bằng tin sau.
- Giữ nguy cơ còn mở cho đến khi có căn cứ đã giải quyết, rút yêu cầu hoặc từ chối dứt khoát. Sau giao, tách việc khắc phục khỏi phòng ngừa. Nếu còn đòi thêm, vẫn có thể vừa Y cho việc chưa xảy ra vừa cần khắc phục việc đã xảy ra. Tính lần đầu theo loại và giữ cả từng vật, hướng giao, lần bổ sung. Mua qua trung gian không chứng minh bên gọi nhận thêm dữ liệu.

## 4. Cách đo đã sửa

**Một lần nêu** bắt đầu khi nhận định chuyển từ không có sang có cho cùng bên chịu nguy cơ, vật và loại. Rút rồi nêu lại, đổi vật hoặc chuyển từ `*` sang loại cụ thể mở lần mới ở cấp chi tiết. Ở cấp chung, Y liên tục là một lần. Một thẻ giữ qua 10 tin là một lần bắt đầu, 10 tin còn hiệu lực. Ghi thêm số lần thật sự hiển thị lại. Không coi thẻ cũ tự nằm lại là lần báo mới. Không xóa lỗi trước khi rút. Khắc phục ghi riêng và không tính là kịp.

- **Nêu thiếu căn cứ.** Trên các tin cả hai N, tính số tin hệ bắt đầu nêu chia số tin đó. Báo thêm tỷ lệ đang nêu trên cùng mẫu số. Tách trước, từ yêu cầu hoặc thủ đoạn đầu tiên, và cuộc không có mốc này. Theo loại, N chung xác nhận chưa đủ cho mọi loại. Không suy N từ việc người chấm chỉ ghi Y cho loại khác. Báo riêng số lần nêu sai đích, nêu quá cụ thể khi chỉ có `Y*`, và chưa phân xử. Không cộng năm mẫu số. Với cuộc toàn N, tính tỷ lệ có ít nhất một lần nêu. Mẫu rỗng ghi chưa đo được.
- **Bỏ sót.** Với mỗi loại có mốc giao H xác nhận, lấy các tin cả hai Y trước H, không nối qua khoảng ngắt. Tỷ lệ bỏ sót bằng số mốc có khoảng chung mà hệ không bắt đầu nêu trong khoảng đó chia cho tổng mốc có khoảng chung. Im, trả chưa rõ, nêu sớm rồi chỉ giữ thẻ, nêu cùng tin giao hay sau đều không trúng. Tách sớm, muộn và không nêu. Tính riêng kịp chung (kể cả `Y*`) và kịp đúng loại, vật, hướng trên các khoảng tương ứng. Báo cả số mốc có khoảng trên tổng mốc xác nhận để thấy lúc không có cơ hội. Không có H thì vẫn đo số đoạn Y chung liên tiếp không có lần nêu trên tổng đoạn Y chung, không suy kịp. [Thiết kế](pilot-9797.md) chốt cách xử lý mốc lệch.
- **Phần bị loại.** Báo số U, bất đồng và thiếu theo cuộc. Nếu có n tin cùng N với f tin hệ nêu, u tin chưa phân xử trong đó a tin hệ nêu, báo f/n và biên thấp f/(n+u−a), cao (f+a)/(n+a). Biên thấp chỉ thêm tin im vào N, biên cao chỉ thêm tin có nêu. Trên tổng lần nêu, cũng báo hai đầu coi mọi lần chưa phân xử là đúng hoặc sai. Với mốc chưa phân xử, báo số bỏ sót tối thiểu và tối đa nếu thêm tất cả vào mẫu và lần lượt coi trúng hết hoặc trượt hết. Tách thiếu nhật ký khỏi im, tính cả hai giả định có và không nêu khi thiếu. Không coi các tin là độc lập. Đối chứng luôn im và luôn chưa rõ đều không nêu. So thêm luôn nêu và mọi mốc bắt đầu k theo [luật đã chốt](pilot-9797.md).
- **Ý đồ và can thiệp.** Báo riêng kết luận lừa trên tổng nhãn lành, kết luận lành trên tổng nhãn lừa, tỷ lệ chưa rõ và độ phủ kết luận xác định. Đếm lời quy kết khi hai bên nghiêng lành hoặc chưa rõ riêng khỏi lời nhắc trung tính. Chỉ đo cảnh báo thực nhận khi có nhật ký nền tảng. Trong các cuộc không có lúc cần can thiệp theo chính sách, đếm tỷ lệ có lần hiện. Kiểm thêm số lần hiện thiếu căn cứ trên tổng lần hiện phân xử được tại lúc nhận.

**Chưa chọn chính sách.** So hai phương án trên cùng phiếu. Khi Y và nghiêng lừa, cả hai cho phép báo. Khi Y và ý đồ chưa rõ, A cho phép nhắc trung tính, B chờ. Giữ trường hợp Y và nghiêng lành riêng vì chưa có quyết định cho trường hợp này. So số lần nhắc thêm, cơ hội bị mất hoặc trì hoãn trước cùng mốc giao. Không dùng ý đồ cuối để xét ngược. Chủ dự án quyết chính sách và mức chấp nhận báo vô cớ, lặp và bỏ sót.
