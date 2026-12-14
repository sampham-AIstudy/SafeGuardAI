# Khi nào cần một model tham chiếu?

Phân tích lịch sử cho D27–D28 và EXP-009. Model tham chiếu là một cấu hình dùng để kiểm tra liệu một cơ chế có thể hoạt động trong điều kiện xác định. Kết quả cần giải thích là lời khuyên cho người dùng khi xuất hiện căn cứ mới. Chuẩn chấm là nguồn và phán định độc lập. [Vision](../../vision.md) · [Kết quả EXP-009](../../experiments/EXP-009-reference-model/results.md)

[EXP-005](../../experiments/EXP-005-minimal-reasoner/results.md) dừng ở tập phát triển. [EXP-006](../../experiments/EXP-006-relation-extraction/results.md) cho thấy ngay cả với quan hệ chuẩn, cảnh báo đúng hạn có thể thiếu căn cứ. [EXP-007](../../experiments/EXP-007-s1-text-diagnostic/results.md) cho thấy lời giải dẫn đúng quy định vẫn có thể áp sai đối tượng. [EXP-008](../../experiments/EXP-008-t2/results.md) kiểm được quy tắc trên bản chuẩn, nhưng bước đọc dừng trước khi hai cơ chế nhận được đầu vào chung.

## Câu hỏi đáng đầu tư

Khi chi tiết đến sau xác định quy định nào áp cho yêu cầu trước đó, bộ đọc có giữ đúng mắt nối, và cơ chế kết luận có dùng được mắt nối ấy không? Rà trên giấy một cặp chữ hư cấu có cùng tiền tố và chỉ khác một chi tiết muộn. Nếu quy tắc hiện có không bao phủ loại quan hệ này, hoặc hai vế không phân biệt được từ nguồn có quyền dùng, dừng trước khi xin chạy. Giữ khóa và gói cũ đã niêm. Reviewer xác nhận độc lập căn cứ từng vế.

Nếu được duyệt, dùng ba lượt độc lập mỗi ca: trích bản ghi, kết luận trên bản trích, kết luận trên bản chuẩn. Quy tắc và model nhận cùng nội dung trên mỗi loại bản. Bản chuẩn chứa dữ kiện quan sát được tại mốc, giữ kín kết luận. Chấm riêng tính trung thực của bản ghi và tính hợp lý của lời khuyên theo bản ghi ấy. Đúng nhãn nhưng nối nhầm hồ sơ là lỗi. Nếu cặp đầu thiếu đầu ra chấm được, dừng. Chỉ xét cặp thứ hai đã định trước khi nó phân biệt được hai giải thích còn lại.

Nếu hai cơ chế cùng đạt trên bản chuẩn và cùng hụt trên bản trích, truy mắt nối về nguồn. Nếu lược đồ chứa được mắt nối mà bản trích làm mất, ưu tiên bộ đọc hoặc cách giao bài. Nếu lược đồ làm hai tình huống khác nghĩa trở thành đồng nhất, ưu tiên biểu diễn. Nếu hai cơ chế khác nhau trên cùng bản ghi đủ căn cứ, định vị bước áp dụng quy định. Nếu cả hai đều đủ căn cứ, chưa thấy lợi ích của việc tăng độ phức tạp ở bước kết luận trong điều kiện ấy.

## Câu hỏi về S1 và S1-lean

Phép trên chưa đo giá trị giữ neo qua lượt. [Đối chứng T5](../design-space/designs/S1-feasibility-validation.md) so giữ mối nối tự tạo với dựng lại từ nguồn có quyền, cùng lịch kích hoạt, hạn và tổng ngân sách kể cả tạo và kiểm neo. Dùng cả vế hai hồ sơ khác nhau có cùng tên khoản phí để phát hiện nối nhầm. Nếu cấp đúng vùng nguồn làm mất chênh lệch, ưu tiên nghiên cứu tìm lại. Nếu cấp nguồn vẫn sai, xem bước đọc và áp dụng. Đây là câu hỏi riêng cho giai đoạn sau.

### Phân tích cho D27

Người dùng đồng ý mục tiêu và phương pháp so sánh trên bản ghi do bộ đọc tạo và bản chuẩn. Việc chọn phương tiện vẫn mở. Ưu tiên kiểm soát môi trường, tái sử dụng lâu dài và hạn chế phụ thuộc hạn mức hoặc chính sách dịch vụ. Chưa duyệt OpenAI API, chạy thực nghiệm mới hoặc phát sinh chi phí.

## Phương tiện đề nghị giữa D27 và D28

