# Nhật ký EXP-003

## Sai lệch và sửa sau khi đã thấy đáp án lượt 1

Sau khi xem đối chiếu của `d1dbdc1`, đã bỏ hậu tố bản sửa cố định trong bộ chạy. Theo [đặc tả schema 2](../../../experiments/fixtures/exp003/README.md#bổ-sung-cho-schema-2), khóa căn cứ dùng nguyên `revision_version` từ dữ liệu. Riêng đường hồi quy schema 1 khai báo phép chuyển đổi `E-K7Q@1` sang mã bản sửa `2` trong đầu vào chuyển đổi và tắt quy tắc phát cập nhật. Phép chuyển đổi này dùng kiến thức từ lượt 1.

Khi `update_on_revision` bật, cảnh báo của cùng đích đã hiện từ tick trước và dịch vụ vừa nhận bản sửa trước hạn, nền tảng cập nhật căn cứ ngay trong tick nhận. Vết ghi tick và tập căn cứ của cập nhật đã hiển thị. Bộ chấm EXP-001 nhận cả hai qua lớp chuyển đổi dùng `DisplayChange`. Cửa sổ khớp chỉ được xác định từ nhãn và giữ dạng nửa mở. Kiểm độ nhạy đổi riêng căn cứ của cập nhật vốn khớp và kiểm số cơ hội giữ nguyên trong khi số bỏ lỡ tăng một. Quy tắc thực thi không nhận nhãn hay đáp án. [Bổ sung kế hoạch](plan.md#7-bổ-sung-2026-12-05-sau-lượt-nghiệm-thu-đầu-tiên)

## Hồi quy và khóa lượt nghiệm thu 2

SHA-256 mã khóa lượt 2: `0651a1173a6fb22994d06d07c94e7ed822122aabb930bdf36d2cc1e2baa848df`

Đặc tả công khai lượt 2: `4853bd4c193da0dc75dedccb8ce5d4000659d267`

Tập nghiệm thu lượt 2: `experiments/fixtures/exp003/hidden-v2`

Chưa mở nội dung tập ẩn mới trước khi khóa mã. Researcher đã commit riêng tập mới ở `5f1d12ea6f1ecf40f35f1096700f1f5ccb55018b`. Chế độ hồi quy chỉ đọc tập schema 1 đã mở trước đó. Chế độ nghiệm thu kiểm commit, mã khóa, đặc tả và cây tập mới trước khi đọc đầu vào. Bộ mô phỏng kết thúc ở cả hai thứ tự trước bước đọc nhãn, và cả hai lần chấm kết thúc trước bước đọc đáp án.

Hồi quy chạy bằng `unshare --user --map-root-user --net -- python3 -B -m experiments.exp003.run --stage regression`. Khớp 20/20 lượt công khai và 8/8 lượt cũ ở `d1dbdc1`, toàn bộ số gộp và phép đảo thứ tự. Tỷ lệ chấp nhận đúng từ đầu tới cuối của nhánh hiển thị lần lượt là 3/7 và 1/2. Đây là hai kết quả hồi quy. Đầu ra riêng `.local/exp003/regression-v1-after-fix.json` có SHA-256 `85d273d47443e5ea16bfd4d50168f9e7019fe3e8c17bc9c7f8e992a4547e5a90`.

Kiểm thử EXP-003 và EXP-001 trong namespace mạng riêng ghi `Ran 35 tests in 0.540s` và `OK`. Bộ test mới kiểm mã phiên bản phân biệt hoa thường, cửa sổ hiển thị/cập nhật, quyền truy cập hai tập và việc căn cứ sai làm tăng số cập nhật bỏ lỡ. Đối chiếu báo cáo và SHA-256 của đầu ra lượt 1 xác nhận giữ nguyên trước khi khóa.

Chế độ nghiệm thu mở tập mới lần đầu với mã `fbc9491` và trả mã 0. Khớp 6/6 lượt, kể cả khi đảo thứ tự. Đổi riêng căn cứ cập nhật ở ca D9N làm số bỏ lỡ tăng một trên cùng một cơ hội. Đầu ra ghi riêng ở `.local/exp003/acceptance-v2.json`. Mã và fixture được giữ như tại thời điểm khóa. [Lượt nghiệm thu 2](results.md#lượt-nghiệm-thu-2)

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
