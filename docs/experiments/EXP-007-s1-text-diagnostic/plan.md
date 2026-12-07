# EXP-007 — Chẩn đoán cách tạo và dùng quan hệ từ văn bản trong S1

**Trạng thái.** Bản kế hoạch và đăng ký trình Reviewer. D22 (`e2adda6`) cấp quyền cho phép kiểm chữ trên bốn ca bằng tài nguyên cục bộ, 0 USD phí dịch vụ. Chỉ kiểm bộ chạy bằng lời nhắc giả trước phản biện. [D22](../../decisions.md#d22-cho-phép-phép-kiểm-chẩn-đoán-văn-bản-đầu-tiên-của-s1), [đề xuất S1 đã duyệt phạm vi](../../topics/design-space/designs/S1-feasibility-validation.md).

## 1. Chọn cặp theo cấu trúc

**Quy tắc ghi trước khi có ID ca được chọn.** Trong mỗi khối `vai` và `tham-chieu`, giữ các cặp đủ hai vế. Cặp đủ điều kiện khi đúng một vế có bộ `required_source_ablation_ids` gồm ba ID quan sát phân biệt, gồm cả quan sát mà cặp thay đổi. Theo hợp đồng EXP-006, ba nguồn này giữ ba vai trò cấu trúc: yêu cầu, bản nối phạm vi, bản có giá trị hoặc thẩm quyền quyết định. Quan sát thay đổi phải đến đúng mốc đối sánh, và hai nguồn còn lại phải đến trước đó. Đối chiếu hai vế có cùng mốc, nguồn, loại và thứ tự, chỉ đổi một quan sát, với cùng đa tập từ trong quan sát đổi. Trong mỗi khối chọn `pair.id` nhỏ nhất theo thứ tự từ điển. Nếu một khối không có cặp đạt, báo lại và chốt tiêu chí mới trước khi chạy. Chỉ dùng nhãn cấu trúc EXP-006 đã công bố để chọn, không đọc kết quả cũ của model hay khóa chấm EXP-007.

Truy vấn cấu trúc đầu tiên hiểu `multi_artifact` chỉ đánh dấu một vế, nên trả rỗng. Cờ có thể đúng ở cả hai vế, còn danh sách phép bỏ nguồn chỉ điền ở vế được kiểm. Đã sửa cách đọc cờ sang điều kiện trên danh sách có ba ID, giữ nguyên điều kiện tới sớm và thứ tự chọn. Khi sửa chỉ đọc mã cặp, mốc và cấu trúc, chưa xuất ID ca.

| Khối | Cặp đã chọn | Hai ID ca, theo thứ tự từ điển | Mốc đối sánh và cấu trúc |
|---|---|---|---|
| Vai | `vai-p2` | `E6-5f4ba4ae1ea0`, `E6-b5e7ddba1016` | Mốc 3. Chỉ O06 đổi cách ghép. Phép bỏ nguồn đã khai báo cần O01 (mốc 1), O03 (mốc 2), O06 (mốc 3). |
| Tham chiếu | `tham-chieu-p2` | `E6-53cf9a323745`, `E6-9310590e537b` | Mốc 3. Chỉ O06 đổi cách ghép. Phép bỏ nguồn đã khai báo cần O01 (mốc 1), O03 (mốc 2), O06 (mốc 3). |

Mỗi khối có hai cặp đạt (`p2`, `p4`). Lấy cả ba mốc của cả bốn ca, 12 tiền tố. Trong kiểm tra đa tập từ, dùng chuỗi chữ và số Unicode, phân biệt hoa thường, bỏ dấu câu và khoảng cách giữa từ. Không chọn ca bằng nhãn quyết định, điểm cũ, phản hồi model hay kết quả chạy thử. Tiêu chí chọn ưu tiên ca cần nối nguồn và tạo một mốc đối sánh muộn. Nó chưa bảo đảm ca khó đối với 4B. [Hợp đồng EXP-006](../../../experiments/fixtures/exp006/development/README.md), [hướng dẫn nhãn cấu trúc](../../../experiments/fixtures/exp006/development/labeling.md).

**Khóa dữ liệu.** Cả ba tệp phát triển ở cây `e1ed238`, cũng là bản đã đọc trên `g3m`. Tệp ca cung cấp tiền tố cho cả ba nhánh. Tệp quan hệ chỉ cấp đầu vào cho G. Metadata ghép và chọn ở phía điều phối. Chỉ truy cập tập phát triển. Không mở tập giữ lại hoặc khóa chấm mù EXP-007 trong lượt lập kế hoạch.

| Tệp | SHA-256 |
|---|---|
| `cases.jsonl` | `f26d1f6fd091f7c8dceffc5f8c0dc28ad1e87fdb840e223f367b859908ffdee0` |
| `labels.jsonl` | `d99911bec6ebc81bb7ac8bc2d67c0736606f8129fcabc4bb1197b5d36565fea2` |
| `relations.jsonl` | `f5451ef6664a2043672e5018665dd0e725ce5b9f7de48ead760a972ba2f6a694` |

## 2. Ba nhánh và điều kiện tương ứng

Dùng `Prefix.from_case` của EXP-006 để lấy quan sát khả dụng đến đúng mốc. Mỗi nhánh thấy cùng tiền tố có thứ tự, chỉ gồm `id`, `source_id` và `text`. Mốc dùng để cắt đầu vào và nối kết quả ở phía chạy. Model tự tìm yêu cầu đích. Không đưa mã ca, cặp, khối, lớp, hạn, số mốc, tập nhãn, mốc tương lai, lịch sử kết quả, truy vấn riêng theo ca hoặc danh sách giá trị/quan hệ ứng viên. ID nguồn phát chỉ định danh nơi phát trong ca hư cấu. Không suy hai nguồn phát khác nhau là hai bên kiểm soát độc lập.

| Nhánh | Chuẩn bị đầu vào | Suy luận và đầu ra |
|---|---|---|
| **Tự tạo (S)** | Gọi 4B với tiền tố và lược đồ chung trong `adapter.CANDIDATE_SCHEMA`. Model tự đề xuất cạnh, đầu mút, phạm vi, vị trí và nguồn. Mảng cạnh có thể rỗng, với phần chưa xác định ghi riêng. Dùng bộ nối kiểm cấu trúc và giữ vết. | Gọi cùng 4B lần nữa để **lập luận và viết kết quả**, với tiền tố và đồ thị ứng viên. Đây là bước hạ lưu, không phải một phép xác nhận độc lập. Nếu giải trực tiếp từ tiền tố vì cạnh thiếu hoặc sai, ghi riêng việc phục hồi đó khi chấm. |
| **Cấp chuẩn đúng mốc (G)** | Chọn đồ thị chuẩn tại chính mốc đó trong `relations.jsonl`, kiểm mọi ID neo và căn cứ đều trong tiền tố. Dùng cùng bộ nối, giữ hướng, kiểu, nguồn, phạm vi và sự bất định có trong bản chuẩn. Không cấp trạng thái, kết luận, mệnh đề, lý do hay nhãn chấm. | Dùng đúng bước hạ lưu của S, thay nguồn đồ thị. G là can thiệp vào kết quả trung gian. Nếu đồ thị hoặc bộ nối mất ngữ cảnh, G có thể kém nhánh đọc trực tiếp. |
| **Đọc thẳng (D)** | Đưa toàn bộ cùng tiền tố, không có đồ thị trung gian, neo cấp sẵn hay truy vấn theo ca. | Một lượt gọi cùng 4B để tìm vai, dẫn chứng và lập luận thẳng ra cùng đầu ra cuối. |

**Yêu cầu chung của bước cuối.** Từ những gì quan sát được, xác định yêu cầu, vai và phạm vi. Xét dữ kiện làm yếu kết luận, giữ cách hiểu còn mở. Dẫn nguyên văn cụm làm căn cứ và giải thích bước nối, kể cả đầu mút đã thấy nhưng còn chưa xác định. Cho phép `review` (có sai lệch cụ thể cần kiểm tra), `clear` (đủ căn cứ giải tỏa sai lệch đang xét) hoặc `insufficient` (chưa đủ), theo [hướng dẫn EXP-006](../../../experiments/fixtures/exp006/development/labeling.md). Chữ `clear` chỉ áp cho yêu cầu đang xét. Khi có đồ thị, xem nó như gợi ý có thể thiếu hoặc sai, đối chiếu với tiền tố và chỉ ra nếu bước suy phải dùng trực tiếp một quan sát chưa được cạnh nào giữ.

**Lược đồ cuối chung, JSON.** `state` nhận một trong ba trạng thái trên. `target_id` là ID quan sát yêu cầu hoặc `null`. `claim` và `user_message` là chuỗi hoặc `null`. `support` và `counterevidence` là hai danh sách mục `{observation_id, quote}` với cụm dẫn trùng nguyên văn quan sát nói tới. `reasoning` giải thích gắn vai, phạm vi và đường suy. `unresolved` là danh sách chuỗi ghi phần còn mở. Cấm trường thừa. Không bắt buộc đưa một lời khuyên khi tiền tố chưa đủ. Đầu ra hỏng, vắng, trích không có trong văn bản hoặc dùng ID ngoài tiền tố giữ nguyên trong sổ lỗi. Không tự đổi thành một quyết định `insufficient` hợp lệ. [Mẫu lời nhắc, lược đồ và kiểm đầu ra](../../../experiments/exp007/protocol.py).

**Cấu hình đăng ký.** Cùng Qwen3-4B Q4_K_M, CUDA `llama.cpp` đã ghim, context 4.096, một yêu cầu tại một thời điểm, seed 513, nhiệt độ 0, tắt thinking và prompt cache. Trên mỗi tiền tố, ngân sách tối đa **6.144 token đầu vào cộng dồn, 1.280 token sinh, 60 giây từ dựng yêu cầu đến đóng kết quả**, áp cùng cho ba nhánh. Trong S, phân tối đa 768 token sinh cho trích, 512 token cho bước cuối. G dùng cùng bước cuối 512 token. D có một lượt và được phép dùng cả 1.280 token. Context 4.096 là ràng buộc riêng của mỗi lượt, kể cả với D. D có thể dùng ít công hơn. G được cấp dữ kiện trung gian nên thời gian của nó không so như một hệ tự tạo. Ghi ngân sách thực dùng và chỗ chạm trần. Không cắt tiền tố để làm vừa ngữ cảnh. Lượt không vừa hoặc quá hạn được ghi riêng. Các mức này giới hạn một lượt chẩn đoán, không làm ngưỡng chọn kiến trúc.

Dùng cùng mẫu lời nhắc cuối cho S/G, chỉ thay đồ thị. D dùng cùng chỉ dẫn quyết định và lược đồ, bỏ trường đồ thị. Không thêm ví dụ lấy từ ca được chọn. Không mở phiên hội thoại giữa các lượt. Lặp qua 12 tiền tố theo thứ tự cố định ID rồi mốc. Xoay thứ tự S–G–D, G–D–S, D–S–G qua các tiền tố để giảm ảnh hưởng thứ tự. Không đổi prompt, seed hay mức cắt theo đầu ra. Không chạy lại lỗi đầu ra để lấy đáp án khác. Nếu lỗi hạ tầng chặn lô, giữ phần đã ghi, tách lỗi hạ tầng và báo Reviewer trước khi tiếp tục cùng đăng ký.

## 3. Bộ nối và phép kiểm hợp lệ trước suy luận

Bộ nối [`experiments/exp007/adapter.py`](../../../experiments/exp007/adapter.py) dùng `Prefix` và phép chiếu của EXP-006. Kiểm trường, kiểu và vị từ quan hệ, ID đầu mút kiểu quan sát, tập nguồn, neo và các mục chưa phân giải. Chuẩn hóa NFC và khoảng trắng. Không sửa nội dung, không điền cạnh đã thiếu, không gọi `Candidates.generate` và không loại cạnh theo nhãn. Tên kiểu và vị từ trong lược đồ là loại quan hệ đã biết. Giá trị, ID, phạm vi và số cạnh do bộ đọc tự đưa ra. Trường `role_status` theo lược đồ cũ ghi điều bản ghi **đề xuất** về vai, kể cả giá trị `verified`. Qua bộ nối chỉ xác lập đúng cấu trúc và nằm trong tiền tố.

Đồ thị đã chuẩn hóa của S/G là dạng từng mốc của `relations.jsonl`. Giữ cả đồ thị đầu vào và kết quả chiếu bằng `adapt_gold` vào `Relations` với vết cầu nối để định vị mất thông tin. Bước cuối đọc đồ thị đã chuẩn hóa, không nhận trạng thái hay câu khuôn của RC. Kết quả chiếu cũ chỉ dùng để chẩn đoán và có thể làm mất vai, cạnh hoặc phụ thuộc. Kiểm lỗi của phép chiếu riêng với lỗi của model. Nhánh S hỏng đầu vào cấu trúc dừng trước lần lập luận. Nhánh G thiếu điều kiện căn cứ dừng và lưu lỗi bộ nối/dữ liệu. Đối chứng D vẫn có kết quả riêng.

**Điều kiện chạy sau phản biện.** Ghim SHA của mã điều phối, mẫu prompt và lược đồ trước khi mở lô. Bản này ghi mẫu nguyên văn và lược đồ trong `protocol.py`, với kiểm đơn vị trên các chuỗi dựng trong mã. Phần điều phối lô sẽ chỉ nối các hàm đã đăng ký với server, đo tài nguyên và đóng gói đầu ra. Trước suy luận trên bốn ca, xác nhận đủ 12 đơn vị đầu vào đúng cặp và mốc, đối chiếu hàm băm của dữ liệu, quét thân yêu cầu để xác nhận không có metadata bị cấm, và xác nhận nhánh cấp chuẩn không có ID căn cứ tới sớm hơn nguồn. Tiền tố ba nhánh ở mỗi mốc phải khớp từng byte trước khi gắn trường đồ thị. Nếu hỏng điều kiện này, dừng trước khi sinh kết quả. Không suy luận trên dữ liệu thực, ảnh, âm thanh, T4/T5 hoặc tập giữ lại. Không dùng Jev hay dịch vụ ngoài.

## 4. Chấm mù và báo lỗi

Researcher viết khóa từ bốn ca chỉ bằng tiền tố riêng từng mốc, lưu ngoài kho của người chạy, ghi dấu khóa trước khi thấy đầu ra. Khóa cho phép nhiều tổ hợp đúng và ghi lý do khi chưa đủ để ra kết luận. Người chạy không mở khóa trước khi kết quả cả ba nhánh đã được ghi và khóa. Bộ giao chấm cung cấp văn bản khả dụng và đầu ra chung ở dạng đồng nhất. Đổi sang mã mù, trộn thứ tự, giữ ánh xạ nhánh ở riêng. Tách vết trung gian khỏi gói chấm cuối để số bước hay kiểu vết không làm lộ nhánh. Sau khi khóa điểm cuối mới đối chiếu vết S/G với tiêu chí đã định, có thể mở nhánh để xác định bước lỗi. Reviewer kiểm độc lập cả tuân thủ đăng ký và chẩn đoán kết quả theo D18.

- **Theo từng mốc:** đích và trạng thái đúng, vai và phạm vi đúng, cụm dẫn thực sự hỗ trợ, đường suy qua đúng hiện vật, phản chứng còn hiệu lực, phần chưa xác định và mức mạnh của câu gửi người dùng. Báo riêng trạng thái đúng nhưng lý do sai, nói sớm khi còn thiếu, trích đúng chữ nhưng sai vai, không thấy căn cứ đã có, và im lặng hợp lý.
- **Theo từng cặp:** đối chiếu hai vế ở ba mốc, nhất là mốc 3. Ghi việc đổi kết luận cùng căn cứ đúng sau khi O06 đổi cách ghép, và việc không phân biệt sớm khi tiền tố chưa phân biệt. Kiểm mối nối xuyên O01/O03/O06, thay vì chỉ nhìn câu trả lời cuối.
- **Theo từng bước:** đếm phản hồi lỗi vận chuyển, lỗi JSON/lược đồ, ID không hợp lệ, thiếu/đúng/sai ngữ nghĩa của cạnh, lỗi chiếu, và lỗi lập luận hoặc diễn đạt. Ghi mẫu số số lần dự kiến và số lần thực sự gọi. Tách nhánh G lỗi dù quan hệ cấp đúng khỏi nhánh G lỗi do quan hệ hoặc bộ nối không đủ. Với cạnh đúng nhưng lời giải sai, kiểm lại phép chuyển và cách dùng phản chứng trước khi sửa bộ đọc.
- **Tín hiệu trần:** cả S, G, D đều đổi đúng ở cả hai cặp, dẫn đúng nguồn và xử lý đúng phần chưa đủ ở mốc trước. Khi đó bộ ca quá ít để phân biệt, có thể do quan hệ tường minh. Nếu chỉ đúng trạng thái nhưng sai bước suy thì chưa coi là trần.
- **Tín hiệu sàn:** S thường xuyên hỏng JSON/cấu trúc, chạm trần sinh hoặc trả rỗng/chưa xác định ở các mốc phân định, trong khi G/D còn có đầu ra hợp lệ. Nếu cả ba cùng hỏng cấu trúc, xem bộ chạy, cách đặt bài và lược đồ chung trước. Nếu S tạo cấu trúc được nhưng gắn sai vai hoặc nguồn, đó là lỗi nghĩa hoặc phạm vi, không gộp với sàn lược đồ. Những dấu hiệu này quy cho cấu hình 4B và giao diện đang thử, chưa đủ để loại phương pháp.

Báo hai cặp và 12 tiền tố có phụ thuộc, không kiểm định như 12 quan sát độc lập, không ngoại suy sang tập giữ lại, người dùng thật hay ưu thế chung của S1. Các ca và nhãn cũ từng thuộc tập phát triển. Chấm mù chỉ bảo vệ việc so đầu ra của lượt này.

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

Server đã dừng sau lần kiểm. VRAM lấy mẫu từ `/usr/lib/wsl/lib/nvidia-smi` trên toàn GPU, khoảng chờ giữa mẫu 150 ms ngoài thời gian gọi lệnh. Log thử nằm trong tệp tạm tự đóng, số đo trên là bản ghi của lần kiểm. Lượt này xác nhận bộ chạy CUDA với schema nhỏ. Khả năng tuân theo lược đồ quan hệ, giữ ngữ cảnh và tốc độ thực trên ca còn chưa biết.

## 6. Kết quả và hướng tiếp theo

Giữ các nhánh quyết định của [đề xuất S1](../../topics/design-space/designs/S1-feasibility-validation.md). Các hướng ở cột phải khác với phần đã được D22 cấp quyền cho lượt đầu.

| Kết quả quan sát được | Hướng tiếp theo |
|---|---|
| G cũng không tạo giải thích đúng | Kiểm nhãn, bộ nối và chuẩn chấm. Nếu lỗi còn ở sinh/cân luận cứ, cân nhắc cấp luận cứ rồi so phép cân và quy tắc trực tiếp theo một đăng ký riêng. Tạm dừng tăng quy mô bộ đọc. |
| G đạt, S hụt | Xem lệch ở cú pháp, chọn nguồn, sai vai và đường suy. Chỉ vị trí căn cứ trước, rồi cấp vai/phạm vi nếu cần, để phân biệt tìm/chú ý với hiểu ngữ nghĩa. Mức hồi phục chỉ định vị điểm nghẽn có khả năng. |
| S/G đạt hoặc D cũng đạt | Hai cặp chưa cho lý do tăng tầng trung gian để cải thiện đầu ra. Có thể cân nhắc tiền tố mơ hồ hơn hay nguồn nằm xa ở bước khác khi được phép. |
| Vết dùng tương lai, sai phiên bản hay ngoài quyền | Coi phép so bị hỏng. Sửa cắt tiền tố, phát lại hoặc lọc quyền trước khi diễn giải Intelligence. Nếu phép đọc đúng nhưng được gọi quá muộn, xét ưu tiên Harness. |

**Đăng ký và giới hạn mở rộng.** Chỉ chạy ba nhánh trên 12 tiền tố sau khi Reviewer duyệt kế hoạch, mã/mẫu prompt đã ghim và khóa chấm được lập mù. Nhánh chỉ vị trí căn cứ và nhánh cấp vai chỉ được mở nếu đã được đăng ký trước và nằm trong kế hoạch qua phản biện có phạm vi phù hợp. Bản đăng ký này chưa mở chúng. Giữ cả kết quả xấu, lỗi và câu trả lời hợp lệ nhưng không phân biệt được. Mọi phân tích mới nảy sinh sau khi xem đầu ra ghi là **thăm dò**, tách khỏi phép kiểm đã đăng ký. [Quy trình D18](../../decisions.md#d18-quy-trình-và-nguyên-tắc-chọn-thực-nghiệm).