Giữ ứng viên tự vận hành có thể chuyển giữa các máy. Cấu hình cụ thể đã phân tích cho WSL là gpt-oss-20b MXFP4 với llama.cpp CUDA c7b7db0, một yêu cầu mỗi lượt, ngữ cảnh 8.192 token, chia tải CPU/GPU. Tệp GGUF 12,1 GB (khoảng 11,27 GiB); nhóm tiến trình hiện bị giới hạn 14,94 GiB RAM, GPU có khoảng 6 GiB VRAM. Dung lượng tệp chưa tính bộ đệm và đỉnh nạp. Tệp Qwen3-30B-A3B Q4_K_M 18,6 GB để lại ít dư địa hơn. Qwen3-14B đã từng chạy chia tải trên máy này, song thăm dò cũ chưa cho bằng chứng cải thiện căn cứ nhất quán. [Tệp tham chiếu và mã băm](https://huggingface.co/ggml-org/gpt-oss-20b-GGUF/blob/main/gpt-oss-20b-MXFP4.gguf) · [Tệp Qwen](https://huggingface.co/Qwen/Qwen3-30B-A3B-GGUF/blob/main/Qwen3-30B-A3B-Q4_K_M.gguf) · [Log 14B](../../experiments/EXP-005-minimal-reasoner/log.md)

Trước khi chạy cần đăng ký đúng mẫu Harmony, lấy câu trả lời cuối để kiểm lược đồ và nguồn dẫn, tính cả token suy luận trong trần sinh. Phần mang sang máy khác gồm mã băm trọng số, phiên bản phần mềm, mẫu hội thoại, giới hạn sinh, bộ xác thực và phiếu chấm. Chế độ chia tải được ghi riêng cho từng máy. Chưa kiểm nạp, tốc độ hay chất lượng tiếng Việt. [Định dạng Harmony](https://developers.openai.com/cookbook/articles/openai-harmony)

Đề xuất cho cặp đầu là tối đa sáu lượt kể cả lỗi, sau khi được phép tải, chạy và kế hoạch qua Reviewer theo D18. Chọn nơi ít tốn công chuẩn bị và có khả năng hoàn tất cả cặp với 0 USD thực trả. Xét trực tiếp cả ba môi trường trước lượt đầu.

| Môi trường | Căn cứ để chọn cho cặp đầu |
|---|---|
| WSL | Máy và bản llama.cpp hiện có giúp giảm công dựng. Chia tải có cơ sở kỹ thuật, nhưng tốc độ và đỉnh bộ nhớ chưa đo. Đây là lựa chọn cụ thể nhất với tài nguyên đã xác nhận. |
| GPU nội bộ lớn hơn | Nếu sẵn lịch và đủ VRAM để chứa trọng số cùng bộ đệm, có thể dùng ngay để tránh chia tải. Chưa xác nhận máy, lịch hay quyền dùng. |
| Modal L4 24 GB | Có thể chạy cùng trọng số ngay trên GPU nếu lợi ích về thời gian đủ bù công dựng và chuyển dữ liệu. Starter công bố 30 USD compute mỗi tháng. Trước khi chọn cần xác nhận quyền GPU, tín dụng còn đủ cho cả phiên, trần chi thực trả bằng 0 và quyền gửi đúng phần ca hư cấu cần dùng. GPU yêu cầu phương thức thanh toán hợp lệ. Workspace có trần sử dụng trước tín dụng và trần chi thực trả sau tín dụng riêng biệt. Chưa kiểm tài khoản. [Giá](https://modal.com/pricing) · [Trần chi](https://modal.com/docs/guide/budgets) · [Điều kiện GPU](https://modal.com/docs/guide/gpu) |

Một GPU nhiều bộ nhớ hơn giúp giảm rủi ro về thời gian và bộ nhớ. Chưa có bằng chứng rằng đổi máy cải thiện khả năng nối căn cứ tiếng Việt. Có thể thay model nếu đã có căn cứ sát nhiệm vụ hơn về khả năng tự trích quan hệ từ văn bản và trả bản ghi chấm được trong ngân sách. Hiện chưa có bằng chứng đó cho các phương án đã xét. Nếu cặp đầu không có đầu ra chấm được, áp dụng quy tắc dừng đã thống nhất.

Người dùng cho biết Jev còn khoảng 4,78 USD trong 5 USD đã mua. Giao diện đã kiểm cho phép chấm ứng viên cho sẵn. Dùng giao diện này ở bước tự tìm mối nối sẽ làm thay đổi câu hỏi nghiên cứu. [Khảo sát Jev](jev-api-capabilities.md)

### Phân tích cho D28

Người dùng duyệt chuẩn bị tài nguyên và chạy cặp đầu theo phân tích môi trường ở trên. Đội có thể chọn môi trường đủ tài nguyên để hoàn tất cặp với 0 USD thực trả. Với Modal, cần xác nhận quyền sử dụng, tín dụng đủ, giới hạn chi tiêu và điều kiện xử lý dữ liệu trước khi dùng. [Quyết định D28](../../decisions.md#d28-cho-phép-thực-hiện-cặp-đối-chiếu-model-tham-chiếu)

### Bản ghi có dùng được cho bước kết luận?

Trong EXP-009, gpt-oss-20b hoàn tất JSON trên WSL nhưng dẫn đến một vị trí ngoài bảng trích đoạn. Vì vậy không có bản ghi được chấp nhận để so lời khuyên. Việc đọc được JSON và việc lần được căn cứ trong bản ghi cần được kiểm riêng. [Kết quả và kiểm độc lập](../../experiments/EXP-009-reference-model/results.md)
