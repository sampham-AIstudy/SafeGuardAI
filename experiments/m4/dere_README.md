# M4 · Thăm dò DeReLab cục bộ

Thiết kế và căn cứ nằm ở [lịch sử M4](../../docs/experiments/m4-lich-su.md), mục *Tách tác dụng của lịch sử và dự đoán cũ*, phần *Phạm vi 4B*. Phép thăm dò kiểm đường chạy và cho tín hiệu đầu về câu hỏi của M4: khi tin mới đến, mô hình sửa đúng mốc phải đổi và giữ đúng mốc phải giữ hay không, và việc mang dự đoán trước của chính mô hình có làm thay đổi kết quả hay không. Đây là mẫu phát triển nhỏ. Kết quả không dùng để chọn cấu hình hay suy rộng.

## Dữ liệu và khóa

- **Nguồn.** Sáu JSON chính của [DeReLab](https://github.com/Jayanta47/DeReLab/tree/21d8e471005354859a4ff0947123a3a1d412b69e/datasets) ở commit `21d8e471005354859a4ff0947123a3a1d412b69e`, giấy phép CC BY 4.0. Bỏ bản đảo thứ tự, bản sinh lại và bản thực thể thật. Bộ đọc kiểm mã blob Git của từng tệp và của LICENSE trước khi dùng.
- **Nhóm và tách.** Mỗi mẫu là một đồ thị. Khóa nội dung là SHA-256 của tập câu cạnh đã phát hành. Không có hai mẫu trùng nội dung giữa các tệp. Mỗi nhóm vào `dev` nếu băm có muối `m4-dere-split-v1|` dưới 0,2, còn lại giữ cho đánh giá. Tỷ lệ dev theo sáu tầng: 28, 35, 36, 27, 22, 28 trên 150.
- **Mẫu thăm dò.** Trong phần dev của mỗi tầng, lấy hai đồ thị đầu theo băm có muối `m4-dere-probe-v1|`. Phép chọn không đọc nhãn hay đầu ra mô hình; kiểm thử xác nhận đảo toàn bộ nhãn không đổi phép chọn. Khóa ghi trước khi chạy mô hình tại `.local/m4/dere-lock/lock.json`.
- **Đổi và giữ.** Mỗi đoạn giả thuyết bắt đầu ở `initial_answer` và đặt lại mốc trước. Ở mỗi `update_answer`, so nhãn với nhãn ngay trước trong cùng đoạn. Toàn bộ sáu tệp có 2.436 mốc đổi, 9.246 mốc giữ, trong đó 1.621 mốc giữ có tác động `weaken`, khớp mục *Khảo sát và kiểm trực tiếp* của [lịch sử M4](../../docs/experiments/m4-lich-su.md).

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

- **Khóa chung.** Mọi lần chạy giữ khóa `.local/m4/dere.STOP.guard/` suốt lúc chạy, nên chỉ một lần chạy DeReLab hoạt động tại một thời điểm, với mọi thư mục chạy. Lần chạy chết không sạch (SIGKILL, mất điện) được phát hiện ở lần mở kế tiếp, từ bất kỳ thư mục nào: ghi tệp dừng, tính lượt đang gửi và chặn khi tiến trình con còn sống.
- **Dừng.** `python3 -B -m experiments.m4.run_guard stop .local/m4/dere.STOP "lý do"`. Bộ chạy kiểm ngay trước khi giữ chỗ một lượt và kiểm lại sau khi nạp mô hình, trước khi yêu cầu rời tiến trình. SIGTERM, SIGINT, SIGHUP, hai lỗi dịch vụ liên tiếp (đếm qua các lần chạy), lỗi bất thường hoặc còn lượt dở khi kết thúc cũng ghi tệp này. Tệp rỗng, `{}` hay không đọc được vẫn là dừng.
- **Gỡ dừng là lệnh riêng.** Lệnh chạy không gỡ được dừng. `--clear-stop` cũ luôn bị từ chối. Người có thẩm quyền xem tệp dừng và mã của nó bằng `python3 -B -m experiments.m4.run_guard check .local/m4/dere.STOP`, rồi gỡ bằng `python3 -B -m experiments.m4.run_guard clear .local/m4/dere.STOP <mã-dừng> "<căn cứ cho phép>"`. Lệnh gỡ bị từ chối khi căn cứ rỗng, mã không khớp tệp đang có (nên phát lại lệnh gỡ cũ không gỡ được lần dừng mới), có lần chạy đang hoạt động hoặc tiến trình con của lần trước còn sống. Căn cứ được ghi vào sổ chung và vào lần chạy kế tiếp trong `guard.json`.
- **Chạy nối.** Thư mục đã có tiến độ cần `--resume`. Khóa đã gửi mà không ghi được kết quả không bao giờ được gửi lại và được báo ở `lost_not_resent`.
- **Giới hạn cộng dồn.** `guard.json` giữ thời gian chạy (tính cả nạp mô hình, không tính lúc nghỉ giữa hai lần chạy), số yêu cầu và chi phí qua mọi lần. Mỗi yêu cầu được giữ chỗ trước khi gửi, kèm chi phí tối đa một lượt `--call-cost-usd`. Chỉ thay mức giữ chỗ bằng số đo thật sau khi dòng vết đã ghi. Thiếu số đo, lỗi dịch vụ và lượt dở giữ nguyên mức tối đa. Không nâng được giới hạn khi chạy nối. Mặc định 4 giờ, số yêu cầu bằng số lời gọi trong kế hoạch, 0 USD. `--max-requests 0` nghĩa là không gửi.
- **Thư mục cũ chưa có `guard.json`.** Phải nhập số đã dùng đã đối chiếu, kèm `--resume`: `--legacy-requests` (số nguyên, không nhỏ hơn số dòng vết), `--legacy-elapsed-seconds` (lớn hơn 0), `--legacy-cost-usd` và `--legacy-source` không rỗng. Thiếu một mục thì từ chối. Khóa của lượt cũ bị mất không xác định được, nên chưa chặn gửi lại riêng từng khóa ấy. Chúng chỉ bị tính vào trần số yêu cầu.
- **Xem trạng thái.** `python3 -B -m experiments.m4.run_guard status <thư-mục-chạy>`.

Cơ chế này chỉ chặn bộ chạy DeReLab dùng chung tệp dừng. Nó không chặn lệnh khác dùng GPU, không phân biệt ai chạy lệnh gỡ, và không thay việc xin phép người dùng trước khi gỡ.

## Đầu ra

- `manifest.json`: băm khóa và sáu tệp, trọng số, phiên bản và băm llama.cpp, lệnh máy chủ, tham số sinh, lời nhắc, băm mã, HEAD, từng đợt chạy.
- `trace.jsonl`: mỗi khóa `đồ_thị|hội_thoại|mốc|cách` một dòng, gồm yêu cầu nguyên văn và băm, dự đoán mang theo, kết quả quét rò nhãn, đầu ra gốc, đáp án đã đọc, trạng thái, token và thời gian. Vết không giữ nhãn.
- `summary.json`: số lượt theo trạng thái, token, thời gian sinh, lý do dừng và số cộng dồn của guard.
- `guard.json`: giới hạn, từng lần chạy (bắt đầu, lần cuối hoạt động, cách kết thúc, pid tiến trình con, lần gỡ dừng trước đó kèm căn cứ), số yêu cầu đã gửi, lượt không ghi được, chi phí, số lỗi dịch vụ liên tiếp, số nhập từ vết cũ.
- `.local/m4/dere.STOP.guard/state.json`: sổ chung, gồm lần chạy đang hoạt động, các lần chạy trước và mọi lần gỡ dừng.
- `scores.json`: đúng mốc đầu, đúng ở mốc đổi và mốc giữ, trung bình đều hai tỷ lệ, đúng cả hai mốc, tỷ lệ hợp lệ, so ghép cặp `carry` với `reread`, mức trùng dự đoán trước khi dự đoán ấy đúng hoặc sai, tách theo tác động và loại cập nhật, và khoảng tin cậy 95% lấy mẫu lại theo đồ thị.

## Hạn chế

- Kho tác giả ở commit này không có mã đánh giá hay lời nhắc gốc. Lời nhắc ở đây do đội viết, nên điểm không so được với bài báo.
- Nhãn `initial_answer` luôn là `yes` ở cả sáu tệp. Điểm mốc đầu không đo hiểu.
- Đọc lại và mang dự đoán dùng chung dự đoán mốc trước của `reread`, nên phép so cô lập việc hiển thị dự đoán, không mô phỏng chuỗi tự mang qua nhiều mốc.
- Mẫu nhỏ, phân bố đổi/giữ lệch theo tầng và hai đồ thị default dễ được chọn không có mốc đổi. Không chọn lại theo nhãn.
- Dữ liệu tổng hợp tiếng Anh theo mẫu, công khai, có thể đã vào dữ liệu huấn luyện. Nhãn do thuật toán trên đồ thị, chưa đối chiếu với người.
