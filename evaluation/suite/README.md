# Bộ chạy Evaluation `eval-suite/1` · vận hành

Bộ chạy đo một hệ bất kỳ trên các benchmark ở `.local/evaluation/`, độc lập với Core. Nó không gọi mô hình. Hệ được đo là một chương trình riêng, nhận đầu vào và trả dự đoán qua dòng JSON. Ranh giới giữa các phần được chốt trong [CONTRACT.md](CONTRACT.md).

```mermaid
flowchart LR
    D[".local/evaluation/<bộ>"] -->|băm đã khóa| P[prepare]
    P -->|inputs/tasks.jsonl<br/>không đáp án, mã mờ| X{hệ được đo}
    X -->|live: stdin/stdout| E[execute]
    X -->|file: tệp dự đoán| I[ingest]
    E --> S[niêm phong]
    I --> S
    S -->|rồi mới đọc đáp án| C[score · module Researcher]
    C --> H[(runs/index.jsonl)]
    H --> R[report · Designer]
    H --> V[compare · cùng dấu vân tay]
    H --> A[audit · Reviewer]
```

## Môi trường

Chạy từ gốc dự án. Môi trường pixi của suite nằm trong `evaluation/suite/` (Python 3.12, `pyarrow`, `ujson`), thư mục `.pixi/` ngoài Git.

```bash
cd evaluation/suite && pixi install && cd ../..
PY=evaluation/suite/.pixi/envs/default/bin/python
$PY -m evaluation.suite --help
```

Phần lõi của bộ chạy chỉ dùng thư viện chuẩn. `pyarrow` và `ujson` phục vụ bộ đọc và bộ chấm gốc của Researcher.

## Lệnh

| Lệnh | Việc làm |
|---|---|
| `list` | Các bộ và điều kiện đã đăng ký, lỗi nạp module nếu có |
| `verify [bộ…] [--full]` | Kiểm kích thước và SHA-256 của tệp đã khóa. Không có `--full` thì dùng bộ đệm theo thiết bị, inode, cỡ, mtime và ctime |
| `population BỘ --condition C` | Cỡ và băm của tập mục |
| `sample BỘ --condition C --seed S [-n N] --out TỆP` | Ghi tệp mẫu `eval-sample/1`. Không ghi đè tệp có sẵn |
| `prepare BỘ --condition C (--sample TỆP \| --seed S [-n N])` | Kiểm dữ liệu, kiểm mẫu, ghi đầu vào không đáp án vào thư mục lần chạy |
| `execute RUN -- LỆNH…` | Giao đầu vào cho hệ chạy trực tiếp, đo thời gian và tài nguyên, niêm phong |
| `ingest RUN --predictions TỆP` | Nhận dự đoán làm ở nơi khác, niêm phong |
| `score RUN` | Kiểm toàn vẹn, kiểm lại dữ liệu, đọc đáp án, chấm bằng module Researcher |
| `run BỘ --condition C … -- LỆNH…` | `prepare` + `execute` + `score` |
| `history`, `show RUN` | Lịch sử và chi tiết lần chạy |
| `compare A B [--metric M]` | So cặp từng mục, chỉ khi cùng dấu vân tay, chế độ đo, bộ chấm và cả hai qua kiểm toàn vẹn |
| `report RUN… [--out THƯ_MỤC]` | Gọi bộ trình bày của Designer, không có thì ghi `summary.md` tối giản. Từ chối lần chạy không qua kiểm toàn vẹn |
| `audit RUN` | Kiểm toàn vẹn của bộ chạy và kiểm độc lập của Reviewer |
| `trace-proxy --upstream URL --log TỆP` | Proxy ghi vết cổng gọi mô hình, dùng độc lập |

`RUN` là mã lần chạy, tiền tố duy nhất của mã, hoặc đường dẫn thư mục.

Tùy chọn của `prepare` và `run`:

- `--deadline-ms` (mặc định 60000): thời hạn mỗi mục, tính cả lúc ghi đầu vào.
- `--interface task|events`: giao từng bài, hoặc phát lại luồng sự kiện theo thứ tự.
- `--pace sync|fixed:<ms>`: nhịp phát lại, chỉ cho `events`.
- `--full-verify`: băm lại toàn bộ, bỏ qua bộ đệm.

Tùy chọn của `execute` và `run`:

- `--trace-upstream URL`: bật proxy ghi vết tới máy chủ mô hình loopback. Hệ nhận `EVAL_MODEL_BASE_URL`.
- `--store-bodies`: lưu cả thân yêu cầu và phản hồi theo băm.
- `--gpu`: lấy bộ nhớ GPU toàn thiết bị bằng `nvidia-smi` ở đầu và cuối mỗi mục.
- `--cwd`: thư mục làm việc của hệ.

## Ví dụ

```bash
# 1. Kiểm dữ liệu và chốt mẫu (Researcher quyết cỡ và hạt giống trong giao thức)
$PY -m evaluation.suite verify hotpotqa
$PY -m evaluation.suite sample hotpotqa --condition distractor --seed hp-2026-12 -n 200 \
    --out evaluation/suite/benchmarks/samples/hotpotqa-distractor-200.json

# 2a. Hệ chạy trực tiếp
$PY -m evaluation.suite run hotpotqa --condition distractor \
    --sample evaluation/suite/benchmarks/samples/hotpotqa-distractor-200.json --deadline-ms 120000 \
    -- python path/to/system.py

# 2b. Hoặc xuất đầu vào, chạy ở nơi khác, rồi nhận kết quả
$PY -m evaluation.suite prepare hotpotqa --condition distractor --sample …
#    → inputs ở .local/evaluation/runs/<run>/inputs/tasks.jsonl
$PY -m evaluation.suite ingest <run> --predictions preds.jsonl --system-name "…"
$PY -m evaluation.suite score <run>

# 3. Lịch sử, so cặp, báo cáo, kiểm
$PY -m evaluation.suite history --benchmark hotpotqa
$PY -m evaluation.suite compare <runA> <runB>
$PY -m evaluation.suite report <runA> <runB>
$PY -m evaluation.suite audit <runB>
```

