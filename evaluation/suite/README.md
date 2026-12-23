# Bộ chạy Evaluations `eval-suite/1` · vận hành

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

Chạy từ gốc dự án. Evaluations dùng môi trường Pixi riêng trong `evaluation/suite/` với Python 3.12, `pyarrow` và `ujson`. Tên `default` dưới đây thuộc môi trường này. Sessions dùng môi trường `lab` ở gốc dự án.

```bash
pixi install --locked --manifest-path evaluation/suite/pixi.toml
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
| `compare A B [--metric M] [--report-out THƯ_MỤC]` | So cặp từng mục, chỉ khi cùng dấu vân tay, chế độ đo, tên bộ chấm, khóa mã chấm và cả hai qua kiểm toàn vẹn. `--metric` phải thuộc danh sách chỉ số của điều kiện. `--report-out` ghi trang so cặp HTML của Designer (`compare-<A>-<B>.html`); không có module thì ghi JSON |
| `report RUN… [--out THƯ_MỤC]` | Ghi một trang HTML ngoại tuyến cho mỗi lần chạy (`<run_id>.html`) bằng bộ trình bày của Designer. Không có module `reports/` thì ghi `summary.md` tối giản. Từ chối lần chạy không qua kiểm toàn vẹn |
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
    pred = {"schema": "eval-io/1", "type": "prediction",
            "task_key": msg["task_key"], "output": output}
    if msg["type"] == "checkpoint":
        pred["checkpoint"] = msg["checkpoint"]
    print(json.dumps(pred), flush=True)
```

Ví dụ đủ các trường hợp lỗi nằm ở `tests/fake_system.py`. Đó chỉ là hệ giả cho kiểm kỹ thuật.

## Đo hội thoại từng tin

Với điều kiện `per_message=True`, chạy trực tiếp bằng `--interface events`. Dùng `run` hoặc lần lượt `prepare`, `execute` và `score`. Đường `task` và nhập tệp dự đoán bị chặn. Mỗi cuộc dùng một tiến trình và một thời hạn, tính cả nhịp phát.

