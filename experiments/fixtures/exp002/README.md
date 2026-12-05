# Bộ ca hư cấu cho EXP-002

Theo [kế hoạch EXP-002](../../../docs/experiments/EXP-002-hybrid-retrieval/plan.md). Toàn bộ ca là phiếu, sổ và biên mục tiếng Việt viết cho vật phẩm tưởng tượng. Mã `FICT-…` và đơn vị “hạt mô phỏng” chỉ dùng trong bộ thử.

## Tệp và quyền đọc

| Tệp | Nội dung | Dùng ở |
|---|---|---|
| `dev/cases.jsonl` | Dữ liệu quan sát cho 40 ca phát triển | Viết nguyên mẫu và tinh chỉnh |
| `dev/labels.jsonl` | Nhãn, lát chấm và mục nhiễu của 40 ca | Kiểm trên tập phát triển |
| `test/cases.jsonl` | Dữ liệu quan sát cho 120 ca chấm | Chạy sau khi chốt tham số và qua kiểm kế hoạch |
| `test/labels.jsonl` | Nhãn và lát chấm đã chốt của 120 ca | Chỉ bộ chấm đọc trong lượt chấm |

Tệp JSON Lines dùng UTF-8, một đối tượng mỗi dòng. Ghép hai tệp bằng `case_id`. Truy xuất và xác minh nhận dữ liệu quan sát theo mốc hỏi. Không đưa dòng nhãn, mã họ, mã mẫu, nhãn lát, thứ tự dòng hay lý do không có đáp án vào retriever hoặc bộ xác minh. Đọc README và `dev/` để xây nguyên mẫu. Tập `test/` tách riêng để giữ quy trình không xem trước, theo mục 4 của kế hoạch.

## Định dạng đầu vào quan sát

| Khóa | Ý nghĩa |
|---|---|
| `case_id` | Mã ghép ở phía bộ chạy. |
| `query.text`, `query.tick`, `query.access_scope` | Câu hỏi, tick hỏi và phạm vi quyền đọc. Khóa có kiểu chỉ được trích từ nội dung quan sát. |
| `passages[]` | Mỗi mục gồm `document_id`, `passage_id`, `version_id`, `access_scope`, `source_kind`, `received_tick`, `effective_from_tick` và `text`. Mã đoạn ổn định khi sửa phiên bản. Mỗi ca có sẵn ranh giới đoạn. |
| `changes[]` | Thông báo có `kind` (`superseded` hoặc `expired`), `document_id`, `version_id`, `effective_tick` và `received_tick`. Thông báo hết hạn có thể tới sớm hơn mốc có hiệu lực của nó. |

Chỉ giao đoạn cùng `access_scope` có `received_tick ≤ query.tick` và đã đến `effective_from_tick`. Giao thông báo cùng phạm vi khi `received_tick ≤ query.tick`, kể cả thông báo nêu mốc hết hạn ở tương lai. Một phiên bản đã biết hết hiệu lực khi thông báo vô hiệu đã đến và `effective_tick ≤ query.tick`. Áp dụng cùng quy tắc cho ba nhánh. Bên chấm vẫn cần vết đầu ra để phát hiện phiên bản cũ mà chỉ mục trả về. Nhiễu sai phạm vi **nghiệp vụ** có thể nằm trong cùng phạm vi **quyền đọc**. Phạm vi nghiệp vụ, giá trị và vai trò ở trong văn bản. `source_kind` mô tả nguồn là sổ đã xác nhận (`signed_register`), nháp (`draft`), biên nhận một lượt (`receipt`) hay ghi chú (`transaction_note`). Tính hợp lệ vẫn phụ thuộc ngữ cảnh của mục được hỏi.

## Định dạng nhãn và cách chia

