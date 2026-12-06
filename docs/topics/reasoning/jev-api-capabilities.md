# Năng lực API Jev cho phép kiểm trần EXP-005

Khảo sát ngày 2026-12-06. Jev có thể chấm các lựa chọn định trước, nhưng API không cung cấp logprobs từng token hay seed và không sinh phần giải thích tự do. Dùng Jev sẽ đổi cách đặt câu hỏi và cách tính điểm của R. Kết quả của phép so đó không thể quy riêng cho cỡ mô hình. [Cách chấm của R](../../experiments/EXP-005-minimal-reasoner/log.md), [giới hạn Jev](https://docs.typesafe.ai/model-jaggedness).

## Tài liệu của TypeSafe AI

- **Mô hình.** Jev là mô hình quyết định System One của TypeSafe AI, nhận `state` và các câu hỏi định kiểu. Bản 1.14 cải thiện hỗ trợ đa ngôn ngữ. Giới hạn mặc định là 64k token cho cả yêu cầu và 32k cho mỗi câu hỏi, đều tính cả `state`. Header `TypeSafe-Danger-Zone-Long-Context: true` nâng cả hai lên 262k. [Mô hình và giới hạn](https://docs.typesafe.ai/models), [lịch sử phiên bản](https://docs.typesafe.ai/changelog).
- **Giao diện.** Base URL `https://api.typesafe.ai`, Bearer token, `GET /v1/models` và `POST /v1/systemone`. API riêng dùng `model`, `state`, `questions` và trả JSON kiểu cố định (Choice, Score, Noul, Box trên 1.14). Không có trường công khai cho JSON Schema tùy ý, grammar, thinking, seed hay nhiệt độ 0. [OpenAPI](https://api.typesafe.ai/openapi.json), [tài liệu API](https://docs.typesafe.ai/api/system-one).
- **Điểm.** Choice trả đủ xác suất của các phương án đã khai báo (tối đa 255) và chọn phương án có xác suất cao nhất. Score trả phân bố trên các mức, Noul trả xác suất trả lời có. `confidence` của Choice và Score được tính từ phân bố. Nhà cung cấp mô tả việc trả xác suất song song. API không lộ logits, xác suất thô trước sampler, logprobs từng token hay top-n token. [Choice](https://docs.typesafe.ai/primitives/choice), [Confidence](https://docs.typesafe.ai/confidence), [công bố kỹ thuật](https://typesafe.ai/blog/introducing-system-one-models-and-jev).
- **Giá và hạn mức.** 0,042 USD/triệu token đầu vào, đầu ra miễn phí. Hạn mức khởi điểm theo tổ chức là 100.000 token/giây và 80 yêu cầu/giây. Hết tín dụng trả 402, vượt tốc độ trả 429. [Giá và hạn mức](https://help.typesafe.ai/articles/5187202169-how-much-does-jev-cost).
- **Dữ liệu.** TypeSafe nói không dùng đầu vào hoặc đầu ra của khách hàng để huấn luyện. Dữ liệu được xử lý tại Mỹ và có thể lưu theo nhu cầu vận hành, với thời hạn mặc định không công bố. Help Center nói có thể yêu cầu zero data retention (ZDR) miễn phí cho mọi tổ chức. [Chính sách lưu và sử dụng dữ liệu](https://help.typesafe.ai/articles/5974925716), [cách bật ZDR](https://help.typesafe.ai/articles/9520184411).

## Kiểm trực tiếp qua API

Python 3.14.4 qua HTTPS, gọi tuần tự từ máy làm việc. Dùng câu tự đặt “Có một chiếc ô màu đỏ bên cạnh chiếc ghế màu xanh”, hỏi màu ô (đỏ, xanh, vàng) và không khí của cảnh (vui vẻ, bình thường, căng thẳng). Tổng cộng 9 POST, chỉ 6 lượt trả quyết định, với 2.034 token đầu vào theo `usage` (khoảng 0,000085 USD theo bảng giá).

| Kiểm | Kết quả quan sát |
| --- | --- |
| Liệt kê và gọi mô hình | GET trả 200, liệt kê `jev-latest` và `jev-preview`. Cả hai bí danh trả 200 và báo `jev-1.14.0`. Gọi trực tiếp `jev-1.14.0` và `jev-1.13.0` đều trả 200. |
| Điểm, tiếng Việt và ép nhãn | Jev chọn đúng “đỏ” và trả đủ phân bố đỏ/xanh/vàng là 1/0/0. Giới hạn danh sách còn “xanh” thì API trả xanh=1. Cách này ép đầu ra được, nhưng làm mất xác suất của nhãn đó khi còn đủ phương án. |
| Tham số sinh và JSON | Cả hai gói thêm `seed` (42 hoặc 43), `temperature: 0`, `logprobs`, `top_logprobs`, `logit_bias`, `reasoning_effort`, `response_format` và `grammar` đều trả 400. Phép thử gộp không xác định trường gây lỗi. POST `/v1/chat/completions` trả 404. |
| Lặp cùng yêu cầu | Hai lần gửi cùng payload qua `jev-latest` đều chọn “bình thường”. Xác suất của nhãn này đổi 0,89 → 0,90 và thân phản hồi khác byte. |

## Ước tính và điều chưa biết

Với một yêu cầu cho mỗi quyết định và hai lượt (432 yêu cầu), giả định 1.000–4.000 token tính phí/yêu cầu thì tổng khoảng **0,018–0,073 USD**. Trong sáu lượt thành công, các lượt dùng 1.14 mất 0,283–1,613 giây/yêu cầu ngắn. Ngoại suy tuần tự là **2–12 phút**, chưa tính retry và chưa đo với đầu vào dài cỡ ca. Nếu mỗi quyết định cần thêm API call, tính lại theo tổng token và số lượt.

Chưa thấy số tham số được công bố, số đo chất lượng tiếng Việt phù hợp với phép kiểm hoặc chi tiết biến đổi xác suất trong sampler của Jev. Chưa kiểm giới hạn thực tế, số dư và trạng thái ZDR của tài khoản. Phép khảo sát chỉ dùng dữ liệu tự đặt.
