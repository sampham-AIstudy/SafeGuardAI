# EXP-008 · T2 dừng ở bước trích căn cứ

Reviewer đã kiểm độc lập băm của nguồn sàn, phiếu và log với sổ r2, xác nhận điều kiện dừng theo D18. Lượt trích đầu tiên nhận đủ 1.155 token trong ngữ cảnh 4.096. Qwen3-8B sinh 576/576 token, lặp `0,` liên tiếp 210 lần trong danh sách chỉ số căn cứ rồi dừng giữa bản ghi JSON. Bản chuẩn cho chính gói đó chỉ cần 429 token kể cả kết thúc. [Kiểm sức chứa trước chạy](d18-review-r2.md) · [Log máy chủ trên máy dự án](../../../.local/exp008/gate/private/server.log)

Sổ ghi một lượt gọi 22,28 giây, tổng 27 giây GPU gồm 4,23 giây nạp, phí dịch vụ 0 USD. Hai ô bản ghi và bốn ô quyết định đều trống. Gói sàn thứ hai và tám gói mục tiêu chưa chạy. Không có lời khuyên để chấm mù. [Sổ chạy](../../../.local/exp008/state.json) · [Phiếu bản ghi](../../../.local/exp008/gate/records.json) · [Phiếu quyết định](../../../.local/exp008/gate/decisions.json)

## Ý nghĩa đối với thiết kế

Trên mười bản chuẩn có đủ căn cứ, bộ quy tắc tái tạo được mệnh đề và dẫn đúng nguồn theo khóa. Kiểm này cho thấy các phép đối chiếu tường minh biểu diễn được những phân biệt đã thiết kế. Khi chạy từ văn bản, cả hai cơ chế quyết định đều phụ thuộc vào việc bộ đọc hoàn tất bản ghi chung. Ở gói đầu, bản chuẩn vừa ngân sách nhưng bộ đọc không tạo được bản ghi để chuyển tiếp. Vì vậy chưa đo được giá trị tăng thêm của quy tắc so với model trên cùng dữ kiện thực trích. [Đối chứng trên bản chuẩn](d18-review-r2.md) · [Câu hỏi thiết kế](../../topics/reasoning/t2-verification-plan.md)

Một lượt cho thấy hiện tượng lặp ở cấu hình đã thử. Chưa tách được ảnh hưởng của model, lời nhắc và lược đồ. Kết quả không ước lượng tần suất lỗi, khả năng tự khám phá căn cứ, chọn phép kiểm hay hiệu quả giảm hại. Phép kiểm kết thúc theo D25.
