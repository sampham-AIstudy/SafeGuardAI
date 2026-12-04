# Độ trung thực và cách kiểm ranh giới tích hợp

Tóm tắt: **Đề xuất.** Chọn mức mô phỏng theo kết luận cần kiểm. Đối chiếu từng chiều với một nguồn độc lập khi có nền tảng đích. Kiểm riêng việc thay môi trường ở ranh giới Safeguard. Đây là tiêu chí nghiên cứu theo D7.

## Độ trung thực theo loại kết luận

| Kết luận cần kiểm | Điều môi trường cần tái hiện | Căn cứ cần thêm để nói về hệ thật |
|---|---|---|
| Cảnh báo và thu hồi đúng với dữ kiện đã biết | Tin mới, sửa, xóa, thay thế, hiệu lực, các bản đến muộn. Có tiền tố chú giải, quyền quan sát, mất hỗ trợ và phản chứng. Phát lại xác định có thể kiểm đúng sai cho từng ca đã định. | Đối chiếu với ngữ nghĩa sự kiện của nhà vận hành và những trường hợp nó thực sự cung cấp. Kết quả trên ca chế tạo trả lời hành vi có điều kiện. |
| Độ bền trước lỗi và giới hạn tích hợp | Trễ, giao trùng, đảo thứ tự, mất tín hiệu, mất quyền, tệp hết hạn, từ chối gửi và xác nhận muộn. Thử từng yếu tố và một số tổ hợp có tương quan. | So mẫu hành vi được phép quan sát từ tích hợp đích. Khi chưa biết tần suất, báo theo mức giả định hoặc tình huống biên. |
| Độ trễ và tài nguyên | Tải theo thời gian thực, kích cỡ và dạng dữ liệu, giới hạn đồng thời, chi phí tra cứu ngoài. Đo ranh giới thời gian xử lý của Safeguard và đường giao hoặc hiển thị cảnh báo. | Thông số môi trường, tải và các chặng giao nhận có thể đo ở đích. Mốc chỉ xuất hiện trên đồng hồ mô phỏng dùng cho thứ tự và thời hạn logic. |
| Khả năng phát hiện trên hội thoại mới | Họ tình huống giữ lại, hội thoại lành tính khó, thời điểm xuất hiện chứng cứ và tỷ lệ nền thay đổi. Tách nguồn sinh ca với chấm căn cứ. | Đối chiếu với mẫu hoặc số liệu độc lập, được phép dùng, có chú giải và phạm vi dân số rõ. Suy ra giảm thiệt hại cần phép đo hành vi và kết quả thực tế riêng. |
| Trình diễn và nghiên cứu phản ứng | Trình bày mốc hiển thị, căn cứ, thay đổi và gỡ cảnh báo. Nếu khảo sát hành vi thì hội thoại phải có khả năng thay đổi theo việc người tham gia thấy cảnh báo. | Đánh giá với người tham gia phù hợp hoặc dữ liệu quan sát độc lập. Bản trình diễn cho thấy luồng có thể diễn ra, còn vai chơi mô phỏng cho giả thuyết về phản ứng. |

**Căn cứ.** [Xác nhận mô phỏng và chuyển giao](../../sources/simulation-validity-and-transfer.md), [FoundationDB](../../sources/foundationdb-deterministic-simulation.md), [testbed và mô phỏng hội thoại](../../sources/messaging-and-dialogue-testbeds.md), [giao thức đo](../evaluation/temporal-evaluation.md).

**Đề xuất kiểm theo từng nấc.** Trước hết cố định luồng, nhãn và các phản hồi ngoài để cô lập một thay đổi, rồi phát lại cả ca thuận lợi và ca biên. Tiếp đó quét các điều kiện có thể làm đổi kết luận, như độ trễ phân phối theo đoạn, mất cả cụm sự kiện, tỷ lệ nền và cách chọn kịch bản. Ghi mức biến thiên của phép đo và điểm đảo thứ hạng giữa các phương án. Khi có nguồn tham chiếu đích được phê duyệt, giữ một phần độc lập để đối chiếu các đại lượng có ảnh hưởng như độ phủ sửa/xóa, thời gian tín hiệu đến, trạng thái giao và kiểu hội thoại. Nếu chưa có nguồn đó, báo kết quả theo từng cấu hình đã thử và đánh dấu suy rộng còn mở. Cửa sổ hoặc giới hạn của API công khai có thể gợi kịch bản căng tải, với phạm vi vốn có của chúng. [Q-010 và D7](../integration-privacy/README.md).

**Đề xuất về dữ liệu sinh.** Kịch bản viết trước dễ phát lại và kiểm căn cứ. Hội thoại tương tác qua tác nhân có thể thử phản ứng khác nhau, song cần đánh giá riêng sự đa dạng, độ giống hành vi đích và dấu vết của bộ sinh. Giữ nguyên bản phát sinh đã ghi khi so mô hình trên cùng luồng. Nếu thử vòng kín, kiểm cả kịch bản giữ lại và nhãn chấm độc lập. Kết quả của người tham gia mô phỏng chỉ có giá trị theo điều kiện thử. FoundationDB kiểm soát tận nguồn thời gian và ngẫu nhiên; trong luồng có dịch vụ hoặc mô hình ngoài, cùng seed vẫn có thể cho phản hồi khác. [FoundationDB](../../sources/foundationdb-deterministic-simulation.md), [SimulatorArena và ScamPilot](../../sources/messaging-and-dialogue-testbeds.md).

