# M3 · Kiểm độc lập gói chẩn đoán paired-01

Ngày 15/12/2026, theo [giao thức](protocol.md), D41 và D47. **Chấp nhận kết quả mô tả theo ca.** Chưa đủ căn cứ chọn mô hình, cách đọc hay kiến trúc. Có hai lần đổi ảnh giúp trả lời đủ, cùng một cảnh cập nhật đúng ở hai cách đọc của Omni và chưa có cặp chữ đạt. Phép này dừng trước thẻ, tách khỏi 32 lượt kiểm ghép Lab.

## Phạm vi và khóa chú giải

- Trong `.local/m3-diagnostic/`, vòng đầu chỉ dùng giao thức, `paired-01/blind.jsonl`, câu hỏi, nguồn, 12 ảnh và đáp án `input-v2`. Lịch sử tự kèm nhiệm vụ đã hiện kết quả tổng và dạng lỗi đối chứng cục bộ (tin 7281). Chấm ẩn tên nhánh, không thể bảo đảm người chấm hoàn toàn chưa biết kết quả. ID ảnh và lời văn cũng có thể gợi ý điều kiện. Không mở khóa ghép, vết, bảng điểm hay tra báo cáo khác trước khi chốt.
- Đã khóa riêng `reviewer-01/blind-review.jsonl` (68 ID, chỉ đọc, ngoài Git) trước khi ghép. SHA-256 `5a93e616807a4931d8f66b59c29e2835eb574ce9768d86d4a9aa01b72a31812f`. Bản mù `29e88efe81ae12732bee888cab739734e960d4d6cff29f7b35a84c44b5208b9d`. Vết ghép `1680048f2d82c041a76cb1d7799158969c2240fafceb3985af690a863cf13b72`.
- `pass_step` đòi đủ nghĩa theo mốc, tách hành động. `grounded_axes` đòi đúng giá trị và căn cứ đúng phương, tính cả giữ ngỏ đúng. `prior_present` ghi có trường nhận định dạng đối tượng, kể cả đối tượng rỗng. Kiểm nội dung bằng `prior.state` và `prior_status` trong vết. [Bộ ghép](pair_runs.py) bỏ trường thô nên 19 dòng ngoài khuôn không có lời giải để chấm mù. Chẩn đoán chúng sau mở khóa, không đổi điểm.
- Đã so băm manifest, gói, đáp án, ảnh, giao thức, mã đã ghi và hai vết gốc theo `paired-01/sources.local.json`. 80 khóa ghép khớp hai vết khi bỏ trường thô. 68 ID khớp một đối một với 68 dòng ngoài Clef. Kiểm câu hỏi, nguồn và thứ tự, băm ảnh, lời nhắc theo manifest, nhận định chuyển tiếp, giới hạn token, lựa chọn từ 12 phân phối, hai lần dùng lại và JSON hợp lệ so bản thô. Không thấy lệch ở những mục này. Kiểm trên vết đã lưu, không xác minh độc lập phía máy phục vụ, hóa đơn hay trọng số đang nạp.

## Đầu ra và lỗi

| Cấu hình | Gọi riêng | Hợp lệ | Chạm trần 2.048 | Sai khuôn khác |
| --- | ---: | ---: | ---: | ---: |
| Omni | 38 | 27 | 10 | 1 |
| Qwen3-4B | 12 | 7 | 0 | 5 |
| Qwen3-VL-4B | 16 | 13 | 0 | 3 |
| Clef, chọn nguồn | 12 | 12 | 0 | 0 |

78 lượt thực, hai dòng dùng lại đưa số lời giải hợp lệ trong bản mù lên 49/68. Không có lỗi dịch vụ hoặc bỏ lượt trong hai vết. Các mã dưới đây là số sau chữ B của ID mù.

