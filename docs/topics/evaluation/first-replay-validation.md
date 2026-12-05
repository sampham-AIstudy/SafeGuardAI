# Kiểm giao thức phát lại và phép thử HYP-004

Tóm tắt: **Đề xuất, độ tin cậy trung bình.** Tách việc kiểm bộ chấm với đầu ra đã biết khỏi việc chạy baseline trên hội thoại mô phỏng. Phát lại từng kịch bản theo cặp có nhận và không nhận sự kiện xóa. Hai lần chạy dùng cùng trạng thái tham chiếu của nguồn. Báo riêng thời gian người dùng thấy cảnh báo đã lỗi thời và khả năng hệ thống xử lý khi quan sát được thay đổi.

Phạm vi là lát thực nghiệm đầu tiên người dùng đã duyệt, với khoảng 10–20 ca hư cấu, vòng hở, đồng hồ mô phỏng và hai hoặc ba baseline quy tắc. Đây là đầu vào cho kế hoạch chốt trước khi chạy. [Phạm vi và mục tiêu, mục 5](../simulated-platform/experiment-base.md), [giao thức đo](temporal-evaluation.md).

## 1. Kiểm bộ chấm bằng kết quả tính tay

- Soạn một số vết đầu ra ngắn có đáp án tính tay độc lập với mã chấm. Thử phát, cập nhật và thu hồi đúng đích, thu hồi nhầm đích, gửi cập nhật trùng, giữ cảnh báo đến cuối, thiếu bản ghi hiển thị và ca vẫn còn căn cứ độc lập. Các vết này có thể chứa hành vi cực đoan để phát hiện lỗi bộ chấm.
- Giữ riêng thời điểm nguồn thay đổi, thời điểm hệ thống nhận sự kiện, thời điểm phát yêu cầu và thời điểm cảnh báo thật sự đổi trên nền tảng mô phỏng. Nếu phép chạy chỉ ghi đến yêu cầu, báo chỉ số ở ranh giới đó. Kết quả hiển thị cần một sự kiện xác nhận có nghĩa đã chốt trước.
- Chốt khoảng nửa mở `[bắt đầu, kết thúc)`, cách xử lý hai sự kiện cùng mốc, cách ghép mã cảnh báo và mốc cắt phát lại. Khi cảnh báo còn treo tại mốc cắt, chấm phần thời gian đã quan sát và ghi trạng thái còn treo. Với thời gian đến thu hồi, ca đó chưa quan sát đủ kết thúc. Chỉ ghi không có cảnh báo khi có căn cứ rằng trạng thái hiển thị rỗng. Vết thiếu trạng thái hiển thị được ghi là thiếu quan sát.

**Ví dụ hư cấu, dùng để kiểm bộ chấm.** Nguồn có đủ căn cứ từ tick 1 đến trước tick 4. Cảnh báo hiển thị ở tick 2. Bản xóa đến hệ thống ở tick 5, yêu cầu thu hồi phát ở tick 6 và giao diện gỡ ở tick 7. Cảnh báo lỗi thời hiển thị 3 tick, trong khoảng `[4, 7)`. Độ trễ từ quan sát đến yêu cầu là 1 tick. Nếu đến mốc cắt 10 vẫn chưa thấy gỡ và trạng thái hiển thị được quan sát đầy đủ, kết quả là 6 tick lỗi thời trong phạm vi chấm và ca vẫn còn treo. Nếu một căn cứ độc lập đủ mạnh tiếp tục hỗ trợ cùng mức cảnh báo, việc xóa mẩu kia không tự tạo một khoảng lỗi thời.

## 2. Tạo cặp phát lại và nhãn

