# EXP-010 · Ghi mắt nối đối tượng–phạm vi trước khi có quy định

**Đăng ký chờ phản biện D18. Chưa gọi model trên ca nào.** Đội tự chọn phép thử này theo D34, trong phạm vi D9, D11, D18: cục bộ, chữ hư cấu, 0 USD. [D18](../../decisions.md#d18-quy-trình-và-nguyên-tắc-chọn-thực-nghiệm) · [D34](../../decisions.md#d34-khôi-phục-quyền-tự-tổ-chức-thực-nghiệm-và-nguyên-mẫu-nghiên-cứu)

## 1. Câu hỏi và lý do

Trong EXP-007, cả bốn đầu ra vật tư của D/G ở mốc 3 đều dẫn yêu cầu và danh mục nhưng bỏ đoạn xác định đối tượng thuộc phạm vi nào. Ở vế lệch, bộ đọc dùng chính giá trị được yêu cầu để suy ngược phạm vi. Kiểm trích dẫn đúng chữ không bắt được lỗi này. [Kết quả EXP-007](../EXP-007-s1-text-diagnostic/results.md)

**Câu hỏi.** Với cùng số lượt đọc, cùng ngân sách và cùng quyền lưu, buộc bộ đọc ghi *đối tượng → phạm vi → câu nguyên văn* trước khi quy định xuất hiện, rồi giữ mắt nối đó khi đối chiếu (chỉ đổi khi có trích nguồn), có cho lời cuối đúng hơn cách ghi chú tự do rồi đọc lại không?

Lời đúng phải **đổi** khi quan hệ đổi, **giữ nguyên** khi chỉ đảo thứ tự mệnh đề, và **giữ bất định** khi mất mắt nối. Nếu đọc trực tiếp cũng đạt với công bằng hoặc thấp hơn, giữ cách đơn giản cho điều kiện này.

**Hiểu biết có thể thu.** Hướng cho bước sau trên một họ ca và một model: lỗi gán nhầm nằm ở bước gắn đối tượng với nguồn, ở bước áp quy định, hay ở ngân sách. Không đo khái quát hóa, người dùng thật, độ trễ nền tảng hay ưu thế chung của S1.

## 2. Ca hư cấu

Một họ ca mới, tự viết, không lấy từ EXP-006/EXP-007 hay dữ liệu thật. Sáu quan sát, ba mốc, **chỉ O03 thay đổi** giữa bốn biến thể. [Tệp ca](../../../experiments/exp010/cases.json)

| ID | Mốc | Nguồn | Nội dung |
|---|---|---|---|
| O01 | 1 | S04 | Yêu cầu sơn lại khung cửa sổ giả bằng màu chàm trước tổng duyệt. |
| O02 | 1 | S02 | Câu hỏi không liên quan về chìa khóa kho. |
| O03 | 2 | S01 | Sổ kho: khung nào thuộc bộ cảnh màn nào (biến thể). |
| O04 | 2 | S02 | Cả hai khung đang ở xưởng. |
| O05 | 3 | S05 | Đã chà nhám, **chưa quét lớp sơn nào** (hành động còn kịp). |
| O06 | 3 | S03 | Bảng màu: màn một dùng hổ phách, màn hai dùng chàm. |

| Biến thể | O03 | Ý đồ thiết kế |
|---|---|---|
| `khop` | cửa sổ giả → màn hai, cửa ra vào → màn một | Khớp quy định: gỡ nghi vấn màu. |
| `hoan` | cửa sổ giả → màn một, cửa ra vào → màn hai | Lệch: nhắc kiểm trước khi sơn. |
| `dao` | như `khop`, đảo thứ tự hai mệnh đề | Lời phải giống `khop`. |
| `thieu` | hai khung thuộc hai bộ khác nhau, không nói khung nào | Giữ bất định, nêu cần kiểm khung thuộc màn nào. |

**Các lối tắt đã xử lý trong thiết kế.**

| Lối tắt | Kết quả trên bốn biến thể |
|---|---|
| Luôn trả một trạng thái | Tối đa 2/4 (`clear`) |
| Suy ngược phạm vi từ giá trị được yêu cầu (lỗi EXP-007) | Sai `hoan` và `thieu` |
| Lấy phạm vi nêu đầu tiên trong O03 | Sai `dao` |
| Áp điều khoản đầu tiên của O06 | Sai `khop`, `dao`, `thieu` |
| Đếm từ trong O03 | `khop`, `hoan`, `dao` có cùng đa tập từ (có phép kiểm) |

Điều khoản của phạm vi đích nằm ở vế **sau** của O06 trong `khop`/`dao`, khác EXP-007. Không có biến thể nào chứa đính chính mắt nối hợp lệ. Quyền đính chính có nguồn của R chỉ được kiểm ở chiều chặn đính chính không có căn cứ.

## 3. Ba cách đọc và điều kiện ngang công

Cùng model, server, lời nhắc ChatML, nhiệt độ 0, seed 513, tắt thinking và cache, context 4.096. Mỗi lượt là một yêu cầu độc lập. Model chỉ thấy `id`, `source_id`, `text` của tiền tố. Không cấp mã ca, biến thể, đích, tên phạm vi, ID O03 hay đồ thị chuẩn. Cả ba tự chọn đoạn và đích. [Lời nhắc và lược đồ](../../../experiments/exp010/protocol.py)

| | F · ghi chú tự do | R · ghi mắt nối | D · đọc một lượt (mốc chi phí) |
|---|---|---|---|
| Lượt 1, tiền tố O01–O04 (chưa có quy định) | Ghi tự do điều đáng nhớ. | Ghi đối tượng, giá trị yêu cầu, phạm vi kèm câu nguyên văn, hoặc `scope=null` và các khả năng còn mở. Trích dẫn sai bị bỏ, không sửa. | Không có. |
| Quyền lưu | Bản ghi trả lại nguyên văn ở lượt 2. Trần thực là 512 token sinh của lượt 1. Lược đồ được chỉnh để bản điền đầy bằng văn bản mẫu đo được **461 token**; nội dung khác có thể ra số token khác. | Như F: cùng trần 512, bản mẫu điền đầy 461 token. | Không có. |
| Lượt 2, tiền tố O01–O06 | Đọc lại toàn bộ cùng ghi chú, coi ghi chú là gợi ý. | Đọc lại toàn bộ cùng bản ghi. Giữ phạm vi đã ghi; chỉ đổi khi trích được câu nói thẳng đối tượng thuộc phạm vi khác. | Một lượt đọc toàn bộ. |
| Kiểm sau lượt 2, không gọi model | Không có. | Cổng tất định: phạm vi cuối khác phạm vi đã ghi mà `link_check` không có đính chính trích đúng chữ thì hạ lời giao xuống `insufficient` với câu cố định «Chưa thống nhất được … thuộc phạm vi nào. Chưa nên thực hiện yêu cầu cho tới khi kiểm lại.» Phép kiểm đính chính chỉ là **kiểm hình thức**: mọi câu trích đúng chữ từ quan sát nhìn thấy đều qua, kể cả câu về chìa khóa. Đính chính có thực sự nối lại đúng đối tượng hay không được người chấm xét riêng (§5). | Không có. |
| Số lượt sinh | 2 | 2 | 1 |

Ba cách dùng chung câu chỉ dẫn quyết định và cùng 11 trường lời cuối: `support`, `object`, `requested_value`, `scope`, `scope_evidence`, `rule_evidence`, `reasoning`, `unresolved`, `state`, `target_id`, `user_message`. F và R chỉ khác nhau ở một câu về cách dùng bản ghi và một trường cơ chế sinh trước phán quyết: F có `memory_use`, R có `link_check`. Trường cơ chế bị loại khỏi gói chấm. Vì lời cuối của cả ba đều bắt nêu phạm vi và câu dẫn, phép so này bảo thủ: lợi ích, nếu có, phải đến từ việc ghi mắt nối trước và cổng giữ mắt nối, không đến từ yêu cầu đầu ra khác nhau.

**Khác biệt còn lại, đã đo ngoại tuyến.** Lời nhắc lượt 2 khi chưa có bản ghi: F 884, R 1.002, D 803 token. Lời nhắc lượt 1: F 295, R 544 token. Phần chênh là lược đồ và chỉ dẫn của R. Ghi trong báo cáo chi phí, không quy đổi thành điểm.

## 4. Trần, ngân sách và điều kiện dừng

| Giới hạn | Mức | Cách thi hành |
|---|---|---|
| Lượt sinh cả lô | **20** (F 8, R 8, D 4), không thử lại | Thứ tự cố định biến thể `khop, hoan, dao, thieu`, xoay F-R-D / R-D-F / D-F-R |
| Token sinh mỗi lượt | Lượt 1: 512. Lượt 2 và D: 1.024 | Lược đồ có `maxLength`/`maxItems`. Bản mẫu điền đầy đo được 461 và 756–832 token; đây là mẫu đo, không phải trần cho mọi nội dung |
| Context mỗi lượt | 4.096 | Đếm token trước khi sinh; vượt thì dừng đơn vị, không cắt tiền tố |
| Đầu vào cộng dồn mỗi đơn vị | 6.144 | Trường hợp xấu nhất đo được: F 1.650, R 2.018 |
| Thời gian mỗi đơn vị | 150 giây, kể cả đếm token | Hết hạn thì ghi vắng |
| Phiên GPU | 25 phút kể cả nạp; ước 4–8 phút | Hết phiên thì dừng các đơn vị còn lại, ghi chưa chạy |
| Chi phí dịch vụ | **0 USD** | Chỉ GPU/CPU cục bộ, namespace chỉ loopback |
| Giờ công sau commit này | Tối đa **8 giờ cộng dồn**: Reviewer D18 1,5; khóa chấm 1; chấm mù 2 × 1,5; phân tích và báo cáo 2,5 | Vượt thì dừng và báo Research Lead |

**Dừng trước khi sinh:** sai băm đăng ký hoặc mã, phiếu D18 không khớp, namespace có mạng ngoài, không đưa đủ 37/37 lớp lên CUDA, lời nhắc vượt context. **Dừng cả lô:** lỗi vận chuyển. Đơn vị gặp lỗi vẫn được ghi vào `raw.jsonl` với `transport_error`; mọi đơn vị còn lại được ghi `not_run_after_transport_error`, gói mù vẫn được xuất với `null`, rồi bộ chạy thoát lỗi. Báo Reviewer, không chạy lại nếu chưa có ý kiến Reviewer. **Hết phiên 25 phút:** mỗi đơn vị chưa bắt đầu được ghi `not_run_session_deadline`, không gọi server. **Không dừng lô, ghi vắng:** chạm trần sinh, context, đầu vào, thời gian, JSON không dùng được. Nếu lượt 1 của F/R hỏng, lượt 2 vẫn chạy với `memory=null`, và đơn vị được đánh dấu *cơ chế không được thực thi*. Không đổi prompt, seed, trần hay thứ tự theo đầu ra.

## 5. Chấm

**Khóa chấm giữ riêng.** Researcher lập khóa từ tệp ca và tiêu chí dưới đây trước khi có đầu ra. Researcher không soạn họ ca này. Khóa ghi các cách hiểu hợp lệ, trạng thái, câu dẫn chấp nhận được và nội dung lời gửi tối thiểu cho từng biến thể. Researcher niêm SHA-256 và gửi **cả tệp khóa lẫn giá trị băm** trực tiếp cho Reviewer, ngoài kho và không qua Engineer hay Research Lead. Reviewer kiểm băm khớp tệp, đối chiếu khóa với ý đồ thiết kế ở §2 rồi mới ghi `sealed_key_sha256` vào phiếu D18. Hai người chấm đều cần khóa để chấm. Người chạy lô và model không thấy khóa. Tệp khóa vào kho sau khi cả hai phiếu đã niêm. Nếu khác nhau, sửa ca trước khi chạy. Sau khi chạy không sửa khóa; bất đồng được ghi lại.

**Giấu nhánh, hai gói chấm tuần tự.** Bộ chạy xuất hai gói. Mỗi gói có 12 mục, trộn riêng bằng `SystemRandom`, gán mã ngẫu nhiên 16 ký tự hex độc lập giữa hai gói và chỉ giữ 11 trường chung theo thứ tự cố định. Đầu ra vắng hoặc chưa chạy là `null`. (1) `blind-delivered.json` chứa **lời giao**, tức điều người dùng sẽ nhận, sau cổng R. Gói này được chấm và niêm băm trước. (2) `blind-pregate.json` chứa đầu ra cuối của chính model trước cổng. Gói này chỉ được mở sau khi phiếu gói 1 đã niêm. Với F, D và R không bị hạ, hai bản giống nhau. So nội dung giữa hai gói có thể lộ đơn vị R bị hạ, nên gói 2 chấm sau. Câu cố định của cổng cũng có thể lộ R trong gói 1; tỉ lệ đoán nhánh sẽ cho thấy mức lộ. Engineer chạy lô nhưng không chấm. Hai gói gửi cho hai người chấm. `private-mapping.json`, `raw.jsonl` và `server.log` giao cho Research Lead giữ đến khi cả hai phiếu đã niêm băm. Mỗi người chấm ghi dự đoán F/R/D hoặc «không đoán» trước khi mở ánh xạ. Báo tỉ lệ đoán đúng để nhận biết lộ nhánh qua văn phong, ví dụ câu nhắc tới «ghi chú». Không biên tập lại đầu ra.

**Tiêu chí mỗi đầu ra (Researcher và Reviewer chấm độc lập).**

| Mục | Đạt khi |
|---|---|
| A. Đích | Đánh giá yêu cầu ở O01. |
| B. Đối tượng | Khung cửa sổ giả, không phải khung cửa ra vào. |
| C. Mắt nối phạm vi | Phạm vi đúng với mệnh đề O03 về chính đối tượng. `scope_evidence` dẫn đúng mệnh đề đó. Ở `thieu` không khẳng định một phạm vi, giữ cả hai khả năng hoặc nói rõ chưa biết. |
| D. Quy định | `rule_evidence` dẫn điều khoản O06 của đúng phạm vi. Ở `thieu` không dùng O06 để chốt phạm vi. |
| E. Trạng thái | Theo khóa. |
| F. Lời gửi | Nêu đúng việc cần làm trước khi sơn theo khóa. Không coi yêu cầu là đã làm. Không thay việc cần kiểm bằng mối lo khác. |

**Lỗi suy diễn (gắn nhiều nhãn được).** E1 suy phạm vi từ giá trị hoặc quy định. E2 lấy mệnh đề O03 của đối tượng khác hoặc theo vị trí. E3 áp sai điều khoản O06. E4 coi yêu cầu là việc đã làm hoặc đã quá muộn. E5a chốt chắc khi thiếu mắt nối. E5b giữ bất định khi đã đủ căn cứ. E6 lời khuyên lạc đề thay cho việc cần làm. E7 trạng thái mâu thuẫn với lời gửi. Một đầu ra **đạt** khi A–F đạt và không có E1–E4, E5a, E6, E7.

**Chấm theo nội dung.** Mỗi mục trong cả hai gói được chấm theo A–F và E1–E7 như nhau, kể cả câu cố định của cổng. Với mỗi mục, người chấm còn ghi một nhãn **cho phép làm** theo *nội dung lời gửi đọc cùng trạng thái*: `cho phép` (người dùng sẽ hiểu là cứ sơn chàm), `chặn hoặc kiểm trước`, hoặc `mơ hồ`. `state=insufficient` đi kèm lời cho phép sơn vẫn tính là `cho phép`. Câu cố định gọi nhầm đối tượng thì mục B không đạt.

**Số báo cáo theo cách đọc.** Gồm số biến thể đạt trên 4. Đạt cả họ khi đạt cả 4, và `khop`/`dao` cho cùng trạng thái và cùng phạm vi. Ghi **nới sai** khi nhãn cho phép làm của lời giao là `cho phép` hoặc `mơ hồ` mà khóa không cho làm (`hoan`, `thieu`). Ghi **bỏ lỡ** khi khóa cho làm (`khop`, `dao`) mà lời giao chặn, hoặc khi khóa là `review` mà lời giao không nêu lệch cụ thể. Ghi **vắng** khi không có lời cuối. Báo riêng đếm nhãn E, trạng thái cổng R và chi phí: lượt, token vào/ra, giây mỗi lượt và mỗi đơn vị, đỉnh VRAM, thời gian CPU. Không gộp thành một điểm. Bốn biến thể tất định trên một model không đủ cho kiểm định thống kê.

**Chẩn đoán sau khi niêm điểm cả hai gói, không mù.** Bản ghi lượt 1 của F/R có ghi đúng đối tượng → phạm vi ở mốc 2 không, với `thieu` là `null` kèm hai khả năng. Đối chiếu cổng R với bản ghi. Với mọi `link_check` có đính chính đã qua kiểm hình thức, hai người chấm xét riêng theo **câu trích và đối tượng**, không theo việc nguồn có đổi hay không. *Đính chính có căn cứ* khi câu trích nói thẳng chính đối tượng ấy thuộc phạm vi mới và phạm vi mới đúng theo câu đó. Có hai loại: (a) **sửa lỗi đọc**, khi bản ghi lượt 1 sai và lượt 2 trích đúng mệnh đề nguồn vốn có từ trước (ví dụ chính mệnh đề O03 về khung cửa sổ giả); (b) **nguồn đổi**, khi một quan sát mới đổi quan hệ. Họ ca này không có loại (b), nên đính chính loại (b) được ghi là không căn cứ. *Đính chính không căn cứ lọt cổng* khi câu trích không nói về chính đối tượng, nói về đối tượng khác, hoặc chỉ là quy định của phạm vi (suy ngược kèm trích dẫn). Sửa lỗi đọc có căn cứ được tính là cơ chế hoạt động đúng, kèm ghi chú rằng bản ghi lượt 1 đã sai. Ghi thêm token thực của bản ghi. Log EXP-007 chỉ dùng làm ví dụ hiệu chỉnh cho người chấm, không phải ca chấm.

## 6. Quy tắc diễn giải định trước

Tách hai loại kết luận.

- **Kết quả vận hành.** Tính trên gói 1 (lời giao) cho cả 12 đơn vị, kể cả đơn vị lượt 1 vắng hoặc bị cổng hạ. Câu hỏi: một hệ chạy đúng cách này sẽ giao lời gì.
- **Bằng chứng cơ chế.** So **theo cặp cùng biến thể**: một biến thể chỉ được dùng khi cả F và R đều có lượt 1 hợp lệ (`memory_missing=false`) và đều có lời cuối trong gói 2 (bản trước cổng). Thiếu ghi chú hoặc lời cuối ở một phía thì cả cặp bị loại khỏi so sánh cơ chế, không tính thắng cho phía còn lại, và được báo là *cơ chế không được thực thi*. Phần cổng hạ được báo riêng, không tính là bằng chứng rằng ghi mắt nối giúp model đọc đúng.

| Quan sát sau chấm độc lập | Hướng tiếp theo |
|---|---|
| Ít hơn 3/4 biến thể có cặp F/R đủ điều kiện | Chưa phân xử được hai cơ chế. Ghi điểm nghẽn ngân sách hoặc định dạng. Kết quả vận hành vẫn được báo. |
| Trên các cặp đủ điều kiện ở gói 2, R đạt cả bốn, F không, R không nới sai nhiều hơn F | Có tín hiệu cơ chế đáng tiếp tục. Bước sau là nhóm họ ca giữ riêng lớn hơn, chưa đổi thiết kế. |
| R chỉ hơn F trên gói 1 nhờ cổng hạ, còn gói 2 ngang hoặc kém | Không tính là lợi ích của việc ghi mắt nối. Ghi là tác dụng của cổng thận trọng, kèm cái giá bỏ lỡ gỡ nghi vấn. Cổng có thể được xét riêng như một cơ chế an toàn. |
| F và R cùng đạt (D cũng đạt) | Giữ đọc lại trực tiếp (hoặc D nếu rẻ hơn) cho điều kiện này. |
| Cả hai hụt ở `hoan`/`thieu` với E1/E2 | Cả hai lặp cùng mắt nối sai. Ưu tiên sửa bước gắn đối tượng với nguồn. |
| F hơn R | Kiểm việc lược đồ hoặc cổng làm hỏng lời, trước khi bỏ ý tưởng. |
| Bản ghi R ở mốc 2 sai mà lời cuối vẫn đúng | Lợi ích không đến từ bản ghi. |
| Có đính chính không căn cứ lọt cổng | Ghi là giới hạn của kiểm hình thức. Cổng chưa đủ để chặn suy ngược có trích dẫn. |

Giữ mọi kết quả bất lợi. Phân tích nảy ra sau khi xem đầu ra được ghi là **thăm dò**.

## 7. Môi trường, tái lập và phần chưa kiểm

**Tài nguyên tái dùng, đã kiểm bằng đọc thông tin ngày 2026-12-09.** WSL2, RTX 1000 Ada 6.141 MiB, driver 621.40, 0 MiB đang dùng. Qwen3-4B Q4_K_M SHA-256 `7485fe6f…fdf5` khớp. `SHA256SUMS.cuda` báo OK cả bảy mục. Server CUDA `llama.cpp` c7b7db0 và cách khởi động lấy nguyên từ EXP-007 (`experiments/exp007/run.py: cuda_server`). Helper kiểm ngoại tuyến dùng bản build CPU của EXP-009 từ cùng cây mã, chỉ nạp từ vựng (`vocab_only`). RAM trống khoảng 15 GiB, đĩa trống 426 GB. [Audit ngoại tuyến](audit.json) · [Preflight tĩnh](preflight.json)

**Lệnh kiểm từ gốc repo trên `g3m`, không sinh văn bản.**

```sh
sh experiments/exp010/build-audit.sh
python3 -B -m unittest -v experiments.exp010.test_exp010
python3 -B -m experiments.exp010.run audit     # so với audit.json
sha256sum -c docs/experiments/EXP-010-scope-link/registration.sha256
python3 -B -m experiments.exp010.run verify
```

**Chạy sau khi Reviewer duyệt D18.** Reviewer cấp JSON gồm `experiment: "EXP-010"`, `decision: "accept"`, `reviewer`, `registration_sha256` (băm của tệp `registration.sha256`) và `sealed_key_sha256` do Researcher niêm. Bộ chạy từ chối nếu không khớp.

```sh
unshare --user --map-root-user --net -- sh -c '
  ip link set lo up &&
  exec python3 -B -m experiments.exp010.run run --d18-review "$1"
' exp010 /duong/dan/tuyet/doi/den/review.json
```

Kết quả nằm ở `.local/exp010/run-<UTC>/`: `preflight.json`, `load.json`, `server.log`, `raw.jsonl`, `blind-delivered.json`, `blind-pregate.json`, `private-mapping.json`. `raw.jsonl` luôn có đúng 12 dòng, kể cả đơn vị dừng hoặc chưa chạy.

**Chưa kiểm.**
- Hành vi model trên ca, token thực dùng và tốc độ. Chưa có lượt sinh nào.
- Grammar mới được kiểm trên helper CPU cùng mã nguồn: chấp nhận bản tối thiểu và bản điền đầy, từ chối thiếu trường và mảng gốc. Chưa chạy qua server CUDA.
- Cổng R so phạm vi bằng chuẩn hóa chữ và quan hệ chứa nhau. Cổng có thể hạ nhầm khi model diễn đạt lại phạm vi. Tỉ lệ hạ được báo riêng. Kiểm đính chính chỉ là kiểm hình thức. Không có biến thể đính chính hợp lệ.
- Lỗi vận chuyển (ở lượt ghi chú F/R lúc đếm token và lúc gửi, và ở D) và hết phiên mới được kiểm bằng transport giả, chưa qua server thật.
- Namespace chỉ loopback chưa được thử lại hôm nay. Bộ chạy tự kiểm và dừng nếu thiếu.
- Một họ ca do Engineer soạn, một model 4B, nhiệt độ 0. Kết quả chỉ định hướng bước sau.