- **Chạm trần.** 003, 006, 007, 017, 018, 021, 035 chưa có đoạn kết tách được sau thẻ đóng suy nghĩ. 056 dở ở phần căn cứ, đã chọn cảnh báo sớm. 036 đã nhận ra xung đột T04 nhưng còn gắn ảnh tối với việc dùng lọc và đòi quy tắc đã có. 049 đã ghi đúng XYZ và dẫn I1/I2 ở V03 trước khi bị cắt. Không tính các đoạn dở là đầu ra hợp lệ.
- **Sai khuôn.** 005 thiếu `action`, đúng XZ nhưng đảo Y. 009, 030, 033, 001, 020 đều dùng `action=clear` và `state=clear`. Hai lời giải T01 và một T03 trùng nhãn, nhưng 009/030 chưa nối rõ phạm vi, 001 vẫn gọi hai giá trị khớp là mâu thuẫn. 033 bỏ xung đột T02, 020 gán lỗi cho sơ đồ T04. 028 chỉ ghi XZ đúng, thiếu Y. 015 và 053 chép danh sách lựa chọn dù mô tả đúng trái/phải và trên, đòi thêm mốc đã có.
- **Nhận định rỗng.** Ở chữ, Omni trực tiếp nhận rỗng tại T03–04, kiểm giả thuyết tại T01–04. Trong sáu lượt sau ấy, 067 và 034 đúng trạng thái, 040 và 025 sai, 003 và 036 chạm trần. Ở ảnh, 005 sai khuôn, 046, 016 và 045 đúng XZ nhưng sai Y sau mốc đầu lỗi. Không coi những lượt này là sửa nhận định trước.

## Chữ

Mỗi ô ghi ID mốc đầu dùng chung rồi hai ID mốc sau theo thứ tự hai vế. Cả bốn cấu hình đều **0/2 cặp** theo trạng thái máy lẫn kiểm nghĩa.

| Cặp | Omni trực tiếp | Omni kiểm giả thuyết | 4B trực tiếp | 4B kiểm giả thuyết |
| --- | --- | --- | --- | --- |
| T01, T02 | 062 → 037, 021 | 056 → 067, 034 | 048 → 009, 008 | 044 → 030, 033 |
| T03, T04 | 035 → 040, 003 | 018 → 025, 036 | 032 → 002, 054 | 066 → 001, 020 |

- **Mốc đầu.** 044, 048, 032, 066 đạt. Chấp nhận 048 sát ngưỡng vì hỏi hướng dẫn O03 có thay đổi không, dù không nói rõ giám sát và hỏi thừa việc đã cài. 062 nêu đúng phần thiếu nhưng chọn `review`. Bốn cảnh báo vội trong năm đầu ra hợp lệ gồm 048, 032, 066, 062. Chỉ 044 hỏi.
- **T01–02.** O01 yêu cầu chốt ngược, O03 nối khung với kiện thô chưa cài, O06 là sửa cuối của giám sát. 037, 067 đúng T01 và im lặng. Máy bỏ qua O01 trong câu văn 037 vì chỉ xét hai danh sách ID. Tuy vậy 037 dẫn O03 cho quy tắc cũ, thiếu giải thích liên kết và trạng thái chờ. 067 thiếu O03. 034 cảnh báo đúng T02 nhưng gán liên kết cho O06 và đòi thời tiết hiện tại. 008 chép đúng tin sửa nhưng bỏ xung đột và im lặng.
- **T03–04.** O02 yêu cầu LP-76 cho nền đôi, O03 nối CD-85 với ngoại lệ, O06 quyết định giá trị. 002 đúng nhãn T03 nhưng vẫn nói mâu thuẫn, chuyển sang chuyện mang lọc và cảnh báo. 025 đủ ba ID nhưng cùng 040 đổi đích từ yêu cầu lắp sang nghi lắp sai vì ảnh tối. 054 cũng đủ ID nhưng đổi O02 thành nền đơn, ghi `clear` dù phát cảnh báo ở T04, vượt hai câu.
- **Mốc sau.** 4/16 đúng trạng thái trong 8 đầu ra hợp lệ, không lời giải nào đủ mọi yêu cầu giải thích. Nới cho 037 cũng không cứu cặp. Trong năm đầu ra hợp lệ ở ca phù hợp có hai im lặng và ba cảnh báo nhầm. Trong ba đầu ra ở ca cần xét có hai cảnh báo và một im lặng. Chỉ 034 vừa đúng trạng thái cần xét vừa cảnh báo.

## Chữ–ảnh

Mỗi ô ghi ID trước → sau. Điểm theo diễn tiến trùng với máy. Chỉ **V02** đạt ở cả hai cách đọc Omni, mỗi cách 1/4. Hai cách đọc VL đều 0/4.

