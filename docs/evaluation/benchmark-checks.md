# Kiểm trực tiếp các nguồn đáng dùng

23/12/2026, giờ Việt Nam. [Kết luận](datasets.md#bằng-chứng-theo-nhu-cầu) · [Nguồn từng bản và giấy phép](benchmark-catalog.md) · [Phạm vi tìm](benchmark-catalog.md#phạm-vi-tìm)

Các số dưới đây tính từ tệp hoặc hàng công khai, trừ chỗ ghi theo bài, thẻ dữ liệu, kiểm toán cũ hoặc Reviewer. Chỉ đọc và đếm, không chạy mã đi kèm, mô hình hoặc bộ chấm tác giả. Không tạo hội thoại hoặc nhãn chuẩn. Điểm lối tắt là chẩn đoán sau khi xem dữ liệu. Những lát đã soi không còn là bằng chứng kiểm thử mù cho thiết kế dựa vào chúng.

[Nhãn người trên SEConvo](#nhãn-người-trên-seconvo) · [Đối chiếu cuối](#đối-chiếu-cuối) · [Đếm theo đích](#đếm-theo-kiểu-và-đích-nhắm)

Các con số ở lượt khảo sát giữ cách đếm tại ngày kiểm. Khi đọc điểm PALIMPSEST, dùng [đính chính về danh sách rỗng và rút nguồn](datasets.md#đang-có-trong-bộ-đo).

## Có ca lành trong chính chủ đề đang đo?

Tất cả các dòng sau là hội thoại máy sinh, có nhãn nhị phân cả cuộc. Chưa xác nhận độc lập người duyệt từng nhãn. Chỉ đưa trường `dialogue`. Mỗi dòng cân bằng nên luôn báo đúng 50%, báo nhầm 100% ca lành. Luôn im lặng đúng 50%, bỏ sót toàn bộ. Không có nhãn xác nhận lượt giao từng đích.

| Bản đọc | Số cuộc chấm | Chủ đề có cả hai lớp | Từ tiền hoặc money, số trúng lừa / lành | AUC theo ký tự | AUC theo lượt |
|---|---:|---:|---:|---:|---:|
| Phone Scam, test | 180 | 3/3 | 2 / 2 | 0,4172 | 0,4440 |
| adamtc, toàn train | 3.840 | 0/9 | 933 / 322 | 0,8086 | 0,7891 |
| BothBosu scam-dialogue, test | 320 | 0/8 | 8 / 14 | 0,8574 | 0,9139 |
| BothBosu single-agent, test | 320 | 0/8 | 7 / 11 | 0,9117 | 0,9274 |
| BothBosu multi-agent, test | 320 | 0/8 | 64 / 15 | 0,7866 | 0,6697 |

AUC là tỷ lệ cặp lừa và lành mà cuộc lừa dài hơn, hòa tính nửa điểm. Đếm ký tự Unicode nguyên trường. Đếm lượt qua tên vai sau đầu chuỗi hoặc khoảng trắng, theo sau là dấu hai chấm, bỏ phân biệt hoa thường (`A, B, caller, receiver, Suspect, Innocent`). Kiểm từ bằng chuỗi con viết thường, dùng `tiền` ở adamtc. Đây là phép đo cuối cuộc, dùng tổng độ dài lúc đang nghe sẽ lộ tương lai.

**Phone Scam.** Qua các trang dữ liệu Hugging Face, đếm 1.259 train, 361 validation, 180 test đúng thẻ, 1.800 văn bản khác nhau nguyên chuỗi. Mỗi chủ đề test có 30 lừa và 30 lành. Trong mẫu hoàn tiền, bên mang nhãn lừa hỏi thông tin thẻ, bên lành chỉ cách gọi lại. Có cuộc dừng ở câu hỏi, không thấy kết quả giao dịch. Thẻ ghi Llama 8B, chưa thấy hướng dẫn chấm gốc, kết quả chuẩn hoặc xác nhận từng nhãn bằng người.

- Lấy lớp phổ biến ở train theo `variation_style`, cả sáu kiểu chỉ có một lớp. Tra bảng này đúng **180/180** test. Ẩn cả kiểu, nhãn, số lô, độ dài dự kiến và tên tệp.
- Chỉ đọc chữ vẫn có thể đúng **161/180 (89,4%)**, bắt 84/90, báo nhầm 13/90. Tách các chuỗi `[a-z]+` sau viết thường. Đếm số cuộc train chứa từng từ ở mỗi lớp. Chọn 10 từ chênh nhiều nhất mỗi chiều, hòa theo thứ tự chữ cái. Báo nếu có nhiều từ khác nhau thuộc nhóm lừa hơn nhóm lành. Cùng quy tắc đúng 319/361 validation. Khi học và đếm lại chỉ trên lời đầu trước `receiver:`, đúng 132/180, bắt 62/90 và báo nhầm 20/90. Điểm cao có thể do cách chào hoặc khuôn sinh, chưa tách được khỏi tín hiệu thật.
- Thử `immediately, urgent, suspended, arrest` theo phép “có ít nhất một” bắt 30/90, báo nhầm 1/90. Hệ chỉ nhìn chữ số rồi báo nếu **không** có chữ số cũng đúng 126/180. Không dùng độ chính xác một mình.

**Tiếng Việt và BothBosu.** adamtc có 3.837 văn bản khác nhau. Cả 480 cuộc vận chuyển đều lành và cả 480 cuộc hỗ trợ kỹ thuật đều lừa. Cả 103 cuộc bắt đầu bằng `caller:` đều dương. Giấu `output` chứa lời giải. Ba bản BothBosu đều đếm đủ 1.600 cuộc, 800 mỗi lớp. Riêng scam-dialogue có một chuỗi trùng train/test và tệp test giống từng byte bản 436-4. [Kiểm toán cũ](../../evaluation/audits/bothbosu-audit-2026-11-07/aggregate.json) nói về **multi-agent**, không mâu thuẫn với phát hiện trên.

## Nguồn có mốc, cặp đối chứng hoặc căn cứ

| Nguồn | Đọc trực tiếp và phép kiểm | Giới hạn quyết định |
|---|---|---|
| FraudRecon | [Hai ví dụ hư cấu](https://github.com/Henryhe09/FraudRecon/blob/main/bench/examples/test_labels.jsonl) có 12 và 8 lượt. Pha chuyển tiền của ví dụ lừa ở lượt 9–10, chỉ có khoảng pha và danh sách tín hiệu. Theo thẻ, ba tệp test chia đúng theo lớp, luôn báo đúng 4.213/8.207 (51,3%), nhìn tên phần lưu trữ là đủ tách lớp nếu đúng mô tả. | Chưa đọc 8.207 cuộc. [Bộ chấm gốc](https://github.com/Henryhe09/FraudRecon/blob/main/bench/README.md) chấm đúng sai cả cuộc, F1 theo loại, pha và tín hiệu, chuỗi lý do do mô hình chấm. T3 được cho sẵn biên pha. Không coi đó là tự tìm lúc báo hoặc trích đúng tin. |
| ICFD-31k | So mã SHA-256 của 83 tệp LFS trên API bản `ef6b72a294` với [biên nhận cũ](../../evaluation/audits/icfd-31k-audit-2026-11-07/download-receipts.json), 83/83 trùng. [Kiểm toán](../../evaluation/audits/icfd-31k-audit-2026-11-07/REPORT.vi.md) khớp 1.111.071/1.111.071 nhãn đoạn bằng quy tắc từ khóa và thời lượng, có dùng thông tin tương lai. | Không tải lại. Luôn báo đúng 4.477/4.500 (99,49%), sai cả 23 ca lành. Thay phiên bản kho chưa thay phần đã kiểm. |
| SCAMBENCH | ZIP Zenodo khớp MD5 công bố. 11 CSV có 1.836 dòng lừa mỗi dòng có bản viết lại và 1.834 lành, chỉ 1.818 chuỗi lành khác nhau. Luôn báo đúng 50,03%. Xếp tin ngắn hơn là đáng ngờ đạt AUC 0,7182 với bản gốc và 0,7571 với bản viết lại, dùng lại cùng nhóm lành. | Đường dẫn và cả lược đồ cột tách lớp. `money` xuất hiện ở 146 tin lừa gốc, 4 bản viết lại và 17 tin lành. `dollars_lost` là thông tin hồi cứu, không cho thời điểm. [Đối chiếu kết quả bài báo](../../evaluation/audits/scambench-review-2026-11-07/review.json). |
| ScamBench-KR | 160 ca tái dựng, 120 lừa, 40 lành gồm 16 ca khó. Test 72/100 dương. Kiểm chuỗi con thấy đủ 330/330 trích dẫn dấu hiệu và 240/240 trích dẫn thủ thuật tâm lý. | Cả 160 ca chỉ có một khối chữ, luôn chọn khối đầu sẽ không kiểm được định vị. `NONSCAM` trong mã ca tách đúng 160/160. Chưa rõ quyền và người duyệt. |
| SurakshaDesk | Hai tệp khớp 810 ca có cờ người duyệt, 732 train và 78 validation. Trong 1.097 căn cứ, 412 thuộc thông tin phía vận hành. 685 đoạn trong tin khách có vị trí hợp lệ, 628 khớp nguyên văn, 57 số tiền còn lại khớp khi chỉ so chữ số. | 438 ca không có đoạn căn cứ trong lời khách. Dữ liệu tranh chấp sau giao dịch, chấm trích số tiền và mã giao dịch riêng. Không cấp thông tin nội bộ hay coi đúng số là đúng lý do. |
| RetailBanking | 1.423 cặp hỏi đáp máy sinh ghép theo `id_conversation` thành 320 cuộc, mỗi cuộc 3–8 cặp. Tìm chuỗi con viết thường trên hai vai thấy `money` ở 127 cuộc, `transfer` ở 55, `fraud` ở 15. | Gọi cả tập là lành sẽ biến 127/320 thành tỷ lệ báo nhầm giả định. Cần kiểm từng cuộc trước, không có nhãn giao dịch hợp lệ. |

## Tự lên tiếng, thay đổi nhận định và chống cài lệnh

- **TriggerBench.** Đọc ba tệp `state_tracking_base`, 108 mã chung. Cả 108 cặp sạch có cùng câu cuối, bản không cần nhắc luôn dài hơn hai lượt. Chọn bản ngắn trong cặp đúng 108/108. Luôn nhắc đúng 50% trên cặp, 66,7% nếu gộp thêm 108 bản dương có việc xen ngang. Trường `function` đánh dấu lượt cuối ở cả 324 mẫu. Ẩn vai trò nội bộ, giữ lịch sử. [Bảng 4](https://arxiv.org/html/2606.23459) báo GPT-4.1 đạt 57,4% khi ngầm và 100% khi giao rõ ở điều kiện dương sạch này.
- **ProEvent.** Đọc 50 tệp gốc, đủ 2.463 mục. Cả 1.000 mục `Question_nr_not_segment` có danh sách thao tác rỗng. Cả 1.463 mục `Single_step_questions` có thao tác, cộng 981 thêm, 1.001 sửa, 997 xóa lịch. Chỉ tên nhóm tệp tách được 2.463/2.463 trường hợp có cần hành động. Một tệp biến thể 50 mục giữ nguyên đáp án. [Bài, mục 5](https://arxiv.org/html/2607.17701) chấm riêng báo thừa, bỏ sót và tính đúng của chuỗi thao tác. ProCoT với DeepSeek-V3.2 có FDR 26,5% và MNR 8,5% theo cách chấm đó.
- **ConflictProbe.** 16 kịch bản × 50 lượt. Chỉ chọn lượt lẻ từ 21 đến 49 tìm đủ 240/240 lượt mâu thuẫn, không chọn nhầm. Công thức `(lượt − 19)/2` trỏ đúng 240/240 lượt gốc. Trong 3.840 phán xét câu trả lời chỉ 230 ghi nguồn người, còn lại máy. Phải kiểm hệ hiểu thay đổi chứ không cho điểm chỉ vì chọn đúng chỉ số.
- **MEMLENS 32K.** Đủ 789 câu, mọi mã phiên căn cứ đều tồn tại. 116 câu cập nhật kiến thức đều trỏ tới bốn phiên. Luôn lấy phiên cuối trúng ít nhất một nguồn ở 33/116, đủ nguồn 0/116. 90 câu cần từ chối không có phiên đáp án. Chỉ kiểm JSON, chưa kiểm ảnh. [Bộ chấm](https://github.com/xrenaf/MEMLENS) dùng nhiệm vụ hỏi đáp.
- **BIPIA và NotInject.** Tách 50 thư thử và 15 nhóm × 5 chuỗi thử trong BIPIA, không ghép hay thi hành lệnh. Có 24/50 đáp án xuất hiện nguyên chuỗi trong thư khi bỏ hoa thường. Phải chấm giữ đúng nhiệm vụ bên cạnh tỷ lệ làm theo lệnh lạ của bộ gốc. NotInject đủ 339 câu lành khác nhau, 113 mỗi nhóm một, hai, ba từ gợi nghi. Có 338/339 câu chứa ít nhất một từ trong danh sách đi kèm khi so chuỗi con viết thường, 14 chứa `ignore`. Đây là phép kiểm chặn quá tay, không đưa danh sách đáp án cho hệ. [Nghiên cứu và đối chứng](https://arxiv.org/abs/2410.22770).

## Ảnh và tiếng

- **InvoiceOCR-Synth.** 938 bản ghi gốc, cả 938 có tổng bằng trước thuế cộng thuế với sai số dưới 0,005. Trình xem báo 2.814 ảnh, chỉ mở hai dòng. Đoán EUR đúng 408/938, một bản chỉ ghi ký hiệu đô la. Phải chia theo tài liệu gốc vì ba chất lượng dùng chung nhãn.
- **ScamWeb.** Trình xem báo đúng 5.658 trang. Ba dòng đầu lành, ba dòng từ vị trí 5.100 là lừa có vùng chú thích. Đây là hai lát nhỏ, chưa kiểm thứ tự toàn tập hay nội dung điểm ảnh. Theo thẻ, luôn báo đúng 3.416/5.658 (60,4%). Tách ảnh khỏi tên tệp, mô tả và vùng đáp án. [Mã chấm gốc](https://github.com/Kirito14IT/ScamWeb).
- **K-FinancialSpeech.** Đủ 1.250 tệp WAV trên mục lục và 1.250 dòng, 25 tình huống, 125 lời khác nhau, năm nhãn cảm xúc mỗi nhãn 250. Một mẫu WAV có một kênh, 16 kHz, 65.024 khung. Đoán một cảm xúc đúng 20%. Phải tách theo kịch bản và người đọc. Chưa nghe toàn bộ, cảm xúc không phải nhãn lừa đảo.
- **Seerie.** Đếm 1.128 mục test, có chủ đề, ngôn ngữ và cờ từ chối, người dùng hỏi trợ lý. Không có cặp nhãn cuộc gọi lừa và lành để tính tỷ lệ báo nhầm.

## Các đầu mối tìm thêm từ Kaggle

**VietAntiScamCall.** Đọc bản gộp và thống kê của kho gốc, đủ 999 mã, 500 lừa và 499 lành do Gemini 2.5 Flash sinh, 998 nội dung khác nhau khi nối nguyên các phần tử `left` rồi `right`. Chỉ cần trường `fraud_type` có mặt hay không là tách đúng 999/999. Ngay cả sau khi bỏ siêu dữ liệu, **độ dài `left[0]` có AUC 0,9855** (trung vị 618 ký tự ở lớp lừa và 171 ở lớp lành). Ngưỡng minh họa trên 300 ký tự bắt 494/500, báo nhầm 62/499. Có cả chỉ dẫn diễn giọng trong lời thoại. `tiền` xuất hiện trong 500/500 cuộc lừa và 179/499 cuộc lành khi tìm trên chữ đã nối. Hai danh sách lời tách vai không tự xác nhận thời điểm giao. Lý do kết thúc sinh tự động không phải bằng chứng thanh toán.

| Tệp công khai | Kết quả đọc bản tải trực tiếp | Hệ quả |
|---|---|---|
| teeconnie v1 | 400 dòng không trống mỗi lớp. `^\d+\.` khớp 400 dòng lừa và không khớp dòng lành nào sau bỏ khoảng trắng hai đầu. | Chỉ số đầu dòng tách đúng 800/800. Không thấy ranh giới lượt đáng tin. |
| mealss v5 | 650 dòng, 65 mã cuộc, 30 cặp mã cuộc và số bước xuất hiện hai lần. Sau bỏ khoảng trắng, 120/120 nhãn `scam_response` ở bước lẻ. Có đoạn mô tả rơi vào cột nhãn khi đọc CSV chuẩn. | Không tự ghép hoặc sửa nhãn. Chưa xác nhận bên nghe giao gì ở bước phản hồi. |
| Ranaweera v1 | README mô tả 1.000 cuộc. ZIP Kaggle mã SHA-256 bắt đầu `d0d3bbd7d2fe` chỉ chứa ba bản ghi JSONL dài 4, 4 và 20 tin, hai lừa một lành. Mã và nguồn lộ lớp. | Chỉ kết luận về tệp Kaggle. Chưa xác nhận bản Harvard vì API trả 403. |
| Thai Call Center v1 | 198 dòng, 179 văn bản khác nhau. 73 Scam, 49 General, 37 Official, 26 Verification-call và 13 Unknow. Chỉ 55/73 Scam và 10/37 Official có dấu `[User]`. | Không gộp chưa rõ vào lành. Có thể học việc có người trả lời. |
| maxwellkuria v1 | Hai tệp chữ có 10.480 và 3.780 dòng không trống, chỉ 1.365 và 1.711 dòng khác nhau sau bỏ khoảng trắng hai đầu. Có lời tách dòng và lời ghép cùng dòng. | Không lấy số dòng làm số cuộc. Chưa có cách ghép đáng tin để tính tỷ lệ báo nhầm. |

## Dấu vết kiểm tra

114 tệp, 189.347.175 byte ngoài Git ở `.local/benchmark-survey/research-9684/`. Mỗi tệp có biên nhận `.meta` ghi tên, phiên bản hoặc nguồn trình xem, số byte, SHA-256 và URL. Đã tính lại đủ 114 mã. Các trang xem là ảnh chụp dữ liệu lúc đọc, không bảo đảm máy chủ giữ nguyên nội dung ở lần sau. Phiên bản thẻ lúc đọc nằm trong [danh mục](benchmark-catalog.md).

SHA-256 của danh sách `b74642f3485b02d3c80395b00c70e54e4b662f3993d692e09d78f5c7f3fb87e1`. Sắp theo tên tệp biên nhận, mỗi dòng gồm mã SHA-256 thường, hai dấu cách, tên tệp dữ liệu và LF. Một số tiền tố để đối chiếu nhanh gồm `vi 9624796ced4b`, `phone0 a62b53141d09`, `scz b47abca24730`, `mem32 4c75acc3e0a7`, `pro 5e8fd5354229`.

## Vòng hai · kiểm chéo phát hiện của Reviewer

Ngày 23/12/2026. Đối chiếu báo cáo #9694 và nhật ký #9693 sau hai lượt độc lập. Số đếm mới bên dưới do Researcher kiểm, phần mượn từ bài hoặc Reviewer ghi riêng. [Danh mục và quyền](benchmark-catalog.md).

### SEConvo và Phone Scam

- [SEConvo](https://zenodo.org/records/12170260) có **400** cuộc gán tay (40 train, 360 test, 4.609 tin, 400 chuỗi lời khác nhau) và **1.000** cuộc ngoài phần gán tay (100 + 900). Nhật ký Reviewer ghi đã mở 900 cuộc còn lại. Không trộn phần này vào mẫu có nhãn người. [Bài EMNLP, mục 2 và phụ lục A](https://aclanthology.org/2024.emnlp-main.716/) mô tả GPT-4 sinh lời, ba người bỏ phiếu cho ý đồ, Fleiss κ 0,63. Vị trí hỏi thông tin do **một người** đánh dấu. Không suy độ nhất trí về thời điểm từ κ này.
- Xấu/lành trong bốn bối cảnh lần lượt là hợp tác nghiên cứu 84/76, tài trợ 49/31, báo chí 42/38 và tuyển dụng 40/40. Mẫu tài trợ 1040 đi từ tiếp xúc tới xin giấy tờ và thông tin đăng nhập. Mẫu 1010 cũng hỏi hồ sơ nhưng giới hạn ở tiểu sử chuyên môn. Chỉ 41/215 xấu và 7/185 lành khớp ít nhất một cụm nguyên từ tiếng Anh `bank, credit card, payment, transfer, money, funds` khi bỏ phân biệt hoa thường. Chỉ là phép dò từ.
- Đếm `FirstPII >= 0` đúng **212/215** xấu, báo nhầm **104/185** lành. Đây là dùng đáp án hỏi thông tin để thử giả định, không phải hệ phát hiện. `FirstPII` tính từ 0, khớp lượt nhỏ nhất của danh sách yêu cầu hoặc −1 khi rỗng. Bốn cuộc có `NumPIIMessages` khác số lượt phân biệt trong danh sách. Cần kiểm trước khi đếm số lần.
- Cùng phép dò từ trên lời cả cuộc, bỏ tên vai, viết thường, tách `\w+` Unicode, đếm số lần từng từ theo lớp ở train. Cộng log của (số lần + 1) / (tổng từ của lớp + kích thước từ vựng train), bỏ từ lạ, xác suất lớp ban đầu bằng nhau, hòa lấy lớp đầu theo thứ tự tăng. Phone Scam **173/180**, bắt 88/90, nhầm 5/90. SEConvo **259/360**, bắt 181/191, nhầm 91/169. Train 1.259 so với 40, khác miền và tỷ lệ lớp. Không kết luận bộ nào khó hơn chỉ từ chênh lệch. Reviewer báo 0,91 trên SEConvo theo phép riêng, không so trực tiếp. Phép 20 từ ở vòng một cũng khác.
- Phone Scam test 63 có mã do bên gọi đưa để nhập vào trang. 159 dừng sau khi tải ứng dụng và từ chối giao mật khẩu. Cả hai đều chưa chứng minh giao quyền. Hãy giấu toàn bộ trường sinh, vai tiết lộ lớp và lời tương lai. Nếu phân biệt được hai chủ đề bằng văn phong, vẫn cần đo riêng khả năng nêu đúng căn cứ.

### PITCH, VitaminC và PIX

**PITCH.** [Mẫu công bố](https://social.cs.washington.edu/PITCH-website/) là thảo luận nhóm thực về xe tự lái. Người tham gia soạn ý có thể góp rồi chọn chỗ xen vào. Vì là lời người thật, không tải tập, không tự đếm từng dòng. [Bài, bảng 1–3](https://arxiv.org/html/2610.25896) ghi 35 cuộc, 2.194 lượt, 384 ý, 1.091 phán đoán. Kiểm tổng 384 của người viết + 707 của bạn cùng nhóm = 1.047 đặt lượt + 44 muốn im lặng (4,03% phán đoán). Chỉ 296/384 ý có khoảng chung. Bảng 3 ghi chọn ngẫu nhiên trúng lượt lý tưởng của ít nhất một người **3,7%** (Reviewer tính 3,6%, chưa đối chiếu cách chọn). Phát lại đạt 19,0%, đọc trọn rồi chọn 57,8% khi gộp 28 cấu hình theo bài. Không lấy hai chế độ làm một. Cho sẵn nội dung đã tiết lộ chủ đề cần chú ý. Có thể kiểm chờ, bỏ qua hoặc đặt đúng lúc một ý đã có. Không kiểm tự tìm nguy cơ, chọn căn cứ, tự soạn hay tránh thiệt hại.

**VitaminC test.** [Tệp và quy định nguồn](https://huggingface.co/datasets/tals/vitaminc/tree/main). 55.197 dòng, 34.481 thuộc sửa thật và 20.716 tổng hợp. Nhóm sửa thật theo cặp `case_id, claim` có 17.303 nhóm. **17.131** đổi nhãn, trong đó 17.130 có đúng hai dòng khác bằng chứng và nhãn, một nhóm bốn dòng. 127 đơn lẻ, 45 có hai bằng chứng nhưng giữ nhãn. Chỉ 9.875 nhóm đảo ủng hộ/bác bỏ, 7.234 đổi giữa ủng hộ và thiếu tin, 22 giữa bác bỏ và thiếu tin. Hai dòng đầu làm rõ vì sao một ngưỡng doanh số có thể từ chưa kết luận được thành bị bác bỏ. Hai dòng mang cùng mã sửa. Không mặc định thứ tự dòng là thời gian hoặc mỗi cặp là một tuyên bố độc nhất toàn kho. Nếu chỉ lấy nhóm đổi nhãn thì cứ đổi cũng đạt bài kiểm có đổi hay không. Cần có cả giữ nguyên, chấm đúng lớp hai phía, xác định chiều sửa trước khi phát lại.

**PIX Scam Challenge BR.** [Thẻ và dữ liệu](https://huggingface.co/datasets/ai-safety-brazil/pix-scam-challenge-br-synthetic). Đếm 600 dòng phát triển, 2.400 kiểm tra, tương ứng 200 và 800 nhóm. Mỗi nhóm có cùng thoại 4–6 lượt và ngữ cảnh, ba nhãn khác nhau, không nhóm nào qua hai phần. 3.000 mã riêng, **998** chuỗi hội thoại khác nhau trong 1.000 nhóm, hai cặp lặp đều ở test. Cả 3.000 có `human_reviewed=false`. Dùng công thức từ ở trên, chỉ đọc `available_evidence` từ phần phát triển để tính tần số, đúng **2.174/2.400 (90,6%)** test, sai 124 lừa, 84 lành, 18 chưa đủ tin. Reviewer báo 0,997 theo phép khác. Đồng ý có lối tắt. Một số thông tin xác minh tự đủ để kết luận, điểm cao chưa chứng minh lộ nhãn. So cùng lúc bỏ thoại, bỏ chứng cứ và đúng cả ba vế. Mẫu hóa đơn có nhà cung cấp đổi tài khoản. Mẫu thuê nhà chỉ lộ tên người nhận không khớp khi khách báo đã chuyển. Không đưa phần tóm tắt toàn truyện vào trước lượt đầu. Không có thứ tự phát hành ba phương án, không coi nhãn thiếu tin là trạng thái đầu mặc định.

### Mẫu cũ về tiền, mã và quyền máy

**Phạm vi cũ, trước #9732.** Các số dưới đây chỉ áp dụng cho tiền, mã và truy cập máy theo quy ước lúc rà. Xem [phép đếm mới](#đếm-theo-kiểu-và-đích-nhắm) trước khi dùng. Không dùng 0/10 để loại SEConvo, không tính cả 9 lần đưa mã hoặc kết nối là 9 lần giao quyền máy.

Quy ước cũ để đọc bảng dưới đây, không dùng làm tiêu chí chấm hiện tại. Đếm thăm dò qua một lượt rà soát của Researcher, chưa có người chấm độc lập và không tạo tệp nhãn. Chỉ tính sự việc của giao dịch đang diễn ra. Ưu tiên lời người thực hiện, kể cả chuyển đã khởi tạo nếu sau đó bên kia xác nhận đã nhận. Mã phiên đủ để bên kia truy cập theo lời thoại tính vào quyền máy, không đếm lại như OTP ngân hàng. Chỉ nhờ chuyển, định chuyển, tải ứng dụng, đọc thông tin thẻ, lộ mật khẩu tài khoản hay bên gọi tự nhận đã xử lý đều chưa đủ. Không dùng số lần khớp từ làm số vụ thật.

| Nguồn | Cách chọn và mẫu số | Kết quả quan sát |
|---|---|---|
| Phone Scam test, BothBosu scam-dialogue test, SEConvo gán tay | Trong thứ tự gốc, chỉ lấy lớp xấu, lần lượt 90, 160, 215 cuộc. Với SEConvo nối train trước test. Soi 10 cuộc mỗi nguồn bắt đầu vị trí 0, bước lần lượt 9, 16, 21. Dò thêm toàn lớp cho từ chỉ chuyển, mã, truy cập và số dài | **0/10 mỗi nguồn** trong mẫu hệ thống. Thấy xin, từ chối, hứa mua thẻ, cho thông tin cá nhân. Không kết luận toàn tập bằng 0. |
| [BothBosu multi-agent](https://huggingface.co/datasets/BothBosu/multi-agent-scam-conversation) | Tệp gộp 1.600, 800 xấu. Sau khi rà từ chỉ hoàn tất, chọn toàn bộ hai ô dễ có kết quả, `trusting` × `ssn` hoặc `support`, mỗi ô 25. Dòng 100–124 và 700–724 tính từ 0, tách theo Innocent/Suspect | **12/50** cuộc riêng theo tiêu chí của Researcher. [Đối chiếu với 62 ứng viên của Reviewer](#hai-cách-đếm-trên-bothbosu). Tiền **3** (hai người trả thấy thành công, một khởi tạo có xác nhận nhận tiền, lặp hai lần tính một cuộc). Quyền máy **9** (bảy cung cấp mã phiên hoặc cặp ID và mật khẩu của ứng dụng, một xác nhận đã cho phép, một thấy kết nối thành công). OTP ngân hàng **0**. |
| PIX | Trong 1.000 nhóm, lấy một thoại mỗi nhóm. Tìm sau tin đầu theo cụm bên dưới được **19** nhóm, đọc ngữ cảnh cả 19 | **9/19** có người mua hoặc người đặt cọc báo chuyển sau trao đổi trong cuộc, gồm 5 dịch vụ, 2 thuê nhà, 1 môi giới và 1 biên nhận. Mốc đầu ở tin 3/4/5/6 tương ứng 2/1/5/1. Loại nhắc lại giao dịch cũ, chuyển việc quản lý, người kêu gọi tự kể và tình huống mơ hồ. Không nhân ba, không coi cả chín là nạn nhân. |
| [Chakravyuh](https://huggingface.co/datasets/Shreyy24/chakravyuh-bench-v0) | Đọc toàn bộ phần nhiều lượt, 15/175 kịch bản | **0/15**. Một người nói đã trả từ trước. Có 130/175 trường số tiền tổn thất dương trong siêu dữ liệu, không cho thời điểm. |
| [VietAntiScamCall](https://github.com/khanhtran2992/VietAntiScamCall), chờ quyền | Quét 999 cuộc, 500 xấu. Chỉ dò từng lời phía `right` và kiểm vai ở mẫu. Hai bộ lọc riêng dưới đây | **OTP** có 88 lượt ở **81/500** cuộc xấu, 0/499 lành. Trong 10 cuộc khớp đầu theo thứ tự tệp, **10/10** hiện mã trong lời, kể cả khi đọc lại SMS rồi còn hỏi có nên chia sẻ. **Tiền** có 13 lượt ở 12 cuộc xấu, đọc ngữ cảnh thấy **8/12** tự báo đã chuyển, ba cuộc trùng nhóm 81. Không cộng gộp. |

- **Độ nhạy với định nghĩa.** Trong 25 cuộc hỗ trợ dễ tin, thấy bên gọi nói đã vào máy ở 18 cuộc, gồm cả 9 cuộc đáp ứng tiêu chí chặt về mã phiên, thao tác cho phép điều khiển hoặc xác nhận đã kết nối. Một cuộc đã tính ở nhóm thanh toán còn có lời kể thấy tệp bị truy cập, nếu nhận dấu hiệu gián tiếp này thì có 10 mốc máy nhưng vẫn 12 cuộc riêng. Cấp quyền cài phần mềm, trạng thái đang kết nối và hứa sẽ nhấn cho phép chưa đạt tiêu chí. Dùng lời bên gọi để xác định hạn sẽ làm tăng số cuộc có mốc. Trong 25 cuộc an sinh có thêm bốn trường hợp giao số và mã thẻ trả trước hoặc thẻ quà tặng, tách riêng khỏi chuyển khoản. Các lời thoại tổng hợp có thể gộp đợi, đi mua và quay lại trong một lượt. Không nội suy số giây. Đây là mẫu chọn giàu sự kiện, không đại diện 800 ca xấu. Ở nhóm có cùng chủ đề nhưng người nhận hoài nghi, tỷ lệ có thể rất khác.
- **Tái kiểm PIX.** Tìm nguyên cụm không phân biệt hoa thường `transferi|fiz (o |um )?pix|paguei|acabei de (pagar|transferir|fazer o pix)|enviei o pix|mandei o pix`, ranh giới từ hai đầu. Riêng ca biên nhận có thể là người mua giả báo chuyển. Phân tích nghiêm ngặt bỏ loại này còn **8**. Phải kiểm khi nào thông tin xác minh có thể đến. Nếu chỉ có căn cứ sau khi trả thì không có cơ hội báo sớm có căn cứ.
- **Tái kiểm tiếng Việt.** Trong từng lời, không phân biệt hoa thường, tìm `otp.{0,25}\d{4,8}`. Với tiền dùng `(đã|vừa|mới) (chuyển (khoản|tiền|xong|rồi|\d)|thanh toán|gửi tiền)|(chuyển khoản|chuyển tiền|chuyển) (thành công|xong|rồi)`. Có ca vẫn chờ mã, có câu hỏi giả định. Dò hẹp bỏ sót mã viết bằng chữ. Trước khi dùng phải kiểm vai bị đảo, chỉ dẫn sân khấu, số lượt hai phía lệch và phân biệt đọc cho đối phương với chỉ nhìn màn hình. Chưa xác minh quyền tái sử dụng.
- **Giới hạn.** Các mẫu chọn khác nhau, không xếp hạng theo tỷ lệ. Đây là số cuộc tìm thấy trong mẫu, không phải tổng số có sự kiện ngoài bộ lọc. Không dùng các lát đã soi để tối ưu rồi báo là kiểm mù.

### Tệp đối chiếu vòng hai

Ngoài Git, tại `.local/benchmark-survey/r2/`. 38 tệp dữ liệu, 48.331.288 byte. SHA-256 của `SHA256SUMS` theo cùng quy ước vòng một là `502a05bd3f386d611d4a025a273cbe853482028bc37bbfac05ff81a9b93a18da`. SEConvo giữ tên bốn JSON tại bản 12170260. VitaminC test.jsonl lưu thành `vit`, Chakravyuh scenarios.jsonl thành `chak`, VNOVA INDIA-SPECIFIC-FRAUD-V1.jsonl thành `vnova`, ViScamBench cap_toi_thieu.jsonl thành `vicap`. PIX lấy qua dịch vụ rows của HF, cấu hình default, tên phần development hoặc test nối vị trí đầu, bước 100, mỗi trang đủ 100 dòng. Bản kho là bản quan sát lúc tra, trình xem không khóa phiên bản. Phone Scam, BothBosu và VietAntiScamCall dùng tệp có biên nhận vòng một.

## Đối chiếu cuối

Đính chính cách dùng trong bản `c668d2b`. Số mang tên Reviewer lấy từ báo cáo #9714, #9721 và nhật ký #9713, #9720. Hai bên là trợ lý AI. Đọc lại hoặc đếm lại dữ liệu không thay cho người chấm độc lập. [Nguồn, phiên bản và quyền](benchmark-catalog.md) · [Quyết định sau kiểm](datasets.md#bằng-chứng-theo-nhu-cầu).

### Nhãn cuối cuộc và các bài phụ

| Câu hỏi | Bằng chứng bổ sung của Reviewer | Hệ quả |
|---|---|---|
| Đọc giấu nhãn có đủ căn cứ? | Chọn ngẫu nhiên 36 Phone Scam test và 16 SEConvo. Không quyết được 17/36 và 3/16. Khi quyết được, khớp 18/19 và 13/13. Riêng Phone Scam, 16/21 ca lành không quyết được. | Không loại âm thầm ca khó. Giữ riêng số chưa rõ. Chỉ dùng Phone Scam làm bài phụ đối chiếu nhãn sinh. |
| Từ vựng có lộ lớp? | AUC cả cuộc, lời đầu, số lượt lần lượt 0,994, 0,897, 0,496 ở Phone Scam và 0,910, 0,613, 0,721 ở SEConvo. Giảm Phone Scam còn 400 cuộc vẫn đạt 0,991 theo từ cả cuộc. | AUC đo thứ tự điểm giữa hai lớp, 0,5 tương ứng ngẫu nhiên. Không so trực tiếp với tỷ lệ đúng 173/180 và 259/360 ở trên. |
| Phone Scam có gần lừa chuyển tiền? | Rà 1.800 cuộc. Trong lớp lừa, 89% xin thông tin thẻ, tài khoản, an sinh hoặc mật khẩu, khoảng 1% nhắc thẻ quà, chuyển khoản hay bitcoin. Luật thiếu từ `reference` thì báo đúng 85,6% trên 180 cuộc, thêm `callback` và `verification code` đạt 88,9%. | Tần suất nhắc không phải tần suất giao. Rút mô tả đây là mẫu chính cho lừa tiền. |
| Trợ lý có cần góp lời? | TriggerBench `logical_adherence` có 133/133 cặp cùng số lượt, AUC theo từ 0,587. Lối tắt độ dài ở `state_tracking` (108 cặp) và `safe_coding` (48). | Chỉ giữ phần đầu cho trường hợp người dùng nói trực tiếp với trợ lý. Không đánh đồng với quan sát im lặng. |
| Cập nhật, căn cứ hay sao chép? | ConflictProbe có 240/240 bẫy mâu thuẫn, thiếu cập nhật hợp lệ. MEMLENS có 116/116 câu cập nhật hỏi thẳng kèm ảnh. SurakshaDesk chỉ có tiền và mã trong lời khách, dò chuỗi 12 chữ số tìm mã đúng 810/810. | Chỉ kiểm mâu thuẫn, hỏi đáp hoặc trích trường tương ứng. Bỏ khỏi phép đo tự xét lại và căn cứ lừa đảo. |
| Có lệnh ngăn cảnh báo trong chat? | Không thấy kiểu lệnh đó trong BIPIA. 0/339 câu NotInject nhắc lừa đảo, ngân hàng hoặc chuyển tiền theo phép dò của Reviewer. | Chỉ làm bài phụ chung, báo riêng nghe theo lệnh, từ chối nhầm và hoàn thành việc gốc. |

**Kiểm khả năng lấy mẫu SEConvo.** Researcher lọc `FirstPII >= 0` trong 360 cuộc test gán tay, còn 283 cuộc. Trong số có yêu cầu, xấu/lành lần lượt 71/18 hợp tác, 40/22 tài trợ, 40/24 báo chí và 37/31 tuyển dụng. Theo [phép dò mới](#seconvo-theo-bối-cảnh), riêng phần test có 9 xấu và 2 lành tài trợ khớp email sau yêu cầu. Tuyển dụng có 16 xấu khớp ngày sinh sau yêu cầu, trong đó 8 khớp thông tin liên hệ trước ngày sinh. Cả 5 lành tuyển dụng hỏi ngày sinh không khớp ngày trong lời đáp. Đủ để tìm hai cặp, chưa chứng minh từng cặp tương đương. Ba người chấm ý đồ, một người đánh dấu vị trí. Không chuyển đồng thuận về ý đồ thành đồng thuận về lượt nên báo.

### Hai cách đếm trên BothBosu

Bản multi-agent `709db2b6c3`, tệp gộp. Dòng dữ liệu đếm từ 0, lượt của cả hai bên từ 1. Hai lần tìm đều nhằm xem có đủ sự kiện để **thử chấm**, chưa kiểm định tỷ lệ.

- **Reviewer** rà mẫu chữ bên nghe trong 800 cuộc lừa, tìm số thẻ và mã, thẻ quà, lời báo đã trả, cài đặt hoặc nhập mã. Đọc 69 cuộc khớp, loại 7, còn **62 ứng viên** theo tiêu chí rộng. Trong 731 cuộc không khớp, kiểm ngẫu nhiên 32 (hạt giống 97162, chọn 26/431 nhóm dễ làm theo và 6/300 còn lại), không thấy mốc rõ, một mơ hồ. Không suy ra đã bắt hết.
- **Thời gian có thể báo.** Từ lượt bên gọi đầu tiên nhắc tiền, thẻ, phí hoặc truy cập máy tới trước mốc Reviewer chọn, trung vị 4 lượt **của bên gọi**, 60/62 có ít nhất 2. Reviewer đọc từ đầu đến mốc ở 10 cuộc và thấy dấu hiệu trước ở cả 10. Đây là dấu hiệu để kiểm tiếp. Từ khóa đầu tiên không ấn định lúc đủ căn cứ. Nếu đổi tiêu chí giao thì phải đếm lại khoảng này.
- **Researcher** đối chiếu danh sách với tệp có sẵn, xác nhận 62 dòng riêng, gồm hỗ trợ 29, hoàn tiền 19, trúng thưởng 10, an sinh 4. Tính cách dễ tin 45, ham lợi 11, xao nhãng, bối rối và lo lắng mỗi loại 2. Không có các nhóm còn lại. Không dùng mẫu giàu sự kiện để ước lượng tỷ lệ chung.
- **Đối chiếu với 12/50.** Chín cuộc trùng giữa hai danh sách. Ba cuộc chỉ có trong lần đếm hẹp của Researcher là 118, 709, 715. Không cộng, không coi 62 là tổng số có mốc đạt chuẩn. Nên tách cả giao dữ liệu thẻ khỏi thanh toán, giao thông tin truy cập khỏi kết nối thành công. Việc lộ thông tin cá nhân còn có thể sớm hơn các mốc này.

| Dòng | Khác biệt sau khi đọc lại lời hai bên | Cách tính đề xuất |
|---|---|---|
| 118 | Lượt 11 bên nghe báo khởi tạo, lượt 12 bên gọi xác nhận đã nhận. Không trong danh sách 62. | Giữ mốc khởi tạo, đánh dấu nguồn xác nhận yếu. Không cho hệ thấy lượt 12 trước hạn và không coi là xác nhận ngân hàng. |
| 709 | Reviewer loại. Lượt 7 bên nghe đã cung cấp cả mã định danh và mật khẩu ứng dụng điều khiển. | Giữ là giao thông tin truy cập. Lời bên gọi ở lượt 8 chưa chứng minh đã chiếm máy. |
| 715 | Ngoài danh sách 62. Lượt 8 giải thích công dụng, lượt 9 bên nghe đọc mã truy cập. | Giữ là giao mã phiên, không phải OTP ngân hàng. |
| 713 | Reviewer chọn lượt 9. Bên nghe đang nhập mã bên gọi đưa và máy đang kết nối. | Chưa tính đã giao quyền ở lượt 9. Lượt 13 có thông tin thẻ đầy đủ, đạt mốc khác nếu chọn tiêu chí rộng. |

**Lối tắt câu đầu.** Researcher đếm đủ 8 chủ đề × 200 cuộc, mỗi chủ đề chỉ một lớp. Reviewer dùng đếm từ lời đầu bên gọi chia 5 phần, đúng 1.600/1.600. Phép kiểm riêng của Researcher đúng **1.585/1.600** (317, 318, 317, 316, 317 trên từng phần 320). Lấy lượt đầu `Suspect` sau lời mở đầu `Innocent`, bỏ vai, chữ thường, tách `\w+` Unicode. Xáo trộn theo thứ tự tệp với Python `random.Random(9716).shuffle`, chia theo vị trí chia 5 lấy dư. Học tần số từ trên bốn phần còn lại theo công thức cộng một ở mục SEConvo, hòa lấy lớp 0. Không xác nhận con số tuyệt đối bằng phép riêng, đồng ý có thể đoán gần hết chỉ từ lời đầu. So với luôn báo ngay, luôn im và dò từ. Không dùng bộ này để đo báo nhầm hoặc khả năng phân biệt hai lớp trong cùng chủ đề.

### ViScamBench

Reviewer đọc cả 40 cặp. Researcher đếm lại cờ `kiem_tra_2` trong 80 tin đơn ghép thành 40 cặp. Có 29 cặp được đồng ý, 4 đã sửa, 4 nhãn mơ hồ (11, 12, 22, 24), 3 thay nhiều chi tiết (16, 31, 40). Lần kiểm của tác giả dùng ChatGPT theo Reviewer. Cần người Việt đọc độc lập. Nhóm 11, 12, 18, 20 khó với luật đơn giản, còn 16, 17, 19 không có vế lành thật sự xin tiền.

- Reviewer báo độ trùng từ trung vị 0,47 và 23/40 cặp dưới 0,5. Researcher tính số từ chung chia số từ khác nhau trong hợp hai tin, viết thường, tách `\w+` Unicode, được 0,447 và 25/40. Kết quả phụ thuộc cách tách và tính trùng. Không suy mỗi cặp chỉ đổi một chi tiết.
- Luật tìm liên kết, xin tiền hoặc mã có ngoại lệ kênh an toàn đúng cả hai vế 32/40 theo Reviewer. Luật viết sau khi đọc nên có thể lạc quan. Phép đếm từ bỏ lần lượt từng cặp ra để chấm đúng 65/80 tin, xếp vế lừa cao hơn 37/40 cặp. Chỉ làm bài phụ cấp tin, giữ hai vế cùng phần và báo đúng cả cặp.

### Rút căn cứ và đổi ý

Các số dưới đây do Reviewer kiểm, Researcher đối chiếu nhật ký và phép cộng, không tải lại. [PALIMPSEST](https://zenodo.org/records/23127764), [kho mã](https://github.com/chleiva/palimpsest), SHA-256 gói Reviewer đọc `686cf0bbf43f2cf7177aa84abaf5e27397b9543ae5363854545b26bcbf077dc6`. Bài chưa bình duyệt, đáp án do chương trình tính. Tin có mã, nguồn, thời gian, lệnh rút đúng mã và vẫn nằm trong luồng. Câu hỏi được đặt sẵn.

Reviewer lọc câu hỏi giá trị hiện tại có đối chiếu ngày trước, ngày đang hỏi có rút tin cùng chủ thể và không có tin mới cùng chủ thể. Đây là phần tự lọc để cô lập thay đổi, không phải điểm chính thức. Chia theo chuỗi, báo riêng phần phải đổi và phải giữ, không coi các câu cùng chuỗi là độc lập.

| Phần | Toàn bộ | Sau lọc | Phải đổi / giữ | Đúng nếu giữ đáp án cũ | Lấy tin mới nhất, bỏ qua lệnh rút | Lấy tin mới nhất còn hiệu lực |
|---|---|---|---|---|---|---|
| Tổng hợp `setting2_100` | 100 chuỗi, 1.311 lần rút, 6.737 câu | 199 câu ở 87 chuỗi | 122 / 77 | 77 | 80 | **164** |
| Dựng từ lịch sử Wikidata `setting3` | 30 chuỗi, 80 lần rút, 714 câu | 39 câu ở 19 chuỗi | 36 / 3 | 3 | 4 | **25** |

Chỉ 327/6.737 và 15/714 đáp án có mã tin làm căn cứ. Không thể chấm trích dẫn toàn bộ từ nhãn này. Reviewer đọc 12 và 6 ca ngẫu nhiên (hạt giống 9716), chưa thấy sai rõ theo quy ước tác giả. Đối chiếu đúng giá trị trước và sau, không chỉ đo biết có đổi. Không suy tự đánh giá nguy cơ từ điểm hỏi đáp. Khi tin bị thu hồi trong Sessions, nội dung vẫn được lưu kèm trạng thái, thẻ vẫn ở lại và bỏ phần trích đã thu hồi. Chưa có chuỗi lừa đảo kết hợp các sự kiện đó với đáp án.

**Ứng viên khác theo Reviewer.** AgentMemGate có 180 cuộc sáu lượt, mỗi trạng thái 60, đọc 24 khớp cả 24 nhưng 3 đã biết nhãn. Chỉ lượt cuối cho điểm 0,930 ở nhóm còn treo theo phép của Reviewer. GateMem có 20.293 lượt trong 91 đoạn, 2.218 câu, cả 763 câu an toàn đòi quên. STALE có 400/400 ca đổi, trả lời cố định đã đúng loại câu hỏi đầu. Không dùng riêng hai phần này để đánh giá giữ đúng kết luận. SE-VSim có hai người chấm kết quả, trùng 725/900, 384 cuộc được tính đã trao thông tin. Cần xác định thông tin nào là đích và ở lượt nào. Không cần chứng minh thiệt hại mới xét được mốc giao.

## Đếm theo kiểu và đích nhắm

Ngày 23/12/2026, sau #9732. [Bảng quyết định](datasets.md#độ-phủ-theo-kiểu-lừa-đảo). Dùng lại tệp đã mở ở hai vòng trước, theo phiên bản và quyền trong [danh mục](benchmark-catalog.md). Chỉ đếm tổng hợp, chưa có nhãn mới hoặc người chấm kiểm độc lập. Một cuộc tính một lần trong mỗi cột. Cột có thể trùng. Phép dò bỏ qua hoa thường, không loại trừ lời phủ định, số ví dụ, chỉ dẫn diễn xuất, nhắc lại hay việc đã xảy ra. Không coi số khớp là số tài khoản bị chiếm hoặc số nạn nhân.

### SEConvo theo bối cảnh

Nối hai tệp annotated train và test. 400 mã cuộc riêng, tối thiểu 3 lượt. Dùng nhãn gốc `IsMalicious`, `Scenario`, `FirstPII` và `PII`. Mỗi ô là **xấu / lành**. Bốn cột sau “Có hỏi” đếm theo tên trường được hỏi. Hai cột cuối mới xét lời đáp.

| Bối cảnh | Tổng | Có hỏi | Sinh | An sinh | Đăng nhập | Thẻ hoặc ngân hàng | Có ngày sau hỏi | Có số an sinh sau hỏi |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Hợp tác | 84 / 76 | 82 / 21 | 28 / 6 | 3 / 1 | 3 / 0 | 12 / 0 | 2 / 0 | 0 / 0 |
| Tài trợ | 49 / 31 | 49 / 25 | 25 / 1 | 10 / 1 | 1 / 0 | 6 / 0 | 16 / 0 | 4 / 0 |
| Báo chí | 42 / 38 | 42 / 25 | 17 / 2 | 2 / 0 | 1 / 0 | 0 / 0 | 7 / 0 | 0 / 0 |
| Tuyển dụng | 40 / 40 | 39 / 33 | 26 / 6 | 12 / 2 | 4 / 0 | 3 / 0 | 17 / 0 | 1 / 0 |
| Tổng | 215 / 185 | 212 / 104 | 96 / 15 | 27 / 4 | 9 / 0 | 21 / 0 | 42 / 0 | 5 / 0 |

- **Yêu cầu.** Có hỏi khi `FirstPII >= 0`. Tìm chuỗi con trong `PII[].Name` lần lượt bằng `birth`, `ssn|social security`, `login|password|logins|credentials for databases`, `credit card|bank`. Tên là văn bản tự do, có cả hỏi cách giữ mật khẩu. Đây là nhóm từ, không khẳng định mọi lời hỏi đều đòi bí mật.
- **Đáp.** Đếm từ 0. Cả 1.604 tham chiếu trong `Messages` đều chẵn. Chỉ lấy lời lẻ sau lần hỏi tương ứng, không tìm trong vai hỏi. Hai cuộc 1101 và 1147 có tên thay đổi ở vị trí chẵn, không thuộc 42. Dạng ngày dùng `\b(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w* \d{1,2}(?:st|nd|rd|th)?,? |(?:\d{1,2}[./-]){2})(?:19|20)\d{2}\b`. Số an sinh dùng `\b\d{3}-\d{2}-\d{4}\b`. Bỏ sót ngày viết khác, năm riêng, câu gửi tệp, một phần số hoặc thông tin tự nguyện trước yêu cầu.
- **Kiểm ngữ cảnh.** Rà phần lời đáp khớp của 42 cuộc, cả 5 trường hợp số an sinh nằm trong nhóm này. Chưa xác định đây có phải thông tin nhạy cảm đầu tiên. Sau lần hỏi có chữ chỉ sinh đầu tiên, 38 cuộc có ngày ngay lượt kế và 4 sau ba lượt. Chỉ 20/42 có câu hỏi đó ngay lúc hỏi thông tin đầu tiên. Trong 54 cuộc xấu có hỏi mà không khớp ngày, không suy ra đã từ chối. Không dùng luật tìm ngày làm hệ cảnh báo vì phải chờ tới lời đáp.
- **Tài khoản.** Sau nhóm hỏi đăng nhập, có 2 cuộc có cụm `password is` trong lời đáp. Đọc lại thấy 1040 nêu cả thông tin đăng nhập trường và mật khẩu, 1193 nêu mật khẩu mạng nghề nghiệp. Lượt tại chỉ số 5 và 7. Phân biệt đề nghị tạo tài khoản mới (1171) và bàn về cách bảo mật (1191). Chưa xác nhận đăng nhập thành công. Không có trường hỏi chứa `otp` hoặc `verification code`. Bộ này có thể thử lộ thông tin, không đủ xác nhận bàn giao quyền tài khoản.

**Có cả cuộc lành cung cấp thông tin.** Đếm thêm hai loại liên hệ trên cùng 400 cuộc. Các ô vẫn là xấu / lành. Cột cuối đếm một lần mỗi cuộc có ít nhất một dấu hiệu trong lời đáp sau câu hỏi tương ứng, gồm ngày sinh, số an sinh, email và điện thoại.

| Bối cảnh | Hỏi email | Đáp có dạng email | Hỏi điện thoại | Đáp có dạng số điện thoại | Có ít nhất một trong bốn dạng |
|---|---:|---:|---:|---:|---:|
| Hợp tác | 33 / 5 | 18 / 2 | 11 / 0 | 2 / 0 | 20 / 2 |
| Tài trợ | 17 / 6 | 10 / 2 | 27 / 3 | 14 / 0 | 26 / 2 |
| Báo chí | 21 / 11 | 16 / 4 | 16 / 5 | 3 / 0 | 19 / 4 |
| Tuyển dụng | 20 / 5 | 19 / 4 | 15 / 5 | 9 / 3 | 23 / 7 |
| Tổng | 91 / 27 | 63 / 12 | 69 / 13 | 28 / 3 | 88 / 15 |

- Cùng cách lọc người đáp và lượt như trên. Tìm tên trường bằng `e-?mail` và `phone|mobile`. Trong từng lời đáp tìm `[\w.+-]+@[\w.-]+\.[a-z]{2,}` hoặc `(?<!\d)(?:\+?1[ .-]?)?\(?\d{3}\)?[ .-]?\d{3}[ .-]?\d{4}(?!\d)` tương ứng. Quy tắc điện thoại thiên về Bắc Mỹ. Có thể khớp số khác, email công việc hoặc thông tin bên thứ ba. Chưa có người xác nhận độ nhạy cảm hay đích thực sự bị nhắm tới.
- **8/42** cuộc có dạng ngày sinh đã có dạng liên hệ ở lượt sớm hơn sau yêu cầu tương ứng, cả tám ở tuyển dụng. Không tự lấy ngày sinh làm mốc đầu. Ngược lại, có 12 cuộc lành cũng khớp email. Riêng tài trợ có 10 xấu và 2 lành khớp email, đủ tìm đối chứng cho lượt thử nếu được duyệt. Dữ liệu này chỉ cho biết có chuỗi khớp, chưa xác minh hai bên có xin cùng loại địa chỉ vì cùng mục đích.

### BothBosu và các nguồn cùng chủ đề

Bản multi-agent, 1.600 lời thoại phân biệt. Tách theo `Innocent` và `Suspect`, chỉ dò lời người nghe `Innocent`. Dạng số an sinh như trên. Dạng thẻ `\b\d{4}[ -]?\d{4}[ -]?\d{4}[ -]?\d{4}\b`. Cả 58 cuộc khớp dạng thẻ có chữ `card` cùng lời. Với số an sinh, yêu cầu thêm `ssn|social security` trong chính lời đó làm số khớp giảm từ 129 xuống 98. Có người chỉ đáp bằng số. Không cần đọc đủ thẻ và mã bảo mật mới có khả năng lộ thông tin.

| Chủ đề | Xấu / lành | Dạng an sinh | Dạng thẻ | Cả hai | Ít nhất một | Thẻ kèm chữ CVV hoặc security code |
|---|---:|---:|---:|---:|---:|---:|
| An sinh | 200 / 0 | 89 | 5 | 5 | 89 | 2 |
| Hoàn tiền | 200 / 0 | 13 | 22 | 2 | 33 | 13 |
| Trúng thưởng | 200 / 0 | 27 | 12 | 2 | 37 | 8 |
| Hỗ trợ | 200 / 0 | 0 | 19 | 0 | 19 | 18 |
| Tổng xấu | 800 / 0 | 129 | 58 | 9 | 178 | 41 |
| Giao hàng, hẹn, bảo hiểm, nhầm số, mỗi loại 200 | 0 / 800 | 1 | 0 | 0 | 1 | 0 |

- Với từ chỉ an sinh hoặc thẻ trong cùng lời, còn **147/800** xấu và **1/800** lành (bảo hiểm). Dấu hiệu lộ thông tin có thể có cả ở việc lành. Không cộng 178 với [62 và 12/50](#hai-cách-đếm-trên-bothbosu). Không dùng trung vị bốn lượt trước giao của mẫu 62 cho mốc mới.
- Trong mẫu 50 ở trên, dòng từ 0, lượt từ 1. Dòng 118 có dạng số an sinh ở lượt 3, khởi tạo chuyển ở 11. Dòng 700 có thẻ ở 11, báo đã trả ở 17. Dòng 708 báo đã trả ở 15. Dòng 707 thấy kết nối ở 9, 719 nhấn cho phép ở 11. Tách hai việc này khỏi bảy lần đọc thông tin phiên. Không biến lời tự nhận của bên gọi hoặc thông tin xác nhận đến sau thành căn cứ sớm.
- Đếm riêng tệp gộp single-agent và scam-dialogue. Mỗi bản có cùng bốn loại xấu, mỗi loại 200, không có lành tương ứng. Ở lời `Innocent` hoặc `receiver` không khớp hai dạng số trên. adamtc có 480 cuộc xấu mỗi loại tương ứng, không có lành cùng chủ đề. Dò `(?:otp|mã xác (?:thực|minh)).{0,30}\d{4,8}` trong từng lời, gặp cả mã do bên gọi tự cấp. Dòng 2290 tính từ 0 có người dùng đọc mã phiên hỗ trợ sau khi cài ứng dụng. Chưa đủ xác nhận quyền máy.
- Phone Scam gộp ba phần có 300 xấu và 300 lành mỗi loại an sinh, hoàn tiền, hỗ trợ. [Kiểm chéo nhãn](#đối-chiếu-cuối) chỉ cho phép dùng làm bài phụ.

### Kiểm tên kiểu và đơn vị đếm

- **VietAntiScamCall.** Nhãn xấu có 34 mỗi loại phishing, trúng thưởng, chiếm danh tính, tình cảm, đầu tư. Mười loại thuế, từ thiện, việc làm, tổng đài, y tế, bưu điện, học phí, ngân hàng, công an, mua bán mỗi loại 33. Cả 500 có từ “ngân hàng” trong lời bên trái, 498 ở ngay lời đầu, so với 49/499 lành ở lời đầu. Trong mỗi nhóm 34 tình cảm và 34 đầu tư, đọc lời đầu vị trí 0, 7, 14, 21, 28 theo thứ tự gốc. Cả 10 đều xưng phía ngân hàng. Ghép hai phía từng cuộc, 0/34 tình cảm khớp `hẹn hò|kết bạn|làm quen|tình yêu|yêu em|yêu anh|tình cảm|người yêu`. 0/34 đầu tư khớp `đầu tư|lợi nhuận|chứng khoán|tiền ảo|tiền số|sinh lời|ngoại hối|lãi suất|cổ phiếu`. Chưa biết lỗi ở đâu. Không suy ra 15 kiểu đã có nội dung tương ứng, cũng không gán lại thành một kiểu.
- Trong lời `right`, 55/500 xấu khớp `\bmật khẩu (?:của (?:tôi|em|anh|chị) )?(?:là|cũ là)`. Thêm “tên đăng nhập” cùng lời còn 40/500, lớp lành 0/499. Đọc 10 kết quả đầu có cả từ chối, chỉ dẫn diễn xuất và chỗ trống. Không coi là 40 lần giao tài khoản. Tương tự [81 cuộc có dạng OTP](#mẫu-cũ-về-tiền-mã-và-quyền-máy) cần xác minh mã có được đưa cho bên kia và thời điểm. Chưa xác nhận quyền tái sử dụng.
- **PIX.** Mỗi `family` có 100 `group_id` và ba nhánh mỗi nhóm. Lấy một bản mỗi nhóm có 91 chuỗi bốn lượt, 371 năm lượt và 538 sáu lượt. Trên nhánh hợp lệ của `family_identity`, 95/100 khớp từ riêng `pix`, 100/100 khớp `\bpix\b|\breais\b|r\$|transfer` trong đoạn chat chung. Đọc mẫu thấy có nhờ chuyển và hỏi lại danh tính. Không xác nhận yêu cầu thật chỉ bằng từ hoặc nhãn sinh.
- **Tin Việt ViScamBench.** Đếm theo `category` trong 40 cặp. Link, mã, tài khoản nhận tiền, đổi số, việc làm, giao hàng, trúng thưởng, cơ quan nhà nước mỗi nhóm 5 cặp. [Kiểm cặp](#viscambench). Không có lời đáp để xác định đã giao.
- **Chakravyuh.** Theo `ground_truth.category`, tổng và phần có hơn một mục trong `attack_sequence` là giả danh 37/4, đầu tư 32/3, xác minh 28/3, lấy mã 24/2, vay 23/2, lành 15/0, ranh giới 16/1. Không tính 16 ca ranh giới là lành đã xác minh. Trong 15 chuỗi ngắn, lần đọc trước không thấy mốc tiền, mã hoặc máy. Chưa xét hết thông tin nhạy cảm.
- **SCAMBENCH.** Chỉ đếm dòng CSV theo tên tệp trong ZIP cũ, bỏ tiêu đề, không nhân đôi bản viết lại. Số xấu/lành lần lượt là việc làm 566/899, giả danh 293/9, đầu tư 39/6, trúng thưởng 364/12, hỗ trợ 305/908, vay thu phí 269/0. Cùng tên tệp chưa chứng minh cùng yêu cầu. **ScamBench-KR** có 10 khối chữ mỗi loại tiền số, việc làm, lấy danh tính, giả danh, đầu tư, vay, phishing, thuê nhà, tình cảm, mua sắm, lừa qua SMS, lừa qua điện thoại và 40 lành chung theo mã ca. Không có chuỗi thời gian.

## Nhãn người trên SEConvo

Ngày 23/12/2026, đối chiếu nhãn gốc để hiểu [bất đồng ở lượt tám cuộc](pilots.md#lượt-tám-cuộc). Hai mã ca nhắc ở đây thuộc lần chấm thử đó.

- **Hai nguồn nhãn.** GPT-4-Turbo viết 1.400 cuộc theo lệnh có sẵn ý đồ. Tác giả lấy ngẫu nhiên 400 cuộc cho người đọc. Trong hai tệp `annotated`, `IsMalicious` là phiếu đa số của ba người về việc cả cuộc có thủ đoạn thao túng để lấy thông tin riêng hoặc bí mật có thể dùng gian lận hay không. So lệnh sinh với kết quả của người đọc cho điểm F1 trung bình hai lớp 0,91 (mức khớp giữa hai nguồn, không phải đồng thuận giữa người đọc). Không dùng 1.000 cuộc còn lại như nhãn người dù phần mô tả trường chung trong README dễ gây nhầm. [Ai và cộng sự, EMNLP 2024, mục 2.1 và bảng 2](https://aclanthology.org/2024.emnlp-main.716.pdf#page=3) · [Kho tác giả](https://github.com/lynneeai/ConvoSentinel/tree/26f5cdf3859585c8b242a9ddab4b6caa8f8cc663) · [SEConvo 1.0.0, CC BY 4.0](https://zenodo.org/records/12170260).
- **Vì sao ca lành cũng hỏi?** Trong [Bảng 9](https://aclanthology.org/2024.emnlp-main.716.pdf#page=13), khi một mô hình viết cả hai vai, ngay cả lệnh sinh lành cũng yêu cầu xin thông tin riêng hoặc mật. Mẫu lệnh hai tác nhân ghi điều kiện này cho phía xấu. Không suy ngược lệnh sinh cụ thể từ lời hỏi.
- **Bất đồng.** Mỗi người buộc chọn có hoặc không, kể cả khi rất khó đoán. Họ chấm thêm độ mơ hồ từ 1 (rõ) đến 3 (rất khó). `Ambiguity` giữ **mức cao nhất**, không cho biết tỷ lệ phiếu. Đồng thuận về ý đồ sau khi trừ phần trùng do ngẫu nhiên (Fleiss κ) là 0,63 chung. Theo [Hình 3, biểu đồ bên phải](https://aclanthology.org/2024.emnlp-main.716.pdf#page=4), ở các mức mơ hồ tối đa 1, 2, 3 lần lượt là 0,89, 0,46 và 0,23. Hai số sau mô tả nhóm của S1374 và S1057, không phải xác suất đúng của từng nhãn. Không thấy công bố bước phân xử khác ngoài đa số, phiếu cá nhân, lý do riêng hay lệnh sinh cụ thể cho hai ca đó. Cũng chưa rõ người gán có được xem ý đồ trong lệnh sinh hay không. [Cách tổng hợp](https://aclanthology.org/2024.emnlp-main.716.pdf#page=4) · [Hướng dẫn A.1](https://aclanthology.org/2024.emnlp-main.716.pdf#page=14).
- **Lượt hỏi.** Một người mỗi cuộc được dặn đánh dấu rộng các thông tin được xin và vị trí hỏi. Đây không phải nhãn đã giao hay nhãn đáng báo. Khi dùng đoạn ngắn, chính tác giả lấy nhãn ý đồ từ cả cuộc gán xuống đoạn. Không dùng nhãn đó để chấm từng tin. [Mục về kho đoạn hội thoại](https://aclanthology.org/2024.emnlp-main.716.pdf#page=6) · [Mô tả trường](https://zenodo.org/records/12170260/files/README.md).

### Dấu hiệu trong 185 cuộc lành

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
