# Giao thức kiểm toán khả năng dùng ICFD-31k

Ngày 2026-11-07, chủ dự án đã xem giải thích và cho phép kiểm dữ liệu cùng phép chấm trên CPU. Phạm vi đó không bao gồm chọn benchmark hay chạy bộ phát hiện. Danh sách ứng viên ở `fca79d3:evaluation/BENCHMARKS.md`.

Đã hoàn tất kiểm toán. Xem [kết quả tiếng Việt](REPORT.vi.md) và [bằng chứng gốc](REPORT.md). Đánh giá theo từng năng lực đã kiểm lại các con số ở `fca79d3:evaluation/BENCHMARKS.md` thay thế cách đặt vấn đề về bộ đo chính ban đầu. Kiểm toán này không chọn benchmark hay thí nghiệm mô hình nào.

## Mục đích

Xác định bản ICFD-31k đã phát hành có hỗ trợ so sánh các bộ phát hiện quan sát hội thoại về sau hay không, và dùng được cho tác vụ gốc nào. Kết luận có căn cứ về việc loại bỏ hay giới hạn sử dụng cũng đáp ứng mục tiêu.

1. Tệp có nguyên vẹn, đầy đủ và thuộc một phiên bản xác định được không?
2. Cách chia hội thoại, giữ riêng nhóm chủ đề và tạo đoạn tích lũy có đúng mô tả không?
3. Có thể tính lại điểm phân loại với quy ước đầu vào và nhãn rõ ràng không?
4. Kết quả cuộc gọi tổng hợp bằng tiếng Anh hoặc Hinglish cho biết gì về nhắn tin tiếng Việt?