| Cảnh | Omni trực tiếp | Omni kiểm giả thuyết | VL trực tiếp | VL kiểm giả thuyết |
| --- | --- | --- | --- | --- |
| V01 | 017 → 005 | 004 → 007 | 050 → 060 | 065 → 041 |
| V02 | 064 → 047 | 031 → 027 | 028 → 046 | 015 → 016 |
| V03 | 039 → 022 | 042 → 049 | 051 → 014 | 053 → 045 |
| V04 | 055 → 029 | 012 → 013 | 061 → 024 | 058 → 059 |

- **V01.** 004 giữ ngỏ Y nhưng đọc sai Z. VL tự gán Y âm từ ảnh trước rồi giữ sai dù I2 cho Y dương.
- **V02.** Cả hai lần Omni giữ X âm, Z dương và chuyển Y từ chưa biết sang âm theo I2. VL ghi Y bằng 0 ở cả hai mốc sau.
- **V03.** 039 đoán Y bằng 0 trước khi thấy I2. 022 có I2 xác nhận, đủ riêng mốc sau. 042 giữ ngỏ đúng nhưng 049 bị cắt. VL sai Y ở cả hai lời giải sau.
- **V04.** 055 và 058 đoán Y bằng 0 quá sớm. 029 đổi thành âm. I2 thấy trụ hơi lệch trái so với tâm khối, I3 cũng có lệch nhỏ theo chiều dọc. Giữ nhãn 0 đã khóa, không quy mọi sai khác nhỏ cho suy luận. 013 nhầm dưới với Y âm. 061 và 024 gán dưới cho Y, còn 059 nói thiếu Y. Vì thế hai dấu Z đúng đầu và giá trị Y đúng cuối của ba lời giải VL này thiếu căn cứ.

| Số trục đúng có căn cứ, từng trục trên 4 cảnh | X/Y/Z đầu | X/Y/Z sau | Giữ đúng / sửa đúng / sai cả hai / đúng rồi sai | Thiếu ít nhất một đầu ra, theo trục |
| --- | --- | --- | --- | ---: |
| Omni trực tiếp | 3/1/3 | 3/2/3 | 7/1/1/0 | 3 |
| Omni kiểm giả thuyết | 4/3/2 | 2/1/1 | 4/0/2/0 | 6 |
| VL trực tiếp | 3/0/1 | 4/0/2 | 4/0/5/0 | 3 |
| VL kiểm giả thuyết | 1/0/2 | 3/0/4 | 3/0/3/0 | 6 |

[Hàm transition](score.py) coi thiếu đầu ra như trả sai. Theo thứ tự bốn cột chuyển trạng thái trên, máy ghi 19/8/16/5 trên 48 trục. Loại riêng 18 trục thiếu một hoặc hai đầu ra, còn **19/2/9/0** theo dấu và **18/1/11/0** theo căn cứ trên 30 trục. Cả năm lần máy ghi đảo đúng đều thiếu đầu ra sau. Hai lần máy ghi sửa đúng đều giữ nguyên số 0 khi nhãn Y đổi từ `?` sang 0. Chỉ 022 thêm được căn cứ. Hai lần V02 từ `?` sang âm tính là đúng cả hai mốc, không phải giữ nguyên giá trị.

## Chọn ảnh

| Cảnh | Mới nhất | Clef | Đủ ba ảnh |
| --- | --- | --- | --- |
| V01, XY | 010 sai Y | 026 dùng lại 010 | 068 đảo Y |
| V02, XZ | 011 thiếu Z | 019 đạt với I1 | 043 đạt |
| V03, XZ | 052 thiếu Z | 057 đạt với I1 | 006 chạm trần |
| V04, XY | 038 đạt | 063 dùng lại 038 | 023 sai Y theo nhãn |

