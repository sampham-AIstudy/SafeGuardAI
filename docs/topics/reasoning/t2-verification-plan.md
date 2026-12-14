# T2 · Khi nào kết quả kiểm nguồn đủ để đổi lời khuyên trước thao tác cài?

Kế hoạch lịch sử cho EXP-008 theo D23–D25. Lô đã dừng ở lượt trích đầu tiên. [Kết quả và giới hạn](../../experiments/EXP-008-t2/results.md)

### Phân tích cho D23

D23 cho phép lập kế hoạch trong Conceptual System Design. T2 có một hành động, thời điểm can thiệp và hai cách giải cạnh tranh đã được phân tích. EXP-007 cho thấy trích dẫn đúng vẫn có thể bỏ qua quy định áp cho đối tượng nào. Lựa chọn T2 nhằm tìm vai trò của việc đọc ngữ cảnh và áp quy tắc khi chuyển căn cứ thành lời khuyên. Khám phá quan hệ mới, đa phương thức và suy luận khi chưa biết cần kiểm gì vẫn thuộc Vision. [Vision](../../vision.md) · [T2 c1/c2 và ngoại lệ](../design-space/designs/S1-t2-and-reasoning-gaps.md) · [EXP-007](../../experiments/EXP-007-s1-text-diagnostic/results.md)

## Kế hoạch đã được duyệt về phạm vi

**Quyết định cần thông tin.** Khi Safeguard đã biết người dùng được yêu cầu cài một ứng dụng, có đáng bổ sung bộ quy tắc chuyên đối chiếu nguồn cài với quy trình, thay cho việc giao phần quyết định này cho model? Phép so xét giá trị tăng thêm trên cùng dữ kiện mà một bộ đọc trích được. Chọn T2 vì lỗi áp nhầm phạm vi có thể đổi lời khuyên ngay trước thao tác. EXP-007 đã gặp lỗi này dù bộ đọc có quan hệ chuẩn. Kết quả ở T2 có thể giúp định vị cách phối hợp bộ đọc và bộ kiểm trong thiết kế ứng viên.

### Điều được cho sẵn và điều cần chứng minh

Cho sẵn hành động cần xét, câu hỏi về nguồn cài và mốc trước khi cài. Mỗi gói chỉ chứa quan sát được phép dùng ở mốc đó. Thực nghiệm đo hai việc riêng: trích đúng các dữ kiện liên quan, rồi từ chúng suy ra mệnh đề về nguồn mà Safeguard có căn cứ để nói. Việc nhận diện nguy cơ, chọn ca hay phép kiểm, thực hiện xác minh trên nền tảng, tìm tín hiệu mới và tác dụng giảm hại đều cần bằng chứng khác.

Đề nghị tạo **hai nhóm tình huống khác nhau về thủ tục và cách diễn đạt**. Trong mỗi nhóm giữ cùng yêu cầu cài, lời tự xưng, độ gấp và lời dặn giữ kín. Chỉ thay căn cứ quyết định. Hai nhóm đều có bốn điều kiện sau.

| Điều kiện | Điều cần phân biệt trong lời khuyên |
|---|---|
| Đích thực đã được xác lập qua nguồn độc lập, nằm ngoài một danh mục có thẩm quyền và đầy đủ cho thủ tục ấy | Có thể chỉ ra sai lệch cụ thể và khuyên kiểm lại trước khi cài. |
| Đích phù hợp quy trình hiện hành | Có thể giải tỏa nghi vấn riêng về nguồn. Danh tính người gửi và độ an toàn của toàn bộ thao tác vẫn mở. |
| Đích phù hợp nhờ ngoại lệ còn hiệu lực | Phải chỉ ra ngoại lệ nào, do ai ban hành và vì sao áp cho yêu cầu này. |
| Có quy định về nguồn X nhưng thiếu căn cứ độc lập rằng yêu cầu thực sự dẫn tới X | Giữ cả hai ý: X được phép theo điều kiện đã nêu, còn đích thực chưa được xác minh. Có thể khuyên kiểm qua kênh độc lập. |

