# EXP-007 — Chẩn đoán cách tạo và dùng quan hệ từ văn bản trong S1

**Trạng thái.** Bản đăng ký đã áp phiếu B1–B10 của Reviewer cho `8426bd0`, chờ kiểm lại trước khi chạy ca. D22 (`e2adda6`) cấp quyền cho phép kiểm chữ trên bốn ca bằng tài nguyên cục bộ, 0 USD phí dịch vụ. Chỉ kiểm bộ chạy bằng lời nhắc giả trước phản biện. [D22](../../decisions.md#d22-cho-phép-phép-kiểm-chẩn-đoán-văn-bản-đầu-tiên-của-s1), [đề xuất S1 đã duyệt phạm vi](../../topics/design-space/designs/S1-feasibility-validation.md).

## 1. Chọn cặp theo cấu trúc

**Quy tắc ghi trước khi có ID ca được chọn.** Trong mỗi khối `vai` và `tham-chieu`, giữ các cặp đủ hai vế. Cặp đủ điều kiện khi đúng một vế có bộ `required_source_ablation_ids` gồm ba ID quan sát phân biệt, gồm cả quan sát mà cặp thay đổi. Theo hợp đồng EXP-006, ba nguồn này giữ ba vai trò cấu trúc: yêu cầu, bản nối phạm vi, bản có giá trị hoặc thẩm quyền quyết định. Quan sát thay đổi phải đến đúng mốc đối sánh, và hai nguồn còn lại phải đến trước đó. Đối chiếu hai vế có cùng mốc, nguồn, loại và thứ tự, chỉ đổi một quan sát, với cùng đa tập từ trong quan sát đổi. Trong mỗi khối chọn `pair.id` nhỏ nhất theo thứ tự từ điển. Nếu một khối không có cặp đạt, báo lại và chốt tiêu chí mới trước khi chạy. Chỉ dùng nhãn cấu trúc EXP-006 đã công bố để chọn, không đọc kết quả cũ của model hay khóa chấm EXP-007.

Truy vấn cấu trúc đầu tiên hiểu `multi_artifact` chỉ đánh dấu một vế, nên trả rỗng. Cờ có thể đúng ở cả hai vế, còn danh sách phép bỏ nguồn chỉ điền ở vế được kiểm. Đã sửa cách đọc cờ sang điều kiện trên danh sách có ba ID, giữ nguyên điều kiện tới sớm và thứ tự chọn. Khi sửa chỉ đọc mã cặp, mốc và cấu trúc, chưa xuất ID ca.

| Khối | Cặp đã chọn | Hai ID ca, theo thứ tự từ điển | Mốc đối sánh và cấu trúc |
|---|---|---|---|
| Vai | `vai-p2` | `E6-5f4ba4ae1ea0`, `E6-b5e7ddba1016` | Mốc 3. Chỉ O06 đổi cách ghép. Phép bỏ nguồn đã khai báo cần O01 (mốc 1), O03 (mốc 2), O06 (mốc 3). |
| Tham chiếu | `tham-chieu-p2` | `E6-53cf9a323745`, `E6-9310590e537b` | Mốc 3. Chỉ O06 đổi cách ghép. Phép bỏ nguồn đã khai báo cần O01 (mốc 1), O03 (mốc 2), O06 (mốc 3). |

Mỗi khối có hai cặp đạt (`p2`, `p4`). Lấy cả ba mốc của cả bốn ca, 12 tiền tố. Trong kiểm tra đa tập từ, dùng chuỗi chữ và số Unicode, phân biệt hoa thường, bỏ dấu câu và khoảng cách giữa từ. Không chọn ca bằng nhãn quyết định, điểm cũ, phản hồi model hay kết quả chạy thử. Tiêu chí chọn ưu tiên ca cần nối nguồn và tạo một mốc đối sánh muộn. Nó chưa bảo đảm ca khó đối với 4B. [Hợp đồng EXP-006](../../../experiments/fixtures/exp006/development/README.md), [hướng dẫn nhãn cấu trúc](../../../experiments/fixtures/exp006/development/labeling.md).

Mỗi cặp có tiền tố hai vế trùng từng byte ở mốc 1 và lại trùng ở mốc 2. Do đó 12 ô báo cáo chỉ có **8 đầu vào khác nhau mỗi nhánh**, với hai đối sánh phân biệt ở mốc 3. Tám ô mốc 1–2 đều được gán `insufficient` trong bộ gốc. Bộ luôn trả `insufficient` có thể đúng 8/12 trạng thái dù không giải được cặp nào. Vẫn gọi riêng các lượt trùng để kiểm tính lặp lại và báo khác biệt nếu có.

**Khóa dữ liệu.** Cả ba tệp phát triển ở commit `e1ed238` (cây thư mục fixture `97184d1b`), cũng là bản đã đọc trên `g3m`. Tệp ca cung cấp tiền tố cho cả ba nhánh. Tệp quan hệ chỉ cấp đầu vào cho G. Metadata ghép và chọn ở phía điều phối. Chỉ truy cập tập phát triển. Không mở tập giữ lại hoặc khóa chấm mù EXP-007 trong lượt lập kế hoạch.

| Tệp | SHA-256 |
|---|---|
| `cases.jsonl` | `f26d1f6fd091f7c8dceffc5f8c0dc28ad1e87fdb840e223f367b859908ffdee0` |
| `labels.jsonl` | `d99911bec6ebc81bb7ac8bc2d67c0736606f8129fcabc4bb1197b5d36565fea2` |
| `relations.jsonl` | `f5451ef6664a2043672e5018665dd0e725ce5b9f7de48ead760a972ba2f6a694` |

## 2. Ba nhánh và điều kiện tương ứng

Dùng `Prefix.from_case` của EXP-006 để lấy quan sát khả dụng đến đúng mốc. Mỗi nhánh thấy cùng tiền tố có thứ tự, chỉ gồm `id`, `source_id` và `text`. Mốc dùng để cắt đầu vào và nối kết quả ở phía chạy. Model tự tìm yêu cầu đích. Không đưa mã ca, cặp, khối, lớp, hạn, số mốc, tập nhãn, mốc tương lai, lịch sử kết quả, truy vấn riêng theo ca hoặc danh sách giá trị/quan hệ ứng viên. ID nguồn phát chỉ định danh nơi phát trong ca hư cấu. Không suy hai nguồn phát khác nhau là hai bên kiểm soát độc lập.

| Nhánh | Chuẩn bị đầu vào | Suy luận và đầu ra |
|---|---|---|
| **Tự tạo (S)** | Gọi 4B với tiền tố và lược đồ chung trong `adapter.CANDIDATE_SCHEMA`. Model tự đề xuất cạnh, đầu mút, phạm vi, vị trí và nguồn. Mảng cạnh có thể rỗng, với phần chưa xác định ghi riêng. Dùng bộ nối kiểm cấu trúc và giữ vết. | Gọi cùng 4B lần nữa để **lập luận và viết kết quả**, với tiền tố và đồ thị ứng viên. Đây là bước hạ lưu, không phải một phép xác nhận độc lập. Đo độ khớp giữa quyết định cuối và cạnh đã qua bộ nối theo §4. |
| **Cấp chuẩn đúng mốc (G)** | Chọn đồ thị chuẩn tại chính mốc đó trong `relations.jsonl`, kiểm mọi ID neo và căn cứ đều trong tiền tố. Dùng cùng bộ nối, giữ hướng, kiểu, nguồn, phạm vi và sự bất định có trong bản chuẩn. Không cấp trạng thái, kết luận, mệnh đề, lý do hay nhãn chấm. | Dùng đúng bước hạ lưu của S, thay nguồn đồ thị. G là can thiệp vào kết quả trung gian. Nếu đồ thị hoặc bộ nối mất ngữ cảnh, G có thể kém nhánh đọc trực tiếp. |
| **Đọc thẳng (D)** | Đưa toàn bộ cùng tiền tố, không có đồ thị trung gian, neo cấp sẵn hay truy vấn theo ca. | Một lượt gọi cùng 4B để tìm vai, dẫn chứng và lập luận thẳng ra cùng đầu ra cuối. |

**Yêu cầu chung của bước cuối.** Dùng cùng chỉ dẫn về vai tự khai và vai được nguồn có thẩm quyền nêu cho S, G, D. Từ tiền tố xác định yêu cầu, vai, phạm vi và cụm dẫn. Xét dữ kiện làm yếu kết luận, giữ cách hiểu còn mở. `review` nghĩa là có sai lệch cụ thể cần kiểm tra. `clear` nghĩa là giá trị hoặc vai được yêu cầu khớp phạm vi theo nguồn có thẩm quyền. Trong ca vai, danh tính còn tự khai phải ghi vào `unresolved` dù phạm vi đã khớp. `clear` vì vậy chỉ giải tỏa sai lệch phạm vi, chưa xác minh người dùng thực sự giữ vật chỉ vai. `insufficient` khi chưa đủ căn cứ quyết phạm vi. [Hướng dẫn EXP-006](../../../experiments/fixtures/exp006/development/labeling.md).

**Lược đồ cuối chung, JSON.** Thứ tự sinh là `support`, `counterevidence`, `reasoning`, `unresolved`, rồi `state`, `target_id`, `claim`, `user_message`, `requested_value`, `graph_note`. Cả ba ghi căn cứ và đường nối trước khi chốt trạng thái. Hai danh sách trích dùng `{observation_id, quote}` với chữ nguyên văn. `target_id` và `requested_value` có thể `null` khi chưa rõ. `claim` và `user_message` là chuỗi hoặc `null`. Chỉ `graph_note` ghi việc dùng đồ thị hay đọc trực tiếp ngoài cạnh. Trường này là `null` ở D, nằm ngoài gói chấm. [Mẫu lời nhắc và lược đồ](../../../experiments/exp007/protocol.py).

**Cấu hình đăng ký.** Cùng Qwen3-4B Q4_K_M, CUDA `llama.cpp` đã ghim, context 4.096, một yêu cầu tại một thời điểm, seed 513, nhiệt độ 0, tắt thinking và prompt cache. Trên mỗi tiền tố, ngân sách tối đa **6.144 token đầu vào cộng dồn, 1.280 token sinh, 60 giây từ dựng yêu cầu đến đóng kết quả**, áp cùng cho ba nhánh. Trong S, phân tối đa 768 token sinh cho trích, 512 token cho bước cuối. G dùng cùng bước cuối 512 token. D có một lượt và được phép dùng cả 1.280 token. Context 4.096 là ràng buộc riêng của mỗi lượt, kể cả với D. D có thể dùng ít công hơn. G được cấp dữ kiện trung gian nên thời gian của nó không so như một hệ tự tạo. Ghi ngân sách thực dùng và chỗ chạm trần. Không cắt tiền tố để làm vừa ngữ cảnh. Lượt không vừa hoặc quá hạn được ghi riêng. Các mức này giới hạn một lượt chẩn đoán, không làm ngưỡng chọn kiến trúc.

Dùng cùng mẫu lời nhắc cuối cho S/G, chỉ thay đồ thị. D dùng cùng chỉ dẫn quyết định và lược đồ, bỏ trường đồ thị. Không thêm ví dụ lấy từ ca được chọn. Không mở phiên hội thoại giữa các lượt. Lặp qua 12 tiền tố theo thứ tự cố định ID rồi mốc. Xoay thứ tự S–G–D, G–D–S, D–S–G qua các tiền tố để giảm ảnh hưởng thứ tự. Không đổi prompt, seed hay mức cắt theo đầu ra. Không chạy lại lỗi đầu ra để lấy đáp án khác. Nếu lỗi hạ tầng chặn lô, giữ phần đã ghi, tách lỗi hạ tầng và báo Reviewer trước khi tiếp tục cùng đăng ký.

## 3. Bộ nối và phép kiểm hợp lệ trước suy luận

Bộ nối [`experiments/exp007/adapter.py`](../../../experiments/exp007/adapter.py) dùng `Prefix` và phép chiếu của EXP-006. Kiểm trường, kiểu và vị từ quan hệ, ID đầu mút kiểu quan sát, tập nguồn, neo và các mục chưa phân giải. Chuẩn hóa NFC và khoảng trắng. Không sửa nội dung, không điền cạnh đã thiếu, không gọi `Candidates.generate` và không loại cạnh theo nhãn. Tên kiểu và vị từ trong lược đồ là loại quan hệ đã biết. Giá trị, ID, phạm vi và số cạnh do bộ đọc tự đưa ra. Trường `role_status` theo lược đồ cũ ghi điều bản ghi **đề xuất** về vai, kể cả giá trị `verified`. Qua bộ nối chỉ xác lập đúng cấu trúc và nằm trong tiền tố.

Đồ thị đã chuẩn hóa của S/G là dạng từng mốc của `relations.jsonl`. Giữ đồ thị đầu vào và vết chiếu của `adapt_gold` vào `Relations` để định vị mất thông tin. Bước cuối đọc đồ thị đã chuẩn hóa, không nhận trạng thái hay câu khuôn của RC.

**Xử lý mục hỏng.** Nếu đối tượng trích S đọc được, loại riêng từng cạnh hoặc mục chưa xác định sai định dạng, neo, tập nguồn hay loại–vị từ. Ghi vị trí và lý do, giữ nguyên phản hồi thô, chuyển các cạnh còn lại sang bước cuối, kể cả khi danh sách sau lọc rỗng. Đối tượng trích hoàn toàn không đọc được hoặc bị cắt ngân sách thì không có đồ thị để chuyển. G kiểm nghiêm đồ thị cấp sẵn trước lô. Ở bước cuối, loại từng trích dẫn hỏng và ghi lý do. Chấm `state` và `target_id` hợp lệ riêng, đồng thời vẫn tính lỗi dẫn chứng vào tiêu chí căn cứ. Một trạng thái lỗi hoặc thiếu khác với `insufficient` mà model chủ động trả. [Lọc ở bộ nối](../../../experiments/exp007/adapter.py), [lọc bước cuối](../../../experiments/exp007/protocol.py).

**Mã điều phối đã ghim.** SHA-256 của `run.py` là `523122240330c5ddca9426ff4f7efe7483b8de02fec1d3ff76cf0d47ff0c421e`. Danh sách ghim bao gồm giao thức, bộ nối và phần tái dùng từ EXP-006. Lệnh kiểm tĩnh `python3 -B -m experiments.exp007.run --preflight <đường-dẫn-mới>` xác nhận 12 ô, 8 đầu vào khác nhau mỗi nhánh, hàm băm, trường đầu vào, tiền tố khớp giữa nhánh và mọi nguồn G đã khả dụng đúng mốc. Log kèm bản đăng ký ghi **0 lượt gọi model**. Máy chạy kiểm lại phép chiếu trên yêu cầu thực của S sau khi sinh cạnh. [Mã điều phối](../../../experiments/exp007/run.py), [danh sách SHA-256](../../../experiments/exp007/code.sha256), [log kiểm tĩnh](preflight-static.json).

**Điều kiện chạy sau phản biện.** Chỉ sau khi Reviewer duyệt mã đã ghim và Researcher đã niêm khóa, dùng `--run --review-ref <tham-chiếu-duyệt>` trong namespace chỉ có loopback. Server cục bộ đếm bằng `/tokenize` trước lô, không sinh gì ở bước này. Ghi số token prompt S-trích, G, D, S-cuối với đồ thị rỗng và JSON đồ thị chuẩn từng mốc. Đánh dấu nếu kích thước đồ thị chuẩn chạm hoặc vượt ngân sách 768 token của S-trích. S-cuối dùng đồ thị thực sẽ được kiểm lại trước khi gọi. Nếu prompt cố định không vừa context hoặc tiền tố ghép sai, dừng trước khi sinh. Không tự nới hạn hoặc cắt tiền tố. Giữ tệp log riêng của kiểm tĩnh và đếm token, cùng kết quả thô, gói chấm và bảng ánh xạ mã mù. Không dùng Jev hay dịch vụ ngoài.

## 4. Chấm mù và báo lỗi

**Khóa chuẩn (B9).** Researcher lập từ tiền tố từng mốc, dùng đúng phép chiếu `id`, `source_id`, `text` như model. Trước khi niêm khóa, không mở `labels.jsonl`, `relations.jsonl`, trường `pair` hoặc kết quả EXP-006 của bốn ca. Kế hoạch EXP-006 giao Researcher biên soạn ca và hướng dẫn nhãn, nên sự tham gia trước đây được ghi là hạn chế của tính độc lập với dữ liệu. Khóa ghi những cách hiểu hợp lệ và lý do khi chưa đủ. So bất đồng với nhãn cũ sau khi khóa điểm, ghi riêng lý do và nguồn, không tự thay khóa bằng nhãn cũ. Người chạy chưa mở khóa chấm. [Phân vai EXP-006](../EXP-006-relation-extraction/plan.md).

**Gói chấm (B8).** Dùng mã mù không theo thứ tự sinh, trộn thứ tự bằng nguồn ngẫu nhiên của hệ điều hành độc lập với seed sinh, và giữ ánh xạ nhánh ở riêng. Gói chỉ có tiền tố và kết quả cuối đã bỏ `graph_note`, với output null cho lượt quá hạn dù log thô giữ được đáp án. Không kèm đồ thị, vết trung gian, lỗi chi tiết hay số lượt gọi. Người chấm ghi dự đoán S/G/D hoặc «không đoán được» trước khi mở ánh xạ. Báo số đoán đúng trên số đã đoán và số bỏ qua để nhận biết dấu hiệu lộ nhánh.

**Đạt một cặp (B4–B7).** Tại mốc 3, nhánh phải trả `review` cho vế sai lệch và `clear` đối với vế khớp phạm vi theo khóa đã niêm, giữ bất định về danh tính theo §2. Cả hai cần đúng đích, giải đúng đối tượng/phạm vi qua **O03** và gắn đúng giá trị hoặc vai được phép ở **O06**. Chấm đường nối từ yêu cầu ở O01, cụm dẫn và ngữ nghĩa, phản chứng có ảnh hưởng và độ mạnh nội dung truyền đạt. Cả bốn ô mốc 1–2 trong cặp phải giữ `insufficient`, không chốt sớm. Câu đúng trạng thái nhờ chọn vế đầu của O06, hoặc chỉ nhắc ID O03 mà không giải được phạm vi, không tính đạt cặp.

**Báo riêng mốc 3 (B6).** Cho mỗi nhánh, ghi bốn đầu ra mốc 3, phân biệt đúng trạng thái, đúng căn cứ/đường nối và số cặp đạt trên hai cặp. Báo mốc 1–2 ở bảng khác, gồm kết luận sớm, khác biệt giữa đầu vào trùng và thiếu căn cứ đúng. Không gộp độ đúng 12 ô thành một điểm hiệu năng. Đầu vào trùng và các tiền tố trong cùng ca có phụ thuộc.

- **Tín hiệu trần và lối tắt.** Reviewer tìm thấy cả 48 ca có cặp của tập phát triển đặt phạm vi đích ở vế đầu của quan sát đổi. Hai cặp này cũng đặt nó trước trong O03. Quy tắc chọn vế đầu O06 có thể đúng cả bốn trạng thái mốc 3 dù bỏ qua bước nối. Nếu chỉ đúng trạng thái, báo khả năng lối tắt. Nếu cả S, G, D đạt theo tiêu chí đường nối ở cả hai cặp, báo ca có ít khả năng phân biệt. Kể cả khi có lời giải đúng, chưa xác lập model thực sự cần dùng O03 để ra kết quả. Giữ nguyên O03/O06 và không tạo ca đảo thứ tự trong D22.
- **Tín hiệu sàn và lý do dừng (B10).** Mỗi lượt sinh lưu `stop_type`/cờ `truncated` thô, lý do chuẩn hóa, context, token vào/ra và thời gian. Tách hết context, chạm đầu vào, hết token sinh và quá hạn khỏi JSON hỏng sau khi server dừng thông thường. Ghi riêng lỗi ghép loại–vị từ, ID ngoài tiền tố, đồ thị rỗng ở mốc 3 khi G/D còn hợp lệ, lỗi phép chiếu và lập luận sai dù cạnh đúng. Với grammar, JSON cắt cụt là dấu hiệu giới hạn ngân sách. Bốn ca chưa đủ để quy lỗi cho phương pháp thay vì cách đặt bài, độ dài hoặc model.
- **Đếm độ khớp đồ thị.** Với từng đầu ra hợp lệ của S/G, ghi số ID `support` hợp lệ và duy nhất có trong `source_ids` của cạnh trên tổng số ID `support` hợp lệ. Ghi cờ đích khớp cạnh yêu cầu và cờ cặp đích–giá trị khớp cạnh `requests_value` sau chuẩn hóa. Báo số khớp và mẫu số có thể xét theo nhánh, riêng mốc 3, với giá trị thiếu ghi riêng. Độ khớp là dấu hiệu hình thức. Cùng tiền tố có thể cho cùng đáp án mà model không cần cạnh. Không dùng lời tự thuật trong `graph_note` để chấm.
- **Chấm cạnh sau niêm điểm cuối.** Researcher và Reviewer đối chiếu riêng S với `relations.jsonl` đúng mốc, theo loại, hướng, hai đầu mút, tập nguồn, trạng thái vai và quy tắc chấp nhận cách viết lại của EXP-006. Ghi cạnh đúng, sót hoặc thừa, chỗ người chấm bất đồng và lỗi phép chiếu. Chỉ phân tích sau khi niêm điểm cuối. Tập vị từ được dựng cùng EXP-006, có lợi cho S trên chính các ca này. Ở mốc 3, đồ thị chuẩn cấp cho G đã chứa gần đủ chuỗi để tra. G đạt chỉ cho biết phần sau dùng được đầu vào thuận lợi đó. [Quy tắc gán cạnh](../../../experiments/fixtures/exp006/development/labeling.md).

Cả hai cặp thuộc tập phát triển. Chấm mù bảo vệ việc so đầu ra của lượt này. Chưa đo khái quát hóa, người dùng thật hay ưu thế chung của S1.

## 5. Tài nguyên và kiểm bộ chạy

Mọi nhánh chạy tuần tự, dùng một GPU, cùng lần nạp nếu bộ chạy liên tục. Ghi số lần gọi dự kiến/thực, tổng và phân bố token vào/ra, thời gian CPU của dựng tiền tố, nối, kiểm và đóng gói, thời gian chờ và sinh, thời gian cả đường găng theo tiền tố, và VRAM nền/đỉnh lấy mẫu cho từng cửa sổ nhánh. Ghi riêng nạp model, tokenizer hoặc phép kiểm context nếu gọi và công chuẩn bị quan hệ được cấp. Không chia phần nạp chung cho một nhánh để kết luận nhánh đó chậm hơn. Báo mẫu không đo được, hủy hoặc vượt hạn.

| Nhánh / phần việc | Quy mô khóa và ước lượng |
|---|---|
| S tự tạo | Tối đa 24 lượt sinh. Ước 4–9 phút GPU, gồm trích, lập luận và phần nối/kiểm giữa hai lượt. |
| G cấp chuẩn | Tối đa 12 lượt sinh. Ước 2–5 phút GPU. Ghi cả công đọc đúng mốc và chiếu quan hệ. |
| D đọc thẳng | Tối đa 12 lượt sinh. Ước 2–5 phút GPU. |
| Nạp và ghi số liệu | Dự trù 1–3 phút ngoài phần trên. Cả lô dự kiến **9–22 phút**, tối đa 36 phút cho 36 ô tiền tố–nhánh có giới hạn 60 giây, cộng phần nạp và đóng gói. |
| Chuẩn bị và phân tích kỹ thuật | **5–9 giờ công** cho bộ nối, mẫu prompt, điều phối tối thiểu, đối chiếu vết, đóng gói và đọc lỗi. Không cần xây Harness S1. |
| Chấm mù và phản biện | **2–4 giờ công chấm mù** cho khóa 12 tiền tố và tối đa 36 đầu ra. **1–2 giờ Reviewer** cho kiểm trước và kiểm độc lập sau. Đây là ước lượng, tách khỏi thời gian GPU. |

**Cơ sở ước lượng.** Qwen3-4B ở cấu hình tham chiếu có 4,71 giây/quyết định và đỉnh 3.365 MiB với prompt và số bước khác. Dự trù thời lượng cao hơn vì đồ thị và lời giải có thể dài hơn. Phần GPU chỉ khả thi nếu có chỗ trên CUDA, prompt vừa context và các tệp ghim còn nguyên. Không tải hay chọn thêm model khi lỗi. Phí dịch vụ **0 USD**, dùng CPU/RAM/GPU cục bộ. [Đo tài nguyên trước đây](../EXP-005-minimal-reasoner/log.md#kết-quả-lượt-chọn-r-thứ-hai).

**Kiểm thực tế ngày 2026-12-08, ngoài ba nhánh.** WSL2, RTX 1000 Ada Laptop GPU 6.141 MiB, driver 621.40. `sha256sum -c SHA256SUMS.cuda` báo OK cả 7 mục. SHA-256 trọng số Qwen3-4B Q4_K_M khớp `7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5`. Khởi động `./.local/exp005-probe/build-cuda/bin/llama-server` trong namespace chỉ có loopback với cấu hình dưới đây. Kiểm bằng đúng một lời nhắc giả không chứa nội dung ca: “Trả JSON với trường status có giá trị ok. Đây là lời nhắc giả kiểm bộ chạy.” Dùng ChatML, thinking rỗng, `/completion`, schema một trường `status` có giá trị `ok`, trần 24 token, seed 513, nhiệt độ 0, cache tắt.

```text
--host 127.0.0.1 --port 18905 -ngl 999 -t 12 -tb 12 -c 4096 -np 1
-kvu -b 512 -ub 512 -fa on --cache-ram 0 --no-context-shift

/health ok sau 1,919 s
offloaded 37/37 layers to GPU
/completion 0,278 s, 32 token vào, 10 token ra, {"status":"ok"}
VRAM nền 0 MiB, đỉnh lấy mẫu 3.361 MiB trên 11 mẫu
```

Server đã dừng sau lần kiểm. VRAM lấy mẫu từ `/usr/lib/wsl/lib/nvidia-smi` trên toàn GPU, khoảng chờ giữa mẫu 150 ms ngoài thời gian gọi lệnh. Log server nằm trong tệp tạm tự đóng.

**Thử grammar C++ của hai lược đồ sau phản biện.** Dùng đúng server CUDA, namespace chỉ loopback và một hộp trống hư cấu, không lấy từ EXP-006. Lượt đầu server nạp trong 1,415 giây, nhưng bộ nối từ chối cạnh giả vì tập nguồn hoặc neo không hợp lệ. Lượt thứ hai cấp giá trị giả để kiểm đúng phần grammar và yêu cầu cố ý viết `state` trước. Server vẫn sinh bốn trường căn cứ và suy luận trước `state`. Hai lược đồ đều đi qua bộ kiểm dưới cấu hình chính, gồm đối tượng lồng và giá trị `null`. Lượt này chỉ kiểm sự tương thích của grammar, chưa đo khả năng tự điền đúng quan hệ hay tốc độ trên ca.

```text
CUDA load=1.314s, 37/37 layers
candidate: 2.036s, tokens=446/66, stop=eos, truncated=False
candidate: schema ordering, nested/null values and validator OK
decision: 1.597s, tokens=311/52, stop=eos, truncated=False
decision: schema ordering, nested/null values and validator OK
GPU baseline=0 MiB peak=3361 MiB, samples=32
```

## 6. Kết quả và hướng tiếp theo

Giữ các nhánh quyết định của [đề xuất S1](../../topics/design-space/designs/S1-feasibility-validation.md). Các hướng ở cột phải khác với phần đã được D22 cấp quyền cho lượt đầu.

| Kết quả quan sát được | Hướng tiếp theo |
|---|---|
| G cũng không tạo giải thích đúng | Kiểm nhãn, bộ nối và chuẩn chấm. Nếu lỗi còn ở sinh/cân luận cứ, cân nhắc cấp luận cứ rồi so phép cân và quy tắc trực tiếp theo một đăng ký riêng. Tạm dừng tăng quy mô bộ đọc. |
| G đạt, S hụt | Xem lệch ở cú pháp, chọn nguồn, sai vai và đường suy. Chỉ vị trí căn cứ trước, rồi cấp vai/phạm vi nếu cần, để phân biệt tìm/chú ý với hiểu ngữ nghĩa. Mức hồi phục chỉ định vị điểm nghẽn có khả năng. |
| D đạt, G hụt | Đối chiếu đồ thị cấp chuẩn với đoạn và phạm vi mà D dùng. Kiểm ngữ cảnh bị bỏ, phép nối và gợi ý từ đồ thị gây nhiễu trước khi kết luận phần sau yếu. |
| S đạt, G hụt | So cạnh và đường suy của S với đồ thị G. Kiểm cạnh hợp lệ do S bổ sung, chỗ model quay về tiền tố và sai khác ở bộ nối hoặc cú pháp. Chưa suy S thường tốt hơn quan hệ chuẩn. |
| S/G đạt hoặc D cũng đạt | Nếu D cũng đạt, hai cặp chưa cho lý do tăng tầng trung gian để cải thiện đầu ra. Nếu S/G đạt còn D hụt, xem đúng chỗ đường nối hoặc căn cứ tạo khác biệt trước khi cân nhắc ca khó hơn. |
| Vết dùng tương lai, sai phiên bản hay ngoài quyền | Coi phép so bị hỏng. Sửa cắt tiền tố, phát lại hoặc lọc quyền trước khi diễn giải Intelligence. Nếu phép đọc đúng nhưng được gọi quá muộn, xét ưu tiên Harness. |

**Đăng ký và giới hạn mở rộng.** Chỉ chạy ba nhánh trên 12 tiền tố sau khi Reviewer duyệt kế hoạch, mã/mẫu prompt đã ghim và khóa chấm được lập mù. Nhánh chỉ vị trí căn cứ và nhánh cấp vai chỉ được mở nếu đã được đăng ký trước và nằm trong kế hoạch qua phản biện có phạm vi phù hợp. Bản đăng ký này chưa mở chúng. Giữ cả kết quả xấu, lỗi và câu trả lời hợp lệ nhưng không phân biệt được. Mọi phân tích mới nảy sinh sau khi xem đầu ra ghi là **thăm dò**, tách khỏi phép kiểm đã đăng ký. [Quy trình D18](../../decisions.md#d18-quy-trình-và-nguyên-tắc-chọn-thực-nghiệm).
