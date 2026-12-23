# Đọc báo cáo Evaluation tại máy

Từ gốc dự án, đặt `A` và `B` bằng mã hai lượt đã lưu. Lệnh đầu tạo một trang cho từng lượt. Lệnh sau tạo một trang chung, mặc định so chỉ số chính. Thêm `--metric` kèm mã chỉ số để chọn phép đo khác.

```sh
PY=evaluation/suite/.pixi/envs/default/bin/python
"$PY" -B -m evaluation.suite report "$A" "$B" --out .local/reports
"$PY" -B -m evaluation.suite compare "$A" "$B" --report-out .local/reports
```

Mở tệp HTML trong thư mục đích bằng trình duyệt. Mỗi trang tự chứa kiểu trình bày, không chạy mã hay tải tài nguyên ngoài. Tên trang so cặp chỉ chứa hai mã lượt. Dùng thư mục riêng cho mỗi chỉ số nếu cần giữ nhiều trang của cùng một cặp.

## Cách diễn giải

- **Phiên bản.** Phân biệt hợp đồng dùng chung `eval-suite/1`, giao thức bài và bộ chấm. LongMemEval dùng giao thức v2 cho cả S, M và Oracle. S và M dùng bộ xếp hạng phiên `longmemeval-session-rank/2`. Oracle vẫn dùng `longmemeval-oracle-qa/1`. Cả ba chưa đo điểm hỏi đáp. Báo cáo từ chối lượt có phiên bản hoặc điều kiện khác bản đăng ký hiện tại. Không sửa nhãn lượt cũ để so với lượt mới. So cặp còn yêu cầu cùng khóa mã chấm.

- **Phạm vi.** Kiểm kỹ thuật chỉ xác nhận đường chạy. Điểm thành phần chỉ có nghĩa trong điều kiện đã ghi. Với các bộ công khai, hợp đồng v1 chưa phân loại mục đích từng lượt nên trang ghi rõ khi chưa biết. Chưa nghiệm thu Core, chưa đo khả năng tự phát hiện theo thời gian. Không cộng các chỉ số thành điểm chung.
- **Mẫu.** Đầu trang ghi số mục chọn trên tổng thể. Mỗi dòng kết quả có mẫu số riêng. CER dùng số ký tự chuẩn. Tử số F1 có thể là tổng điểm lẻ. Số hiển thị làm tròn tới 8 chữ số có nghĩa. Phân biệt chưa chấm cả lượt, chưa đo từng chỉ số và điểm 0.
- **Căn cứ.** Đọc riêng các dòng đáp án, căn cứ và kết hợp khi có. HotpotQA cấp sẵn đoạn văn ở cả hai điều kiện. Đúng định dạng chưa xác nhận đáp án đúng. Xem [giao thức từng bộ](../benchmarks/README.md) để kiểm các ngoại lệ.
- **Báo trước.** SEConvo và BothBosu hỏi sau từng tin. Mốc ngày sinh, số thẻ và số an sinh do máy dò theo dạng chữ, không phải nhãn người. Mỗi ô báo trước luôn kèm tỷ lệ từng báo nhầm SEConvo của cùng lượt, cả khi so cặp. Thiếu tỷ lệ này thì ghi chưa đo. Luôn báo cũng đạt báo trước tối đa nên không đọc riêng thành năng lực.
- **Rút căn cứ.** PALIMPSEST tách câu phải đổi và câu phải giữ, tách đúng cả hai ngày và đúng riêng ngày sau. Hỏi hồi cứu, câu cùng chuỗi phụ thuộc nhau.
- **So sánh.** Bộ chạy kiểm toàn vẹn, cùng điều kiện, mẫu, cách thu và bộ chấm rồi tính lại kết quả trước khi xuất. Chỉ so chênh lệch B trừ A khi cả hai có điểm từng mục. Điểm phạt 0 vẫn là điểm. Kiểm tra cả bảng trạng thái vì hai đầu ra thiếu có thể cùng nhận 0. Kiểm dấu hai phía chỉ hỗ trợ chẩn đoán. Chiều tốt hơn phụ thuộc từng thước đo.
- **Chi phí.** Chỉ cộng phần tự khai theo từng mã tiền tệ ba chữ in hoa, không xác minh hóa đơn. Khi nhập tệp, thời gian chạy hệ thống chưa đo. Mã lượt rút gọn giúp đối chiếu lịch sử. Trang không in tên hệ tự khai, câu hỏi, tệp nguồn, đáp án, dự đoán, ghi chú hay thông báo lỗi thô.

## Kiểm lại bằng mẫu kỹ thuật

```sh
PY=evaluation/suite/.pixi/envs/default/bin/python
"$PY" -B -m unittest evaluation.suite.reports.test_reports
"$PY" -B -m unittest discover -s evaluation/suite/audit -t .
"$PY" -B -c 'from pathlib import Path; from evaluation.suite.reports.test_reports import preview; print(preview(Path(".local/reports-check")))'
```

Mở hai trang trong `.local/reports-check` ở chiều rộng 390 và 1440 px. Lượt A có một mục đúng, một sai định dạng, một lỗi và một thiếu. Kiểm điểm 1/4. Lượt B thiếu cả bốn, điểm 0/4. Trang so cặp phải ghi một mục A cao hơn, ba bằng nhau và chưa quy định chiều tốt hơn. Các bảng phải vừa màn hình. Mẫu chỉ dùng bộ kiểm nội bộ, không cần mô hình hoặc dữ liệu benchmark.

Tích hợp qua [hợp đồng mục 7](../CONTRACT.md). Dùng đường xuất của bộ chạy để kiểm lịch sử. Hai hàm tạo HTML chỉ trình bày dữ liệu đã kiểm, không thay thế việc xác minh tệp.
