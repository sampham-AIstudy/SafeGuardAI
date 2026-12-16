# M4 · Thăm dò DeReLab cục bộ theo D49

Phép thăm dò kiểm đường chạy và cho tín hiệu đầu về câu hỏi D48: khi tin mới đến, mô hình sửa đúng mốc phải đổi và giữ đúng mốc phải giữ hay không, và việc mang dự đoán trước của chính mô hình có làm thay đổi kết quả hay không. Đây là mẫu phát triển nhỏ. Kết quả không dùng để chọn cấu hình hay suy rộng.

## Dữ liệu và khóa

- **Nguồn.** Sáu JSON chính của [DeReLab](https://github.com/Jayanta47/DeReLab/tree/21d8e471005354859a4ff0947123a3a1d412b69e/datasets) ở commit `21d8e471005354859a4ff0947123a3a1d412b69e`, giấy phép CC BY 4.0. Bỏ bản đảo thứ tự, bản sinh lại và bản thực thể thật. Bộ đọc kiểm mã blob Git của từng tệp và của LICENSE trước khi dùng.
- **Nhóm và tách.** Mỗi mẫu là một đồ thị. Khóa nội dung là SHA-256 của tập câu cạnh đã phát hành. Không có hai mẫu trùng nội dung giữa các tệp. Mỗi nhóm vào `dev` nếu băm có muối `m4-dere-split-v1|` dưới 0,2, còn lại giữ cho đánh giá. Tỷ lệ dev theo sáu tầng: 28, 35, 36, 27, 22, 28 trên 150.
- **Mẫu thăm dò.** Trong phần dev của mỗi tầng, lấy hai đồ thị đầu theo băm có muối `m4-dere-probe-v1|`. Phép chọn không đọc nhãn hay đầu ra mô hình; kiểm thử xác nhận đảo toàn bộ nhãn không đổi phép chọn. Khóa ghi trước khi chạy mô hình tại `.local/m4/dere-lock/lock.json`.
- **Đổi và giữ.** Mỗi đoạn giả thuyết bắt đầu ở `initial_answer` và đặt lại mốc trước. Ở mỗi `update_answer`, so nhãn với nhãn ngay trước trong cùng đoạn. Toàn bộ sáu tệp có 2.436 mốc đổi, 9.246 mốc giữ, trong đó 1.621 mốc giữ có tác động `weaken`, khớp D49.

## Ba cách dự đoán

Cùng Qwen3-4B Q4_K_M bật Thinking qua llama.cpp CUDA của M3, chỉ nghe loopback, sinh xác định, seed 0, tối đa 2.048 token sinh, ngữ cảnh 8.192, 150 giây mỗi lượt, không tự thử lại.

- **Đọc lại (`reread`).** Toàn bộ thông tin người dùng đến mốc t, nguyên văn, đã bỏ phần câu hỏi của các lượt trước và câu hỏi tác động. Câu hỏi của mốc t giữ nguyên văn.
- **Mang dự đoán (`carry`).** Cùng lời nhắc, thêm đúng một câu ghi đáp án `reread` ở mốc t-1. Nếu mốc trước không có đáp án hợp lệ, câu ấy ghi `not available`.
- **Giữ nguyên (`keep`).** Không gọi mô hình, lấy đáp án `reread` ở mốc t-1.

Lời nhắc không chứa nhãn, tác động, loại cập nhật, khoảng cách, cấu hình, mã mẫu hay tên tệp. Bộ quét kiểm 13.268 lời nhắc dựng được từ sáu tệp và từng yêu cầu đã gửi. Không hỏi câu tác động.

## Lệnh

Chạy từ gốc kho. Thư mục khóa phải mới.

```bash
python3 -B -m experiments.m4.dere_data .local/m4/dere-lock-replay      # khóa lại, so với lock.json
python3 -B -m unittest experiments.m4.dere_test
python3 -B -m experiments.m4.dere_run .local/m4/dere-probe-replay
python3 -B -m experiments.m4.dere_score .local/m4/dere-probe-replay
```

Bản phát hành đặt tại `.local/m4/dere-input/upstream` theo đúng cây thư mục của kho tác giả.

## Dừng, chạy nối và giới hạn

[`run_guard.py`](run_guard.py) mở trước máy chủ mô hình. Bị từ chối thì thoát mã 4 và không gửi yêu cầu nào. Bị dừng thì thoát mã 3. Thoát mã 3 hay 4 là tín hiệu không được tự chạy lại.

- **Dừng.** `python3 -B -m experiments.m4.run_guard stop .local/m4/dere.STOP "lý do"`. Bộ chạy dừng trước lượt kế. SIGTERM, SIGINT, SIGHUP, hai lỗi dịch vụ liên tiếp và lần chạy trước chết không sạch (SIGKILL) cũng ghi tệp này. Tệp có hiệu lực với mọi thư mục chạy DeReLab.
- **Chạy nối.** Thư mục đã có tiến độ cần `--resume`. Còn tệp dừng thì cần thêm `--clear-stop "<căn cứ cho phép>"`. Căn cứ được ghi vào `guard.json`.
- **Giới hạn cộng dồn.** `guard.json` giữ thời gian chạy (tính cả nạp mô hình, không tính lúc nghỉ giữa hai lần chạy), số yêu cầu và chi phí qua mọi lần. Mỗi yêu cầu được đếm trước khi gửi. Lượt bị ngắt giữa chừng nằm trong `unrecorded` và vẫn bị tính. Không nâng được giới hạn khi chạy nối. Mặc định 4 giờ, số yêu cầu bằng số lời gọi trong kế hoạch, 0 USD.
- **Thư mục cũ chưa có `guard.json`.** Phải nhập số đã dùng đã đối chiếu: `--legacy-elapsed-seconds`, `--legacy-requests`, `--legacy-source`, kèm `--resume --clear-stop`.
- **Xem trạng thái.** `python3 -B -m experiments.m4.run_guard status <thư-mục-chạy>`.

Cơ chế này chỉ chặn bộ chạy DeReLab. Nó không chặn lệnh khác dùng GPU, cũng không chặn người cố ý gỡ tệp dừng rồi chạy lại.

## Đầu ra

- `manifest.json`: băm khóa và sáu tệp, trọng số, phiên bản và băm llama.cpp, lệnh máy chủ, tham số sinh, lời nhắc, băm mã, HEAD, từng đợt chạy.
- `trace.jsonl`: mỗi khóa `đồ_thị|hội_thoại|mốc|cách` một dòng, gồm yêu cầu nguyên văn và băm, dự đoán mang theo, kết quả quét rò nhãn, đầu ra gốc, đáp án đã đọc, trạng thái, token và thời gian. Vết không giữ nhãn.
- `summary.json`: số lượt theo trạng thái, token, thời gian sinh, lý do dừng và số cộng dồn của guard.
- `guard.json`: giới hạn, từng lần chạy (bắt đầu, lần cuối hoạt động, cách kết thúc, pid tiến trình con), số yêu cầu đã gửi, lượt không ghi được, chi phí, lần gỡ dừng kèm căn cứ.
- `scores.json`: đúng mốc đầu, đúng ở mốc đổi và mốc giữ, trung bình đều hai tỷ lệ, đúng cả hai mốc, tỷ lệ hợp lệ, so ghép cặp `carry` với `reread`, mức trùng dự đoán trước khi dự đoán ấy đúng hoặc sai, tách theo tác động và loại cập nhật, và khoảng tin cậy 95% lấy mẫu lại theo đồ thị.

## Hạn chế

- Kho tác giả ở commit này không có mã đánh giá hay lời nhắc gốc. Lời nhắc ở đây do đội viết, nên điểm không so được với bài báo.
- Nhãn `initial_answer` luôn là `yes` ở cả sáu tệp. Điểm mốc đầu không đo hiểu.
- Đọc lại và mang dự đoán dùng chung dự đoán mốc trước của `reread`, nên phép so cô lập việc hiển thị dự đoán, không mô phỏng chuỗi tự mang qua nhiều mốc.
- Mẫu nhỏ, phân bố đổi/giữ lệch theo tầng và hai đồ thị default dễ được chọn không có mốc đổi. Không chọn lại theo nhãn.
- Dữ liệu tổng hợp tiếng Anh theo mẫu, công khai, có thể đã vào dữ liệu huấn luyện. Nhãn do thuật toán trên đồ thị, chưa đối chiếu với người.