Lệnh trong ví dụ chỉ minh họa cú pháp. Chưa có cỡ mẫu, hạt giống hay hệ nào được chốt.

## Hệ được đo viết thế nào

Một chương trình đọc từng dòng stdin và in đúng một dòng dự đoán cho mỗi dòng `task` hoặc `checkpoint`. Các dòng khác trên stdout được ghi vào `stdout-extra.log` và bỏ qua.

```python
import json, sys
for line in sys.stdin:
    msg = json.loads(line)
    if msg["type"] == "event":          # chỉ có ở giao diện sự kiện
        continue                        # cập nhật trạng thái của hệ, không trả lời
    output = {"answer": "…"}            # đúng output_schema của điều kiện
    print(json.dumps({"schema": "eval-io/1", "type": "prediction",
                      "task_key": msg["task_key"], "output": output}), flush=True)
```

Ví dụ đủ các trường hợp lỗi nằm ở `tests/fake_system.py`. Đó chỉ là hệ giả cho kiểm kỹ thuật.

## Tài nguyên, thời gian, chi phí

| Số liệu | Nguồn | Ghi chú |
|---|---|---|
| Thời gian mỗi mục | Bộ chạy đo (`live`) | Từ lúc bắt đầu ghi đầu vào tới lúc nhận dòng dự đoán |
| CPU | Bộ chạy đo, cây tiến trình của hệ | Gồm tiến trình con đã thu hồi. Tiến trình tách khỏi cây không được tính |
| RAM đỉnh | Bộ chạy lấy mẫu mỗi 0,2 giây | Đỉnh ngắn hơn chu kỳ có thể bị bỏ sót |
| GPU | `nvidia-smi`, nếu có và bật `--gpu` | Bộ nhớ toàn thiết bị, gồm cả tiến trình khác. Máy WSL hiện không có `nvidia-smi` trong PATH; bộ chạy thử thêm `/usr/lib/wsl/lib/nvidia-smi` |
| Lời gọi mô hình, token | Proxy ghi vết | Chỉ những lời gọi đi qua proxy. Gọi thẳng thì ghi "không quan sát được" |
| Chi phí | Hệ tự khai | Bộ chạy không ước tính. Đường tệp không có số đo của bộ chạy |

## Kiểm thử

```bash
$PY -m unittest discover -s evaluation/suite/tests -t .   # bộ chạy, Engineer
$PY -m unittest discover -s evaluation/suite/audit -t .   # kiểm độc lập, Reviewer
```

Kiểm của bộ chạy dùng bộ benchmark giả `tests/toybench/` (12 phép cộng) và hệ giả `tests/fake_system.py`. Đây là dữ liệu kỹ thuật tối thiểu, không phải dữ liệu đánh giá. Các ca gồm: chọn mẫu, kiểm băm và bộ đệm, lộ đáp án, mẫu lệch tập mục, hệ đúng, quá hạn, sập, sai lược đồ, báo lỗi, dòng rác, sửa sau niêm phong, chạy lại lần hai, thiếu mục và dự đoán trùng ở đường tệp, so cặp và từ chối so khác điều kiện, phát lại sự kiện đúng thứ tự, proxy ghi vết, CLI đầu cuối.

## Giới hạn hiện có

- Bộ chạy chưa đo được gì trên 7 bộ thật cho tới khi có module trong `benchmarks/`. Xem mục "Trạng thái tích hợp".
- Một mục, một mốc chấm. Đánh giá theo nhiều mốc thời gian trong một hội thoại cần hợp đồng `/2`.
- Chạy tuần tự một hệ một mục. Chưa có chạy song song hay tiếp tục lần chạy dở; lần chạy dở được giữ ở trạng thái `failed`, chạy lại là lần chạy mới.
- Bộ chuyển thể chung `generic-single/1` chỉ là đường kỹ thuật. Luồng sự kiện có ý nghĩa cho LoCoMo và LongMemEval cần `events()` của Researcher.
- Proxy đệm toàn bộ phản hồi, nên hệ dùng stream nhận một khối. Nội dung không đổi, thời gian từng token phía hệ thì đổi.
- Proxy chỉ thấy lời gọi HTTP đi qua nó. Mô hình nạp trong tiến trình của hệ thì không có vết độc lập.
- Kiểm dấu trong `compare` chỉ là chẩn đoán. Phép thống kê chính thức thuộc giao thức của Researcher.
- Kết quả và dữ liệu nằm ở `.local/`, không lên Git. Bằng chứng tái lập là commit mã, bảng băm, tệp mẫu và `run.json`.

## Trạng thái tích hợp

Cập nhật lần cuối: 19/12/2026.

| Phần | Trạng thái |
|---|---|
| Bộ chạy, CLI, phát lại sự kiện, ghi vết, lịch sử, so cặp | Có, đã kiểm bằng bộ giả |
| Module 7 bộ (`benchmarks/`, Researcher) | Chưa có tại thời điểm cập nhật |
| Bộ trình bày (`reports/`, Designer) | Chưa có; bộ chạy dùng `summary.md` tối giản |
| Kiểm độc lập (`audit/`, Reviewer) | Có; các ca nhắm vào bộ chạy đều qua |
