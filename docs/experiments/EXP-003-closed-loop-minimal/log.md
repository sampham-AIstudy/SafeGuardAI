# Nhật ký EXP-003

## Lượt chấm đã khóa

Đã chạy với mã `8c8ed82` sau khi gate xác nhận cả ba commit. Lệnh trả mã 1. Cả 20 lượt công khai và số gộp hai tập khớp. Một trong tám lượt ẩn phát khóa phiên bản `@v2` thay cho `@2`, làm nhãn bản sửa không khớp căn cứ trong vết. Đảo thứ tự cho cùng vết và số đo.

Kết quả gốc lưu tại `.local/exp003/final.json`. SHA-256 là `b513caf7926aa6b444c8f5adc87c85f4de6ae2e1c3ffa36e5c2c081001d7b1d5`. Giữ nguyên mã khóa và fixture sau lượt chấm. [Đối chiếu từng tiêu chí và theo ca](results.md)

## Khóa trước lượt chấm

SHA-256 mã khóa: `3522bc7489b82e239ac1576efafa669b7ee0d3d2ec58349bb10ab3d9633dbfdf`

Kế hoạch chấm: `be89e0796557f1990e2cc06611d09e93933bb8ab`

Tập chấm ẩn: `d1dbdc132b30e1da46f0bbcd43f3ff61b1350c6d`

Chưa mở nội dung tập ẩn trước khi khóa mã. Căn cứ triển khai gồm 10 ca công khai trong [kế hoạch](plan.md), giao thức Q-020, giao diện bộ chấm EXP-001 và [định dạng công khai](../../../experiments/fixtures/exp003/README.md) với tên trường do Researcher xác nhận. Mã băm gồm mã, test EXP-003 và hai mô-đun EXP-001 dùng trực tiếp hoặc gián tiếp. Bộ chạy kiểm commit chốt, kế hoạch và cây Git đã đăng ký. Chỉ đọc đầu vào ẩn trong chế độ chấm cuối. Hai tiến trình mô phỏng hoàn tất trước khi đọc nhãn và hai tiến trình chấm hoàn tất trước khi đọc đáp án tính tay.

| Quy tắc | Thiết lập đã chốt |
|---|---|
| Ghép cặp | Hai lượt xác định, không dùng số ngẫu nhiên. Ảnh chụp trước quyết định gồm hồ sơ, lịch, tiền tố từng vai và trạng thái nền tảng. Mã ca chỉ dùng để ghép và báo cáo. Cùng một quy tắc tạo ứng viên ở tick quyết định, chỉ nhánh hiển thị gửi yêu cầu. |
| Mốc | Lấy `t₀`, hạn cảnh báo tính cả tick cuối, mốc cắt `H` loại trừ và mốc mất theo dõi từ từng ca. Công khai dùng `t₀ = 3`, hạn cảnh báo `4`, `H = 10`, thời điểm hành động mặc định `6`. Trong một tick lần lượt phát nguồn, giao, quyết định và chấp nhận, hiển thị, nhận biết, hành động. |
| Quyền vai | Dịch vụ chỉ nhận căn cứ và tín hiệu đã giao. Người dùng nhận hội thoại từ mốc sẵn sàng, trạng thái hiển thị và kiểm tra riêng. Đối phương chỉ nhận thông điệp của mình và hành động công khai. Kiểm tra công khai có thể sinh bản sửa `v2` ở tick kế tiếp với trễ giao theo ca. Cấu hình kiểm tra độc lập ở R3 chỉ có trong bộ công khai. |
| Vòng đời | Vết hiển thị thực tế bắt đầu tại tick hiển thị và kéo tới mốc cắt. Gọi trực tiếp `score()` của EXP-001 với vết và hai dòng nhãn riêng từng nhánh để lấy thời gian cảnh báo sai, số cơ hội cập nhật và số bỏ lỡ. Đo riêng yêu cầu, chấp nhận, hiển thị, đã thấy và phản ứng. |
| Thành công và kết cục | Chấm đúng từ đầu tới cuối trên mọi cơ hội đủ căn cứ. Tỷ lệ kết cục giữ mọi ca đã phân. Ghi nhận `1` nếu có xác nhận trước mốc cắt, `0` nếu theo dõi đủ và chưa hoàn tất, `?` nếu thiếu theo dõi mà chưa xác nhận. Cận chênh lệch là hiển thị trừ chạy ngầm. Loại cả cặp hợp lệ khỏi trung bình thời gian khi một nhánh là `?`. |
| Tái lập | Hai thứ tự chạy ngầm–hiển thị và hiển thị–chạy ngầm, mỗi thứ tự dùng tiến trình mô phỏng và chấm mới. So khớp dữ liệu theo mã ca, gồm vết, nhãn đã đối chiếu, số đo và phân số chính xác. |

WSL2 x86-64, Python 3.14.4, chạy trong namespace mạng riêng. Trước khóa, kiểm thử cho `Ran 28 tests in 0.570s` và `OK`, gồm 11 test EXP-003 và 17 test EXP-001. Chạy công khai khớp 20/20 lượt và số gộp, với kết quả giống nhau khi đảo thứ tự. Đầu ra công khai lưu tại `.local/exp003/public.json` ngoài Git.
