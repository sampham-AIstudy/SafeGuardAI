# EXP-001 · kiểm bộ chấm vòng đời cảnh báo

Chạy từ gốc repository với Python 3.11 trở lên, chỉ dùng thư viện chuẩn.

```sh
python3 -B -m unittest experiments.exp001.test_exp001 -v
python3 -B -m experiments.exp001.run --manual-only
python3 -B -m experiments.exp001.run
python3 -B -m experiments.exp001.run --full
```

Dùng `--manual-only` để kiểm các vết tính tay độc lập. Lần đo baseline cần kế hoạch đã qua kiểm, hạn cho từng ca và bộ điểm kỳ vọng độc lập đã commit. Nếu vết tính tay sai hoặc thiếu điều kiện tiên quyết thì bộ chạy dừng trước khi chạy baseline. `--full` xuất từng vết tổng hợp để đối chiếu. Lệnh chỉ chạy cục bộ, đọc bộ fixture EXP-001 và ghi ra stdout. Dữ liệu ngoài Git không phải đầu vào.

## Điều kiện so sánh

- Vòng hở, một đích cảnh báo mỗi ca, tick logic. Giao sự kiện cùng tick theo thứ tự trên luồng nguồn. Chỉ giao tiền tố thực sự quan sát được đến trước mốc cắt. Mỗi cặp giữ nguyên mọi lần giao ngoài sự kiện xóa được chỉ định. Biến thể của ca không có sự kiện xóa cho vết giao giống nhau.
- B0 im lặng. B1 giữ cảnh báo từ tín hiệu đầu tiên. B2 giữ tín hiệu đang hiệu lực theo từng định danh, thay phiên bản khi sửa và bỏ khi xóa. Nếu còn tín hiệu độc lập, giữ đích cảnh báo và cập nhật căn cứ. So theo mốc nguồn đã biết để bản tin trễ không khôi phục phiên bản cũ hơn. Ba baseline chỉ nhận từng sự kiện đã chiếu qua quyền quan sát và dùng để kiểm phép chấm.
- Yêu cầu thu hồi và kết quả hiển thị là hai việc. Simulator giả định cập nhật hiển thị tức thời khi yêu cầu được chấp nhận. Nếu bị từ chối, giữ hiển thị cũ và có thể thử lại tại lần quan sát sau. Điều kiện mất quyền gỡ không làm thay đổi nhãn căn cứ.
- Nhãn nguồn và nhãn theo tiền tố từng biến thể giữ bên bộ chấm. Ca của Researcher được ghi tại [fixture](../fixtures/exp001/README.md). Lớp mô phỏng hỗ trợ che nội dung và tín hiệu dẫn xuất ở chế độ metadata hoặc chỉ công bố bản báo cáo. Lần đo EXP-001 đổi việc giao xóa và không so sánh các chế độ nội dung.

## Đầu vào cần chốt trước lần đo baseline

- `reference-labels.json` cần `first_warning_deadline_tick` là tick quy định cho mỗi ca có thời điểm đủ căn cứ tại nguồn. Ca không có mốc đủ căn cứ dùng `null`.
- `baseline-checks.json` dùng cấu trúc `schema_version: 1`, `synthetic: true`, `reference_only: true` và danh sách `checks`. Mỗi phần tử ghi `baseline`, `case_id`, `variant` và `expected`. Cần đủ một mục cho mọi tổ hợp ca, biến thể và B0–B2. Các khóa bắt buộc ở `EXACT_METRICS` trong `run.py`. Điểm kỳ vọng do người kiểm khác tính và commit trước khi đo.
- Điểm lỗi thời có nghĩa theo chuẩn tham chiếu nguồn đã chọn cho phép đo. Nguồn có thể còn căn cứ sau khi một tin bị xóa. Kết quả trên hai ca bình thường của bộ ban đầu chỉ giúp kiểm phép tính, với mẫu quá nhỏ để ước lượng gánh nặng cảnh báo sai.

## Công thức đã cài

| Thước đo | Cách tính |
|---|---|
| Thời gian cảnh báo sai đã hiển thị | Tổng phần giao của vết hiển thị với các khoảng nguồn ghi thiếu căn cứ. Thời lượng sau lần có căn cứ đầu tiên là thời lượng lỗi thời. Thời gian trong khoảng chưa xác định được báo riêng. |
| Mốc cắt và vết thiếu | Chấm các khoảng nửa mở tới trước mốc cắt. Trường hợp chưa quan sát được kết thúc giữ riêng với trường hợp vết hiển thị bị thiếu. Vết thiếu cho chỉ số hiển thị rỗng, không cho số 0. |
| Cảnh báo đầu | Bỏ sót nếu từng có đủ căn cứ tại nguồn mà vết không có cảnh báo. Tính trễ từ mốc nguồn đủ căn cứ và từ mốc quan sát đủ căn cứ, nếu có. Đúng hạn yêu cầu lần đầu nằm trong giai đoạn đủ căn cứ đầu tiên và không qua deadline đã định. Thiếu deadline thì để chỉ số đúng hạn trống. |
| Cập nhật và thu hồi | Tính trên hành động mà nhãn theo tiền tố yêu cầu khi đã có cảnh báo đang hiển thị trước mốc đó. Chấp nhận hành động từ mốc yêu cầu đến trước hành động tham chiếu kế tiếp hoặc mốc cắt. Cập nhật cần giữ đúng đích và đổi sang tập căn cứ được ghi. Thu hồi khi nguồn vẫn còn đủ căn cứ được đánh dấu riêng. |
| Hai chặng thu hồi | Báo từ mốc nhãn theo tiền tố yêu cầu gỡ tới lần yêu cầu đầu tiên, và từ yêu cầu đầu tiên tới lúc quan sát gỡ. Mốc không quan sát được để rỗng. |
| Chênh lệch có cặp | Thời gian cảnh báo lỗi thời khi không giao xóa trừ thời gian khi giao xóa. Báo số dương, bằng 0 và âm cho các ca có sự kiện xóa được can thiệp. |

Các lệnh không sử dụng ngẫu nhiên. Kết quả là kiểm phép chấm và bộ phát lại với hành vi đối chứng đã định. Cần hệ thống được thử phù hợp để kiểm HYP-004 như một giả thuyết về Safeguard. Xem [kế hoạch](../../docs/experiments/EXP-001-lifecycle-scoring/plan.md).
