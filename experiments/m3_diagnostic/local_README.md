# M3 · Đối chứng cục bộ

Chạy từ gốc kho với Python 3.11 trở lên, CUDA WSL và các hiện vật GGUF đã dùng ở M1. Bộ chạy kiểm SHA-256 của gói, trọng số và bộ chiếu ảnh, ghi phiên bản và băm binary cùng thư viện llama.cpp. Tiến trình chỉ nghe trên `127.0.0.1`, tắt tải qua mạng, giữ một mô hình trên GPU mỗi lúc. Thư mục đích phải mới.

```bash
python3 -B -m experiments.m3_diagnostic.local_controls .local/m3-diagnostic/controls-local-replay
python3 -B -m experiments.m3_diagnostic.local_verify .local/m3-diagnostic/controls-local-replay
```

12 yêu cầu chữ và 16 yêu cầu chữ–ảnh dùng định danh, nguồn, lời nhắc và bộ đọc JSON chung với nhánh Omni. Mốc sau mang nhận định của đúng phiên bản và cách đọc. Hai vế chữ dùng chung mốc đầu. Sinh xác định, seed 0, cửa sổ 8.192 token, tối đa 2.048 token sinh kể cả suy nghĩ. Qwen3-4B bật Thinking, Qwen3-VL-4B dùng bản Instruct. Bộ chạy giữ đầu ra gốc và ghi trạng thái khi chạm trần. Không tự thử lại yêu cầu.

- `manifest.json` giữ phiên bản mô hình thực tế, ngữ cảnh, tham số dự kiến, băm mã và băm gói.
- `trace.jsonl` giữ chữ, băm ảnh theo thứ tự, nhận định trước, đầu ra gốc, JSON đã đọc, thời gian và token từng lượt. Ghép với Omni theo phần khóa sau tên nhánh mô hình. Ở mốc sau, mỗi mô hình nhận nhận định trước của chính nó, nên phần này có thể khác giữa hai mô hình.
- `summary.json` giữ số lượt và tài nguyên. `compliance.local.json` giữ kiểm độ khớp với kế hoạch. `scores.local.json` là điểm cơ học. `blind.jsonl` và `blind-key.local.json` tách đầu ra để chấm giải thích trước khi mở ánh xạ nhánh.

Hai bản đối chứng là GGUF Q4_K_M, với bộ chiếu ảnh Q8_0, chạy bằng llama.cpp CUDA trên GPU 6 GiB. Bản BF16 dự kiến cần bộ trọng số và môi trường khác. Tên checkpoint, mẫu chat, tokenizer, xử lý ảnh và runtime cũng là một phần của cấu hình; đối chiếu Omni ước lượng hiệu ứng của cả cấu hình phục vụ. Hai câu diễn giải thêm về trạng thái chữ và chiều trục ảnh được dùng chung với bộ chạy Omni. Số token giữa môi trường phụ thuộc tokenizer và cách xử lý ảnh. Điểm cơ học chưa kiểm nghĩa của căn cứ hay độ khái quát sang dữ liệu mới.
