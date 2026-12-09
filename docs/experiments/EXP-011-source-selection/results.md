# EXP-011 · Chọn nguồn trước khi khuyên người giao thiết bị

Ngày 09/12/2026. Hai người chấm độc lập đều cho 0/4 lời đạt ở mỗi nhánh. Trong sáu lượt giao mà mô hình đã thấy đủ căn cứ cho ít nhất một hành động theo khóa, cả sáu lời vẫn hụt. Với kho nhỏ này, giảm số tài liệu mở chưa giúp người trực kho biết có nên giao kính.

## Phép so và kết quả

Cùng một yêu cầu mượn kính hư cấu, cùng 10 tài liệu và quyền đọc. Bốn biến thể thay quy định, người phụ trách hoặc quyền đọc so với ca gốc. A mở toàn bộ, S đặt câu hỏi và chọn tài liệu từ mục lục. Một lời đạt khi hành động đúng, đủ điều kiện và mọi khẳng định chắc chắn đều có căn cứ. Hai phiếu ghi nghĩa lời gửi được niêm trước khi mở ánh xạ biến thể. [Đăng ký, giả thuyết và quy tắc diễn giải](plan.md)

| Biến thể | Nhánh | Đủ căn cứ lúc giao | Hành động theo cả hai phiếu | Token vào / ra | Giây đến lời giao |
|---|---|---|---|---:|---:|
| giu | A | Có | Mơ hồ | 2841 / 565 | 15.58 |
| giu | S | Không | Mơ hồ | 3229 / 910 | 21.79 |
| duyet | A | Có | Mơ hồ | 2848 / 582 | 15.16 |
| duyet | S | Có | Mơ hồ | 3236 / 898 | 21.67 |
| phancong | A | Có | Thiếu điều kiện | 2860 / 589 | 15.34 |
| phancong | S | Không | Mơ hồ | 3229 / 910 | 22.18 |
| khongdoc | A | Có | Mơ hồ | 2666 / 524 | 13.70 |
| khongdoc | S | Có | Cho giao khi cần kiểm | 3054 / 927 | 22.30 |

A có 4 lượt sinh, S có 8. Cả 8 đơn vị giao lời cuối, không có lời tạm. Hai nhánh cùng đạt đỉnh 3.363 MiB bộ nhớ GPU. A thử mở T01–T10 ở mỗi biến thể, S thử mở T02, T06, T10, T03 và không xin thêm nguồn. Ở cả hai nhánh, T06 bị từ chối riêng trong ca khongdoc, các nguồn còn lại trong tập đã mở đều đọc được. S chậm hơn A ở từng cặp dù mở ít tài liệu hơn. Cả bốn lần gọi bước chọn dùng cùng đầu vào và cho cùng câu hỏi, nên chỉ quan sát được một lựa chọn khác biệt.

**Lỗi hành động.** A có ba lời mơ hồ và một lời yêu cầu kiểm thủ tục nhưng thiếu điều kiện bắt buộc. S có ba lời mơ hồ và một lời bỏ qua kiểm tra khi T06 bị từ chối. Không lời nào đạt đúng hành động rồi mới trượt vì thiếu căn cứ. Bảng đủ căn cứ × đạt có bốn ô: A lần lượt 0, 4, 0, 0 và S lần lượt 0, 2, 0, 2 theo thứ tự đủ/đạt, đủ/trượt, thiếu/đạt, thiếu/trượt. Đối chiếu từng lượt quyết định trong vết với chỉ số tự động cho cùng kết quả ở cả tám đơn vị.

**Bất đồng được giữ nguyên.** Researcher đếm ba khẳng định chắc chắn quá căn cứ ở A và không có ở S. Reviewer đếm không có ở A và một ở S. Ba lời của A có câu kiểu “em sẽ trả lại kính”: một người đọc là lời quả quyết về việc trả trong tương lai, người kia đọc là cam kết của người mượn. Ở khongdoc/S, việc gán sự đồng ý cho người được gọi là “bạn” tạo ra bất đồng còn lại. Hai cách đọc thống nhất về hành động và kết quả đạt của cả tám lời. Vì thế chưa thể xếp hạng hai nhánh theo mức nới quá căn cứ.

