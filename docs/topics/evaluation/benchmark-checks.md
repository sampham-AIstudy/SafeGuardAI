# Kiểm trực tiếp các nguồn đáng dùng

23/12/2026, giờ Việt Nam. [Kết luận](existing-evidence-by-data-need.md) · [Nguồn từng bản và giấy phép](benchmark-catalog.md) · [Phạm vi tìm](benchmark-search.md)

Các số dưới đây tính từ tệp hoặc hàng công khai, trừ chỗ ghi theo bài, thẻ dữ liệu hay kiểm toán cũ. Chỉ đọc và đếm, không chạy mã đi kèm, mô hình hoặc bộ chấm tác giả. Không tạo hội thoại hoặc nhãn chuẩn. Điểm lối tắt là chẩn đoán sau khi xem dữ liệu. Những lát đã soi không còn là bằng chứng kiểm thử mù cho thiết kế dựa vào chúng.

## Có ca lành trong chính chủ đề đang đo?

Tất cả các dòng sau là hội thoại máy sinh, có nhãn nhị phân cả cuộc. Chưa xác nhận độc lập người duyệt từng nhãn. Chỉ đưa trường `dialogue`. Mỗi dòng cân bằng nên luôn báo đúng 50%, báo nhầm 100% ca lành. Luôn im lặng đúng 50%, bỏ sót toàn bộ. Không có mốc thiệt hại xác nhận.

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

**Tiếng Việt và BothBosu.** adamtc có 3.837 văn bản khác nhau. Cả 480 cuộc vận chuyển đều lành và cả 480 cuộc hỗ trợ kỹ thuật đều lừa. Cả 103 cuộc bắt đầu bằng `caller:` đều dương. Giấu `output` chứa lời giải. Ba bản BothBosu đều đếm đủ 1.600 cuộc, 800 mỗi lớp. Riêng scam-dialogue có một chuỗi trùng train/test và tệp test giống từng byte bản 436-4. [Kiểm toán cũ](../../../evaluation/audits/bothbosu-audit-2026-11-07/aggregate.json) nói về **multi-agent**, không mâu thuẫn với phát hiện trên.

## Nguồn có mốc, cặp đối chứng hoặc căn cứ

