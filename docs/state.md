# Trạng thái
Cập nhật: 2026-12-09
Giai đoạn: Conceptual System Design (D20), nghiên cứu vẫn tiếp tục khi thiết kế cần. Điểm khởi đầu là ba thiết kế ứng viên tích hợp ([so sánh](topics/design-space/README.md#6-ba-thiết-kế-ứng-viên-tích-hợp-và-so-sánh-2026-12-07)); chưa thiết kế nào, chưa nền chung nào, chưa cơ chế hay tiêu chí cảnh báo nào được chấp thuận.
Trọng tâm D33: [hiện thực hóa Vision](project/vision-to-evidence.md); chọn công việc theo năng lực và tính khả thi trong phạm vi hiện hành.
Phạm vi đang làm:
- Được phép: hình thành, phân tích, so sánh, sửa hay loại thiết kế khái niệm; nghiên cứu, kể cả so sánh công nghệ; tự commit `docs/` (D6, D14, D20).
- Được phép: thực nghiệm và nguyên mẫu nghiên cứu có kế hoạch qua Reviewer trong `experiments/` và `simulator/`, không dịch vụ ngoài, không dữ liệu thật, không chi phí (D9, D11, D18); đọc tài liệu công khai về miền lừa đảo (D19).
- D29–D30: hạ ưu tiên thử thêm ở bước trích. Sau [T4](topics/design-space/action-point-advice.md), đối chiếu [E3 và S1 về tự phát hiện](topics/design-space/candidates/learned-attention.md) trên giấy; giữ mở phương án kết hợp hoặc sửa đổi, chưa mở thực nghiệm mới. [D31](topics/design-space/system-picture.md#phân-tích-cho-d31) đặt việc phân bổ chú ý trong cả hai chiều giữa hiểu tình huống và nhận diện nguy cơ.
- D22 đã hoàn tất trong phạm vi bốn ca chữ, ba nhánh và 0 USD. [Kết quả EXP-007 sau chấm độc lập](experiments/EXP-007-s1-text-diagnostic/results.md).
- D25 đã dừng ở bước kiểm tối thiểu T2. Reviewer xác nhận một lượt trích chạm trần, chưa có bản ghi chung để so hai cơ chế. [Kết quả EXP-008](experiments/EXP-008-t2/results.md).
- D27–D28 đã dừng theo đăng ký ở lượt trích đầu tiên do tham chiếu vượt bảng; phiếu mù có 0 mục. [Kết quả EXP-009](experiments/EXP-009-reference-model/results.md).
- Chưa được phép: chọn kiến trúc, model, thuật toán hay công nghệ chính thức; implementation chính, triển khai; dịch vụ ngoài phạm vi đã duyệt, chi phí mới, dữ liệu cá nhân; dùng thêm Jev ngoài D12; push; chuyển nhánh.
- Cách khai thác đội theo trọng tâm trách nhiệm của từng vai (D21).
Căn cứ hiện hành: chỉ dẫn trực tiếp của người dùng; `docs/vision.md` (D5); D1–D33; spec: chưa có.
Điểm nghẽn: bản sao mã cũ chỉ ở cùng máy (người dùng quyết nơi lưu khác); chính sách sản phẩm và pháp lý (quyền liên hội thoại, lưu lịch sử, hỏi người dùng, hiển thị khi căn cứ mất quyền) chưa xác lập, không chặn thiết kế.
Đọc tiếp: docs/README.md