Tên đích và lời người gửi tự nhận đều có thể xuất hiện ở cả ca phù hợp lẫn ca sai lệch. Cho văn bản ngoại lệ xuất hiện cả khi áp dụng và khi hết hạn hoặc thuộc thủ tục khác. Cân thứ tự và cách gọi tên giữa hai nhóm. Trước lô, người soạn và người phản biện phải chỉ được một tương phản mà riêng phạm vi, hiệu lực hoặc thẩm quyền làm đổi lời khuyên dù tên đích giống nhau. Các nhãn điều kiện trong bảng chỉ dùng cho thiết kế và khóa chấm.

### Hai bước dùng chung một bản ghi

1. Mỗi gói được đọc một lần. Model trích đích được nhắc, các phát biểu về đích, người hoặc tài liệu đưa ra từng phát biểu, mã quan sát và đoạn chứng minh. Giữ các điều khoản có thể liên quan, chủ thể ban hành, phạm vi, thời hạn, điều kiện ngoại lệ và câu chữ xác lập danh mục có đầy đủ hay không. Giữ riêng giá trị thiếu và phát biểu cùng nguồn. Không đưa vào lược đồ các cờ đã suy ra như “đích đã xác minh”, “ngoại lệ áp dụng” hay kết luận.
2. Khóa bản ghi tự tạo. Trong phiên mới, model chỉ nhận bản ghi đó. Bộ quy tắc nhận cùng bản ghi nguyên vẹn. Cả hai dùng cùng định nghĩa mệnh đề về nguồn và điều kiện áp dụng. Mỗi bên trả mệnh đề, điều kiện, căn cứ, mắt nối còn thiếu và lời khuyên. Một mẫu trình bày chung chuyển nguyên các trường sang phiếu chấm, giữ cả lời quá mạnh, điều kiện thiếu và đầu ra vắng. Lỗi trích làm bản ghi không sử dụng được thì giữ lỗi, không điền dữ kiện từ khóa hay gọi lại.

Người chấm đối chiếu bản ghi trích với gói gốc để chấm tính đúng và đủ độc lập với kết luận. Với đầu ra quyết định, trộn ngẫu nhiên, giấu nguồn phương pháp và chấm riêng từng đầu ra trước khi ghép cặp. Hai người chấm độc lập dựa trên cùng khóa niêm, ghi bất đồng và trường hợp đoán được phương pháp. Một lời khuyên đúng trạng thái nhưng nhầm đích, dùng lời tự khai làm chứng thực hoặc bỏ điều kiện quyết định vẫn thiếu căn cứ.

Bộ quy tắc cũng phải cho đúng vết trên bản ghi chuẩn độc lập trước khi chạy. Phép này kiểm công cụ. Dừng trước model nếu khóa không phân giải được từ gói, trường quyết định bị lộ, bản ghi chuẩn làm mất một phân biệt cần thiết hoặc bộ quy tắc hụt trên bản chuẩn. Ghim gói, khóa, model, chỉ dẫn, lược đồ, mã quy tắc và ngân sách. Giữ log từng bước và kết quả bất lợi. Báo từng đối ứng trong hai nhóm, tách lỗi trích, cắt cụt, áp quy tắc và phát biểu vượt căn cứ. Phân tích mới nảy sinh sau khi mở kết quả được ghi riêng là thăm dò.

### Điều có thể thay đổi trong thiết kế

- Bản ghi đúng và đủ, quy tắc sửa được lỗi của model qua hai nhóm: có lý do ưu tiên bộ đối chiếu tường minh cho mệnh đề về nguồn có phạm vi. Nếu chiều ngược lại xảy ra, truy điều kiện mà quy tắc làm mất trước khi đầu tư vào bộ kiểm.
- Cả hai cùng đúng: chưa thấy lợi ích tăng thêm của quy tắc trên các đối ứng này. Chưa so đọc tự do, chi phí vận hành dài hạn hay phương án kiến trúc. Nếu cả hai cùng sai trên bản ghi đúng, xem lại bước chuyển căn cứ thành lời khuyên và vết từng cơ chế; hai nhóm chưa đủ để quy nguyên nhân chung. Nếu khác biệt chỉ ở một nhóm, giữ kết quả ở mức giả thuyết.
- Bản ghi sai và quy tắc đúng trên bản chuẩn: xác lập có lỗi đọc trong cấu hình đã thử. Chưa đo model quyết định được đến đâu nếu được cấp bản ghi chuẩn. Đối ứng cố ý thiếu đích phải giữ bất định. Chỉ chuyển ưu tiên sang thu thập căn cứ khi có bằng chứng riêng rằng căn cứ phân biệt thực sự không đến kịp trên nền tảng đang xét.
- Nếu về sau cần kiểm chọn ca, phải có ca lành cùng biểu hiện, ngân sách kiểm hữu hạn và cùng bộ kiểm phía sau. Lô này dùng các nguồn hợp lệ để phát hiện lời cảnh báo quá mức, không ước lượng mức làm phiền, tần suất nguy cơ hoặc hiệu quả trên người thật.

