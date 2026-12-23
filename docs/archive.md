# Khôi phục hồ sơ cũ

## Mốc trước đợt dọn 22/12/2026

Tag cục bộ `archive/pre-clean-2026-12-22` trỏ tới `da80ad24f8da493b783f002c8a60acf445ffc4c5`. [Bài học](core/lessons.md) dẫn đúng bản này. Tag có thể chưa có ở máy khác. Nếu kho có commit, có thể tra trực tiếp mà không đổi nhánh.

```sh
git show da80ad2:docs/experiments/EXP-002-hybrid-retrieval/results.md
git ls-tree -r --name-only da80ad2 -- docs/experiments experiments evaluation
```

Bản lưu riêng của Lead ở `backups/mini-safeguard-pre-clean-2026-12-22/history.bundle` ngoài kho. Từ thư mục chứa bundle, chọn tên thư mục đích mới. Chạy bước checkout **trong bản sao** vì bundle lưu tag, sau khi nhân bản thư mục làm việc có thể trống.

```sh
git clone --no-checkout history.bundle mini-safeguard-archive
cd mini-safeguard-archive
git checkout archive/pre-clean-2026-12-22
git rev-parse HEAD
git ls-tree -r --name-only HEAD | wc -l
```

Đối chiếu SHA ở trên và 1.102 tệp. Bản kiểm phục hồi độc lập khớp cây Git, 302/303 bài không cần mô hình đạt. Một bài trí nhớ cũ còn gọi thao tác đổi quyền đã bỏ. Đây không phải bản sao trọn môi trường.

Bundle nằm trên cùng máy và không chống mất ổ đĩa. Nó không chứa dữ liệu riêng, bộ chấm riêng, trọng số, kho phiên, vết trong `.local/` hoặc phiếu độc lập ngoài Git. Một số báo cáo chỉ phục hồi được kết luận và mã, chưa đủ đầu vào để chạy lại.

## Trọng số và ảnh thử đã xóa ngày 23/12/2026

Chủ dự án duyệt ở #9676. Trước khi xóa, mã băm trên máy khớp đúng tệp ở revision ghi dưới đây trên Hugging Face. Tải lại thì đặt về đúng thư mục và kiểm SHA-256.