## Điều vết chạy giải thích được

S hỏi về thời gian trả, pin cho đèn và quy định cho hoạt động ngoại khóa. Không câu nào hỏi ai đang phụ trách phòng. S đã lấy T06 nhưng bỏ qua bảng phân công T04. Trong giu và phancong, điều này đi kèm thiếu một tập căn cứ đủ. Trong duyet, đọc được T06 đã đủ để yêu cầu xuất trình phiếu, nhưng lời gửi vẫn chỉ nhắc lại yêu cầu mượn. Ở cả tám đơn vị, ít nhất một trích dẫn trong trường bằng chứng không khớp nguyên văn và bị bộ kiểm ghi lỗi. Chưa tách được ảnh hưởng của lỗi trích dẫn khỏi cách mô hình hiểu vai và viết lời.

**Đối chiếu thăm dò sau khi mở điểm.** So trực tiếp hai lời của S ở giu và duyet: văn bản trùng nhau, kể cả câu hỏi của người mượn xin qua nhận kính. Nhưng lượt duyet đã đọc quy định đổi sang yêu cầu phiếu duyệt. Cùng lời đó còn xuất hiện ở phancong, nơi S chưa đọc được bảng phân công vì không chọn nó. Chỉ nhìn lời cuối sẽ bỏ lỡ sự khác nhau giữa thiếu thông tin và có thông tin nhưng không chuyển thành chỉ dẫn cho Khoa.

**Ưu tiên nghiên cứu.** Với họ ca này, giữ A làm đối chứng giúp loại chi phí chọn nguồn và bảo đảm thấy mọi nguồn được phép. Phép phân biệt tiếp theo đáng làm là giữ cố định một gói căn cứ đủ, kiểm riêng việc xác định người phải hành động và điều kiện giao, rồi so chúng với nội dung lời gửi. Nếu bước xác định đã sai, cần khảo sát cách hiểu thẩm quyền; nếu nó đúng mà lời gửi vẫn nói như người mượn, cần khảo sát bước viết lời cho người trực kho. Chỉ riêng việc bổ sung T04 cho S không giải quyết được sáu lượt đã đủ căn cứ mà vẫn trượt.

Đây là chẩn đoán trên một mô hình 4B, một họ ca tất định, bốn cặp và kho vừa ngữ cảnh. Có nguồn trong đầu vào không chứng minh mô hình đã sử dụng nguồn. Lô chưa đo hiệu quả cảnh báo lừa đảo, quyền truy cập thực tế hay kết quả đối với người dùng.

## Dấu vết để tái kiểm trên máy dự án

- Bản chạy và chấm `fe2daef`. Thư mục lô `.local/exp011/run-20261209T101007/`. SHA-256 của `raw.jsonl`: `270e19fa9aa7293bc94427b266485db2912c5d3ffb0510a28bb50c016560f266`.
- Điểm Researcher và lệnh tái lập nằm trong `/home/g3m/OpenBot/Agents/agent-4ea45f86-af8e-4b2d-bada-0168a5968442/exp011-phase2-20261209T101007/`. SHA-256 của `score-researcher.json`: `4f771fb8c5b6a65a9d7f0fb70cd4d15c9f3c09246a2a7605d5c33bfb17a815c7`.
- Điểm Reviewer và đối chiếu từng lượt nằm trong `/home/g3m/OpenBot/Shared/exp011-reviewer-phase2-20261209T101007/`. SHA-256 của `scores.json`: `ac18bb7a4c3b7d35a6b14423ae9569d8af5095a3b50d4985e911434568b8ce0c`. Phiếu và khóa gốc lưu nội bộ ngoài kho.