| Khóa | Ý nghĩa |
|---|---|
| `case_id`, `family_id`, `template_id` | Khóa nối và cụm giao thức. Bốn biến thể của một họ chia sẻ mẫu tài liệu và nằm cùng một tập. |
| `key_status`, `lexical_overlap`, `scenario_kind` | `present/missing` × `high/low`, và `revision/expiry/late_notice/ordinary`. |
| `lexical_anchor`, `lexical_overlap_counts` | Bộ ba định danh đoạn đích dùng để kiểm thiết kế và số từ chung trên số từ truy vấn. Ca không có đáp án dùng đoạn tham chiếu cùng hạng mục, có thể thiếu trường hoặc đến sau mốc hỏi. |
| `status`, `gold[]`, `required_role`, `business_scope` | `answerable` hoặc `no_answer`. `gold` rỗng khi không có căn cứ hợp lệ quan sát được. Mỗi mục đúng có `document_id`, `passage_id`, `version_id`, `role`, `value`, `valid_from_tick`, `valid_until_tick` và `received_tick`. Hiệu lực dùng khoảng nửa mở, `null` là chưa có mốc kết thúc trong ca. |
| `no_answer_reason` | `null` nếu có đáp án. `not_yet_observed` nếu bản đúng chưa đến. `no_observed_valid_recipient` nếu hồ sơ hiện có không xác nhận bên nhận đúng hạng mục và phạm vi. |
| `confusable` | `similar_copy`, `same_amount`, `similar_scope`, `wrong_role`, mỗi mục là bộ ba định danh đoạn nhiễu. |
| `stale_known[]`, `stale_unobserved[]` | Phiên bản cũ đã hết hiệu lực ở nguồn. Mỗi mục có bộ ba định danh, `role`, `value`, `valid_from_tick`, `valid_until_tick` và `invalidation_received_tick`. Chỉ nhóm `stale_known` tính vào chỉ số “phiên bản cũ lọt vào” của kế hoạch. |

Họ ca dùng ngữ cảnh, giọng văn và mẫu tài liệu viết riêng. Bốn biến thể là bốn ca độc lập về luồng nhưng có chung họ. Hai tập dùng bố cục và họ khác nhau, cùng từ vựng trường để so nhánh có kiểu trên một quy ước đọc chung. Biến thể có khóa ghi mã giả ở vai trò bên nhận trong câu hỏi. Biến thể thiếu khóa giữ thông tin mô tả và có thể ghi mã ở vai trò đơn vị phát hành. Trùng từ đo bằng tỷ lệ từ phân biệt của câu hỏi có mặt trong đoạn tham chiếu sau khi hạ chữ, bỏ mã `FICT-…` và chữ số, tách chuỗi chữ Unicode. Cao từ 0,65 trở lên. Thấp từ 0,40 trở xuống. Đây là phép kiểm bề mặt có thể lặp lại, chưa phải phân loại độ khó của E5 hay BM25.

| Khóa đúng vai trò | Trùng từ | Ca phát triển | Ca chấm |
|---|---|---:|---:|
| Có | Cao | 10 (2 không có đáp án) | 30 (6 không có đáp án) |
| Có | Thấp | 10 (2 không có đáp án) | 30 (6 không có đáp án) |
| Thiếu | Cao | 10 (2 không có đáp án) | 30 (6 không có đáp án) |
| Thiếu | Thấp | 10 (2 không có đáp án) | 30 (6 không có đáp án) |

Tập phát triển có 10 họ, tập chấm có 30 họ. Ở mỗi tập, bốn loại tình huống (bản sửa, hết hạn, thông báo đến muộn, thông thường) có tổng số ca bằng nhau. Ca thông thường là đối chiếu hồ sơ trong tác vụ hư cấu, có thể có căn cứ hợp lệ để truy xuất. Mỗi ca có đoạn nhiễu về bên nhận, số tiền, phạm vi và vai trò, cùng một đoạn ngoài quyền. Đã kiểm số lượng, họ và mẫu tách giữa hai tập, mốc hiệu lực, nhãn theo tiền tố và hơn 10 ứng viên còn được xét tại mốc hỏi. Kiểm này dùng dữ liệu tĩnh, chưa chạy bất kỳ nhánh truy xuất nào.

Với ca không có đáp án, lát trùng từ mô tả cặp truy vấn và đoạn tham chiếu đã chốt, còn recall chỉ có mẫu số khi `gold` khác rỗng. Báo đề xuất sai trên các ca `no_answer`. Khi lượng hóa bất định, bốn ca cùng họ có chung nội dung nền, nên dùng họ làm đơn vị lấy mẫu theo cặp. [Căn cứ kỹ thuật và cách cân bằng](../../../docs/topics/representation/exp002-technical-options.md#thiên-lệch-cần-chặn-từ-thiết-kế).