| Mô hình | Tệp công khai | SHA-256 | Thư mục cũ |
|---|---|---|---|
| Qwen3-1.7B | [Qwen3-1.7B-Q4_K_M.gguf](https://huggingface.co/unsloth/Qwen3-1.7B-GGUF/blob/d7f544eead698dbd1f15126ef60b45a1e1933222/Qwen3-1.7B-Q4_K_M.gguf) | `b139949c5bd74937ad8ed8c8cf3d9ffb1e99c866c823204dc42c0d91fa181897` | `.local/exp005-probe/` |
| Qwen3-4B | [Qwen3-4B-Q4_K_M.gguf](https://huggingface.co/Qwen/Qwen3-4B-GGUF/blob/bc640142c66e1fdd12af0bd68f40445458f3869b/Qwen3-4B-Q4_K_M.gguf) | `7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5` | `.local/exp005-probe/` |
| Qwen3-8B | [Qwen3-8B-Q4_K_M.gguf](https://huggingface.co/Qwen/Qwen3-8B-GGUF/blob/7c41481f57cb95916b40956ab2f0b139b296d974/Qwen3-8B-Q4_K_M.gguf) | `d98cdcbd03e17ce47681435b5150e34c1417f50b5c0019dd560e4882c5745785` | `.local/exp005-probe/` |
| Qwen3-14B | [Qwen3-14B-Q4_K_M.gguf](https://huggingface.co/Qwen/Qwen3-14B-GGUF/blob/530227a7d994db8eca5ab5ced2fb692b614357fd/Qwen3-14B-Q4_K_M.gguf) | `500a8806e85ee9c83f3ae08420295592451379b4f8cf2d0f41c15dffeb6b81f0` | `.local/exp005-probe/` |
| Qwen3-VL-4B | [Qwen3VL-4B-Instruct-Q4_K_M.gguf](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct-GGUF/blob/1cd86afb9a95c410a6038ab3b40d8b578c892266/Qwen3VL-4B-Instruct-Q4_K_M.gguf) | `66358cb18bb6b3b1b6675aa412c7a88ef01d228f481184d13668e5201c730a0a` | `.local/m1-model/` |
| Bộ chiếu ảnh của Qwen3-VL-4B | [mmproj-Qwen3VL-4B-Instruct-Q8_0.gguf](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct-GGUF/blob/1cd86afb9a95c410a6038ab3b40d8b578c892266/mmproj-Qwen3VL-4B-Instruct-Q8_0.gguf) | `30ba2c7dd3127a4561b6cba9d13d0f711c91bdb38742e2f56d73c8cb596bd06d` | `.local/m1-model/` |
| GPT-OSS-20B | [gpt-oss-20b-MXFP4.gguf](https://huggingface.co/ggml-org/gpt-oss-20b-GGUF/blob/41e8a94d15d62070b36cf4553a0250717ecf46b8/gpt-oss-20b-MXFP4.gguf) | `27cd6c432c7672cb812a92f611cf3ba7bbc35928262bb1e1253ff4ee6ae35901` | `.local/models/` |

E5, BGE-M3 và Whisper Tiny được giữ lại. 14 thư mục thử giao diện cũ trong `.local/` cũng đã xóa. Ghi chú, mã thử và số đo của chúng nằm ở bản nén riêng của Lead, `backups/mini-safeguard-designer-notes-2026-12-23/`, cùng máy. Ảnh chụp màn hình không lấy lại được.

## Mốc trước đợt tổ chức lại 05/12/2026

**Dữ kiện.** Tag chú giải cục bộ `archive/pre-reorg-2026-12-05` trỏ tới commit `5822121beda62f0aa7e03de6b77130899426f6c2` trên `g3m`. Git bundle riêng ngoài repository chứa tag và toàn bộ lịch sử tới commit này. Hồ sơ tổ chức lại nằm ở Git 9d370ed (D10). Hồ sơ khảo sát tại `da80ad2:docs/project/repository-survey.md`.

Ví dụ lệnh đọc mã cũ qua SHA mà không cần đổi nhánh:

```sh
git ls-tree -r --name-only 5822121 -- src tests evaluation
git show 5822121:src/safeguard/partner_demo.py
git show 5822121:src/safeguard/service/http.py
git show 5822121:pixi.toml
```

### Bản sao và kiểm phục hồi

Bản sao nằm trong thư mục riêng `backups/mini-safeguard-pre-reorg-2026-12-05/` tại vùng làm việc của Engineer trên cùng máy. Thư mục quyền `0700`, hai bản lưu quyền `0600`. `git-anchor.txt` ghi SHA và tag. `SHA256SUMS` ghi checksum của `history.bundle` và `local-inputs.tar`. `restore-verification.log` ghi kết quả trích xuất và khôi phục. Bản lưu đầy đủ nằm ngoài Git.

- **Git.** `sha256sum -c SHA256SUMS`, `git bundle verify` và `git fsck --full --no-reflogs` đều đạt. Nhập bundle vào kho Git rỗng trong thư mục tạm, kiểm đúng commit, đối chiếu các mục do `git ls-tree` trả về rồi giải nén được 263 tệp được theo dõi ngoài tài liệu.
- **Tài nguyên ngoài Git.** Khôi phục từ tar vào thư mục tạm rồi đối chiếu kích cỡ, SHA-256, quyền và đích symlink của các mục. Khớp 29 tệp benchmark, 15 tệp QC/scorer riêng, 1 mô hình Whisper, 9 tệp kết quả kiểm cũ và prefix Pixi gồm 24.279 tệp thường, 2.969 symlink. Dữ liệu benchmark chỉ được sao chép và băm để xác minh bản sao.
- **Chạy lại bản cũ.** Cây đã phục hồi dùng Python 3.14.4 từ prefix Pixi `speech` đã phục hồi và Whisper Tiny đã lưu. Lệnh tương đương `python -I -B tests/run_checks.py --output-dir <thư-mục-kết-quả>` với `SAFEGUARD_TEST_SPEECH_MODEL` trỏ tới bản phục hồi. Kết quả `Ran 675 tests in 17.960s`, `OK (skipped=3)`, 1.858 ca con, 23/23 ca kiểm schema, 0 lỗi và 0 lần truy cập benchmark bị chặn trong suite. Chạy với môi trường biến được giới hạn; các test dùng fixture tổng hợp.

### Phạm vi dọn và giới hạn

Đợt dọn đã đưa `src/`, `tests/`, manifest/lock Pixi gốc, `pyproject.toml` và `pytest.ini` của implementation cũ ra khỏi cây hiện hành và giữ nguyên audit, danh mục đánh giá, quy tắc bỏ qua dữ liệu, benchmark/QC gốc và môi trường cục bộ. Reader và test cũ có thể truy xuất từ snapshot để cân nhắc tái sử dụng theo nhu cầu.

Phép kiểm xác nhận phục hồi mã, tệp và lần chạy tổng hợp trên máy hiện tại. Chưa thử phục hồi trên máy thứ hai, cài lại gói từ nguồn bên ngoài hoặc chạy dữ liệu đánh giá. Bản sao cùng máy chưa bảo vệ đủ trước sự cố mất ổ đĩa.
