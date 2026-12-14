# Trạng thái
Cập nhật: 2026-12-14
Giai đoạn: Phát triển hệ thống nghiên cứu tích hợp đầu–cuối theo vòng xây dựng, chạy, đánh giá, chẩn đoán và cải thiện (D35). Thiết kế khái niệm tiếp tục phục vụ vòng này.
Nền tảng nhắn tin theo [D38](project/messaging-platform-proposal.md#phân-tích-cho-d38) đã đạt nghiệm thu độc lập D18 qua [đợt 1 tại 2aef998](../evaluation/messaging/d18-2aef998/README.md), [đợt 2 tại 3777ad9](../evaluation/messaging/d18-3777ad9/README.md) và [đợt 3 tại f008da6](../evaluation/messaging/d18-f008da6/README.md). [Hướng dẫn chạy Lab, mở phiên mẫu và phát lại](project/lab-guide.md). Bản bàn giao cục bộ giữ [cải tiến ghi âm tại d72cc01 và xác nhận trên micro vật lý](../evaluation/messaging/ghi-am/README.md), gồm hai hội thoại hai người với ba danh tính hư cấu, Safeguard V1 và EXP-017. Đã tiếp nhận [hồ sơ nhận biết và liên hệ trong hội thoại](project/hieu-hoi-thoai-2026-12-12.md); theo D39, đội đang nghiên cứu cơ chế hình thành và điều chỉnh cách hiểu hội thoại, lấy V1 và Messaging Platform làm nền. V2 chưa thuộc phạm vi.
Phạm vi đang làm:
- Được phép: hình thành, phân tích, so sánh, sửa hay loại thiết kế khái niệm; nghiên cứu, kể cả so sánh công nghệ; tự commit `docs/` (D6, D14, D20).
- D37 cho phép duy trì công cụ web Python và SQLite trong kho, với danh tính và dữ liệu hư cấu, chi phí dịch vụ bằng 0, theo D18.
- Trọng tâm hiện tại theo D40: nghiên cứu tài liệu, phương pháp và thiết kế khái niệm để thảo luận. Tạm dừng mở thực nghiệm mới và phát triển nguyên mẫu. D9, D11 và D18 quy định điều kiện khi tiếp tục; D19 cho phép đọc tài liệu công khai.
- D34 kết thúc giới hạn trên giấy của D29–D30. Đội tự chọn phương pháp theo giá trị với Vision và tiếp tục việc độc lập trong phạm vi khi một quyết định khác đang chờ. D31 giữ cả hai chiều giữa hiểu tình huống và nhận diện nguy cơ.
- Chưa được phép: chọn kiến trúc, model, thuật toán hay công nghệ chính thức của sản phẩm; implementation chính, triển khai; dịch vụ ngoài phạm vi đã duyệt, chi phí mới, dữ liệu cá nhân; tái dùng ngoại lệ Jev của EXP-006; push; chuyển nhánh.
- Cách khai thác đội theo trọng tâm trách nhiệm của từng vai (D21).
Căn cứ hiện hành: chỉ dẫn trực tiếp của người dùng và [Vision](vision.md) (D5). Hướng thiết kế theo D2, D7, D8, D13–D15, D20, D31, D33, D35–D40; quyền vận hành và thực nghiệm theo D6, D9 qua D11, D17–D19, D21, D34. Xem [hiệu lực từng quyết định](README.md#đọc-d1d35-theo-hiệu-lực-hiện-hành) cho quy ước tài liệu, skill và phạm vi đã khép lại. Spec: chưa có.
Điểm nghẽn: bản sao mã cũ chỉ ở cùng máy (người dùng quyết nơi lưu khác); chính sách sản phẩm và pháp lý (quyền liên hội thoại, lưu lịch sử, hỏi người dùng, hiển thị khi căn cứ mất quyền) chưa xác lập, không chặn nguyên mẫu hư cấu trong phạm vi mô phỏng.
Đọc tiếp: docs/README.md