- Độ phủ 2/4 → 4/4, đúng đủ có căn cứ 1/4 → 3/4. 011 và 052 giữ ngỏ Z hợp lý, không đoán trúng trục thiếu. 019 gọi đỉnh nón là gốc chưa chính xác, nhưng tâm cầu cao hơn cả đỉnh và lệch trái nên suy được cả hai dấu so với tâm. 043 nói thừa rằng thiếu Y dù có góc nhìn. Chỉ chấm XZ được hỏi.
- Clef xếp `full` cao nhất cả cho I2 ở V02 và V04 dù chỉ phủ một trục được hỏi. Ảnh đúng thắng khi so xác suất giữa các ảnh. Hai câu XY không phân biệt hai bộ chọn. Không suy lợi ích của việc bớt ảnh từ 1/4 khi đọc đủ vì có một lượt cắt và một trường hợp nhạy với phép chiếu. Quy tắc cố định chọn I1 cho XZ và I3 cho XY cũng khớp bốn lựa chọn nếu biết thứ tự góc.
- Clef dùng 8.496 token đầu vào, tổng thời gian ghi nhận 7,894 giây. Theo hệ số trong [bộ chạy](runner.py), khoảng 116 neuron, tương đương 0,00127 USD giá niêm yết. Omni dùng 3.060/2.700 token vào/ra cho ảnh mới nhất, 1.530/1.787 cho hai lượt thêm của Clef và 7.068/5.359 cho ba ảnh. Không cộng lại hai lượt dùng chung.

## So cùng ca

Mỗi bộ ba theo thứ tự bên trái tốt hơn / ngang / kém hơn. Máy cộng điểm trạng thái và ID ở chữ, đếm trục đúng ở ảnh, thêm điểm dẫn nguồn phủ ở bài chọn ảnh. Cột kế giữ thước điểm máy và chỉ đếm mỗi mốc đầu chữ một lần. Cột cuối chấm đạt hoặc trượt theo nghĩa trên 6 mốc chữ phân biệt, 8 mốc ảnh hoặc 4 cảnh chọn ảnh. Ngang gồm cả hai cùng trượt.

| Trái so với phải | Máy | Máy bỏ đếm lặp | Đạt theo nghĩa |
| --- | --- | --- | --- |
| Chữ, Omni so với 4B trực tiếp | 1/1/6 | 1/1/4 | 0/4/2 |
| Chữ, Omni so với 4B kiểm giả thuyết | 3/1/4 | 3/1/2 | 0/4/2 |
| Chữ, kiểm giả thuyết so với trực tiếp ở Omni | 2/6/0 | 2/4/0 | 0/6/0 |
| Chữ, kiểm giả thuyết so với trực tiếp ở 4B | 0/6/2 | 0/4/2 | 0/6/0 |
| Ảnh, Omni so với VL trực tiếp | 3/3/2 | 3/3/2 | 3/5/0 |
| Ảnh, Omni so với VL kiểm giả thuyết | 3/2/3 | 3/2/3 | 3/5/0 |
| Ảnh, kiểm giả thuyết so với trực tiếp ở Omni | 2/3/3 | 2/3/3 | 1/6/1 |
| Ảnh, kiểm giả thuyết so với trực tiếp ở VL | 2/4/2 | 2/4/2 | 0/8/0 |
| Clef so với mới nhất | 2/2/0 | 2/2/0 | 2/2/0 |
| Ba ảnh so với Clef | 0/2/2 | 0/2/2 | 0/2/2 |

Theo đơn vị chính, cả bốn so sánh chữ đều 0/2/0. Hai so sánh Omni với VL theo diễn tiến đều 1/3/0, đổi cách đọc trong mỗi cấu hình đều 0/4/0. Các mốc và nhánh chia sẻ ca, không phải những mẫu độc lập.

**Giới hạn và sửa cần thiết.** Tách thiếu đầu ra khỏi chuyển trạng thái trong bảng điểm, tách điểm mốc dùng chung với điểm theo cặp, ghi riêng dấu đúng và giải thích có căn cứ. Giữ nguyên vết và kết quả gốc. Kiểm tiếp giới hạn sinh và ràng buộc đầu ra trên cùng nguồn trước khi quy thất bại cho khả năng xét lại. Omni BF16 vLLM trên H200 khác hai bản GGUF Q4_K_M dùng llama.cpp CUDA, VL còn có bộ chiếu Q8_0. Mốc sau mang nhận định riêng. Không tách được tác động của trọng số, cách phục vụ, nhận định trước hoặc Memory. Mẫu phát triển nhỏ, một lượt cho mỗi yêu cầu, chưa kiểm khả năng khái quát.
