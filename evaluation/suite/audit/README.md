# Kiểm độc lập Evaluation · #8360

Phạm vi là tính đúng của phép đo và khả năng truy lại kết quả. Các ca dưới đây là kiểm kỹ thuật tối thiểu. Không có điểm mô hình, Core hay mốc so sánh năng lực.

## Đối chiếu với Engineer, Researcher và Designer

### Bộ chạy

Kiểm lại trên `67e8881` ngày 19/12/2026. Bảng dưới ghi các lỗi đã tái lập khi tích hợp và điều kiện đã kiểm lại sau sửa. Không dùng kết quả nào làm điểm đánh giá năng lực.

| Phản ví dụ | Điều kiện đã kiểm lại |
|---|---|
| Tệp gốc đổi cùng cỡ rồi đặt lại giờ sửa. Cỡ tổng thể trong tệp mẫu từ 2 thành 1 làm độ bao phủ thành 1/1 thay cho 1/2 | Không dùng lại băm cũ ở ca này. Bác cỡ tổng thể sai và đổi mã mục dù đã băm lại danh sách. |
| Ghi đề dài với thời hạn 50 ms nhưng bên nhận đợi hơn 600 ms. Tiêu đề do bên gửi tự ghi có thể thay mã mục bộ chạy quan sát | Hạn bao gồm lúc ghi. Mã tự khai được ghi riêng. Vết mâu thuẫn không chứng minh được truy xuất. |
| Bốn mục có đủ trạng thái nhưng trước đây không chấm được vì ghi JSON sắp khóa lại. Hoặc đổi chỗ hai mã mục sau chuẩn bị | Kiểm theo thứ tự đề, khóa ánh xạ trước nhập. Ca một đúng, một sai định dạng, một lỗi, một thiếu có điểm 1/4. Dòng trùng hoặc ngoài mẫu bị bác cả lượt nhập, cho phép nhập lại trước khi chốt. |
| Sửa bản kê, ảnh sau chuẩn bị, đầu ra, sự kiện sau thu hoặc dữ liệu trước đọc tham chiếu | Phát hiện từng thay đổi riêng lẻ. Bản `7aa1823` chưa chặn đổi ảnh, luồng và cỡ tổng thể. |
| Thay riêng hạn, điểm, số mục, nhân đôi dòng điểm, đổi trạng thái hoặc gói phát sau chấm | So cặp bác cả sáu. Không xuất báo cáo khi điểm đã bị sửa. Khi bộ đọc đổi nội dung với cấu hình cũ, so cặp cũng bị bác. |
| CER cao từng được tính là tốt hơn. Truyền kết quả A–B khi in cặp A–C khác hạn | CER thấp được tính tốt hơn khi khai đúng chiều. API xuất so sánh kiểm lại cặp. Vẫn cần đọc tỷ lệ lỗi toàn tập riêng với trung bình chênh từng câu và không coi câu cùng hội thoại là độc lập. |

Đối chiếu riêng `check_index` với chỉ mục sau khi sửa cỡ mẫu, lặp bước chấm, đảo thời gian hoặc cắt dòng cuối. Hàm trả `False` khi thiếu hoặc không khớp. Chạy `evaluation.suite.audit.check_index(Path(...))` khi thư mục và chỉ mục mẹ còn tại chỗ. Lệnh kiểm một hồ sơ chỉ đọc bên trong hồ sơ nên không tự kiểm chỉ mục mẹ.

## Tái lập không cần Core

Từ thư mục gốc của dự án. Dùng môi trường của suite đã có `ujson` và `pyarrow`. Không tải thêm gói. Mã kiểm chỉ tạo tệp tạm dưới thư mục này, xóa khi kết thúc.

```sh
export PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/evaluation/suite/audit"
PY=evaluation/suite/.pixi/envs/default/bin/python
"$PY" -B -m unittest discover -v -s evaluation/suite/audit -t .
"$PY" -B -m unittest evaluation.suite.tests.test_suite.Cli
```

Khi chỉ cần kiểm một hồ sơ đã có, gọi `evaluation.suite.audit.check(Path(...))` từ Python, hoặc dùng lệnh `audit` của suite. Phần này chỉ đọc thư mục được chỉ định. Không tra đáp án hay gọi lại bộ chấm. Việc tách mẫu và rò đáp án cần đối chứng ở bộ đọc. Không thể chứng minh hoàn toàn bằng cách đọc lịch sử sau chấm.