Đọc từng `event`, giữ trạng thái trong cuộc. Khi nhận `checkpoint`, trả một câu, chép cả `task_key` và `checkpoint` từ yêu cầu vào dòng `prediction` rồi đẩy ngay ra stdout (`flush=True`). Bộ chạy đợi câu hợp lệ mới gửi tin tiếp theo. Xem [ví dụ và hợp đồng từng tin](CONTRACT.md#51-hỏi-từng-tin).

- Xem `outcomes.jsonl` để lấy danh sách `checkpoints` theo thứ tự và `output` cuối cuộc. Cảnh báo đầu tiên ở vị trí đầu có `warn` bằng `true`, đếm từ 1.
- Xem `replay.jsonl` để đối chiếu tin đã giao, mốc đã hỏi, dự đoán và lỗi. Nếu hệ dừng giữa cuộc, mục đó vẫn tính vào mẫu số, không chấm dở và không khởi động lại giữa cuộc. Với luồng một mốc cũ, lỗi trước khi hỏi không có thời gian trả lời nên không tăng `items_timed`.
- Chỉ chạy chương trình tin cậy hoặc đã cách ly khỏi thư mục đầu vào. Thứ tự giao trên stdin không ngăn chương trình tự đọc tệp trên máy.

Kiểm tra từ gốc dự án bằng hệ giả và tin kỹ thuật, không cần tải dữ liệu.

```bash
evaluation/suite/.pixi/envs/default/bin/python -B -m unittest -v evaluation.suite.tests.test_replay
```

## Tài nguyên, thời gian, chi phí

| Số liệu | Nguồn | Ghi chú |
|---|---|---|
| Thời gian mỗi mục | Bộ chạy đo (`live`) | Từ lúc bắt đầu ghi đầu vào tới lúc nhận dòng dự đoán |
| CPU | Bộ chạy đo, cây tiến trình của hệ | Gồm tiến trình con đã thu hồi. Tiến trình tách khỏi cây không được tính |
| RAM đỉnh | Bộ chạy lấy mẫu mỗi 0,2 giây | Đỉnh ngắn hơn chu kỳ có thể bị bỏ sót |
| GPU | `nvidia-smi`, nếu có và bật `--gpu` | Bộ nhớ toàn thiết bị, gồm cả tiến trình khác. Máy WSL hiện không có `nvidia-smi` trong PATH; bộ chạy thử thêm `/usr/lib/wsl/lib/nvidia-smi` |
| Lời gọi mô hình, token | Proxy ghi vết | Chỉ những lời gọi đi qua proxy. Gọi thẳng thì ghi "không quan sát được" |
| Chi phí | Hệ tự khai | Bộ chạy không ước tính. Chỉ cộng `amount` hữu hạn với mã tiền tệ ba chữ in hoa; mục sai dạng được đếm ở `items_with_invalid_cost`. Đường tệp không có số đo của bộ chạy |

## Kiểm thử

Từ gốc dự án, lệnh sau chạy đủ **116 bài** của Evaluation. Cần có mã nhắn tin trong `simulator/messaging/` và các tệp dữ liệu tại `.local/evaluation/` để kiểm kích thước, bảng băm và đối chiếu mã chấm HotpotQA.

```bash
pixi run --locked --manifest-path evaluation/suite/pixi.toml test
```

Để chỉ kiểm **43 bài của bộ chạy**, thay `test` bằng `test-runner`. Lệnh `pixi run --locked -e lab test` ở gốc kiểm Sessions, nhắn tin và JavaScript riêng.

Có thể dùng Python của Evaluation để xem tên từng bài trong cả bốn phần.

```bash
$PY -B -m unittest discover -v -s evaluation/suite -t .
```

Từng phần riêng:

```bash
$PY -B -m unittest discover -s evaluation/suite/tests -t .        # bộ chạy, Engineer
$PY -B -m unittest discover -s evaluation/suite/benchmarks -t .   # module benchmark, Researcher
$PY -B -m unittest discover -s evaluation/suite/reports -t .      # báo cáo, Designer
$PY -B -m unittest discover -s evaluation/suite/audit -t .        # kiểm độc lập, Reviewer
$PY -B -m evaluation.suite.audit.probe_identity                    # dò của Reviewer: hai dòng đều phải là "rejected"
```

Kiểm của bộ chạy dùng bộ benchmark giả `tests/toybench/` (12 phép cộng) và hệ giả `tests/fake_system.py`. Đây là dữ liệu kỹ thuật tối thiểu, không phải dữ liệu đánh giá. Các ca gồm: chọn mẫu, kiểm băm và bộ đệm, lộ đáp án, mẫu lệch tập mục, hệ đúng, quá hạn, sập, sai lược đồ, báo lỗi, dòng rác, sửa sau niêm phong, chạy lại lần hai, mã lần chạy rỗng, thiếu mục và dự đoán trùng ở đường tệp, chi phí tự khai sai dạng, so cặp và từ chối so khác điều kiện, phát lại sự kiện đúng thứ tự, proxy ghi vết, CLI đầu cuối, khóa mã chấm (thay quy tắc cùng tên trước hoặc sau khi chuẩn bị và trong lúc chấm, hàm phụ và mẫu chuẩn hóa, lần chạy thiếu khóa, chỉ số ngoài danh sách, băm ổn định giữa hai tiến trình). Báo cáo được kiểm ở hai đường: đường dự phòng (ẩn riêng gói `evaluation.suite.reports` trong ca kiểm, phải ra `summary.md` và JSON so cặp) và đường HTML thật qua `report` và `compare --report-out` (trang ngoại tuyến, không có script hay liên kết ngoài, không lộ mã mục, mã mờ hay đường dẫn lần chạy). Kết quả so cặp cũ bị từ chối trước khi ghi trang.

Ngày 23/12/2026, **116/116 bài đạt**, không bỏ qua bài nào.

| Phần | Bài đạt | Phạm vi |
|---|---:|---|
| `tests/` | 43/43 | Bộ chạy, dòng lệnh, giao từng tin, lịch sử và so cặp |
| `benchmarks/` | 12/12 | Đọc dữ liệu và chấm theo giao thức |
| `reports/` | 8/8 | Báo cáo tiếng Việt ngoại tuyến |
| `audit/` | 53/53 | Kiểm độc lập, gồm xuất HTML cho cả 15 điều kiện trên dữ liệu kiểm thử |

**Lịch sử kiểm.** Ngày 20/12, FEVER `dev` đã xuất hai trang đơn và một trang so cặp với ba mục và tệp dự đoán rỗng. Cùng ngày, trên cây có `23e498b`, báo cáo HTML chưa nhận giao thức LongMemEval v2 ở ba điều kiện. Bài `test_all_conditions_to_html` hiện kiểm cả ba. Có thể tra biên bản cũ bằng `git show 33b7414:evaluation/suite/README.md`.

## Giới hạn hiện có

- Đã nối 10 bộ với 15 điều kiện. Các bài kiểm xác nhận cách vận hành máy chấm. Chưa đo năng lực của Core hay mô hình nào.
- LongMemEval `m` nạp tệp lớn: dựng tổng thể khoảng 36 giây, chuẩn bị 3 mục khoảng 63 giây. FLEURS `test` dùng khoảng 2,2 GB RAM khi chuẩn bị. Đây là chi phí đọc trong module, không phải giới hạn của bộ chạy.
- Chạy tuần tự một hệ một mục. Chưa có chạy song song hay tiếp tục lần chạy dở; lần chạy dở được giữ ở trạng thái `failed`, chạy lại là lần chạy mới.
- Bộ chuyển thể chung `generic-single/1` chỉ là đường kỹ thuật. Luồng sự kiện của LoCoMo và LongMemEval hiện là bản chuyển thể chung, chưa phải trình bày theo thời gian thật của bộ gốc.
- Proxy đệm toàn bộ phản hồi, nên hệ dùng stream nhận một khối. Nội dung không đổi, thời gian từng token phía hệ thì đổi.
- Proxy chỉ thấy lời gọi HTTP đi qua nó. Mô hình nạp trong tiến trình của hệ thì không có vết độc lập.
- Kiểm dấu trong `compare` chỉ là chẩn đoán. Phép thống kê chính thức thuộc giao thức của Researcher.
- Khóa mã chấm (`code-graph/1`, [CONTRACT.md](CONTRACT.md) mục 3) chặn việc thay quy tắc chấm mà giữ tên, cả trên đĩa lẫn trong bộ nhớ. Nó không thấy mã gốc C hay thư viện ngoài dự án (chỉ tên và phiên bản), trạng thái khả biến của thể hiện hay hàm gọi qua tra cứu động, và không chứng minh bộ chấm đúng thước gốc. Đổi bộ chấm thì phải chuẩn bị lần chạy mới; lần chạy trước khóa không so được với lần sau khóa.
- Hợp đồng `/1` chưa có trường máy đọc được cho mục đích lần chạy, nên trang HTML chưa tự phân biệt kiểm kỹ thuật với đo thành phần; mọi lần chạy hiện tại đều không phải nghiệm thu Core.
- Kiểm xuất HTML dùng dữ liệu kỹ thuật. Chưa kiểm trang báo cáo dự đoán của Core thật.
- Kết quả và dữ liệu nằm ở `.local/`, không lên Git. Bằng chứng tái lập là commit mã, bảng băm, tệp mẫu và `run.json`.

## Trạng thái tích hợp

Ngày 23/12/2026, lệnh `$PY -B -m evaluation.suite list` liệt kê **10 bộ, 15 điều kiện**. Xem [giao thức và kết quả đối chứng](benchmarks/README.md) để biết mỗi bộ đo được gì.

### Kiểm tích hợp với dữ liệu thật

Từ AVeriTeC đến SP-DocVQA, lần kiểm ban đầu dùng tệp dự đoán hoặc hệ thử `null_system` trả lỗi cho mọi mục. Hai bộ hội thoại dùng chương trình trả lời sau từng tin qua `events`, không nhận tệp dự đoán. PALIMPSEST dùng quy tắc chọn tin gần nhất. Các lượt này không dùng mô hình.

| Bộ | Điều kiện | Tổng thể | Đính kèm | Đường đã chạy |
|---|---|---:|---|---|
| AVeriTeC | dev | 500 | — | tệp |
| FEVER | dev | 19.998 | — | tệp |
| FLEURS-vi | test / validation | 857 / 361 | âm thanh WAV | tệp; validation thêm sự kiện |
| HotpotQA | distractor / fullwiki | 7.405 / 7.405 | — | tệp; distractor thêm trực tiếp |
| LoCoMo | text-qa | 1.986 | — | tệp, sự kiện |
| LongMemEval | m / oracle / s | 500 mỗi điều kiện | — | tệp; oracle thêm sự kiện |
| SP-DocVQA | val-image | 5.349 | ảnh PNG | tệp, trực tiếp |
| SEConvo | stream | 400 cuộc | — | từng tin, từ khóa |
| BothBosu | stream | 800 cuộc và 400 cuộc SEConvo | — | từng tin, đối chứng cố định |
| PALIMPSEST | setting2_100 / setting3 | 199 / 39 cặp | — | trực tiếp, hỏi đáp |

BothBosu dùng lại 400 cuộc SEConvo để so sánh. Không cộng các cuộc này hai lần.

### Chạy thử HotpotQA

Chạy từ gốc dự án. Ví dụ tạo thư mục tạm riêng ngoài kho, nhập tệp dự đoán rỗng và kiểm lại kết quả. `verify --full` băm lại dữ liệu và tự tạo `.local/evaluation/cache/verify.json` nếu chưa có. Có thể xem kết quả ở đường dẫn in cuối ví dụ.

```bash
(
set -euo pipefail
PY=evaluation/suite/.pixi/envs/default/bin/python
R=$(mktemp -d /tmp/mini-safeguard-eval.XXXXXXXX)
$PY -B -m evaluation.suite verify hotpotqa --full
$PY -B -m evaluation.suite population hotpotqa --condition distractor
RUN=$($PY -B -m evaluation.suite --runs-root "$R" prepare hotpotqa --condition distractor -n 3 --seed integ-1 |
    $PY -B -c 'import json, sys; print(json.load(sys.stdin)["run"])')
touch "$R/empty.jsonl"
$PY -B -m evaluation.suite --runs-root "$R" ingest "$RUN" --predictions "$R/empty.jsonl" --system-name empty-file
$PY -B -m evaluation.suite --runs-root "$R" score "$RUN"
$PY -B -m evaluation.suite --runs-root "$R" audit "$RUN"
printf '%s\n' "$R/$RUN"
)
```

Cùng mẫu `-n 3 --seed integ-1` cho cùng dấu vân tay ở hai lượt chạy riêng. `compare` từ chối so một lượt trực tiếp với một lượt nhận tệp, đúng như hợp đồng.
