# Khôi phục hồ sơ cũ

## Đợt gỡ phần không dùng 24/12/2026

Chủ dự án duyệt ở #10089. Các phần này không phục vụ Sessions hay Evaluations, và Core mới chưa chọn mô hình.

- **Ba hồ sơ kiểm dữ liệu** của ICFD-31k, SCAMBENCH và nhóm PhishVN, PhishRewrite, BABILong, kèm môi trường riêng của ICFD. [Kết luận và lệnh xem lại](evaluation/datasets.md#hồ-sơ-kiểm-đã-gỡ).
- **Dữ liệu ICFD-31k** ở `data/benchmarks/icfd-31k`. Đã khớp từng tệp với bản trong `private-data.tar.xz` trước khi xóa.
- **Công cụ `ffmpeg`** ở `.local/tools/media`, bản 9.1 từ conda-forge. Tệp khai báo và khóa giữ ở `env/media-tools.*` cạnh kho nén.
- **Ba mô hình** dưới đây. Trước khi xóa, mã băm trên máy khớp với mã Hugging Face công bố ở đúng revision.

| Mô hình | Tệp công khai | SHA-256 | Thư mục cũ |
|---|---|---|---|
| E5 | [model.onnx](https://huggingface.co/intfloat/multilingual-e5-small/blob/8d923955b027282ba975c0a4c825486c9ca4c490/onnx/model.onnx) | `ca456c06b3a9505ddfd9131408916dd79290368331e7d76bb621f1cba6bc8665` | `.local/models/e5/` |
| E5 | [tokenizer.json](https://huggingface.co/intfloat/multilingual-e5-small/blob/8d923955b027282ba975c0a4c825486c9ca4c490/tokenizer.json) | `0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39` | `.local/models/e5/` |
| BGE-M3 | [model.onnx](https://huggingface.co/BAAI/bge-m3/blob/5617a9f61b028005a4858fdac845db406aefb181/onnx/model.onnx) | `f84251230831afb359ab26d9fd37d5936d4d9bb5d1d5410e66442f630f24435b` | `.local/models/bge-m3/onnx/` |
| BGE-M3 | [model.onnx_data](https://huggingface.co/BAAI/bge-m3/blob/5617a9f61b028005a4858fdac845db406aefb181/onnx/model.onnx_data) | `1eebfb28493f67bba03ce0ef64bfdc7fc5a3bd9d7493f818bb1d78cd798416b4` | `.local/models/bge-m3/onnx/` |
| BGE-M3 | [tokenizer.json](https://huggingface.co/BAAI/bge-m3/blob/5617a9f61b028005a4858fdac845db406aefb181/tokenizer.json) | `21106b6d7dab2952c1d496fb21d5dc9db75c28ed361a05f5020bbba27810dd08` | `.local/models/bge-m3/` |
| Whisper Tiny | [ggml-tiny.bin](https://huggingface.co/ggerganov/whisper.cpp/blob/5359861c739e955e79d9a303bcbc70fb988958b1/ggml-tiny.bin) | `be07e048e1e599ad46341c8d2a135645097a538221678b7acdd1b1919c6e1b21` | `.local/models/` |

## Đợt dọn 23/12/2026

Chủ dự án duyệt ở #9975. Vết thí nghiệm, hồ sơ kiểm và đồ thử giao diện cũ rời `.local/` vào kho nén ngoài dự án, `mini-safeguard/backups/mini-safeguard-2026-12-23/` trong vùng làm việc của Lead. Mỗi kho đã giải nén thử và khớp từng tệp với bản gốc.

| Tệp | Chứa gì |
|---|---|
| `history.bundle` | Toàn bộ lịch sử Git, nhánh và tag tới hết đợt dọn |
| `private-data.tar.xz` | `evaluation/private` và `data/benchmarks`. Không gửi ra ngoài |
| `archive/experiments.tar.xz` | `exp002` đến `exp021`, `m1` đến `m4`, `study-8144`, `sgc-v1-d43`, `babilong-retrieval`, `media-scope-probe*`. Có thể chứa nội dung bộ riêng, không gửi ra ngoài |
| `archive/reviews.tar.xz` | `reviewer-*`, `engineer-8995`, `lab-core-runs`, `reouverture-*`, `runs`, `v2-model`, `v21`, `v3`, `v4`, `v4-model` |
| `archive/interface.tar.xz` | `designer-9552`, `ui-*`, `ui-redesign-9205`. Có thể chứa khóa phiên thử cũ |
| `archive/evaluation.tar.xz` | `evaluation/suite-dev`, tệp khóa của `evaluation/verify` |
| `ui-8935-notes/` | Ghi chú và kịch bản của gói `ui-8935`, không có khóa |
| `env/` | Danh sách gói của năm môi trường cũ và khóa Pixi trước 05/12 |

Đường dẫn trong bốn kho `archive/` tính từ `.local/`, trong `private-data.tar.xz` tính từ gốc dự án. Danh sách tệp và mã băm nằm cạnh từng kho. Lấy lại một mục, ví dụ `exp007`, vào thư mục mới:

```sh
grep exp007 archive/experiments.sha256
mkdir khoi-phuc && tar -xpf archive/experiments.tar.xz -C khoi-phuc exp007
```

**Không lấy lại được:** ảnh và phiên thử của `ui-8935`, trọng số tải dở và đệm Python cũ. Năm môi trường cũ đã xóa, còn danh sách gói và tệp khóa, chưa thử cài lại. Riêng khóa của `m3d-template-env` không đủ các gói Python nên có thể không dựng lại được y hệt, `torch` ở đó là bản CPU. Hướng dẫn trong `.local/benchmark-survey/pilot-9797*` còn gọi `.pixi/envs/default` đã xóa, cần đọc lại thì thay bằng `.pixi/envs/lab`. Bảy liên kết trong `engineer-8995/original` trỏ về thư mục dự án và không còn dùng được. E5 và BGE-M3 chuyển từ `.local/exp002-probe/` sang `.local/models/`.

Hồ sơ trước ngày này ghi `Shared/<tên>` thì nay ở `Shared/mini-safeguard/<tên>`. Trang tài liệu đã gộp xem bằng `git show 33b7414:<đường dẫn>`, bản trước khi đổi chỗ bằng `git show 1cf38a6:<đường dẫn cũ>`. Kho nén và bản sao vẫn nằm trên cùng ổ đĩa với dự án.

## Mốc trước đợt dọn 22/12/2026

Từ 1.102 còn 360 tệp trong Git. Hồ sơ chi tiết của Lab và các Core cũ xem bằng `git show da80ad2:docs/state.md`. Kết quả kiểm sau đợt đó xem bằng `git show 33b7414:STATES.md`.

Tag cục bộ `archive/pre-clean-2026-12-22` trỏ tới `da80ad24f8da493b783f002c8a60acf445ffc4c5`. [Bài học](core/lessons.md) dẫn đúng bản này. Tag có thể chưa có ở máy khác. Nếu kho có commit, có thể tra trực tiếp mà không đổi nhánh.

```sh
git show da80ad2:docs/experiments/EXP-002-hybrid-retrieval/results.md
git ls-tree -r --name-only da80ad2 -- docs/experiments experiments evaluation
```

Bản lưu riêng của Lead ở `mini-safeguard/backups/mini-safeguard-pre-clean-2026-12-22/history.bundle` trong vùng làm việc của Lead, ngoài kho. Từ thư mục chứa bundle, chọn tên thư mục đích mới. Chạy bước checkout **trong bản sao** vì bundle lưu tag, sau khi nhân bản thư mục làm việc có thể trống.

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

E5, BGE-M3 và Whisper Tiny được giữ lại ở đợt này, rồi gỡ ngày 24/12. 14 thư mục thử giao diện cũ trong `.local/` cũng đã xóa. Ghi chú, mã thử và số đo của chúng nằm ở bản nén riêng của Lead, `mini-safeguard/backups/mini-safeguard-designer-notes-2026-12-23/`, cùng máy. Ảnh chụp màn hình không lấy lại được.

## Mốc trước đợt tổ chức lại 05/12/2026

**Dữ kiện.** Tag chú giải cục bộ `archive/pre-reorg-2026-12-05` trỏ tới commit `5822121beda62f0aa7e03de6b77130899426f6c2` trên `g3m`. Hồ sơ tổ chức lại nằm ở Git 9d370ed (D10). Hồ sơ khảo sát tại `da80ad2:docs/project/repository-survey.md`.

Ví dụ lệnh đọc mã cũ qua SHA mà không cần đổi nhánh:

```sh
git ls-tree -r --name-only 5822121 -- src tests evaluation
git show 5822121:src/safeguard/partner_demo.py
git show 5822121:src/safeguard/service/http.py
git show 5822121:pixi.toml
```

### Bản sao đã mất

Bản sao riêng của Engineer, gồm `history.bundle` và `local-inputs.tar`, từng phục hồi thử đạt nhưng **không còn từ ngày 23/12/2026**, do bị xóa cùng thư mục cũ trong đợt dọn OpenBot. Mã và lịch sử tới mốc này vẫn còn trong Git và hai bundle mới hơn. Mất hẳn: môi trường Pixi cũ và chín tệp kết quả kiểm cũ. Chi tiết lần kiểm phục hồi xem `git show 33b7414:docs/archive.md`.

### Phạm vi dọn và giới hạn

Đợt dọn đã đưa `src/`, `tests/`, manifest/lock Pixi gốc, `pyproject.toml` và `pytest.ini` của implementation cũ ra khỏi cây hiện hành và giữ nguyên audit, danh mục đánh giá, quy tắc bỏ qua dữ liệu, benchmark/QC gốc và môi trường cục bộ. Reader và test cũ có thể truy xuất từ snapshot để cân nhắc tái sử dụng theo nhu cầu.

Chưa thử phục hồi trên máy thứ hai.