- `test_protocol` kiểm thứ tự mẫu, tệp đổi sau lưu đệm, hạn khi chờ hoặc khi ghi, nguồn mã mục ở ranh giới gọi. Phần ghi vết thay cả máy chủ và máy khách bằng đối tượng trong bộ nhớ.
- `test_runner` tạo lịch sử tạm bằng bộ chạy thật với một giao diện kỹ thuật rất nhỏ. Có ca sạch, ca thiếu và ca đổi sau khi chấm. Nhập dự đoán đảo thứ tự phải giữ nguyên ánh xạ, không xét thứ tự khóa trong đối tượng JSON. Luồng có mốc hỏi ở giữa không được giao sự kiện tương lai.
- `test_adversarial` thử đổi điều kiện, lớp hỗ trợ, gói thực gửi, phiên bản, tệp đính kèm và chiều thước đo. Tiến trình nhận cục bộ đọc một dòng rồi đợi hữu hạn để kiểm xử lý quá hạn. Không chạy Core hoặc mô hình.
- `test_benchmarks` chỉ dùng gói định dạng tối thiểu, bảng băm công bố cục bộ và [bộ chấm HotpotQA](https://github.com/hotpotqa/hotpot/blob/3635853403a8735609ee997664e1528f4480762a/hotpot_evaluate_v1.py) có băm khớp bản đã đọc. Đối chiếu số học theo từng trường hợp. Kiểm thử có thể trả mã lỗi khi phát hiện phản ví dụ. Không gắn nhãn “đạt” cho lỗi đã biết.

## Ranh giới bằng chứng

- Mã băm cùng máy phát hiện mâu thuẫn và thay đổi riêng lẻ. Ai có quyền ghi lại đồng thời mọi tệp lẫn dấu băm có thể tạo lịch sử nhất quán khác. Cần lưu dấu của giao thức, mã chấm, mẫu, ngân sách và tập đối chiếu độc lập **trước khi có điểm**. Khóa từng lần chạy không tự ngăn chọn lần đẹp nhất hoặc đổi hạt giống. Một lần chạy mới phải giữ lý do, mẫu cũ và toàn bộ lịch sử kể cả lỗi.
- Kiểm thứ tự trong phần mẫu đã lưu không chứng minh đã chọn đúng từ toàn bộ quần thể. Kiểm quy tắc tiền tố ở bước nạp mẫu. Khi so cặp cần cả điều kiện như nhau và nội dung thực như nhau. Có cờ cảnh báo không đồng nghĩa nội dung thật đã rò.
- Thư mục `inputs` chỉ tách gói đề ở mức giao diện. Đường dẫn tuyệt đối có thể tiết lộ vị trí thư mục chứa ánh xạ riêng. Tiến trình cùng quyền đọc kho cục bộ có thể thấy cả đề lẫn đáp án. Chưa kiểm một vùng cách ly hệ thống tệp. Với dự đoán nhập tệp, không xác nhận hệ đã đọc gì, khi nào, hoặc đã dùng đúng nguồn. Mọi phép đo chỉ là kiểm kỹ thuật nội bộ.

## Đối chiếu phạm vi trước nghiệm thu

| Bộ | Kiểm xác định được từ dữ liệu và giao thức | Giới hạn cần giữ |
|---|---|---|
| [HotpotQA](https://hotpotqa.github.io/) | Hai chế độ phải có mã khác nhau, giữ điểm đáp án, căn cứ, kết hợp riêng | Hai tệp dev cục bộ cùng 7.405 câu. FullWiki có kết quả truy xuất cấp sẵn. Điểm không chứng minh tự tìm và không được cộng hai lần số câu độc lập. |
| [FEVER](https://fever.ai/2018/task.html) | Nhãn và đủ ít nhất một tập chứng cứ trong năm vị trí đầu, ngoại lệ thiếu thông tin theo [mã chấm](https://raw.githubusercontent.com/sheffieldnlp/fever-scorer/master/src/fever/scorer.py) | Đoán nhãn đúng khác tìm thấy tập căn cứ đủ. Thiếu thông tin trong kho khác mất quyền. |
| [LongMemEval](https://github.com/xiaowu0162/LongMemEval) | Kiểm hậu tố `_abs`, mã phiên chứa đáp án, cờ trong lượt, tách bản chỉ cấp căn cứ | Không suy thước chấm bằng giám khảo từ khớp chuỗi. |
| [LoCoMo](https://github.com/snap-research/locomo) | Giữ riêng loại câu hỏi, đáp án, tóm tắt và lượt có chứng cứ | Không coi mô tả ảnh như ảnh gốc. Phân tích theo cụm hội thoại. |
| [AVeriTeC](https://fever.ai/2025/task.html) | Câu hỏi phụ có đáp án, bài đã kiểm chứng và lý do thuộc phần giữ riêng | Đúng nhãn chưa đủ tính điểm kèm kiểm chứng chứng cứ. Phân biệt các phiên bản bộ chấm. |
| [FLEURS](https://arxiv.org/abs/2205.12446) | Tệp âm thanh tách khỏi bản chép. Lỗi ký tự tính trên tổng số ký tự chuẩn | Tỷ lệ nhỏ hơn tốt hơn, có thể vượt 100% do chèn thừa. Không suy chất lượng hiểu lời nói. |
| [SP-DocVQA](https://site.docvqa.org/challenges/2020) | Câu hỏi và trang tương ứng, kiểm riêng có hay không cấp văn bản nhận dạng, đáp án thay thế và khoảng cách chuỗi | Điểm gần đúng cao vẫn có thể sai một chữ số. Điểm validation không phải điểm test ẩn. |

Ca HotpotQA `hotpot_records` cố ý làm độ chính xác và độ bao phủ trái chiều giữa đáp án và căn cứ. Bộ chấm gốc cho F1 kết hợp 1/2 ở mục đầu, thay vì tích hai F1 là 4/9. Mục thứ hai có “no way” so với “no”, mục thứ ba thiếu. Tổng là 1/6, giữ cả ba trong mẫu số.

### Rủi ro còn lại khi xuất chi phí

Trên `67e8881` chưa có kiểm trường tiền tệ, `test_cost_cannot_disclose_raw_strings` đặt ký hiệu giữ riêng vào `cost.currency` của một dòng dự đoán hợp lệ. Báo cáo Markdown đã in nguyên chuỗi do hệ tự khai. Bộ kiểm độc lập nay chặn báo cáo qua `report.render` khi mã tiền tệ là văn bản tự do, số tiền âm hoặc tổng không khớp. Kiểm định dạng tạm theo mã ba chữ cái viết hoa như USD, VND, không xác nhận tên tiền tệ có thật. Cần **Engineer** thống nhất định dạng ở bước nhập, **Designer** không đưa chuỗi tự khai lên trang và **Lead** chạy lại độc lập. Gọi trực tiếp bộ trình bày ngoài đường kiểm, tệp điểm thô và các lệnh in thông tin thô chưa được bảo đảm bởi lớp kiểm này.

## Điều kiện đóng kiểm tích hợp

Lượt kiểm bộ chạy `67e8881` có 38 ca đạt, 8 ca chưa chạy do thiếu module. Bài kiểm dòng lệnh kỹ thuật riêng `Cli` chạy được. Chưa xác nhận module benchmark hoặc giao diện HTML qua bằng chứng đó.

- **Researcher** · Khi bàn giao, kiểm tên điều kiện, mã chỉ số, cấu trúc tham chiếu và quy ước mẫu số. `test_benchmarks.py` có 7 ca chờ đối chiếu với mã thật, dùng định dạng tệp kỹ thuật tối thiểu. Nếu khác định dạng dự kiến, cần chỉnh phần nối ca kiểm theo hợp đồng đã công bố và ghi lý do. Giữ riêng giá trị kỳ vọng có căn cứ. Đối chiếu đủ cả 7 bộ, các nhánh hỗ trợ, đường dẫn và cờ lộ đáp án, cả khi một mục không được trả lời. Chưa đối chiếu trực tiếp mã chấm ngoài HotpotQA.
- **Designer** · Kiểm hai trang đơn và trang cặp qua `render_run`, `render_compare`. Chưa xác minh trực tiếp HTML, hiển thị nhỏ, nội dung ẩn hay khi chỉ số chưa đo. Phải phân biệt không có số liệu với 0, nhập tệp với chạy trực tiếp, kiểm kỹ thuật với điểm thành phần và nghiệm thu Core.
- **Lead** · Chạy lại hai lệnh trên sau khi gộp. Kiểm kỹ các dòng `skipped` và lỗi từng điều kiện, không lấy riêng mã thoát 0. Cần đối chiếu độc lập phần kiểm do Reviewer viết. Chưa xác nhận ràng buộc mã nguồn bộ chấm nếu thay nội dung mã nhưng giữ tên và phiên bản cũ. Chú thích một phía và công thức hai phía của kiểm dấu cần thống nhất trước diễn giải.
