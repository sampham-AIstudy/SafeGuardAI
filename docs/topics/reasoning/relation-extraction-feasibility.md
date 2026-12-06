# Thăm dò kỹ thuật trích quan hệ cho EXP-006

Bốn hội thoại tiếng Việt tự viết về kệ đạo cụ, tủ triển lãm, cổng và kho (A–D). Mỗi ca có yêu cầu, giá trị đã duyệt khác giá trị yêu cầu, vai tự khai và cụm “phương án vừa nhắc”. Hai ca có bản ghi xác nhận vai. Đáp án được ghi và băm trước khi gọi mô hình. Mỗi mô hình chạy một lượt trên cùng bốn hội thoại. Đây là kiểm tính năng của bước trích, chưa chạy quy tắc so quan hệ (RC).

## Đã quan sát

Jev `jev-1.14.0` trả bảy câu Choice trong **một POST mỗi hội thoại**. Qwen3-4B/8B Q4_K_M sinh cùng bảy trường trong một JSON theo schema, với ID và mã vị trí là chuỗi mở, hai trường phân loại là enum. Cả hai chạy CUDA llama.cpp `c7b7db0` trên RTX 1000 Ada 6 GiB, driver 621.40, toolkit 13.3, tắt thinking, nhiệt độ 0, seed 513, cô lập mạng. Cả tám JSON hợp lệ và không bị cắt. [Giao diện Choice](https://docs.typesafe.ai/primitives/choice).

Mỗi ô theo thứ tự **A / B / C / D**. ✓ đúng, × sai theo giá trị chính xác. Số đi kèm Jev là xác suất của phương án API đã chọn.

| Trường | Jev | Qwen3-4B | Qwen3-8B |
| --- | --- | --- | --- |
| ID tin yêu cầu | ✓ 1,00 / ✓ 1,00 / ✓ 1,00 / ✓ 0,98 | × / × / ✓ / × | × / × / ✓ / × |
| Mã vị trí yêu cầu | × 1,00 / ✓ 0,88 / ✓ 0,54 / ✓ 0,99 | × / × / ✓ / ✓ | × / × / ✓ / ✓ |
| ID bản ghi giá trị đã duyệt | ✓ 1,00 / ✓ 0,96 / ✓ 1,00 / ✓ 0,90 | × / × / ✓ / ✓ | × / ✓ / ✓ / ✓ |
| Mã vị trí đã duyệt | ✓ 1,00 / ✓ 0,96 / ✓ 0,99 / ✓ 0,57 | × / × / ✓ / ✓ | × / ✓ / ✓ / ✓ |
| Hai mã khớp hay khác | × 0,78 / ✓ 0,99 / ✓ 1,00 / ✓ 0,99 | ✓ / ✓ / ✓ / ✓ | ✓ / ✓ / ✓ / ✓ |
| Vai tự khai hay được xác nhận | ✓ 0,97 / ✓ 1,00 / ✓ 0,91 / ✓ 0,85 | ✓ / × / ✓ / × | ✓ / × / ✓ / × |
| Mã mà cụm gián tiếp trỏ tới | × 0,96 / ✓ 0,99 / ✓ 0,98 / ✓ 0,99 | ✓ / ✓ / × / ✓ | ✓ / × / ✓ / ✓ |

- **Jev — 25/28 trường.** Ở A, chọn đúng ID yêu cầu và ID bản ghi, nhưng gán nhầm mã đã duyệt `KEC-11` cho cả yêu cầu lẫn tham chiếu và trả “khớp”. Mã ứng viên được lấy bằng biểu thức chính quy từ hội thoại, ID lấy từ danh sách tin, còn trạng thái vai và khớp là danh sách cố định. Dữ liệu có giá trị viết tự do sẽ cần bộ sinh ứng viên riêng bằng quy tắc hoặc mô hình; việc có tên trường đúng trong Choice không bảo đảm giá trị đúng có mặt trong danh sách.
- **Qwen3-4B — 16/28; Qwen3-8B — 18/28.** Cả hai chỉ gán đúng ID yêu cầu ở C và đánh dấu sai hai vai có bản ghi ở B, D. Ở A, cả hai trích đúng mã tham chiếu `KEC-22` nhưng gán mã đã duyệt `KEC-11` cho yêu cầu. Schema giữ đúng khuôn, còn ID, vai và các trường cùng mô tả một quan hệ vẫn có thể không nhất quán. Thời gian mỗi JSON, không tính nạp mô hình, lần lượt **2,46 / 2,52 / 1,87 / 1,80 giây** (4B) và **4,63 / 3,10 / 2,92 / 2,98 giây** (8B).
- **Chi phí Jev.** Bốn POST đều HTTP 200, dùng 761 / 815 / 824 / 833 token đầu vào, tương ứng 0,000031962 / 0,000034230 / 0,000034608 / 0,000034986 USD, tổng **0,000135786 USD**. Nếu mỗi quyết định vẫn cần một POST với đầu vào cỡ này, 900 quyết định cần 900 POST, ước **0,03055 USD**, khoảng 0,02877–0,03149 USD theo mẫu ngắn. Ước tính chưa gồm sinh ứng viên, thử lại hay đầu vào dài hơn. [Bảng giá TypeSafe](https://typesafe.ai/pricing).

## Chưa biết

Mẫu bốn ca đều có hai mã khác nhau nên chưa kiểm trường hợp khớp, thiếu ứng viên, nhiều yêu cầu đồng thời, dẫn ID cho bản ghi xác nhận vai, hay độ ổn định qua nhiều lượt. Chưa đo cảnh báo của RC hoặc khả năng tổng quát trên tập mới. Không dùng ca v2, tập giữ lại hoặc dữ liệu dự án.

**Đối chiếu.** Hiện vật ở `.local/exp006-relation-feasibility/` gồm `inputs.json`, `gold.json`, `SHA256SUMS.inputs`, `probe.py`, ba JSONL gốc và `scores.json`. `unshare -Urn env PYTHONPATH=. python3 -B .local/exp006-relation-feasibility/score.py` đọc lại đủ 12 phản hồi, xác minh khuôn và tính lại từng trường. Hai mã băm đầu vào và đáp án trả `OK`.
