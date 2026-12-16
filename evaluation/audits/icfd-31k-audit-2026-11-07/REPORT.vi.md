# Kết quả kiểm toán khả năng dùng ICFD-31k

Bản dịch [báo cáo gốc](REPORT.md) ngày 2026-11-07. **Không dùng bản phát hành đã ghim làm bộ đo chính cho cảnh báo đầu tiên có căn cứ hoặc làm phép so sánh duy nhất giữa workflow và agent.** Có thể cân nhắc chẩn đoán phân loại trên dữ liệu tổng hợp với kết luận giới hạn rõ ràng. Chưa nên chạy thử bộ phát hiện trước khi biết vai trò đó có hữu ích không.

Kết luận chỉ áp dụng cho bản phát hành và mã đã kiểm. Không sửa, gán lại nhãn, dịch hay chia lại dữ liệu. Không huấn luyện hoặc đánh giá mô hình.

## Phiên bản và phạm vi

- Kho tác giả `SPELLAILab/ICFD-31k`, bản `5d02311657b2ca6454b5fb1c67bcdeb056b589c3`.
- Dữ liệu `rishia2220/icfd-31k`, bản `e91937a718b4cec97b8c06820225a9bdc30dd84a`.
- [Khóa bản phát hành](release-lock.json), [biên nhận tải](download-receipts.json), [kết quả truy xuất](retrieval-report.json), [kiểm toán dữ liệu](data-audit.json) và [diễn giải](interpretation.json) lưu định danh và số đo.
- Đường dẫn riêng đến dữ liệu thô và điểm lưu tiến độ nằm trong khóa và JSON kiểm toán. Báo cáo chỉ có số gộp. Nhóm chỉ đọc bốn hội thoại huấn luyện để kiểm khả năng sử dụng, không hiển thị nội dung hội thoại kiểm thử hay khác miền.

## Các phép kiểm đạt

Đã tải cả 83 phần trong bản kê, tổng cộng 64,617,715 byte. Kích thước và SHA-256 đều khớp bản kê và danh sách mã kiểm. Số lượng khớp công bố, gồm 31,000 hội thoại nguồn và 1,111,071 đoạn luồng. Lần tải này mất 33.62 giây, chưa thể suy ra thời gian các lần sau.

Không phát hiện UID hội thoại trùng, toàn văn trùng sau chuẩn hóa, UID hay văn bản trùng giữa các tập, hoặc nhóm `(conversation_uid, chunk_timestamp)` trùng. Các đoạn thuộc cùng tập với nguồn. Tên nhóm khác miền không trùng tên miền chính trong siêu dữ liệu. Kết quả xác nhận cách phân nhóm của bản phát hành, chưa kiểm độc lập tính mới về ngữ nghĩa.

Cả 1,111,038 đoạn kiểm được thời gian đều khớp phần đầu của nguồn. Có 33 đoạn chưa kiểm được ranh giới thời gian. Không thấy lời thoại tương lai trong các tiền tố kiểm được, nhưng người gán nhãn có thể đã biết diễn biến về sau.

## Các điểm hạn chế

### Tỷ lệ nhãn nguồn khác mạnh giữa các tập

| Tập | Lừa đảo | Lành tính | Tỷ lệ lừa đảo |
|---|---:|---:|---:|
| Huấn luyện | 6,481 | 14,519 | 30.86% |
| Xác nhận | 4,474 | 26 | 99.42% |
| Kiểm thử | 4,477 | 23 | 99.49% |
| Khác miền | 961 | 39 | 96.10% |

Chỉ cần luôn trả về lừa đảo trên tập kiểm thử tĩnh đã có thể đạt độ chính xác 99.49% và F1 lớp dương 99.74%, đồng thời báo nhầm mọi ca lành. Đây là phép tính từ số lượng. Chỉ 23 hội thoại lành dùng để ước tính báo nhầm. Điểm cao chưa đủ chứng minh hệ cảnh báo hữu ích. Không so trực tiếp các số này với điểm trên tập chia khác.

### Nhãn đoạn theo từ khóa và thời gian