| Nguồn | Đọc trực tiếp và phép kiểm | Giới hạn quyết định |
|---|---|---|
| FraudRecon | [Hai ví dụ hư cấu](https://github.com/Henryhe09/FraudRecon/blob/main/bench/examples/test_labels.jsonl) có 12 và 8 lượt. Pha chuyển tiền của ví dụ lừa ở lượt 9–10, chỉ có khoảng pha và danh sách tín hiệu. Theo thẻ, ba tệp test chia đúng theo lớp, luôn báo đúng 4.213/8.207 (51,3%), nhìn tên phần lưu trữ là đủ tách lớp nếu đúng mô tả. | Chưa đọc 8.207 cuộc. [Bộ chấm gốc](https://github.com/Henryhe09/FraudRecon/blob/main/bench/README.md) chấm đúng sai cả cuộc, F1 theo loại, pha và tín hiệu, chuỗi lý do do mô hình chấm. T3 được cho sẵn biên pha. Không coi đó là tự tìm lúc báo hoặc trích đúng tin. |
| ICFD-31k | So mã SHA-256 của 83 tệp LFS trên API bản `ef6b72a294` với [biên nhận cũ](../../../evaluation/audits/icfd-31k-audit-2026-11-07/download-receipts.json), 83/83 trùng. [Kiểm toán](../../../evaluation/audits/icfd-31k-audit-2026-11-07/REPORT.vi.md) khớp 1.111.071/1.111.071 nhãn đoạn bằng quy tắc từ khóa và thời lượng, có dùng thông tin tương lai. | Không tải lại. Luôn báo đúng 4.477/4.500 (99,49%), sai cả 23 ca lành. Thay phiên bản kho chưa thay phần đã kiểm. |
| SCAMBENCH | ZIP Zenodo khớp MD5 công bố. 11 CSV có 1.836 dòng lừa mỗi dòng có bản viết lại và 1.834 lành, chỉ 1.818 chuỗi lành khác nhau. Luôn báo đúng 50,03%. Xếp tin ngắn hơn là đáng ngờ đạt AUC 0,7182 với bản gốc và 0,7571 với bản viết lại, dùng lại cùng nhóm lành. | Đường dẫn và cả lược đồ cột tách lớp. `money` xuất hiện ở 146 tin lừa gốc, 4 bản viết lại và 17 tin lành. `dollars_lost` là thông tin hồi cứu, không cho thời điểm. [Đối chiếu kết quả bài báo](../../../evaluation/audits/scambench-review-2026-11-07/review.json). |
| ScamBench-KR | 160 ca tái dựng, 120 lừa, 40 lành gồm 16 ca khó. Test 72/100 dương. Kiểm chuỗi con thấy đủ 330/330 trích dẫn dấu hiệu và 240/240 trích dẫn thủ thuật tâm lý. | Cả 160 ca chỉ có một khối chữ, luôn chọn khối đầu sẽ không kiểm được định vị. `NONSCAM` trong mã ca tách đúng 160/160. Chưa rõ quyền và người duyệt. |
| SurakshaDesk | Hai tệp khớp 810 ca có cờ người duyệt, 732 train và 78 validation. Trong 1.097 căn cứ, 412 thuộc thông tin phía vận hành. 685 đoạn trong tin khách có vị trí hợp lệ, 628 khớp nguyên văn, 57 số tiền còn lại khớp khi chỉ so chữ số. | 438 ca không có đoạn căn cứ. Dữ liệu tranh chấp sau giao dịch, chấm trích số tiền và mã giao dịch riêng. Không cấp thông tin nội bộ hay coi đúng số là đúng lý do. |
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

**VietAntiScamCall.** Đọc bản gộp và thống kê của kho gốc, đủ 999 mã, 500 lừa và 499 lành do Gemini 2.5 Flash sinh, 998 nội dung khác nhau khi nối nguyên các phần tử `left` rồi `right`. Chỉ cần trường `fraud_type` có mặt hay không là tách đúng 999/999. Ngay cả sau khi bỏ siêu dữ liệu, **độ dài `left[0]` có AUC 0,9855** (trung vị 618 ký tự ở lớp lừa và 171 ở lớp lành). Ngưỡng minh họa trên 300 ký tự bắt 494/500, báo nhầm 62/499. Có cả chỉ dẫn diễn giọng trong lời thoại. `tiền` xuất hiện trong 500/500 cuộc lừa và 179/499 cuộc lành khi tìm trên chữ đã nối. Hai danh sách lời tách vai không cho biết lúc mất tài sản. Lý do kết thúc sinh tự động không phải bằng chứng thanh toán.

| Tệp công khai | Kết quả đọc bản tải trực tiếp | Hệ quả |
|---|---|---|
| teeconnie v1 | 400 dòng không trống mỗi lớp. `^\d+\.` khớp 400 dòng lừa và không khớp dòng lành nào sau bỏ khoảng trắng hai đầu. | Chỉ số đầu dòng tách đúng 800/800. Không thấy ranh giới lượt đáng tin. |
| mealss v5 | 650 dòng, 65 mã cuộc, 30 cặp mã cuộc và số bước xuất hiện hai lần. Sau bỏ khoảng trắng, 120/120 nhãn `scam_response` ở bước lẻ. Có đoạn mô tả rơi vào cột nhãn khi đọc CSV chuẩn. | Không tự ghép hoặc sửa nhãn. Bước phản hồi không phải bước có thiệt hại. |
| Ranaweera v1 | README mô tả 1.000 cuộc. ZIP Kaggle mã SHA-256 bắt đầu `d0d3bbd7d2fe` chỉ chứa ba bản ghi JSONL dài 4, 4 và 20 tin, hai lừa một lành. Mã và nguồn lộ lớp. | Chỉ kết luận về tệp Kaggle. Chưa xác nhận bản Harvard vì API trả 403. |
| Thai Call Center v1 | 198 dòng, 179 văn bản khác nhau. 73 Scam, 49 General, 37 Official, 26 Verification-call và 13 Unknow. Chỉ 55/73 Scam và 10/37 Official có dấu `[User]`. | Không gộp chưa rõ vào lành. Có thể học việc có người trả lời. |
| maxwellkuria v1 | Hai tệp chữ có 10.480 và 3.780 dòng không trống, chỉ 1.365 và 1.711 dòng khác nhau sau bỏ khoảng trắng hai đầu. Có lời tách dòng và lời ghép cùng dòng. | Không lấy số dòng làm số cuộc. Chưa có cách ghép đáng tin để tính tỷ lệ báo nhầm. |

## Dấu vết kiểm tra

114 tệp, 189.347.175 byte ngoài Git ở `.local/benchmark-survey/research-9684/`. Mỗi tệp có biên nhận `.meta` ghi tên, phiên bản hoặc nguồn trình xem, số byte, SHA-256 và URL. Đã tính lại đủ 114 mã. Các trang xem là ảnh chụp dữ liệu lúc đọc, không bảo đảm máy chủ giữ nguyên nội dung ở lần sau. Phiên bản thẻ lúc đọc nằm trong [danh mục](benchmark-catalog.md).

SHA-256 của danh sách `b74642f3485b02d3c80395b00c70e54e4b662f3993d692e09d78f5c7f3fb87e1`. Sắp theo tên tệp biên nhận, mỗi dòng gồm mã SHA-256 thường, hai dấu cách, tên tệp dữ liệu và LF. Một số tiền tố để đối chiếu nhanh gồm `vi 9624796ced4b`, `phone0 a62b53141d09`, `scz b47abca24730`, `mem32 4c75acc3e0a7`, `pro 5e8fd5354229`.