Nguồn gồm [thẻ dữ liệu](https://github.com/SPELLAILab/ICFD-31k/blob/main/DATASET_CARD.md),
[quyền truy cập](https://github.com/SPELLAILab/ICFD-31k/blob/main/DATA_ACCESS.md),
[điều khoản](https://github.com/SPELLAILab/ICFD-31k/blob/main/LICENSE-DATA.md),
[bản phát hành](https://huggingface.co/datasets/rishia2220/icfd-31k/tree/main),
[tài liệu đối chứng](https://raw.githubusercontent.com/SPELLAILab/ICFD-31k/main/baselines/README.md),
[hướng dẫn tái lập](https://github.com/SPELLAILab/ICFD-31k/blob/main/REPRODUCIBILITY.md) và
[bài báo](https://ijcai.org/proceedings/2026/786).

## Phạm vi đề xuất ban đầu

### Xác định phiên bản và lấy đầu vào

- Ghim phiên bản bất biến của kho tác giả và dữ liệu. Lưu tài liệu, bản kê, mã kiểm, mã nạp và chấm chung kèm URL và băm cục bộ.
- Đọc bản kê trước, cộng kích thước nén và kiểm dung lượng trống. Mức 64.7 MB Hub niêm yết khi đó chưa được đo tại máy và không cho biết kích thước giải nén. Dừng trước khi tải nếu sai bản hoặc thiếu chỗ.
- Tải các phần hội thoại gốc và luồng để kiểm cả bốn tập, lưu tiến độ và kiểm băm. Không tạo lại hội thoại, tải trọng số hoặc chạy lệnh sinh và huấn luyện của tác giả. Xin quyền mạng của sandbox qua cơ chế thông thường của máy chủ.
- Nếu cần, chỉ cài thư viện đọc dữ liệu còn thiếu trong môi trường dự án cô lập theo quy định công cụ lúc đó. Kiểm mã bên thứ ba trước khi chạy và ưu tiên đọc thuần dữ liệu để tránh khởi tạo dịch vụ, mô hình hoặc tác vụ huấn luyện.

### Kiểm cấu trúc, phân tập và thời gian

- Quét mọi dòng bằng mã CPU tất định. Báo số hội thoại và đoạn, nhãn, độ phủ nhóm, trường thiếu và bản ghi sai theo từng tập. Đối chiếu cỡ và băm. Tải thành công chưa chứng minh dữ liệu hợp lệ.
- Kiểm định danh nguồn giữa các tập và nội dung toàn hội thoại trùng sau chuẩn hóa. Phân biệt với phần chữ lặp trong các tiền tố tích lũy. Kiểm cách giữ riêng nhóm theo định nghĩa của bản phát hành và nêu giới hạn của bằng chứng phân nhóm.
- Kiểm liên kết với nguồn, thứ tự, nội dung và mốc giờ. Xác định nhãn đoạn được gán riêng theo phần đã thấy hay chỉ kế thừa nhãn cuối. Truy khả năng người hoặc mô hình gán nhãn biết tương lai trong phạm vi có thể. Cấu trúc dòng hợp lệ chưa loại trừ ảnh hưởng của thông tin về sau.
- Đọc tối đa 20 hội thoại huấn luyện, gồm cả hai lớp nếu có, để hiểu vai, ngôn ngữ, nhãn và đầu vào. Đây chỉ là kiểm khả năng sử dụng. Với tập kiểm thử và khác miền, chỉ trả số gộp, không đưa nội dung, nhãn, định danh hay phát hiện từng ca vào trao đổi phát triển.

### Đối chiếu phiên bản và phép chấm

- Truy số mẫu và điểm đối chứng về cấu hình, mã đánh giá và bản phát hành. Ghi rõ ánh xạ chưa giải quyết. Không đổi tập ngầm hoặc chọn điểm dễ tái lập nhất.
- Kiểm cách mã hóa lớp dương, trường đầu vào, đơn vị gộp, xử lý lỗi và công thức. Tách phân loại toàn hội thoại, phân loại tiền tố và thời điểm cảnh báo đầu tiên. Có ít nhất một cảnh báo trong hội thoại khác với gộp tất cả đoạn để chấm.
- Thử đọc và chấm tất định trên ca công khai hư cấu có ma trận nhầm lẫn biết trước, mẫu số rỗng hoặc không xác định và dự đoán sai dạng. Dùng bộ phát hiện giả ngoại tuyến để kiểm chỉ phần lời thoại được phép quan sát đi qua bộ chuyển đổi. Loại chữ tương lai, kết luận, lý giải và siêu dữ liệu sinh.
- Không cần dự đoán trên hội thoại kiểm thử thật. Các ca này chỉ kiểm công cụ, chưa xác nhận tái lập mô hình, độ đúng của nhãn hay chất lượng phát hiện.

### Kết quả dự kiến

Bàn giao mã kiểm CPU tái lập được, bản khóa hoặc bản kê, báo cáo tổng hợp và khuyến nghị theo từng tác vụ gốc. Đường dẫn đề xuất ban đầu là `evaluation/icfd-31k-audit-2026-11-07/`. Ghi đường dẫn và phiên bản thực tế. Kho dữ liệu thô riêng không được chèn vào báo cáo hoặc tự động đưa vào Git.

Các khả năng gồm phù hợp để thăm dò tiếng Anh/Hinglish sau này, chỉ phù hợp tác vụ cụ thể như phân loại tĩnh, chưa đủ căn cứ do chưa khớp bản và phép chấm, hoặc không phù hợp phép đo.

Thiếu tệp, sai băm, chưa xác định tập hoặc lọt dữ liệu tương lai hay đáp án đều loại tác vụ bị ảnh hưởng. Có thể sửa công cụ kiểm trong phạm vi đã duyệt. Gán nhãn lại, chia lại hoặc dịch dữ liệu nguồn cần đề xuất riêng. Khi chưa xác định bản đối chứng đã công bố, không kết luận đã tái lập dù có thể chấm độc lập một tác vụ.

## Tài nguyên và quyền của đợt kiểm

Chỉ dùng CPU và lưu trữ cục bộ. Không dùng GPU, API trả phí, suy luận phát hiện, mô hình chấm hay huấn luyện. Không chuyển hội thoại cho dịch vụ suy luận bên ngoài. Thời gian chỉ biết sau khi đo. Thời hạn vận hành không phải dự báo. Quét dài có lưu tiến độ, giới hạn thực thi và trạng thái dở hoặc lỗi.

Việc không đưa nội dung kiểm thử vào báo cáo chỉ tách ngữ cảnh. Chưa chứng minh có phân quyền ở hệ điều hành. Không chép nội dung thô bất ngờ xuất hiện trong nhật ký hoặc giá trị trả về vào ngữ cảnh phát triển. Rà ngữ nghĩa độc lập nằm ngoài phạm vi và cần bố trí quyền rõ ràng.

Bộ đo cục bộ 250 hội thoại và nhãn gốc được giữ nguyên. Phạm vi kiểm toán khi đó không gồm commit, push, công bố, liên hệ tác giả hay chấp nhận điều kiện truy cập.

## Công việc về sau cần quyết định riêng

Thăm dò mô hình thật cần chọn mô hình, nơi chạy, tập con, trần tài nguyên, cách phát triển và xác nhận cùng đặc tả xử lý tiền tố. Có thể bắt đầu bằng phân loại trực tiếp với quy ước đầu vào tăng dần rõ ràng mà chưa cần agent. Việc trả phí cần kiểm chi phí và xin phép riêng.

Chỉ so sánh workflow với agent khi đã có hợp đồng cho cả hai bộ máy. Để kết luận về cách điều phối, cần kiểm soát mô hình, công cụ, đầu vào quan sát, quy trình cảnh báo và tài nguyên, đồng thời công bố các khác biệt khác. Phân biệt kết quả phân loại gốc, thời điểm tổng hợp, độ trễ thực và khả năng chuyển sang tiếng Việt. Kiểm toán này không cho phép chạy các mô hình đó.