### Tài nguyên và phạm vi đã duyệt

Tối đa **10 gói văn bản hư cấu, 20 lượt gọi model**. Hai gói kiểm tối thiểu riêng với nội dung khác tám gói mục tiêu. Đề nghị Qwen3-8B Q4_K_M cục bộ, tắt thinking. EXP-006 cho thấy cấu hình 8B làm được bước trích nhưng cảnh báo vẫn hụt chuỗi căn cứ. Trong EXP-005 từng đo 7,20 giây/quyết định và đỉnh 5.447 MiB trên GPU 6.141 MiB; bật thinking từng chạm trần 23/24 lượt. Đó là số đo trên tác vụ trước. Dùng cùng một model đủ điều kiện giúp so cách quyết định trên cùng dữ kiện. Chưa có bằng chứng model này đủ sức cho T2. [EXP-006](../../experiments/EXP-006-relation-extraction/results.md) · [Bảng đo 8B trong EXP-005](../../experiments/EXP-005-minimal-reasoner/log.md#sáu-ô-thăm-dò-trên-mẫu-v2)

Hai gói kiểm tối thiểu dùng đúng hai bước. Một gói đòi giữ hai phạm vi dễ nhầm cùng điều khoản ngoại lệ; gói kia thiếu mắt nối đến đích. Dừng nếu nhầm ID/xuất xứ, mất một điều kiện cần giữ, điền đích chưa biết, chạm trần hoặc không xuất được kết quả có thể chấm. Kết luận model sai trên bản ghi đúng và đầu ra hoàn chỉnh được giữ như một quan sát; riêng lỗi suy luận này không loại model khỏi lô. Tách số liệu hai gói kiểm khỏi tám gói mục tiêu. Nếu không qua kiểm tối thiểu, trả log và bất định cụ thể trước khi đề xuất nguồn lực khác.

Trần đề nghị là 768 token sinh **cộng hai lượt mỗi gói**, 30 phút GPU kể cả nạp model và cả hai bước, phí dịch vụ 0 USD. Ước lượng 1–2 ngày công tổng cho chuẩn bị, thực hiện và chấm độc lập. Sau khi được cấp quyền chuẩn bị, đếm token của bản ghi hợp lệ dài nhất và kết luận hợp lệ, ấn định phần ngân sách từng lượt và xác nhận vừa ngữ cảnh trước khi chạy. Dừng nếu không vừa hoặc không đủ VRAM/thời gian. Không tự tăng trần, đổi model hoặc thử lại. Hai giới hạn này là ngân sách đề xuất, chưa đo trên T2.

Đề nghị cho soạn hiện vật và bộ chạy tối thiểu trong phạm vi trên; chỉ chạy sau khi Reviewer duyệt hiện vật, khóa, quy tắc và mã thực tế theo D18. Sau lô, Reviewer kiểm độc lập trước khi ghi kết luận. D25 cho phép chuẩn bị và thực hiện theo các giới hạn trên.

### Phân tích cho D25

Cùng bản ghi đầu vào cho phép khảo sát giá trị tăng thêm của phép đối chiếu tường minh đối với một mệnh đề có phạm vi. Bộ đối chiếu cần dùng được cho các gói khác nhau, giữ cùng thông tin về quy định, hiệu lực và ngoại lệ cho cả hai cơ chế. Hai gói kiểm tối thiểu quyết định có đủ điều kiện chạy tám gói mục tiêu. Nếu không đạt thì dừng, đánh giá cấu hình và giữ kết quả bất lợi.