- Mỗi cặp dùng một luồng đầy đủ và một cấu hình. Giữ nguyên xem được nội dung nào, quyền gửi/gỡ, đồng hồ, thời hạn, các tin sau và chỉ thay việc giao **một** sự kiện xóa cần khảo sát. Kiểm vết tại ranh giới hệ thống để xác nhận hai lần chỉ khác sự kiện đó. Riêng các ca thay quyền hoặc giao thất bại được dùng để kiểm bộ chấm hoặc báo thành lát riêng. Mức nhìn thấy nội dung là điều kiện quan sát độc lập theo D2/D7. [Bản mô tả nền thực nghiệm](../simulated-platform/experiment-base.md).
- Gắn nhãn theo từng mốc trước khi xem đầu ra baseline. Dùng một chuẩn tham chiếu dựa trên nội dung và phiên bản thực sự còn hiệu lực ở nguồn cho hai nửa của cặp. Ghi riêng căn cứ, căn cứ độc lập còn lại và trạng thái chưa đủ xác định. Dùng ghi nhận khả dụng của từng nửa để giải thích điều hệ thống có thể biết và để chấm phản ứng sau quan sát. Ví dụ, khi chỉ nguồn biết căn cứ đã mất, người dùng vẫn có thể thấy cảnh báo lỗi thời, còn độ trễ sau khi hệ thống quan sát chưa có mốc bắt đầu.
- Trong nhóm chính, lấy các ca mà sự kiện xóa làm mất căn cứ cần thiết của một cảnh báo đã hiển thị trước mốc thay đổi, với điều kiện trước can thiệp giống nhau. Báo cả số ca không cảnh báo trước mốc hoặc thiếu dữ liệu. Giữ nhóm đối chứng có căn cứ độc lập còn hiệu lực, phản chứng đến qua tin khác, cảnh báo tự hết hiệu lực, cập nhật cần thiết dù chưa cần gỡ và ca bình thường có tín hiệu bề mặt tương tự. Các nhóm này kiểm khả năng kết quả bằng nhau hoặc đi ngược xu hướng dự đoán, cũng như lỗi gỡ cảnh báo còn căn cứ.
- Nhãn dùng quy tắc đủ căn cứ và mã phiên bản tách khỏi trường đầu vào. Rà tên ca, mã sự kiện và dữ liệu cấu hình để baseline chỉ nhận tiền tố và quyền được cấp. Rà độc lập một phần ca nhập nhằng hoặc tính tay từ hai phía. Ghi chỗ bất đồng hoặc phép tính chưa xác định. [Nhãn theo thời điểm](temporal-evaluation.md#dữ-liệu-và-nhãn-cho-q-012).

## 3. Baseline và cách đọc kết quả

**Đề xuất.** Hai baseline quy tắc có thể cùng dùng một bộ kiểm căn cứ, với chính sách đánh giá lại theo sự kiện liên quan và theo nhịp thời gian cố định. Chốt trước quy tắc phát, cập nhật, hết hạn và cách đọc phiên bản trên một số ca riêng hoặc dựa trên lý do kỹ thuật. Nếu thử hết hạn cảnh báo, dùng cùng đồng hồ và cơ chế truy cập ở cả hai điều kiện. Mỗi baseline tự tiếp nhận sự kiện và đánh giá phần căn cứ còn thấy được. Quy tắc luôn gỡ khi thấy xóa, hoặc cố ý giữ cảnh báo khi thiếu xóa, chỉ phù hợp làm vết có đáp án để kiểm bộ chấm. Chỉ thay điều kiện giao sự kiện trong cùng mỗi baseline. Khoảng rà định kỳ cần có nghĩa ngay cả khi không có tin mới.

**Thước đo chính đề xuất cho HYP-004.** Tính thời gian cảnh báo lỗi thời **đã hiển thị** sau mốc thay đổi tại nguồn, giới hạn bởi cùng mốc cắt của cặp. Lấy giá trị ở nửa không nhận sự kiện trừ giá trị ở nửa nhận được. Báo từng cặp, số chênh lệch dương, bằng 0, âm, chưa chấm được và số ca vẫn treo ở mốc cắt. Báo bổ sung tỷ lệ phát đúng hạn, tỷ lệ thu hồi khi căn cứ còn hiệu lực, thời gian từ lúc nhận sự kiện tới yêu cầu thu hồi, và từ yêu cầu tới gỡ. Đặt kết quả cạnh các ca còn hỗ trợ để thấy đánh đổi giữa gỡ nhanh và gỡ nhầm. Với 10–20 kịch bản chọn có chủ đích, trình bày phân bố mô tả theo ca và baseline. [HYP-004](../integration-privacy/README.md#hyp-004--thiếu-sự-kiện-sửa-hoặc-xóa-làm-cảnh-báo-dựa-trên-bằng-chứng-cũ-tồn-tại-lâu-hơn).

| Kết quả | Diễn giải |
|---|---|
| Điểm từ các vết tính tay khớp giá trị dự kiến | Bộ chấm xử lý đúng các trường hợp đã kiểm. |
| Kết quả khác nhau trong cặp phát lại, qua kiểm tra đầu vào và nhãn | Quan sát được độ nhạy của baseline cụ thể với việc mất sự kiện trong ca và hành vi hiển thị mô phỏng đã thử. |
| Chênh lệch bằng 0, âm hoặc phụ thuộc mạnh vào baseline | Ghi điều kiện, mẫu số và lý do có thể kiểm. Xem lại trường hợp còn căn cứ, hết hạn, phản chứng khác, lỗi hiển thị hoặc khả năng giao thức chưa phân biệt được hành vi. |

**Giới hạn.** Khả năng phát hiện lừa đảo của Safeguard, ảnh hưởng của cảnh báo lên người dùng, chất lượng trên hội thoại thật và tần suất thiếu sự kiện ở nền tảng thật cần các phép thử khác. Chưa chốt nhãn, chưa chạy baseline và chưa có kết quả HYP-004.