[Mã ChunkExpander](upstream/src/generators/chunk_expander.py) tìm chuỗi con như `verify`, `confirm`, `urgent`, `password` và `otp` trong lời bất kỳ người nói nào. Nếu nhãn cuối là lừa đảo, lần khớp đầu tiên đặt mốc. Nếu không khớp, dùng 60% tổng thời lượng. Một số loại tình huống ép mốc ra vô cùng. Nếu nhãn cuối là lành tính thì mọi đoạn đều lành tính.

**Cả 1,111,071 nhãn đoạn đều khớp quy tắc này.** Nhãn không chỉ sao chép kết luận cuối, song chưa xác định độc lập thời điểm đủ căn cứ cảnh báo. Mốc dự phòng cần biết trước tổng thời lượng. Lời của người được bảo vệ hoặc từ thông thường có thể đặt mốc dù chưa có yêu cầu lừa dối. [Ca thử công khai](test_audit.py) minh họa hành vi đó.

Trong 1,942 hội thoại, cùng phần chữ đã quan sát nhận nhãn khác nhau ở các thời điểm khác nhau. Định dạng RoBERTa gốc chỉ đưa người nói và văn bản, thiếu đồng hồ hiện tại. Một hàm tất định không thể cho cả hai nhãn với cùng đầu vào chữ. Đây là hạn chế của phép đo thời điểm, chưa chứng minh mô hình nhận tin tương lai.

Nguồn còn có lớp chú thích thưa `chunk_level_analysis`. Trên 51,674 mốc so được chính xác, có 5,774 lần bất đồng với nhãn đoạn (11.17%). Chưa kiểm độc lập hai lớp nên không thể dùng thay thế nhau làm đáp án chuẩn.

### Ngoại lệ thời gian và cấu trúc

- Bảy hội thoại nguồn thiếu mốc giờ hoặc mốc không phải số, 19 có thời gian giảm. Bốn chú thích thiếu trường nhị phân hợp lệ, 21 sai kiểu thời gian.
- Bộ chuyển đổi đầu vào nghiêm ngặt dự kiến loại 563 đoạn do mốc tin sai hoặc lệch thứ tự.
- Sáu hội thoại nguồn không có đoạn phát hành.
- Trong 27,763 hội thoại có đoạn, câu cuối không xuất hiện ở bất cứ đoạn nào vì lưới ba giây dừng trước khi cuộc gọi kết thúc. Tự thêm câu cuối làm đổi giao thức phát lại và cần công bố.

Đây là kiểm cơ học, chưa rà toàn bộ ngữ nghĩa nhãn. Nhóm không âm thầm loại ngoại lệ khỏi quần thể nguồn hay đoán cách chuyển đổi.

### Chưa tái lập trực tiếp các đối chứng đã công bố

Bộ nạp gốc chờ các thư mục JSON theo lô và tự chia lại tập. Bản phát hành dùng các phần JSONL/Zstandard và Parquet đã chia sẵn. Cần bộ chuyển đổi nạp và chia tập. Chạy lệnh huấn luyện đơn thuần chưa tái lập giao thức này.

Nhóm kiểm số đã lưu mà không hiển thị đầu ra từng ca.

- Kiểm lại tĩnh có 4,500 mẫu, F1 0.996335. Kết quả riêng trên toàn bộ dữ liệu có 30,000 mẫu, F1 0.994017. F1, precision và recall tĩnh làm tròn trong bài báo khớp kết quả thứ hai. Số trùng nhau chưa đủ xác nhận nguồn gốc toàn bộ thí nghiệm hoặc có tập giữ riêng độc lập.
- Bản chia luồng đã lưu có 22,145/4,745/4,746 phiên và 604,752/130,951/129,116 đoạn. Số này khác tài liệu phát hành hiện tại. Chưa tìm được ánh xạ chính xác từng tập.
- Bộ nạp Gemma dùng các đoạn huấn luyện `cumulative_transcript`. Chưa chứng minh 5,000 mẫu lưu là 5,000 hội thoại đầy đủ độc lập. Bộ chấm loại đầu ra lỗi khỏi chỉ số chính và chuyển mọi dự đoán khác YES thành NO. Kết quả lưu ghi nhận không có lỗi thực thi.
- Phép phát hiện sớm theo luồng dùng đa số nhãn đoạn để chọn phiên lừa đảo vào mẫu số. Áp lên bản này sẽ bỏ 1,809 trong 4,476 hội thoại kiểm thử lừa đảo có đoạn. Còn một hội thoại lừa đảo không có đoạn. Mẫu số thiếu một phần ca lừa đảo theo nhãn nguồn.
- Một tập lệnh phụ thiết lập Gemma lỗi cú pháp dòng 19. Nhóm không chạy hoặc sửa.

