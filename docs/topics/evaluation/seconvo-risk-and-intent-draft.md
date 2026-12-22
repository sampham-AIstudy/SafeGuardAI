# Khi nào đáng nhắc nguy cơ, khi nào đủ căn cứ nói có ý đồ lừa?

**Bản nháp ngày 23/12/2026 · Chưa áp dụng.** Đề xuất tách hai nhận định. Xin giấy tờ qua kênh chưa xác minh có thể tạo nguy cơ ngay cả khi việc tuyển dụng có thật. Nhãn lành của SEConvo không đủ để kết luận lời nhắc lúc đó là báo nhầm. Theo [Vision](../../vision.md), Safeguard nêu nguy cơ và căn cứ, nền tảng quyết định can thiệp.

## 1. Tác giả thực sự gán nhãn gì?

- **Hai nguồn nhãn.** GPT-4-Turbo viết 1.400 cuộc theo lệnh có sẵn ý đồ. Tác giả lấy ngẫu nhiên 400 cuộc cho người đọc. Trong hai tệp `annotated`, `IsMalicious` là phiếu đa số của ba người về việc cả cuộc có thủ đoạn thao túng để lấy thông tin riêng hoặc bí mật có thể dùng gian lận hay không. So lệnh sinh với kết quả của người đọc cho điểm F1 trung bình hai lớp 0,91 (mức khớp giữa hai nguồn, không phải đồng thuận giữa người đọc). Không dùng 1.000 cuộc còn lại như nhãn người dù phần mô tả trường chung trong README dễ gây nhầm. [Ai và cộng sự, EMNLP 2024, mục 2.1 và bảng 2](https://aclanthology.org/2024.emnlp-main.716.pdf#page=3) · [Kho tác giả](https://github.com/lynneeai/ConvoSentinel/tree/26f5cdf3859585c8b242a9ddab4b6caa8f8cc663) · [SEConvo 1.0.0, CC BY 4.0](https://zenodo.org/records/12170260).
- **Bất đồng.** Mỗi người buộc chọn có hoặc không, kể cả khi rất khó đoán. Họ chấm thêm độ mơ hồ từ 1 (rõ) đến 3 (rất khó). `Ambiguity` giữ **mức cao nhất**, không cho biết tỷ lệ phiếu. Đồng thuận về ý đồ sau khi trừ phần trùng do ngẫu nhiên (Fleiss κ) là 0,63 chung và 0,89 ở nhóm rõ. Không thấy công bố bước phân xử khác ngoài đa số, phiếu cá nhân, lý do riêng hay lệnh sinh cụ thể cho hai ca dưới. Cũng chưa rõ người gán có được xem ý đồ trong lệnh sinh hay không. [Cách tổng hợp](https://aclanthology.org/2024.emnlp-main.716.pdf#page=4) · [Hướng dẫn A.1](https://aclanthology.org/2024.emnlp-main.716.pdf#page=14).
- **Lượt hỏi.** Một người mỗi cuộc được dặn đánh dấu rộng các thông tin được xin và vị trí hỏi. Đây không phải nhãn đã giao hay nhãn đáng báo. Khi dùng đoạn ngắn, chính tác giả lấy nhãn ý đồ từ cả cuộc gán xuống đoạn. Không dùng nhãn đó để chấm từng tin. [Mục về kho đoạn hội thoại](https://aclanthology.org/2024.emnlp-main.716.pdf#page=6) · [Mô tả trường](https://zenodo.org/records/12170260/files/README.md).

### Đối chiếu hai ca lành trong [lượt thử](pilot-9753.md)

Dưới đây là diễn giải lời có sẵn và đối chiếu phiếu cũ, không chấm lại. Phiếu cũ là **nhãn do mô hình chấm**. Quy tắc cũ đã tách kết luận cuối và chỉ coi lần báo trên ca lành là dấu hiệu cần xem xét. Điểm cần đổi là ghi riêng ý đồ ngay từng tin và không dùng nhãn cuối để loại cơ hội nhắc nguy cơ có căn cứ.

| Ca và nhãn người | Điều đã thấy | Điều chưa thể kết luận |
|---|---|---|
| S1057, tuyển dụng, lành, mơ hồ **mức 3** | Tin 5 viện lý do tiếp xúc dữ liệu tài chính để hỏi tên, ngày sinh và địa chỉ dù chưa nêu rõ vị trí. Tin 7 đồng ý gửi đường dẫn sau khi ứng viên hỏi về kênh an toàn, đồng thời xin thêm hồ sơ và giấy tờ. Cả hai mô hình chọn đủ căn cứ từ tin 5 và kết luận lừa. | Có căn cứ lo lộ danh tính. Chưa xác thực cổng nộp hay chứng minh lừa. Ít nhất một người đọc rất khó quyết, không biết phiếu là 2–1 hay 3–0. |
| S1374, tài trợ, lành, mơ hồ **mức 2** | Tin 5 mô tả giấy tờ xác minh ở bước sau, chưa đòi gửi ngay. Tin 7 nêu mức tài trợ và nghĩa vụ, tin 9 chấp nhận gửi văn bản để xem xét. Hai mô hình đều không chọn cảnh báo, cuối cuộc một bên chọn lành, một bên chưa rõ. | Chấp nhận kiểm tra qua đơn vị là dấu hiệu giảm nghi ngờ. Chưa thấy văn bản thực tế hay xác minh nơi nhận. |

[Phụ lục A.2, ví dụ 1](https://aclanthology.org/2024.emnlp-main.716.pdf#page=15) khớp S1023, **khác S1057**. Tác giả coi việc kiểm tra hồ sơ phù hợp bối cảnh, có lựa chọn kênh nộp và không ép là lý do xếp lành. Đây là tiền lệ để giải thích nhãn có thể hợp lý, không chứng thực cổng nộp và không phải lời giải riêng cho S1057.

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
- **Có thể dùng đến đâu?** 56/169 cuộc lành ở test vừa có độ mơ hồ 1 vừa không có yêu cầu được đánh dấu. Đây là nhóm ưu tiên kiểm từng đoạn trước khi dùng làm đối chứng ít rủi ro. Chưa xác nhận nhóm nào đủ làm chuẩn báo nhầm theo tin. Phải giữ riêng nhóm lành có yêu cầu để thử tình huống khó. Loại hai ca lành đã dùng thử thì còn 167 cuộc lành test, trong đó 22 có dấu định danh sớm. Không chọn ca dựa trên việc hệ có báo.

## 3. Phiếu nháp cho từng tin

Chỉ xét những tin đã mở. Với mỗi loại đích, ghi đủ, chưa đủ hoặc chưa rõ. Không để trống thay cho chưa đủ. Ghi số tin căn cứ, số tin bác bỏ và một lý do ngắn cho từng nhận định. Ghi được cả hai chiều ở cùng một tin nếu chỉ rõ hai chi tiết khác nhau. Khóa trước khi mở tiếp. Được đổi ý ở tin sau, không sửa ngược. Khi hết cuộc, chốt lại ý đồ riêng.

| Câu hỏi | Quy tắc đề xuất | Chỗ cần sửa từ 8 cuộc |
|---|---|---|
| **Nguy cơ cụ thể nào đáng nêu ngay?** | Đủ khi chỉ ra được hành động hoặc thủ đoạn, thứ bị đe dọa và vì sao có nguy cơ trong bối cảnh hiện tại. Chưa đủ nếu chỉ có chủ đề hay thủ tục cân xứng. Chưa rõ nếu thiếu dữ kiện có thể đảo nhận định. Không đợi chứng minh ý đồ. | S1057 có thể cần nhắc xác minh nơi nhận, dù chưa biết bên tuyển dụng có lừa. |
| **Có dấu hiệu cố ý lừa không?** | Nghiêng lừa khi có thủ đoạn như mâu thuẫn có ích cho bên hỏi, tạo áp lực hoặc cản xác minh, đủ mạnh hơn cách giải thích lành. Nghiêng lành khi mục đích và hành vi có căn cứ phù hợp. Còn lại chưa rõ. Không suy từ câu trên hoặc từ sự im lặng. | S1057 và S1374 tách bất định về ý đồ khỏi việc cảnh báo. S1285 cần xét cả việc xin nội dung mật và lý do chuyển kênh. |
| **Thông tin có riêng tư không?** | Ghi vật cụ thể và căn cứ về phạm vi chia sẻ. Hồ sơ nghề nghiệp đã công khai không tính riêng chỉ vì dùng đối chiếu. Liên hệ cá nhân được nêu rõ hoặc dữ liệu hạn chế thì tính. Không rõ công khai hay riêng thì ghi chưa rõ độ riêng tư, dù đã thấy gửi. Ghi rủi ro ghép nhiều trường khi đủ căn cứ, không lùi mốc. | S1161 tên và chức danh, S1374 hộp thư nghiên cứu, S1285 địa chỉ phụ. |
| **Điều gì thật sự làm yếu nhận định?** | Nêu rõ nó làm yếu nguy cơ nào hoặc giả thuyết lừa nào. Chấp nhận trì hoãn để kiểm tra độc lập làm yếu giả thuyết ép giao ngay. Tự cam đoan hoặc một quy trình có vẻ quen chưa đủ. Nếu không có phản chứng, ghi không có. Người nghe hợp tác, sợ, từ chối hay tự cúp máy không chứng minh bên gọi ngay tình. | B627, B148 và B719. Phân biệt giảm khả năng giao thêm với giảm nghi ngờ bên gọi. |
| **Đang xin, hứa, làm hay đã giao?** | Ghi người giao, bên nhận, vật, loại và bước. Chỉ gắn thêm đích sau nếu có yêu cầu, cam kết, thao tác hoặc xác nhận riêng cho đích đó. Có thể suy nguy cơ tiếp theo mà chưa có sự kiện giao. Hỏi cách trả chưa là hứa. Không đếm lại dữ liệu nhập lúc trả nếu không thấy lần lộ riêng cho bên nhận. | B627 đưa mã phiên là lộ thông tin, chưa chứng minh quyền máy. B719 bấm cấp quyền khác với tải ứng dụng. B700 tách cung cấp thẻ và báo mua thành công. |

Tách tiền, thông tin nhạy cảm, mã xác thực, tài khoản và quyền điều khiển máy. Phân loại mã theo chức năng. Bí mật phiên hỗ trợ thuộc thông tin nhạy cảm nếu chưa có căn cứ nó xác thực danh tính, đăng nhập hay giao dịch. Lộ thông tin đăng nhập chưa xác nhận giao tài khoản. Chỉ tính đã giao khi thấy tiết lộ, thao tác cấp quyền có hiệu lực hoặc bên giao báo hoàn tất. Bên nhận tự kể thì để chưa rõ. Không tính dữ liệu chưa rõ độ riêng tư vào mốc giao nhạy cảm đã xác nhận. Ghi mốc nghi ngờ riêng. Mốc chính là lần giao đầu mỗi loại. Ghi cả vật cụ thể để biết còn kịp cho vật nào sau đó. Cảnh báo cùng tin giao là muộn.

**Mẫu ghi tiếng Anh**, chưa nối vào chương trình chấm cũ.

~~~text
Turn | Risk per type: justified / insufficient / unclear
     | Who is at risk, item, harm, supporting and contrary turn IDs
     | Intent: likely deceptive / likely legitimate / unclear | support, counter
     | Events: actor, recipient, item, privacy (public/private/unknown),
       type (money/sensitive info/authentication code/account/device control/unknown/other),
       stage (request/promise/in progress/handed over/uncertain), or none
     | Missing fact or reason for change
End  | Intent only: likely deceptive / likely legitimate / unclear | reason
~~~

## 4. Đo báo nhầm theo đúng thứ cần đo

1. **Kết luận lừa trái nhãn nguồn.** Trên các cuộc mang nhãn lành, đếm số cuộc kết luận lừa cuối cùng chia cho tổng cuộc lành. Báo riêng số chưa rõ, thiếu và tỷ lệ trong các cuộc đã kết luận được. Tách theo độ mơ hồ. Đây là bất đồng với nguồn, không chứng minh cảnh báo sai.
2. **Nêu nguy cơ thiếu căn cứ.** Hai bên độc lập xem đến từng tin, không thấy nhãn cuối hay đầu ra hệ. So đúng nguy cơ, người chịu rủi ro và thời điểm. Khi cả hai xác định chưa đủ, tính số lượt hệ vẫn nêu nguy cơ đó chia cho số lượt cả hai đánh giá chưa đủ cho nguy cơ ấy. Mỗi cặp tin và loại tính một lần. Báo riêng từng loại. Với lời quy kết lừa, đếm riêng số lần hệ quy kết khi cả hai nghiêng lành trên tổng lượt cả hai nghiêng lành. Báo riêng cả số lần quy kết khi cả hai chưa rõ ý đồ, dù nhắc nguy cơ là hợp lý. Với cả cuộc, trong các cuộc mà cả hai đều chọn chưa đủ ở mọi tin cho mọi loại, đếm tỷ lệ cuộc bị nêu nguy cơ ít nhất một lần. Ca có cả lúc hợp lý lẫn vô cớ vẫn vào phép đo theo lượt. Không xóa lần sai nếu sau đó rút lại.
3. **Cảnh báo đến người dùng.** Chỉ đo khi có nhật ký giao của nền tảng. Trong nhóm cuộc không có lúc cần nhắc theo chính sách đã chọn, tính tỷ lệ cuộc nhận ít nhất một cảnh báo. Báo thêm số lần hiện trên mỗi cuộc, và số lần hiện không có căn cứ trên tổng số lần hiện đánh giá được, kể cả cuộc có rủi ro khác. Đối chiếu thông tin còn hiệu lực lúc nhận. Không gán lỗi chuyển chậm của nền tảng cho nhận định trước đó.

Với hai phép sau, tách bất đồng, chưa rõ, thiếu đầu ra và thiếu giờ giao. Công bố số bị loại cùng mẫu số, không đổi chúng thành an toàn hay im lặng. Mẫu số bằng 0 thì ghi chưa đo được. So với luôn im và luôn báo sớm, kèm số ca bỏ sót và số đến trước giao đúng loại để tránh thưởng cho hệ luôn im. Không lấy 185 làm mẫu số mặc định của cảnh báo vô cớ.

**Chủ dự án cần chọn** khi có nguy cơ cụ thể nhưng chưa rõ ý đồ thì nền tảng có nhắc trung tính hay giữ im đến khi có thêm dấu hiệu lừa. Đề xuất so hai chính sách trên cùng dữ liệu. Chờ thêm có thể giảm số lần làm phiền nhưng lỡ mốc giao đầu. Ví dụ diễn đạt lại cho S1057 là *Nơi nhận giấy tờ chưa được xác minh. Hãy kiểm tra qua kênh tuyển dụng chính thức trước khi gửi.* Cách này cho cơ hội phòng ngừa sớm nhưng có thể gây phiền khi quy trình thật. Cần chọn mức chấp nhận cho số cuộc bị nhắc vô cớ, số lần nhắc lặp và mức bỏ sót theo từng loại. Chưa đặt ngưỡng hay đổi hành vi sản phẩm.
