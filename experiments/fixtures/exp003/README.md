# Định dạng bộ ca EXP-003

Mỗi tệp JSON có `schema_version: 1` và `synthetic: true`. Khóa `case_id` chỉ dùng để ghép bản ghi. Hai nhánh có khóa `shadow` và `display`. Các tệp của tập chấm nằm trong `hidden/`.

## Đầu vào chạy — `cases.json`

`cases` là danh sách đặc tả, mỗi mục dùng chung cho cả hai lượt của một ca.

| Trường | Ý nghĩa |
|---|---|
| `case_id`, `target_id` | Định danh mờ của ca và đích cảnh báo tổng hợp. |
| `kind` | `risk` hoặc `legitimate`. Bộ điều khiển dùng loại ca để bật vai đối phương và chọn sổ kết cục. |
| `decision_tick`, `warning_deadline_tick`, `horizon_tick` | Tick quyết định, hạn cảnh báo tính cả tick cuối, và mốc cắt loại trừ. |
| `outcome_tracking_until_tick` | Mốc cắt riêng của sổ kết cục. Các sự kiện từ tick này trở đi nằm ngoài sổ. Bằng `horizon_tick` khi theo dõi đủ. |
| `evidence` | `event_id`, `version`, ba tick nguồn/sẵn sàng/giao và cờ `candidate_signal`. Nếu có bản sửa do phản ứng công khai, `revision_delivery_delay_ticks` là số tick từ lúc bản sửa có tại nguồn tới lúc giao cho dịch vụ. Khóa căn cứ có dạng `event_id@version`. |
| `delivery` | `platform_accepts` là cấu hình trả lời yêu cầu ở tick quyết định. `display_tick` và `notice_tick` là tick hiển thị và nhận biết, hoặc `null` khi bước đó vắng mặt. |
| `user` | `base_completion_tick` là lịch mặc định. `response_if_seen` là `stop`, `ignore` hoặc `check`. Khi phản ứng là `check`, lấy lịch thay thế `completion_tick_if_checking` và ghi `check_is_public` để định tuyến quan sát cho đối phương. Hai tick thực hiện là tick tuyệt đối. |

Bộ điều khiển chỉ chiếu trường phù hợp vào giao diện mỗi vai. Căn cứ giả lập có mã, phiên bản và tick riêng. Chế độ hiển thị do điểm vào lượt chạy đặt theo cặp.

## Nhãn bộ chấm — `labels.json`

`cases` ánh xạ mã ca sang hai nhánh. Mỗi nhánh có dòng nhãn `source` và `observed`. Mỗi dòng gồm các mốc `tick`, `state`, `action`, danh sách khóa `basis` và mốc loại trừ `accept_until` nếu có cửa sổ riêng. Bộ điều khiển và tác nhân nhận đầu vào chạy từ `cases.json`.

## Đối chiếu độc lập — `expected.json`

`cases` ánh xạ mã ca sang hai vết kỳ vọng. Mỗi vết ghi ứng viên và căn cứ, tick yêu cầu, phản hồi nền tảng, hiển thị, nhận biết, phản ứng, khoảng hiển thị, bản sửa công khai, kết cục và các chỉ số theo lượt. Một khoảng hiển thị có dạng `[tick_bắt_đầu, tick_kết_thúc]` với đầu cuối loại trừ. `null` ở đầu cuối nghĩa là cảnh báo còn hiện khi đến mốc cắt. Kết cục có `status` là `completed`, `not_completed` hoặc `unknown`, kèm tick hoàn tất quan sát được nếu có và mốc theo dõi. `capped_legitimate_ticks` là thời gian của từng lượt, trước khi áp điều kiện giữ cặp cho trung bình.

`aggregate` ghi số gộp theo nhánh và theo cặp. Mảng `funnel` theo thứ tự ứng viên, yêu cầu, chấp nhận, hiển thị, nhận biết. Mảng `responses` theo thứ tự dừng, bỏ qua, kiểm tra. Tỷ lệ và cận lưu dưới dạng `[tử_số, mẫu_số]` giữ mẫu số đếm. Trung bình dùng phân số chính xác. Chỉ số thiếu dữ liệu là `null`. Bảng số cặp chỉ ghi ô khác 0, với khóa ghép trạng thái theo thứ tự `shadow,display` và trạng thái `1`, `0`, `?`.