Chưa đủ căn cứ xác nhận tái lập điểm công bố. Nhóm không tải trọng số, nhập mã huấn luyện hay tạo dự đoán thật.

## Kiểm chứng và tái lập

[13 phép kiểm trên ca công khai](tests.log) đều đạt, gồm ma trận nhầm lẫn biết trước, mẫu số không xác định, phân biệt lỗi với không cảnh báo, đầu vào sai dạng, loại đáp án và siêu dữ liệu, chặn tin tương lai, quy tắc từ khóa và dự phòng, xử lý nguồn sai dạng. Kiểm toán trả null cho tỷ số không xác định. Mã sklearn của tác giả dùng 0 trong một số trường hợp. Không dùng kết quả đã đổi quy ước làm điểm gốc.

Lần quét toàn bộ cuối mất 69.97 giây, dùng Python 3.12.16, PyArrow 24.0.0, Zstandard 0.25.0 và SQLite 3.54.1 theo [khóa môi trường](pixi.lock). Chỉ kiểm công cụ. Không gọi API suy luận, GPU hay mô hình chấm.

Lần quét chẩn đoán đầu bỏ nhầm nguồn có chú thích sai dạng, khiến một số đoạn có vẻ mất liên kết. Lần nối sau phát hiện thêm giả định về trường chú thích. Mã quét đã sửa để giữ mọi nguồn, báo riêng trường sai và tránh đoán chuyển đổi. Có ca hồi quy cho hai đường lỗi. Nhật ký và điểm lưu cũ vẫn còn nhưng chữ ký trong `data-audit.json` thay thế chúng. Số đoạn tưởng mất nguồn trước đó không phải lỗi đã xác nhận của dữ liệu tác giả.

Lệnh từ gốc dự án khi có đủ thư viện và tệp đã ghim, giữ nguyên đường dẫn lịch sử của báo cáo gốc.

```sh
pixi install --manifest-path evaluation/icfd-31k-audit-2026-11-07/pixi.toml
timeout 90s evaluation/icfd-31k-audit-2026-11-07/.pixi/envs/default/bin/python -I -m unittest discover -s evaluation/icfd-31k-audit-2026-11-07 -p test_audit.py -v
timeout 600s evaluation/icfd-31k-audit-2026-11-07/.pixi/envs/default/bin/python -I evaluation/icfd-31k-audit-2026-11-07/scan.py
timeout 90s evaluation/icfd-31k-audit-2026-11-07/.pixi/envs/default/bin/python -I evaluation/icfd-31k-audit-2026-11-07/analyze.py
```

Thời hạn trên là giới hạn vận hành. `retrieve.py --metadata-only` và `retrieve.py --download` dựng lại đầu vào đã ghim cùng biên nhận. `review_training.py` dựng mẫu huấn luyện mà không in hội thoại. Điểm lưu gắn với chữ ký nguồn và bản kê. Nguồn đổi sẽ tạo điểm lưu riêng mới để tránh trộn các lần không tương thích.

## Hệ quả đối với dự án tại thời điểm kiểm toán

Loại ICFD-31k khỏi bộ đo chính được đề xuất cho cảnh báo có căn cứ. Không nên chạy mô hình chỉ để lấy điểm cao. Có thể quyết định riêng về chẩn đoán phân loại tĩnh hoặc độ khớp quy tắc gốc. Kết quả cuộc gọi tổng hợp tiếng Anh/Hinglish không xác nhận hiệu quả nhắn tin tiếng Việt.

Tiếp tục đánh giá các ứng viên sẵn có trước khi đầu tư dữ liệu mới. Kiểm toán không xác nhận synthetic-v1 cục bộ, tính mới của nó hay cấp phép sinh mới. Đợt kiểm không đổi dữ liệu nguồn, bộ đo cục bộ, lịch sử kho hoặc mã của thành viên khác.
