# Tìm liên kết mới và xem lại căn cứ khi thông tin đổi

Tóm tắt: **Đề xuất.** Với mỗi thay đổi, rà các kết quả có căn cứ bị tác động và tìm thêm ứng viên trong phần dữ liệu có thể liên quan. Khi đo, đối chiếu trạng thái sau từng bước với phép tính lại đầy đủ trên tiền tố quan sát được. Mọi ví dụ bên dưới là tổng hợp và các phép đo mới là đề xuất cho môi trường mô phỏng theo [D7](../../decisions.md#d7-hướng-tích-hợp-với-nhà-vận-hành-nền-tảng-nghiên-cứu-trên-một-nền-tảng-nhắn-tin-mô-phỏng).

## Cập nhật theo thông tin phát sinh

| Điều kích hoạt | Quan hệ đã biết | Khả năng tìm quan hệ mới |
|---|---|---|
| Thêm tin hoặc có kết quả trích xuất mới | Cập nhật các điều kiện hoặc tập căn cứ có liên quan | Tra khóa đã chuẩn hóa, vai trò và phạm vi hội thoại. Mở rộng theo lân cận có chọn lọc khi phù hợp với loại liên kết. |
| Sửa, thay thế hoặc sự kiện đến muộn | Tìm bản quan sát bị đổi, rà quan hệ phụ thuộc trực tiếp và gián tiếp, kiểm phần giao của khoảng hiệu lực. | Tìm theo khóa và điều kiện cũ lẫn mới. Một ghi nhận đến muộn có thể nối với chi tiết cũ hoặc làm một ứng viên trước đây trở nên đủ điều kiện. |
| Xóa, hết hiệu lực, mất quyền hoặc nhận phản chứng | Rà lại các tập căn cứ hợp lệ. Phân biệt mất cơ sở hỗ trợ, thông tin bị phản bác và không còn quan sát được. | Cập nhật chỉ mục và tập đủ quyền trước khi truy xuất. Xem lại ứng viên khác bị xếp sau hay từng bị điều kiện cũ loại trừ nếu chúng có khả năng tạo đường hỗ trợ mới. |
| Đổi phép chuẩn hóa hoặc mô hình trích xuất | Đánh dấu phạm vi phụ thuộc phiên bản, kiểm tính tương thích và cân nhắc tạo lại theo phạm vi ảnh hưởng. | Chạy đối chiếu chọn lọc cho vật liệu chịu tác động; ghi phạm vi đã xử lý khi chưa thể làm hết. |

- **Đề xuất.** Dùng mã sự kiện hoặc mã phiên bản và quy tắc hợp nhất theo nguồn để không đếm hai lần sự kiện phát lại. Với sửa đến sai thứ tự, làm lại các khoảng giao nhau. Mốc nhận, mốc dữ liệu có thể được dùng và mốc hiệu lực cần có nghĩa rõ. Nếu chính sách xử lý yêu cầu bỏ nội dung, khả năng truy hồi quá khứ chỉ áp dụng cho phần được phép giữ. Xem [thời gian hai trục](../../sources/temporal-database-jensen-1992.md) và [giao thức đo theo thời điểm](../evaluation/temporal-evaluation.md#dữ-liệu-và-nhãn-cho-q-012).
- **Suy luận.** Một đường dẫn xuất có thể cần đồng thời căn cứ A và B. Có thể tồn tại một đường khác cần C và D. Khi A mất, xét lại cả đường C và D trước khi bỏ liên kết. Nếu C chỉ là bản OCR của A, cả hai đường vẫn phụ thuộc cùng gốc. Nếu các quan hệ phụ thuộc tạo vòng và mất căn cứ ngoài vòng, việc đếm số liên kết trỏ tới nhau sẽ giữ lại kết quả tự hỗ trợ. Giới hạn vòng hoặc kiểm lại khả năng suy ra từ đầu vào còn hiệu lực. Các kiểu cập nhật tăng dần chỉ đúng trong phạm vi luật và phụ thuộc đã nêu. [DRed và ATMS](../../sources/incremental-maintenance-and-truth-maintenance.md).
- **Đề xuất.** Phép tính lại đầy đủ là mốc đối chiếu cho phần dẫn xuất xác định. Với liên kết đã xác minh, có thể thử lập chỉ mục ngược theo các gốc và phiên bản bắt buộc. Khi tra thêm ứng viên, giữ lý do tra, phạm vi, bộ sinh và điểm xếp hạng; căn cứ của nội dung lấy được vẫn trỏ về nguồn quan sát, theo [Q-015 và HYP-005](../fact-vs-interpretation/README.md#q-015--làm-sao-phát-hiện-và-chặn-việc-kết-luận-cũ-đi-vào-biểu-diễn-hoặc-đánh-giá-độc-lập-qua-đường-gián-tiếp).

## Ví dụ tổng hợp với hai mốc thời gian

Giả sử hai hiện vật A và B được phép đối chiếu trong cùng phạm vi. Mỗi hiện vật có một mệnh đề do nguồn khai báo về mã tham chiếu. Quy tắc giả định chỉ sinh liên kết “hai hiện vật cùng nhắc mã K” khi cả hai mệnh đề cùng hiệu lực, có chung không gian định danh và tên mã giống nhau. Quan hệ này mô tả nội dung, không xác nhận mã K là thật hay hàm ý lừa đảo.

| Mốc Safeguard biết | Điều quan sát được | Quan sát về mốc hiệu lực 10:04 |
|---|---|---|
| 10:02 | Phiên bản A1 ghi mã K có hiệu lực từ 10:02 đến 10:20. A được đưa vào chỉ mục theo phạm vi và mã. | Chưa có B. Ở mốc biết 10:05, chưa đủ căn cứ nối A với B. |
| 10:07 | B1 đến muộn, ghi mã K có hiệu lực từ 10:04 đến 10:20. Tra mã K tìm lại A1. | Ở mốc biết 10:07, có thể suy ra liên kết tại 10:04 với hai căn cứ A1, B1. |
| 10:09 | Bản đính chính A2 nói mã đúng của A là J, hiệu lực từ 10:02. Bản OCR trích từ A1 có cùng gốc A1. | Ở mốc biết 10:09, liên kết mã K mất hỗ trợ tại 10:04. Mốc biết 10:07 vẫn phản ánh điều từng được biết, trong phạm vi lịch sử được phép giữ. |
| Biến thể ở 10:09 | Một nguồn đã cấp quyền ngoài A1 xác nhận A còn nhắc K tại 10:04 và có thể chứng minh điều này độc lập với A1. | Phải kiểm ngữ nghĩa của đính chính và nguồn mới. Nếu A2 chỉ sửa một lần nhắc riêng, nguồn mới có thể giữ liên kết. Nếu các nguồn mâu thuẫn về đúng cùng một lần nhắc, cần ghi mâu thuẫn để rà tiếp. |

Ví dụ chỉ minh họa một kiểu liên kết (đồng nhất qua định danh); các kiểu khác như bất thường theo ngữ cảnh hay thiếu vắng chưa có ví dụ.

## Đề xuất phép đo trên nền tảng mô phỏng

1. **Tính đúng theo sự kiện.** Dùng luồng ngắn có căn cứ độc lập và trùng gốc, bản sửa đến muộn, xóa, hết hiệu lực, hai định danh giống nhau ở hai phạm vi, mất quyền, bản phát lại trùng và vòng phụ thuộc mất gốc. Ở mỗi mốc biết, đối chiếu tập quan hệ dẫn xuất xác định, lịch sử hiệu lực và gốc căn cứ với tính lại đầy đủ chỉ dùng dữ liệu có thể biết ở mốc đó. Ghi số quan hệ đáng ra thu hồi nhưng còn hiển thị trong khung nhìn, và số quan hệ bị bỏ khi vẫn còn căn cứ.
2. **Độ thu hồi của ứng viên.** Trên tập tổng hợp nhỏ, chú giải các quan hệ đúng có thể biết từ tiền tố và dùng so đầy đủ trong cùng phạm vi làm mốc. Giữ cố định bộ kiểm chứng khi đổi bộ sinh ứng viên. Đo tỷ lệ quan hệ đúng xuất hiện trong tập ứng viên với ngân sách cố định, số cặp/nhóm phải kiểm mỗi sự kiện và độ trễ từ căn cứ đủ tới lần đầu sinh ứng viên. Tách lần đầu tìm thấy khỏi tái xuất hiện. Với ANN, báo riêng độ thu hồi lân cận so với tìm vector chính xác.
3. **Đánh đổi khi phình tải.** Tăng riêng số mẩu tin, kích thước khối, bậc nút và số đường căn cứ. Ghi phân vị p95/p99 thời gian cập nhật, RAM, dung lượng chỉ mục và lịch sử, số quan hệ phải rà, số ứng viên rơi do giới hạn và chi phí cập nhật lại chỉ mục. Chọn mẫu âm khó như cùng mã nhưng khác phạm vi, gần ngữ nghĩa nhưng khác vai trò, liên kết từng đúng nay hết hạn. Cặp chưa biết thật giả giữ nhãn chưa biết. [Blocking và ANN](../../sources/blocking-and-ann.md), [Dự đoán liên kết theo thời gian](../../sources/temporal-knowledge-graph-prediction.md).
4. **Ngăn nhìn trước và tự củng cố.** Phát lại theo mốc thông tin sẵn dùng. Nhãn hồi cứu và các bản sửa, vector hay chỉ mục sinh từ bản đến sau chỉ dùng ở những mốc phù hợp. Chạy lại cùng tiền tố và quyền nhưng đổi các kết luận cũ để kiểm tập ứng viên, gốc căn cứ và biểu diễn dùng chung. [HYP-005](../fact-vs-interpretation/README.md), [Q-012 và Q-013](../evaluation/README.md).

**Phần đã hiện thực hóa.** EXP-012 xây bộ cập nhật tăng dần cho quan hệ “hai hiện vật cùng nhắc mã”. Mỗi đường chứng minh mang cặp gốc và khoảng riêng, nhờ đó khi thu hồi một gốc, hệ thống có thể thu hẹp khoảng của liên kết còn được nguồn khác hỗ trợ. Cả 73 trạng thái có nhãn tay đều khớp. Trên 12 luồng tổng hợp, giảm số cặp cần rà giúp cập nhật nhanh hơn với bộ nhớ cao hơn. Đầu vào đã có lần nhắc mã và gốc quan sát. Các câu hỏi về trích xuất, quan hệ khác và tác động đến lời cảnh báo vẫn mở. [Mã và kết quả EXP-012](../../experiments/EXP-012-late-linking/results.md)