## Cách phân định trách nhiệm ở ranh giới

| Hướng | Dùng để kiểm | Đánh đổi |
|---|---|---|
| Nối trực tiếp với API riêng của mô phỏng | Thử nhanh một luồng minh họa. | Phụ thuộc quy ước điều khiển mô phỏng thì khó thay nguồn. Kết quả chỉ áp dụng cho giao diện đã thử. |
| Tái tạo một giao thức bên ngoài, như cách dùng testbed giao thức | So API và hành vi tương thích với giao thức đã chọn trên phần quan sát được. | Mỗi giao thức thêm công sức. API công khai cho bot/OA có phạm vi khác đường tích hợp với nhà vận hành mà D7 nhắm tới. |
| Mô tả các tương tác theo nghĩa Safeguard, ánh xạ qua adapter | So trên các nguồn khác nhau với cùng ý nghĩa sự kiện, quyền và hiệu ứng cảnh báo. | Cần thống nhất nghĩa từng khả năng và kiểm phần bị thiếu hoặc bị đổi khi ánh xạ. Chi phí nằm ở bộ chuyển và kiểm tương thích, nhất là các trường hợp hiếm. |

**Đề xuất, tin cậy trung bình.** Cách thứ ba là giả thuyết đánh giá theo D7. Có thể dùng testbed giao thức để đối chiếu từng adapter khi có cơ sở. Các khả năng cần xét theo thời điểm và phạm vi, ví dụ quyền đọc trước sửa nhưng hết sau sửa. Việc chuẩn hóa sự kiện giữ danh tính trong đúng phạm vi, ý nghĩa thời gian, phiên bản đích, trạng thái thiếu quan sát và ngữ nghĩa của xác nhận cảnh báo. Lớp chấm giữ bản sự thật mô phỏng, nhãn, điều khiển lỗi, cấu hình kịch bản và thông tin chạy thử. Lõi Safeguard chỉ dùng dữ liệu đủ quyền qua bề mặt tích hợp. Các hoạt động đánh giá rủi ro và chọn ý định cập nhật cảnh báo thuộc Safeguard. Phía nền tảng thực hiện trong phạm vi quyền và báo những tác động nó có thể xác nhận. [Ports và adapters](../../sources/ports-and-integration-adapters.md), [CloudEvents và kiểm hợp đồng](../../sources/cloudevents-and-contract-testing.md).

## Kiểm khả năng thay môi trường

- **Kiểm hợp đồng.** Cho hai hiện thực phía nền tảng xử lý cùng một tập tình huống đã thống nhất, gồm bổ sung trường tùy chọn, khác cách đánh mã, gửi trùng và sự kiện phiên bản chưa hỗ trợ. Đối chiếu ý nghĩa sau chuyển đổi ở cả bên phát và bên nhận. Chỉ so trường cần thiết cho tương tác. Việc cả hai dùng chung một bộ giả định vẫn cần đối chiếu với đặc tả hoặc hành vi quan sát độc lập của đích.
- **Kiểm theo dòng thời gian.** Phát lại một ca tương đương qua bản phát lại và một nguồn thay thế. Giữ phần thông tin đã biết, quyền, phản hồi được khống chế và thời gian tương đương, rồi so căn cứ, ý định cảnh báo và trạng thái phản hồi của nền tảng theo nghĩa đã chuẩn hóa. Tiếp đó thay riêng quyền hoặc khả năng giao để kiểm sự khác biệt dự kiến. Thử phát sinh trùng có cùng nội dung và bản sửa thật có mã hoặc phiên bản khác. Bài kiểm từng cặp thông điệp chỉ là một phần, vì cùng một phản hồi có thể dẫn tới hiệu ứng khác theo lịch sử và trạng thái thực.
- **Ví dụ tổng hợp.** Một tin đính chính được nền tảng ghi lúc 10:02 và giao cho Safeguard lúc 10:04. Trong một cấu hình khác, sự kiện chưa hề được cấp quyền. Lớp chấm có thể lưu cả hai tình huống để phân biệt chưa biết với bỏ sót xử lý. Nếu Safeguard đề nghị gỡ lúc 10:05 và nền tảng mới xác nhận tiếp nhận, phép chấm ghi kết quả tới mốc đó. Khả năng xác nhận đã gỡ trên giao diện là một quan sát riêng. Cùng một mô hình lõi có thể gặp cả hai cấu hình qua ranh giới này.

Đối chiếu với hiện trạng API công khai và ca cụ thể xem [bài Tích hợp và quyền riêng tư](../integration-privacy/README.md#so-sánh-các-mô-hình-tích-hợp). Các phép kiểm trên là đề xuất, chưa được chạy.
