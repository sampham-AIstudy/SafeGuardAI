# Testbed nhắn tin và mô phỏng hội thoại

**Giới hạn của ICFD-31k.** Nhãn đoạn khớp quy tắc từ khóa hoặc thời lượng. Không dùng để suy ra mốc đủ căn cứ hay lúc người dùng bị thiệt hại. [Kiểm toán phiên bản đã ghim](../evaluation/datasets.md#ba-giới-hạn-cần-biết-trước-khi-chọn-bộ-đo) · [Đối chiếu dữ liệu](../evaluation/datasets.md).

Tóm tắt: testbed giao thức, mô phỏng người tham gia và thử nghiệm tác động cảnh báo đo các đích khác nhau. Đọc ngày 2026-12-05.

- **Dữ kiện.** Complement là bộ kiểm hộp đen của Matrix cho homeserver có thể thay thế. Kịch bản gọi các bề mặt Matrix và có thể cho máy chủ thử tương tác với một homeserver giả. Công cụ kiểm tương thích khi chạy với hệ được kiểm, còn tài liệu duy trì một danh sách kịch bản theo giao thức. [Matrix, Complement](https://github.com/matrix-org/complement).
- **Dữ kiện.** SimulatorArena so hội thoại nhiều lượt do LLM mô phỏng với 909 hội thoại người–LLM đã chú giải trên hai tác vụ dạy toán và tạo tài liệu. Tác giả đo cả hành vi hội thoại lẫn mức đồng thuận của xếp hạng trợ lý với người chấm. Mô hình người dùng có thông tin hồ sơ đạt tương quan Spearman khoảng 0,7 trên hai tác vụ đã xét. [Dou và cộng sự, SimulatorArena, EMNLP 2025](https://aclanthology.org/2025.emnlp-main.1786/).
- **Dữ kiện.** Nghiên cứu phòng chống lừa đảo SCRIPTMIND có mô phỏng cuộc gọi và kiểm tra thay đổi mức nghi ngờ của người tham gia. Kho dữ liệu ICFD-31k là ví dụ khác về hội thoại tổng hợp và nhãn theo đoạn. [Ghi chú SCRIPTMIND](scriptmind-scam-evaluation-2026.md), [ICFD-31k](icfd-31k-2026.md).
- **Dữ kiện.** ScamPilot dùng hai tác nhân đóng vai trong hội thoại mô phỏng để người tham gia có thể can thiệp và luyện nhận biết tình huống. Nghiên cứu khảo sát một công cụ giáo dục tương tác, với kết quả trong phạm vi nghiên cứu người dùng của họ. [Hoffman và cộng sự, ScamPilot, 2026](https://arxiv.org/abs/2601.22426).
- **Giới hạn nguồn.** Phù hợp giao thức, giống phản ứng của người tham gia, cảnh báo có căn cứ và tránh được thiệt hại là các đích riêng. Các nghiên cứu trên chưa kiểm được mức chuyển giao sang trình tự cảnh báo của Safeguard trong nền tảng nhắn tin thật.
