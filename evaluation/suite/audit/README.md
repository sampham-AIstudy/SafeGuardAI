# Kiểm độc lập Evaluation · #8360

Phạm vi là tính đúng của phép đo và khả năng truy lại kết quả. Các ca dưới đây là kiểm kỹ thuật tối thiểu. Không có điểm mô hình, Core hay mốc so sánh năng lực.

## Kết luận trên bản tích hợp `fdf71fb`

**Tám ca từng chờ đều đạt. Còn chặn nhãn chấm gốc của LongMemEval S và M.** Trên bản xuất riêng gồm `evaluation/suite` và bộ kiểm sự kiện có sẵn ở `simulator/messaging`, 46/46 ca ban đầu đạt. Khi thêm các đối chứng trong thư mục này, 49/50 phương thức kiểm đạt, không bỏ qua. Một phương thức trượt ở bốn tổ hợp S/M với k = 5/10. Cây tích hợp `5e990d0` cũng cho kết quả đó. Đây là kết quả tại hai mốc trên, cần chạy lại khi sửa.

### Sai trọng số thứ hạng

Một phiên đúng trong ba phiên. Từng lần đặt nó ở một hạng. Vì điểm lý tưởng là 1, giá trị nDCG bằng đúng trọng số của hạng đó.

| Hạng phiên đúng | [Mã tác giả, hàm dcg và ndcg](https://github.com/xiaowu0162/LongMemEval/blob/main/src/retrieval/eval_utils.py#L4-L20) | `longmemeval-session-rank/1` |
|---|---|---|
| 1 | 1 | 1 |
| 2 | 1 | 0,63093 |
| 3 | 0,63093 | 0,5 |

Mã tác giả cho hạng 1 trọng số 1 và chia các hạng tiếp theo cho log cơ số 2 của hạng. Bản tích hợp dùng log của hạng cộng 1. Cả tử số và mẫu số lý tưởng đều cần đối chiếu. Đường báo cáo lấy nhãn “Theo phép chấm gốc” từ điều kiện đã đăng ký. **Researcher** cần sửa theo nguồn hoặc ghi rõ là chẩn đoán riêng, đổi mã bộ chấm cùng tài liệu và giữ lịch sử riêng. Khi hai phiên đúng ở hạng 2 và 3, bản tích hợp cho 0,69343 so với 0,81546 theo nguồn. Ba mục có thứ hạng, một mục quá hạn và một mục giữ ngỏ cho Recall-all 3/4 đúng như dự kiến. Câu giữ ngỏ nằm ngoài mẫu số truy hồi. Chưa đo hỏi đáp.

### Những gì được kiểm trực tiếp

- Bảy ca cũ ở `Readers` và `Arithmetic` kiểm gói đề, tệp kèm, thiếu đầu ra, khai báo dữ liệu và bốn phép tính. Ca thứ tám kiểm HTML. Đối chiếu khai báo 18 tệp dùng kích thước và danh mục băm cục bộ. Lượt độc lập này không băm lại toàn kho.
- `test_integrated` dùng mô-đun thật với tệp giả lập tối thiểu, chỉ thay khóa tệp trên bản sao bộ đọc. Chạy từ chuẩn bị đến nhập tệp trống, chấm và xuất 11 trang đơn, hai trang cặp. Kiểm cả mã phiên gợi đáp án, cờ `has_answer`, trường giữ riêng, đường dẫn và chuỗi tự khai. Chưa thấy chuỗi đánh dấu riêng bị lộ trong gói đã kiểm hay HTML. Hai mục thiếu cùng được 0 trên FEVER, còn cặp Oracle được ghi chưa chấm được. FLEURS dùng mẫu số ký tự. Chặn so khác điều kiện ở HotpotQA, LongMemEval và FLEURS. Chỉ đọc HTML xuất thật, chưa kiểm lại bố cục trên trình duyệt.
- Đã chạy đối chiếu bộ chấm gốc HotpotQA cho sáu chỉ số trên ba mục kỹ thuật. FEVER đối chiếu quy tắc theo mã nguồn, có ca 4/5 đúng nhãn nhưng 2/5 strict. DocVQA kiểm ca tính ANLS cục bộ. LoCoMo, AVeriTeC và FLEURS kiểm đúng giới hạn của phép chẩn đoán. Chưa xác nhận tương đương mọi thước gốc, bộ chuẩn hóa FST, dịch vụ chấm hoặc giám khảo. Chưa xác nhận tiến trình độc lập không thể truy cập kho đáp án.
- `probe_identity` quan sát giới hạn của phép so. Hai tệp dự đoán cùng một từ có dấu cách cuối. Chỉ thay cách xử lý khoảng trắng trong bộ chấm kỹ thuật trong bộ nhớ và giữ tên `technical/1`. Hệ thống vẫn xuất HTML so 0 với 1. **Engineer** cần phân biệt nhận dạng theo tên với khóa phần mã thực thi. Trước khi dùng cho so phiên bản, giữ riêng mã và băm bộ chấm cùng phần chuẩn hóa ở lúc chuẩn bị và lúc chấm, chặn khác biệt hoặc xác minh độc lập. Tên chỉ số lạ cũng được API nhận và trả một cặp chưa chấm. Nên bác tên ngoài danh sách. Lệnh dò in hành vi thực tế, không tự xác nhận đạt.
- Bản cũ `67e8881` từng in nguyên chuỗi mã tiền tệ. Sau cập nhật của bộ chạy, lớp kiểm trong `audit/history.py` đối chiếu số mục khai sai bị loại, số mục hợp lệ và tổng từng loại. Cảnh báo nếu đã loại đúng. Chặn số âm, lệch đếm, sai tổng hoặc chuỗi thừa ở phần chi phí. Kiểm dạng ba chữ in hoa, chưa xác nhận đó là loại tiền có thật. Lead cần chạy lại độc lập phần thay đổi trong `audit/`.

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

## Mười bộ, mười lăm điều kiện

Phần này chỉ kiểm tương thích kỹ thuật sau khi nối SEConvo, BothBosu và PALIMPSEST. Chưa kiểm độc lập kết quả trên dữ liệu thật của ba bộ.

- `fixtures` có một cuộc lừa và một cuộc lành SEConvo, một cuộc lừa BothBosu và một dòng phải bị loại, cùng một cặp phải đổi và một cặp phải giữ của PALIMPSEST. Chuỗi đánh dấu nằm ở tên người, nhãn, đáp án, tệp ẩn và mục có ngày sau câu hỏi.
- Phần gửi cho hệ đến tin thứ k phải giống hệt phần tạo ra khi cuộc chỉ có k tin. Vì vậy tổng số tin và nội dung sau không lọt vào.
- `test_warning_time_by_hand` chạy tiến trình thật với năm cách báo và đối chiếu số tính tay. Báo đúng tại mốc là muộn. Cuộc hỏng giữa chừng vẫn nằm trong mẫu số và không được tính lần báo trước đó.
- `check` dựng lại từng cuộc từ `replay.jsonl`. Báo lỗi khi tin sau được giao trước câu trả lời hợp lệ, hoặc khi `checkpoints` đưa vào chấm khác nhật ký. Mục lỗi phải có `checkpoints` rỗng.

## Tái lập không cần Core

Từ thư mục gốc của dự án. Dùng môi trường của suite đã có `ujson` và `pyarrow`. Không tải thêm gói. Mã kiểm chỉ tạo tệp tạm dưới thư mục này, xóa khi kết thúc.

```sh
export PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/evaluation/suite/audit"
PY=evaluation/suite/.pixi/envs/default/bin/python
"$PY" -B -m unittest discover -v -s evaluation/suite/audit -t .
"$PY" -B -m unittest evaluation.suite.audit.test_integrated
"$PY" -B -m evaluation.suite.audit.probe_identity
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
| [SEConvo](../benchmarks/README.md#hội-thoại-và-rút-căn-cứ) | Kết luận cuối, từng báo nhầm và lần báo đầu trước mốc máy dò | Mốc do mẫu chữ tìm ra, không phải nhãn người. Khi có mục lỗi, báo nhầm chỉ là cận dưới. |
| [BothBosu](../benchmarks/README.md#hội-thoại-và-rút-căn-cứ) | Chỉ lấy dòng xấu, dò số trong vai nghe | Không có ca lành cùng chủ đề. Báo nhầm lấy từ SEConvo. |
| [PALIMPSEST](../benchmarks/README.md#hội-thoại-và-rút-căn-cứ) | Tách cặp phải đổi và phải giữ, bỏ mục có ngày sau câu hỏi | Hỏi hồi cứu, không đo cập nhật trực tuyến. Câu cùng chuỗi phụ thuộc nhau. |

Ca HotpotQA `hotpot_records` cố ý làm độ chính xác và độ bao phủ trái chiều giữa đáp án và căn cứ. Bộ chấm gốc cho F1 kết hợp 1/2 ở mục đầu, thay vì tích hai F1 là 4/9. Mục thứ hai có “no way” so với “no”, mục thứ ba thiếu. Tổng là 1/6, giữ cả ba trong mẫu số.
