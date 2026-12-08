# EXP-009 · Kết quả sau kiểm độc lập

Phiên WSL dùng gpt-oss-20b trên một cặp ca chữ hư cấu theo [đăng ký](plan.md) ở commit `a69f32d`. [Phiếu D18 trước chạy](review.json) xác nhận hai bản chuẩn đủ căn cứ để phân biệt hai vế khi kiểm ngoại tuyến.

Lượt trích đầu tiên nhận 1.218 token và sinh 753 token, kết thúc với `finish_reason=stop`. Phần trả lời cuối đọc được thành JSON. Bảng trích đoạn có năm phần tử, được đánh số từ 0 đến 4. Danh sách dẫn chứng của yêu cầu chứa chỉ số 5. Bộ giải mã dừng tại tham chiếu vượt bảng, trước khi nhận bản ghi làm đầu vào chung. Đây là lỗi đầu tiên được phát hiện; các trường còn lại chưa được xác nhận.

Sổ chạy cục bộ `.local/exp009-run/private-state.json` (SHA-256 `573ccaa1ba3be9a64e8ee5f0ea44c3e83c8dd2e523475ad4d0601bb2fe36ab8d`) ghi một lượt trích lỗi, 63,122 giây kể cả nạp model, trạng thái dừng. Phí dịch vụ 0 USD. Năm lượt còn lại không được sử dụng. [Biên bản chấm mù](blind-review.json) xác nhận phiếu rỗng trước khi mở ánh xạ.

Cấu hình WSL đã chạy được đến hết một lần sinh. Phép đối chiếu giữa lời khuyên từ bản tự trích và từ bản chuẩn chưa thực hiện được. Chưa có điểm chất lượng tiếng Việt, căn cứ quy lỗi riêng cho model hay cách biểu diễn, hoặc bằng chứng để đổi ưu tiên giữa S1 và S1-lean.
