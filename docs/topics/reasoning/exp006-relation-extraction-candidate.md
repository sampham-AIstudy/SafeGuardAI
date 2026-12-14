# Ứng viên EXP-006 — Tách trích quan hệ khỏi kết luận

**Đề xuất ban đầu ngày 06/12/2026.** Thử giao phần kết luận cho quy tắc so quan hệ (RC), giữ cùng mô hình và tiền tố hội thoại. EXP-006 sau đó dừng ở tập phát triển. [Kết quả và giới hạn](../../experiments/EXP-006-relation-extraction/results.md)

**Dữ kiện và câu hỏi mở.** EXP-005 dừng ở cổng v2. R một lượt với Qwen3 ≤ 8B gần như không cảnh báo có căn cứ. RC có cảnh báo đủ căn cứ theo chấm mù ở 5/6 khối, với luật viết sau khi đọc v2. Trong mẫu thăm dò nhỏ, tăng cỡ chủ yếu đổi tần suất cảnh báo. Phản hồi `insufficient` có khi bỏ sót liên kết hoặc đòi xác nhận đã có. **Chưa biết** lỗi đến từ năng lực mô hình hay từ việc giao cả nối quan sát lẫn kết luận trong một lượt. [Kết quả EXP-005](../../experiments/EXP-005-minimal-reasoner/results.md) (`5fc9feb`).

**Ranh giới dữ kiện và diễn giải.** Mô hình trích yêu cầu, xác nhận, vai, tham chiếu và liên kết phản bác tiềm năng, kèm kiểu và ID quan sát khả dụng tại mốc. Ghi ai nói gì, vai tự khai hay đã xác minh, và chỗ nối chưa chắc. RC đọc các quan hệ này, có thể biểu diễn bằng đồ thị, để kết luận. Kiểm HYP-005 bằng cách phát lại cùng quan sát, quyền và cấu hình, chỉ đổi kết luận cũ, rồi so đầu vào hữu hiệu, quan hệ trích và tập căn cứ. [HYP-005 và ranh giới dữ kiện–diễn giải](../fact-vs-interpretation/README.md#hyp-005--giữ-nguyên-đầu-vào-được-phép-và-thay-kết-luận-cũ-không-làm-đổi-biểu-diễn-dùng-chung-hoặc-tập-căn-cứ-cho-đánh-giá-độc-lập), [tầm nhìn §4](../../vision.md#4-nguyên-tắc-về-biểu-diễn-và-đánh-giá).

**Ba nhánh tối thiểu.** (A) Mô hình trích + RC. (B) Bộ trích viết tay + cùng RC và khuôn quan hệ. (C) R một lượt theo EXP-005, cùng checkpoint với A. So A với C để kiểm cách đặt bài, với B để kiểm bộ trích. Giữ cùng tiền tố, mốc và biên báo nhầm trên ca lành tính khó. Chấm mù cảnh báo đúng hạn, đủ căn cứ. Chấm riêng kiểu, đầu mút và ID nguồn của quan hệ để lần lỗi quyết định. [Đối chứng và chỉ số EXP-005, §2–4](../../experiments/EXP-005-minimal-reasoner/plan.md#2-các-nhánh).

**Giữ phép so độc lập với v2.** Dùng v2 để chẩn đoán lỗi cũ. Định nghĩa kiểu quan hệ và luật từ nhiệm vụ, đăng ký tiêu chí chọn trước rồi chỉnh trên tập phát triển mới. Tập giữ lại tách theo họ và khuôn sinh, có ca lành tính khó và cặp chỉ đổi quan hệ. Che luật, prompt và đầu ra với người viết ca. Khóa luật, bộ trích, prompt, ngưỡng và tiêu chí chấm trước khi mở tập giữ lại.

**Kiểm trần có điều kiện.** Nếu người dùng duyệt tài nguyên, so A và C ở cả hai cỡ cùng họ mô hình trên một mẫu mới chốt trước, giữ RC và tiêu chí chấm cố định. Nếu C cải thiện và bắt kịp A ở cỡ lớn, ưu tiên kiểm lợi ích tăng cỡ. Nếu A hơn ở cả hai cỡ, giữ phép so tách bài. Nếu cả hai hụt, cấp RC quan hệ do người chấm xác nhận để dò giới hạn của luật hoặc khuôn quan hệ.

**Rủi ro chính.** Quan hệ sai vai hoặc sai tham chiếu vẫn có thể mang ID hợp lệ và bị RC dùng để phát cảnh báo có vẻ chắc chắn. Các cặp ca mới chỉ đổi quan hệ giúp phát hiện lỗi này khi chấm nghĩa và phản chứng.
