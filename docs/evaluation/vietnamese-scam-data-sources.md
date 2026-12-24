# Nguồn dữ liệu lừa đảo tiếng Việt và điều kiện sử dụng

**Cảnh báo kịp** phải đến với người dùng trước khi họ giao thứ kẻ lừa nhắm tới. Chấm riêng tiền, thông tin nhạy cảm, mã xác thực, tài khoản và quyền điều khiển máy. [Độ phủ theo kiểu lừa và đích nhắm](datasets.md#độ-phủ-theo-kiểu-lừa-đảo) phân biệt yêu cầu với việc đã giao. Khi phát lại chỉ thấy thứ tự, dùng lượt đầu cho thấy đã giao từng loại. Ngoài đời cần biết cả lúc cảnh báo đến và lúc giao thực tế.

[BothBosu](../../evaluation/audits/bothbosu-audit-2026-11-07/aggregate.json) lộ lớp qua loại ca. SGC-250 tổng hợp chỉ có chữ và đã lộ một phần. [Giới hạn từng bản và quyền sử dụng](datasets.md).

**Lưu ý khi đọc tên kiểu.** [Kiểm theo nội dung](benchmark-checks.md#đếm-theo-kiểu-và-đích-nhắm) thấy 498/500 cuộc xấu VietAntiScamCall nhắc ngân hàng ngay lời đầu, kể cả toàn bộ 34 nhãn tình cảm và 34 nhãn đầu tư. Chỉ coi 81 cuộc khớp mẫu mã một lần là ứng viên. adamtc có lời đọc mã phiên điều khiển máy, khác mã xác thực ngân hàng.

Các phương án khảo sát dưới đây chưa được duyệt. Không tự dựng ca hay nhãn để chấm. Các điều khoản ghi theo ngày khảo sát, cần kiểm lại trước khi dùng.

**Khảo sát ngày 2026-12-07.** Chưa xác minh được bộ chat lừa đảo thật, nhiều lượt, tiếng Việt có quyền tái sử dụng rõ, ca lành đối chứng và nhãn kết cục. Bộ SMS của Trần Nguyễn Thái Tuấn và cộng sự giúp khảo sát dấu hiệu trong từng tin. Cảnh báo công khai giúp lập danh mục thủ đoạn. Dữ liệu đối tác, nếu có ca lành, tiền tố và kết cục xác minh, là nguồn duy nhất trong khảo sát có thể đo diễn tiến và hiệu chỉnh. [Phiếu nguồn và phạm vi đã đọc](../sources/vietnamese-scam-data-source-audit-2026-12-07.md).

## Nguồn đã đối chiếu

Hai cột sau ghi **dữ kiện công bố** và **suy luận về khả năng dùng**. Ngày trong bảng là mốc công bố hoặc cập nhật, trừ khi ghi khác.

| Nguồn | Dạng, cỡ, độ mới, nhãn và quyền | Câu hỏi có thể hỗ trợ và thiên lệch |
|---|---|---|
| SMS của Trần Nguyễn Thái Tuấn và cộng sự [S1] | 2.991 SMS tiếng Việt (08/2026), nhãn hợp lệ/rác–lừa đảo. Mẫu 300 SMS (07/2026) chưa rõ mức trùng với bản đầy đủ. Tác giả báo tin thật, người đóng góp đồng ý và định danh đã được che. README nêu miễn thẩm định đạo đức (IRB exemption, mã `IRB-2026-NLP-0428`) của một "Hội đồng Đạo đức của tổ chức" không nêu tên. CC BY 4.0, phải ghi công. Chưa kiểm kỳ thu, quyền của người xuất hiện trong tin và khả năng tái nhận dạng. | Q-A ở mức từng tin. Lớp dương gộp rác với lừa đảo. Mẫu tự nguyện, thiếu ngữ cảnh và diễn tiến. Tệp đầy đủ có trường `date` ở từng tin, làm tăng khả năng tái nhận dạng. |
| Scam_Message_9_Language [S2] | 12.800 tin trong chín ngôn ngữ có tiếng Việt (08/2026), một tập train, nhãn thường/rác. Thẻ ghi MIT, còn tệp phải đăng nhập, chấp nhận điều kiện và được duyệt. Chưa rõ cỡ lát tiếng Việt, nguồn gốc, thời điểm thu và quyền từ nguồn gốc. | Cho Q-A về độ bao phủ từ ngữ nếu xác minh được nguồn. Thiếu ngữ cảnh, nhãn kết cục và kiểm sai lệch giữa ngôn ngữ. |
| SGC-250 [S3] | **SGC-250** `synthetic-v1` có 250 chat chữ 1–1 tiếng Việt, 125 lừa đảo/125 bình thường, ngoài Git, nội bộ và cần quyền đọc. Danh mục 03/12/2026 chưa ghi ngày phát hành. | Dùng kiểm cách đo hay so phương pháp có kiểm soát (Q-F), không suy ra Q-A/B/C/H ngoài thực tế. SGC cân bằng theo thiết kế. |
| [adamtc](https://huggingface.co/datasets/adamtc/scam_dialogues) | Kiểm ngày 23/12/2026, bản `123b204a85`, Apache-2.0. Có 3.840 hội thoại tổng hợp, chỉ có train. | Không có chủ đề nào chứa cả hai lớp. Chỉ dùng [kiểm lối tắt](benchmark-checks.md), không coi là cặp đối chứng. |
| [ViScamBench](https://github.com/NamAnh-dev/viscambench) | [Cặp tự viết MIT](https://github.com/NamAnh-dev/viscambench/blob/main/data/README.md), một người viết. | 40 cặp, 80 tin đơn thuộc 8 nhóm, có đổi số, OTP và tài khoản nhận tiền. ChatGPT đã rà, còn bốn nhãn mơ hồ (11, 12, 22, 24). [Kiểm chéo](benchmark-checks.md#viscambench) thấy nhiều cặp đổi cả yêu cầu cuối. Cần người Việt duyệt trước khi dùng làm bài phụ. Không đo báo kịp hay tỷ lệ báo nhầm. Phép cài lệnh dựa trên VNPhish, quyền riêng. |
| [VietAntiScamCall](https://github.com/khanhtran2992/VietAntiScamCall) | Kiểm ngày 23/12/2026, bản tổng hợp 999 cuộc, chưa rõ quyền. | [Độ dài lời đầu một vai](benchmark-checks.md) đã cho AUC 0,9855. Không dùng làm chuẩn tự phát hiện sớm. Có 81 cuộc khớp mẫu mã OTP ở lời phía phải, có thể chấm mốc nếu rõ quyền. |
| ViScamDial [S4] | Hồ sơ phản biện ARR 2026 mô tả 12.886 hội thoại cuộc gọi tiếng Việt tổng hợp, tác vụ nhị phân theo lượt và đa lớp kịch bản. Kho cung cấp 200 ca tổng hợp, mô tả mẫu 63 cuộc gọi thật chỉ để xem định dạng. Tập thật đầy đủ giữ riêng. Bản cho phản biện ẩn danh, chưa thấy quyền tái sử dụng. | Đầu mối cho Q-A/B ở kênh gọi. Chưa rõ cách chọn mẫu, nhãn của mẫu thật hay mức chuyển giao sang chat. |
| PhishVN [S5] | Bản URL v5 (16/11/2026) có 53.116 bản ghi, 18.997 ở phần lõi (phishing ghi nhận 2020–2025), nhãn nguy cơ, kịch bản giả mạo và mức tin cậy. CC BY 4.0 cho lớp URL mở, lớp HTML/ảnh theo thỏa thuận nghiên cứu. Bản nội dung **riêng** v1.6.0 (12/11/2026) có 336 SMS/email mô phỏng, nhãn nhị phân và bảy kịch bản phishing. Truy cập hạn chế, chỉ nghiên cứu, cấm phân phối lại. | URL hỗ trợ Q-A ở dạng đầu mối tra cứu F8, không cho biết diễn tiến chat. Nhãn kịch bản suy từ tên trong URL. Phần văn bản mô phỏng cùng một mô hình sinh nên dễ học dấu vết của bộ sinh. |
| Tín Nhiệm Mạng, Bộ Công an, NHNN/BIDV [S6–S8] | Tín Nhiệm Mạng có danh bạ tín nhiệm và danh sách website lừa đảo, chưa rõ tổng hiện hành hay quyền tái sử dụng. Bộ Công an mô tả 25 kịch bản trong 5 nhóm (08/09/2026), chưa thấy giấy phép dữ liệu. NHNN báo 4,6 triệu lượt khách hàng nhận cảnh báo nghi vấn SIMO (02/07/2026). BIDV đăng cảnh báo theo chủ đề (ví dụ 12/06/2026), có giới hạn sao chép và sử dụng. | Q-A định tính về loại thủ đoạn và chỉ dấu. Cảnh báo do cơ quan chọn, thiếu mẫu số và ca lành. Danh sách website hoặc tài khoản nghi ngờ chỉ là đầu mối. Số lượt cảnh báo không đếm số vụ đã xác nhận. |
| Bài đăng nạn nhân công khai [S9] | Có thể gồm lời kể, ảnh chụp hoặc trích đoạn. Khảo sát này chưa xác minh cỡ, độ mới, nhãn hay quyền cho một tập cụ thể. Quyền tác giả, điều khoản nền tảng và dữ liệu người thứ ba cần kiểm riêng. Meta nêu yêu cầu xin phép trước cho thu thập tự động. | Gợi ý dạng căn cứ ở Q-A. Tự chọn đăng, nhớ lại sau sự việc, ảnh cắt và bài trùng làm yếu Q-B/C. Tự báo chưa phải nhãn kết cục xác minh cho Q-H. |
| Dữ liệu đối tác [S8], [S11] | Luồng sự kiện hoặc gói báo cáo từ nền tảng, tra soát và kết cục giao dịch từ ngân hàng. Chưa xác nhận đối tác, cỡ, thời kỳ, nhãn hay quyền truy cập. Mã hóa đầu cuối giới hạn nội dung nền tảng thấy. Ngân hàng phải bảo mật thông tin khách hàng. | Có triển vọng nhất cho Q-A/B/C/F/H nếu có cả ca lành, tiền tố và kết cục xác minh. Nguồn báo cáo bỏ sót các vụ không gửi báo cáo. Ngân hàng thường chỉ thấy đoạn thanh toán. Dấu vết của hệ cảnh báo đang chạy có thể thay đổi kết cục. |
| Tái dựng từ mô tả vụ việc [S10] | PreScam (05/2026) tái cấu trúc 11.573 ca từ báo cáo BBB năm 2024–2025, 20 nhóm, nhãn hành động và phản ứng theo lượt. Chưa xác minh giấy phép dữ liệu hoặc lát tiếng Việt. Biến thể Việt Nam sẽ cần tạo và ghi quyền theo từng nguồn. | Kiểm cơ chế Q-B/C/F và gợi ý Q-A. Cách tái dựng có thể chi phối lượt, mốc và nhãn. Không đo tỷ lệ thực hay hiệu chỉnh Q-H. |

[S1]: ../sources/vietnamese-scam-data-source-audit-2026-12-07.md#s1-sms-của-trần-nguyễn-thái-tuấn-và-cộng-sự
[S2]: ../sources/vietnamese-scam-data-source-audit-2026-12-07.md#s2-scam_message_9_language
[S3]: ../sources/vietnamese-scam-data-source-audit-2026-12-07.md#s3-sgc-250
[S4]: ../sources/vietnamese-scam-data-source-audit-2026-12-07.md#s4-viscamdial
[S5]: ../sources/vietnamese-scam-data-source-audit-2026-12-07.md#s5-hai-bản-phishvn
[S6–S8]: ../../sources/vietnamese-scam-data-source-audit-2026-12-07.md#s6-đến-s8-cảnh-báo-và-đầu-mối-công-khai
[S9]: ../sources/vietnamese-scam-data-source-audit-2026-12-07.md#s9-bài-đăng-công-khai
[S8]: ../sources/vietnamese-scam-data-source-audit-2026-12-07.md#s6-đến-s8-cảnh-báo-và-đầu-mối-công-khai
[S10]: ../sources/vietnamese-scam-data-source-audit-2026-12-07.md#s10-prescam

**Suy luận về độ đại diện.** Q-A cần khung lấy mẫu và ca đối chứng. Q-B cần thứ tự, mốc biết và nguồn để nhận ra tín hiệu cùng gốc. Q-C cần kỳ vọng và phạm vi quan sát để phân biệt vắng thật với bị che, đến trễ hoặc ngoài kênh. Q-F cần dữ liệu đúng năng lực và đo chi phí riêng. Q-H cần biến cố, cửa sổ, kết cục xác minh và tỷ lệ nền hoặc xác suất lấy mẫu. Ca chưa được báo cáo và giao dịch bị chặn đều cần nhãn riêng. [Định nghĩa các câu hỏi](../topics/reasoning/README.md#câu-hỏi-mở).

## Pháp lý và quyền riêng tư

- **Dữ kiện.** Luật 91/2025/QH15 yêu cầu mục đích cụ thể, phạm vi rõ và thời hạn lưu phù hợp (Điều 3, 18). Điều 9, 11, 19 quy định đồng ý và ngoại lệ. Điều 16 quy định việc công khai theo mục đích. Điều 29(5) đặt điều kiện riêng về đọc tin nhắn hoặc ghi âm cuộc gọi đối với nhà cung cấp thuộc phạm vi điều đó. Nghị định 356, Điều 10(1), cho phép dùng dữ liệu để nghiên cứu AI với điều kiện tuân thủ quy định bảo vệ dữ liệu cá nhân. **Suy luận.** Quyền đọc trang, đồng ý đăng bài hoặc đồng ý dùng dữ liệu để vận hành dịch vụ chưa xác lập quyền gom và tái sử dụng để nghiên cứu. [Đối chiếu pháp lý][S11].
- **Dữ kiện.** Khử nhận dạng đòi hỏi dữ liệu mới không xác định hoặc giúp xác định người cụ thể (Điều 2, Điều 3(7)). Điều 14(6) yêu cầu bảo vệ quá trình khử nhận dạng và hạn chế tái nhận dạng. Lịch sử giao dịch và thông tin xác thực ngân hàng thuộc nhóm nhạy cảm theo Nghị định 356. **Suy luận.** Che tên hay thay số bằng mã vẫn có thể để lộ người qua mốc giờ, ảnh, giọng hoặc tổ hợp sự kiện hiếm. Giấy phép bản quyền và quyền xử lý dữ liệu cá nhân cần được kiểm riêng. [Đối chiếu pháp lý][S11].
- **Đề xuất nếu được duyệt dùng dữ liệu thật.** Chốt căn cứ, mục đích, vai trò, quyền chuyển giao và trách nhiệm xóa trước khi nhận. Ưu tiên đối tác xử lý tại chỗ, giới hạn trường và quyền đọc, mã hóa, định hạn giữ/xóa cả bản sao và dẫn xuất còn khả năng nhận dạng, chỉ xuất kết quả tổng hợp. Đối chiếu đánh giá tác động và chuyển xuyên biên giới theo Điều 20–22 nếu áp dụng. Điều 27 Luật 91 và bảo mật khách hàng áp dụng riêng với ngân hàng. Đây là khảo sát tài liệu, không phải ý kiến pháp lý. [Chủ đề quyền riêng tư](../topics/integration-privacy/README.md), [đối chiếu pháp lý][S11].

[S11]: ../sources/vietnamese-scam-data-source-audit-2026-12-07.md#s11-pháp-lý-và-quyền-riêng-tư

## Phương án để quyết định

Đây là các phương án trong khảo sát ngày 07/12/2026. Ký hiệu A, B, B+ và C chỉ dùng trong bảng này. Ngày 23/12, nhóm đang dùng bộ công khai với nhãn gốc (#9882). [Đề nghị thử sáu cặp tiếng Việt](pilots.md#đề-nghị-chưa-duyệt) chưa được duyệt. Việc xử lý thêm lời người thật vẫn cần quyết định riêng.

| Đề xuất | Lợi ích và câu hỏi | Rủi ro và chi phí tương đối |
|---|---|---|
| **A. Không dùng dữ liệu thật.** Dùng ca hư cấu tự viết. Chỉ cân nhắc bộ hiện có khi khớp phép đo. | Kiểm cơ chế cộng dồn, khoảng trống và so phương pháp trong điều kiện kiểm soát (Q-B/C/F ở mức cơ chế). Q-A, Q-H và các kết luận thực địa cho Q-B/C/F vẫn mở. | Thấp về quyền riêng tư và truy cập. Tốn công viết, soát ca và gán nhãn. Dễ bỏ qua tín hiệu chưa biết hoặc lặp thiên lệch của bộ ca. Kết quả phụ thuộc giả định của người viết ca về dạng căn cứ; không cho biết dạng căn cứ nào phổ biến hay quyết định ngoài thực tế (Q-A). |
| **B. Đọc mô tả công khai và tái dựng ca.** Chỉ giữ mô tả tổng hợp, không sao chép lời thoại. Không dùng dữ liệu cá nhân. | Khảo sát Q-A định tính và chọn biến thể cho thử kiểm soát Q-B/C/F. Q-H vẫn mở. | Thấp đến vừa, chủ yếu đọc, đối chiếu nguồn và gán nhãn. Thiên lệch báo cáo và suy diễn của người tái dựng. |
| **B+ (tùy chọn, cần người dùng duyệt riêng). Phân tích bộ SMS S1.** Đây là xử lý tin nhắn thật có dữ liệu của người thứ ba, dù giấy phép là CC BY 4.0. | Chỉ trả lời Q-A ở mức từng tin; lớp dương gộp rác với lừa đảo. | Cần kiểm quyền xử lý, mức khử nhận dạng (tệp có trường ngày) và cơ sở đạo đức mà tác giả nêu trước khi tải. |
| **C. Khảo sát hợp tác có kiểm soát.** Nếu được duyệt, ưu tiên phân tích tại đối tác với cả hội thoại lành và kết cục kiểm chứng. | Có thể trả lời Q-A/B/C trong phạm vi mẫu và tạo cơ sở so Q-F. Q-H cần tỷ lệ nền, cách lấy mẫu và kết cục. | Cao nhất, gồm thỏa thuận, thẩm định quyền, chuẩn bị môi trường và chú giải. Có rủi ro tái nhận dạng, chọn lệch và thiếu phần ngoài nền tảng. Chưa có căn cứ định lượng chi phí. |

Không phương án nào trả lời Q-H nếu không có kết cục xác minh và tỷ lệ nền; chỉ C có thể tạo điều kiện cho việc đó.

**Reviewer chưa kiểm ở lượt này.** Luật 91 Điều 16, 20–22, 27, 29(5) và Nghị định 356 Điều 7 (không trích được PDF). PhishVN v5, ViScamDial, PreScam và các trang cơ quan nhà nước, ngân hàng.

**Phạm vi khảo sát.** Chỉ đọc tài liệu mô tả, bài báo, giấy phép, văn bản luật và báo cáo audit tổng hợp. Không tải, mở hay lưu hội thoại thật. Không đăng ký, liên hệ, chi tiền hay chạy thực nghiệm. Truy vấn web có dùng tên SGC-250, không gửi nội dung repo hay mẫu dữ liệu.
