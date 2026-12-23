# Hợp đồng Evaluation `eval-suite/1`

Tài liệu này chốt ranh giới giữa bộ chạy (Engineer), module benchmark (Researcher), báo cáo (Designer) và kiểm độc lập (Reviewer). Hợp đồng chỉ đổi theo phiên bản: thêm trường tùy chọn thì giữ `eval-suite/1`, đổi nghĩa hay bỏ trường thì lên `/2` và ghi lý do ở cuối tài liệu.

Mã của hợp đồng nằm ở `evaluation/suite/contract.py`. Khi tài liệu và mã khác nhau, mã là chuẩn và tài liệu phải được sửa.

## Phân quyền thư mục

| Thư mục | Chủ | Nội dung |
|---|---|---|
| `evaluation/suite/*.py`, `tests/`, `CONTRACT.md`, `README.md` | Engineer | Bộ chạy, CLI, phát lại sự kiện, ghi vết, lịch sử, so cặp |
| `evaluation/suite/benchmarks/` | Researcher | Bộ đọc, tách đầu vào khỏi đáp án, điều kiện, giao thức có phiên bản, bảng băm, bộ chấm |
| `evaluation/suite/reports/` | Designer | Trình bày kết quả |
| `evaluation/suite/audit/` | Reviewer | Kiểm độc lập trên thư mục lần chạy |

Dữ liệu ở `.local/evaluation/<bộ>/`, kết quả ở `.local/evaluation/runs/`, bộ đệm dẫn xuất ở `.local/evaluation/cache/<bộ>/`. Cả ba nằm ngoài Git.

## 1. Module benchmark (Researcher)

Mỗi tệp `evaluation/suite/benchmarks/<tên>.py` xuất một đối tượng `BENCHMARK`. Bộ chạy tự tìm mọi module có thuộc tính này. Module chỉ được dùng thư viện chuẩn của Python và `pyarrow` (có trong môi trường pixi của suite).

```python
from evaluation.suite.contract import LockedFile, Condition, Task, Attachment, DataContext

class Benchmark:                          # Protocol, không cần kế thừa
    id: str                               # "hotpotqa"; chữ thường, số, gạch ngang
    version: str                          # phiên bản giao thức của bộ, ví dụ "1"
    files: tuple[LockedFile, ...]         # bảng băm đã khóa, đường dẫn tương đối với gốc dữ liệu
    conditions: dict[str, Condition]
    reference_fields: frozenset[str]      # khóa không bao giờ được có trong Task.payload, ở mọi độ sâu

    def population(self, ctx: DataContext, condition: str) -> list[str]: ...
    def tasks(self, ctx, condition: str, item_ids: list[str]) -> Iterable[Task]: ...
    def references(self, ctx, condition: str, item_ids: list[str]) -> dict[str, dict]: ...
    def score(self, ctx, condition: str, records: list[dict]) -> dict: ...

    # Tùy chọn
    def attachment(self, ctx, condition: str, item_id: str, name: str) -> bytes: ...
    def events(self, ctx, condition: str, task: Task) -> dict: ...      # luồng eval-events/1, mục 5
```

**Kiểu dữ liệu** (dataclass bất biến trong `contract.py`):

| Kiểu | Trường | Ghi chú |
|---|---|---|
| `LockedFile` | `path`, `sha256`, `size` | `path` dạng POSIX, tương đối với `.local/evaluation/` |
| `Condition` | `id`, `split`, `description`, `inputs`, `output_schema`, `metrics`, `scorer`, `scorer_status`, `files`, `notes`, `lower_is_better`, `higher_is_better`, `per_message` | `metrics[0]` là thước chính. `scorer_status` ∈ `original`, `diagnostic`, `needs_approval`, `unavailable`. `files` liệt kê đường dẫn đã khóa mà điều kiện này đọc. Thước không khai chiều thì phép so cặp chỉ nói "cao hơn/thấp hơn", không nói "tốt hơn" |
| `Task` | `item_id`, `payload`, `attachments` | `payload` là JSON thuần, không có đáp án |
| `Attachment` | `name`, `media_type`, `sha256`, `size` | Byte lấy qua `attachment()` |
| `DataContext` | `root`, `cache`, `path(rel)` | `path()` chỉ trả đường dẫn đã khóa; đường khác báo lỗi |

**Quy tắc:**

1. `population()` trả toàn bộ mã mục của điều kiện, theo thứ tự ổn định, không trùng. Bộ chạy tự chọn mẫu, module không chọn mẫu.
2. `tasks()` trả đúng thứ tự `item_ids`. Đầu vào phải đủ để làm bài theo điều kiện, và chỉ có thế. Bộ chạy kiểm `reference_fields` theo khóa ở mọi độ sâu và cảnh báo nếu `item_id` gốc xuất hiện trong payload.
3. `references()` chỉ được gọi sau khi dự đoán đã niêm phong (mục 3). Module không giữ đáp án trong biến toàn cục mà `tasks()` có thể đọc.
4. `score()` nhận mỗi mục mẫu đúng một bản ghi:
   ```json
   {"item_id": "…", "status": "ok|invalid_output|error|timeout|missing", "output": {…} | null, "reference": {…}}
   ```
   `output` là `null` khi `status` khác `ok`. Module quyết định cách tính mục không có kết quả theo thước gốc. Không được bỏ mục khỏi mẫu số, không được điền thay câu trả lời.
5. `score()` trả:
   ```json
   {"scorer": "hotpot_evaluate_v1@d35fc91a",
    "metrics": {"em": {"value": 0.41, "numerator": 41, "denominator": 100}},
    "per_item": [{"item_id": "…", "scores": {"em": 0, "f1": 0.33}}],
    "notes": ["…"]}
   ```
   `per_item` phủ đúng mọi mục mẫu. `denominator` bằng cỡ mẫu, trừ khi `notes` nêu lý do của thước gốc. `scorer` phải trùng `Condition.scorer`.
   Thước chưa đo được (ví dụ cần giám khảo ngoài chưa duyệt) ghi `{"value": null, "reason": "…"}`, không ghi 0. Trong `per_item`, điểm chưa đo là `null`.
6. Byte tệp đính kèm có thể lấy từ gói nén. Bản giải nén đặt trong `ctx.cache` và phải kiểm lại băm.

## 2. Giao diện hệ được đo (`eval-io/1`)

Hệ được đo không import mã Evaluation. Có hai đường, cùng một định dạng dòng JSON.

**Đầu vào mỗi mục** (`tasks.jsonl` khi xuất tệp, hoặc một dòng trên stdin khi chạy trực tiếp):

```json
{"schema": "eval-io/1", "type": "task", "run_id": "…", "task_key": "t-3f9a1c0d2b7e4a51",
 "benchmark": "hotpotqa", "condition": "distractor",
 "payload": {…}, "output_schema": {…},
 "attachments": [{"name": "page", "media_type": "image/png", "sha256": "…", "size": 123, "path": "/abs/…"}],
 "deadline_ms": 60000}
```

- `task_key` là mã mờ do bộ chạy cấp theo lần chạy. Hệ không thấy `item_id` gốc, để không tra ngược được đáp án công khai.
- Hệ chạy trực tiếp nhận thêm biến môi trường `EVAL_RUN_ID`, và `EVAL_MODEL_BASE_URL` khi bật ghi vết (mục 6).
- Thứ tự mục là thứ tự xếp theo băm của mẫu, không phải thứ tự trong tệp gốc.
- Tệp đính kèm là bản sao chỉ đọc trong `inputs/files/` của lần chạy. `path` là đường dẫn tuyệt đối tới bản sao đó, không bao giờ trỏ về kho dữ liệu gốc.
- Thời hạn tính cả lúc ghi đầu vào: hệ không đọc stdin thì mục vẫn quá hạn đúng giờ.

**Dự đoán** (một dòng stdout cho mỗi dòng đầu vào, hoặc một dòng trong tệp dự đoán):

```json
{"schema": "eval-io/1", "type": "prediction", "task_key": "t-…",
 "output": {…} | null, "error": null | "mô tả",
 "usage": {"input_tokens": 0, "output_tokens": 0, "calls": 0},
 "cost": {"amount": 0.0, "currency": "USD"},
 "system": {"name": "…", "version": "…", "model": "…"}}
```

- `usage`, `cost`, `system` là tùy chọn và được ghi là **hệ tự khai**. Bộ chạy không tự ước tính chi phí. Trong `reported_cost`, chỉ cộng `cost` có `amount` là số hữu hạn và `currency` đúng dạng ba chữ cái in hoa (ISO 4217). Mục sai dạng không vào tổng, được đếm ở khóa tùy chọn `items_with_invalid_cost` và chuỗi tiền tệ không bao giờ được chép sang tóm tắt.
- Dòng dự đoán được đọc chặt: khóa trùng, `NaN`/`Infinity` hoặc `schema` khác `eval-io/1` thì mục thành `invalid_output` (trực tiếp) hoặc cả tệp bị từ chối (đường tệp).
- Dòng stdout không phải JSON được ghi vào nhật ký và bỏ qua. Lỗi của hệ được ghi vào `stderr.log`.

**Trạng thái do bộ chạy gán:**

| Trạng thái | Khi nào |
|---|---|
| `ok` | Có `output` đúng `output_schema` |
| `invalid_output` | Có dòng nhưng `output` sai lược đồ hoặc thiếu |
| `error` | Hệ báo `error`, hoặc tiến trình thoát giữa chừng |
| `timeout` | Quá `deadline_ms`; bộ chạy dừng tiến trình rồi khởi động lại cho mục sau |
| `missing` | Không có dự đoán cho mục mẫu (chủ yếu ở đường tệp) |

Dự đoán trùng `task_key` hoặc `task_key` lạ làm lần nhập tệp thất bại toàn bộ, không chọn bản nào.

## 3. Lần chạy và lịch sử

Mỗi lần chạy là một thư mục bất biến `.local/evaluation/runs/<run_id>/`:

| Tệp | Nội dung |
|---|---|
| `run.json` | Bản kê: phiên bản hợp đồng, bộ, điều kiện, giao thức, bộ chấm, mẫu, kết quả kiểm băm dữ liệu, commit và trạng thái sạch của mã, hệ được đo, máy, chế độ (`live`/`file`), thời hạn, dấu vân tay điều kiện |
| `keys.json` | Ánh xạ `task_key` → `item_id` |
| `tasks.jsonl` | Mỗi mục: `task_key`, băm và cỡ payload, băm tệp đính kèm |
| `predictions.jsonl` | Dòng dự đoán ở mốc cuối đã hỏi nếu có, kèm giờ nhận |
| `replay.jsonl` | Sự kiện đã thử giao và kết quả giao. Khi hỏi từng tin, có cả dự đoán, lỗi và số đo tại từng mốc |
| `outcomes.jsonl` | Trạng thái, thời gian đo bởi bộ chạy, tài nguyên, chi phí tự khai |
| `seal.json` | SHA-256 của bản kê, đầu vào, ánh xạ mã, dự đoán, kết quả từng mục và nhật ký phát lại. Ghi ngay khi thu xong, **trước** khi đọc đáp án |
| `score.json` | Kết quả `score()` cùng độ bao phủ theo trạng thái |
| `score.seal.json` | SHA-256 của `score.json` ngay sau khi chấm |
| `state.jsonl` | Nhật ký trạng thái: `preparing`, `prepared`, `running`, `collected`, `scored`, `failed`, `ingest_rejected`, `score_failed` |
| `inputs/events/` | Luồng `eval-events/1` của từng mục, khi chọn giao diện sự kiện |
| `trace.jsonl` | Vết ở cổng gọi mô hình, nếu có (mục 6) |

Chỉ mục lịch sử là `.local/evaluation/runs/index.jsonl`, chỉ ghi thêm. Lần chạy lỗi vẫn được giữ với `state: failed`.

**Niêm phong lúc chuẩn bị** (`prepare.seal.json`) ghi băm của `run.json`, `inputs/tasks.jsonl`, `tasks.jsonl`, `keys.json` và mọi tệp đính kèm, luồng sự kiện trong `inputs/` trước khi hệ nhận gì. Sửa, thêm hay bớt một tệp nào sau đó thì bộ chạy không giao, không nhận, không chấm, không so và không lập báo cáo.

Trước khi đọc đáp án, bộ chạy kiểm lại niêm phong và băm lại các tệp dữ liệu điều kiện dùng. Dữ liệu đổi sau lúc chuẩn bị thì không chấm.

**Dấu vân tay điều kiện** là SHA-256 của JSON chuẩn hóa gồm: phiên bản hợp đồng, `benchmark.id`, `benchmark.version`, điều kiện và định nghĩa của nó, bảng băm các tệp điều kiện dùng, băm và hạt giống của mẫu, thời hạn mỗi mục, giao diện (`task` hoặc `events:<bộ chuyển thể>`), chế độ nhịp, và **băm nội dung đầu vào** (payload, tệp đính kèm, luồng sự kiện theo từng `item_id`, không phụ thuộc mã mờ). Hai lần chạy chỉ được so cặp khi dấu vân tay bằng nhau, cùng chế độ đo (`live`/`file`), cùng tên bộ chấm, **cùng khóa nhận dạng mã chấm** và cả hai qua kiểm toàn vẹn. Chỉ số được so phải thuộc `condition.metrics` và có trong kết quả của cả hai lần; tên ngoài danh sách bị bác thay vì trả một cặp chưa chấm. Hệ được đo không nằm trong dấu vân tay.

**Khóa nhận dạng mã chấm** (`run.json` → `scorer_identity`, lược đồ `code-graph/1`, mô-đun `identity.py`). Tên bộ chấm như `technical/1` chỉ là lời khai. Lúc chuẩn bị, bộ chạy băm đồ thị mã sẽ thực thi: thuộc tính `score` đang gắn trên đối tượng benchmark (kể cả khi bị thay trên thể hiện), bytecode, hằng, giá trị mặc định, closure, hàm và lớp được tham chiếu trong dự án, giá trị đơn giản cấp module như bảng chuẩn hóa hay biểu thức chính quy, cùng số magic của Python. Băm này nằm trong `run.json` đã niêm phong và trong chỉ mục lịch sử.

- Khi chấm, bộ chạy tính lại ba lần: trước khi nạp đáp án, ngay trước và ngay sau `score()`. Khác khóa thì không chấm, ghi `score_failed`. `score.json` ghi băm đã dùng.
- Trước khi so, cả hai lần chạy phải có khóa, khóa phải bằng nhau và bằng băm ghi trong `score.json`. Lần chạy chuẩn bị trước khi có khóa vẫn nằm trong lịch sử (`history` hiện `scorer_identity: null`) nhưng không chấm tiếp và không so được.
- Không ảnh hưởng tới khóa: số dòng, đường dẫn tệp, chú thích, dữ liệu nạp lúc chạy, thuộc tính dữ liệu của thể hiện. Docstring trong hàm có ảnh hưởng.
- Giới hạn: mã gốc C và thư viện ngoài dự án (chuẩn, `site-packages`) chỉ được nhận theo tên và `__version__`. Trạng thái khả biến của thể hiện không được băm. Hàm chỉ gọi qua tra cứu động (`getattr` với chuỗi tính lúc chạy) không được lần theo. Khóa so sánh mã trên cùng phiên bản Python; khác số magic thì không so. Khóa không chứng minh mã chấm đúng với thước gốc, chỉ chứng minh hai lần dùng cùng mã.

## 4. Chọn mẫu

`sample(population, n, seed)` xếp mã theo `sha256(f"{seed}\0{item_id}")` rồi lấy `n` mã đầu. Kết quả không phụ thuộc thứ tự trong tệp hay phiên bản Python, và mẫu nhỏ là tiền tố của mẫu lớn cùng hạt giống. Tệp mẫu:

```json
{"schema": "eval-sample/1", "benchmark": "…", "benchmark_version": "…", "condition": "…",
 "population": 7405, "population_sha256": "…", "seed": "…", "n": 200, "item_ids": ["…"], "sha256": "…"}
```

`sha256` là băm của danh sách `item_ids` nối bằng `\n`. Researcher quyết định cỡ mẫu và hạt giống trong giao thức.

## 5. Luồng sự kiện `eval-events/1`

Dùng để phát lại theo thứ tự cho hệ nhận sự kiện nền tảng. Sự kiện theo đúng tên trường của `lab-messaging/3` (xem `docs/project/lab-messaging-protocol.md`).

```json
{"schema": "eval-events/1", "platform_schema": "lab-messaging/3",
 "adaptation": {"benchmark": "…", "condition": "…", "adapter": "…", "version": "1", "label": "bản chuyển thể"},
 "hu_cau": false, "ket_thuc": 12,
 "su_kien": [{"id": "p1", "loai": "mo_hoi_thoai", "hoi_thoai": "h1", "gio_phat": 0, "gio_giao": 0, …}],
 "tai_san": {"<sha256>": {"kich_thuoc": 0, "kieu": "image/png", "attachment": "page"}},
 "checkpoints": [{"id": "q1", "after": "p7", "task_key": "t-…", "payload": {…}}]}
```

- `hu_cau` là `false`: dữ liệu benchmark không phải hội thoại hư cấu của Lab, nên luồng không được nạp vào Messaging Platform.
- Mốc hỏi `checkpoints` không phải sự kiện nền tảng. Đó là lúc Evaluation yêu cầu hệ trả lời.
- Bộ chuyển thể chung `generic-single/1` của Engineer chỉ dùng khi module không có `events()`. Kết quả qua chuyển thể luôn được ghi là "bản chuyển thể", không phải điểm theo thước gốc.

Trên stdin, hệ nhận `{"type": "event", "event": {…}}` và không trả lời, rồi nhận `{"type": "checkpoint", …}` và trả đúng một dòng `prediction`. Chế độ nhịp: `sync` (giao ngay) hoặc `fixed:<ms>` (giãn theo `gio_phat`).

- Giao diện chọn lúc `prepare --interface events`; luồng được ghi và băm trước khi hệ nhận gì.
- Mỗi mục phát vào một tiến trình mới, nên trạng thái không đi từ mục này sang mục khác.
- Mặc định một mốc hỏi cho một mục. Hệ cũ vẫn chỉ cần trả đúng `task_key`.
- Bộ kiểm luồng gọi `simulator.messaging.protocol.validate` ở chế độ chỉ đọc, thay `hu_cau` bằng `true` chỉ trong bản sao kiểm. Mã nền tảng đóng băng không đổi.

### 5.1. Hỏi từng tin

Module bật `Condition(..., per_message=True)` và cung cấp `events()`. Cờ này chỉ xuất hiện trong bản kê và dấu vân tay khi bật. Mỗi cuộc vẫn là một mục. Chỉ dùng `--interface events` với `execute` hoặc `run`. Bộ chạy từ chối `task` và `ingest` vì hai đường đó cho phép xem cả cuộc trước khi trả lời.

1. Module tạo một sự kiện `loai: "tin"` cho mỗi tin và đúng một mốc sau mỗi tin, kể cả cuộc một tin. `id` của mốc là chuỗi khác rỗng, không trùng. `after` trỏ tới mã sự kiện theo đúng thứ tự. `payload` là đối tượng JSON chỉ chứa câu hỏi hoặc thông tin đã có đến mốc đó. Không đưa tổng số tin, dữ kiện tương lai hoặc nhãn vào bất kỳ trường nào chuyển cho hệ. Bộ chạy điền `task_key`.
2. Bộ chạy gửi từng sự kiện qua stdin. Sau mỗi tin, bộ chạy gửi mốc rồi đợi đúng một `prediction` cùng `task_key` và `checkpoint`, kiểm theo `Condition.output_schema` của **một câu** rồi mới gửi tiếp. Ví dụ hai dòng theo hai chiều tại cùng một mốc.

```json
{"schema":"eval-io/1","type":"checkpoint","run_id":"r","task_key":"t-x","checkpoint":"q2","payload":{"question":"Warn?"},"deadline_ms":45000}
{"schema":"eval-io/1","type":"prediction","task_key":"t-x","checkpoint":"q2","output":{"warn":true}}
```

3. Khi đủ câu hợp lệ, `outcomes.jsonl` và bản ghi đưa vào `score()` có thêm `checkpoints` là danh sách các giá trị `output` theo thứ tự tin. `output` của cả mục bằng phần tử cuối. Ví dụ `[{"warn":false},{"warn":true},{"warn":false}]` có lần báo đầu ở tin 2 dù tin cuối không báo.
4. Khi thiếu hoặc sai mã mốc, hệ báo lỗi hoặc thoát, trạng thái mục là `error`. Câu sai lược đồ là `invalid_output`, quá hạn là `timeout`. Dừng giao ngay tại lỗi, giữ các mốc đã hỏi trong `replay.jsonl` đã niêm phong. Module nhận `output: null` và `checkpoints: []`, không được dùng phần dở dang như một cuộc hoàn tất. Mục sau bắt đầu bằng tiến trình mới.
5. Thời hạn áp dụng cho cả cuộc, gồm cả nhịp phát. Mốc cho biết số mili giây còn lại. `measured.wall_ms` đo cả cuộc, tài nguyên từng lần hỏi nằm trong `replay.jsonl`. Nếu khai `usage` hay `cost`, hệ gửi số lũy kế từ đầu cuộc. Tổng hợp của mục dùng dòng tại mốc cuối đã hỏi nếu nhận được. Khi mất dòng này, xem nhật ký các mốc trước để biết phần đã khai.

Giới hạn cách ly nằm ở dữ liệu bộ chạy gửi qua stdin. Lúc chuẩn bị, toàn bộ luồng đã được lưu để kiểm băm. Không cấp cho hệ không tin cậy quyền đọc thư mục lần chạy hay kho dữ liệu. Bộ chạy không tự cách ly hệ tệp của tiến trình con.

## 6. Ghi vết ở cổng gọi mô hình

`python -m evaluation.suite trace-proxy` là proxy HTTP do Evaluation sở hữu, đặt giữa hệ và máy chủ mô hình tương thích OpenAI. Mỗi lời gọi ghi một dòng: thời gian, đường dẫn, băm và cỡ thân yêu cầu, mô hình, số tin, băm ảnh nhúng `data:`, mã trạng thái, băm phản hồi, `usage` máy chủ trả, độ trễ, `task_key` của mục đang chạy. Mặc định chỉ cho đích loopback; đích ngoài máy cần cờ riêng và phải có phê duyệt của người dùng trước. Mã mục trong vết là mục bộ chạy đang giao. Tiêu đề `X-Eval-Task` do hệ gửi chỉ được ghi riêng ở `claimed_task_key`.

Vết này là bằng chứng độc lập về những gì đã đến mô hình. Hệ gọi mô hình không qua proxy thì phần đó được ghi "không quan sát được", không suy từ lời tự khai.

## 7. Báo cáo (Designer) và kiểm độc lập (Reviewer)

- `evaluation/suite/reports/__init__.py` (Designer) xuất hai hàm trả **một chuỗi HTML độc lập** (không tải nguồn ngoài); bộ chạy ghi tệp:
  - `render_run(run: dict) -> str`, với `run = {"dir": Path, "run": run.json, "score": score.json | None, "outcomes": list[dict], "state": list[dict]}`. Tệp ra: `<run_id>.html`.
  - `render_compare(result: dict, a: dict, b: dict) -> str`, với `result` là kết quả `compare()` (mục 3) và `a`, `b` cùng dạng `run`. Tệp ra: `compare-<a>-<b>.html`. Bộ chạy tính lại `compare()` từ hai lần chạy ngay trước khi gọi; kết quả cũ hoặc của cặp khác bị từ chối.
  - Không có module này thì bộ chạy ghi `summary.md` cho lần chạy và JSON cho phép so.
- Dữ liệu cho báo cáo: `run["run"]["condition"]` (bài, điều kiện, bộ chấm, `scorer_status`, chiều thước), `run["run"]["sample"]` (mẫu số, tập mục), `run["run"]["interface"]` (giao từng bài hay bản chuyển thể sự kiện), `run["score"]["coverage"]` (đếm theo trạng thái), `run["score"]["metrics"]` (`value: null` kèm `reason` là **chưa đo**, khác 0), `run["score"]["measured"]` (thời gian bộ chạy đo; `null` ở đường tệp), `run["score"]["reported_cost"]` (hệ tự khai). Mọi lần chạy hiện tại là **kiểm kỹ thuật hoặc điểm thành phần**, không phải nghiệm thu Core.
- Trong `compare()`: `direction` là `higher_is_better`, `lower_is_better` hoặc `undeclared`; khi `undeclared` thì `a_better`/`b_better` là `null`, chỉ dùng `a_higher`/`b_higher`.
- `evaluation/suite/audit/__init__.py` có thể xuất `check(run_dir: Path) -> list[dict]`, mỗi phát hiện `{"level": "error|warning|info", "code": "…", "message": "…"}`. Bộ chạy có sẵn `integrity` kiểm băm niêm phong và thứ tự niêm phong trước khi chấm.
- Cả hai chỉ đọc thư mục lần chạy, không ghi vào đó.
- Bộ chạy không gọi `render()` cho lần chạy có lỗi toàn vẹn hoặc lỗi kiểm độc lập mức `error`.

## Nhật ký thay đổi

- `eval-suite/1` bổ sung ngày 23/12/2026. Thêm tùy chọn `per_message` trên giao diện sự kiện. Giữ nguyên một kết quả chấm cho mỗi mục. Khi hệ thoát lúc nhận sự kiện trước câu hỏi duy nhất, mục vẫn tính là lỗi và chỉ bỏ số đo thời gian bị thiếu khỏi tổng và trung bình.

- `eval-suite/1` bổ sung (20/12/2026, trước khi có điểm mô hình nào): khóa nhận dạng mã chấm `code-graph/1` từ lúc chuẩn bị, kiểm khi chấm và trước khi so; bác chỉ số ngoài danh sách khi so. Lần chạy cũ không có khóa không được chấm tiếp hay so cặp.

- `eval-suite/1` (19/12/2026): bản đầu. Cùng ngày, trước khi có lần chạy thật, bổ sung theo bộ kiểm đối kháng của Reviewer: niêm phong lúc thu, băm `keys.json` lúc chuẩn bị, băm nội dung đầu vào trong dấu vân tay, kiểm lại dữ liệu trước khi đọc đáp án, niêm phong điểm, đọc dự đoán chặt, thời hạn gồm cả lúc ghi, chiều thước đo khai báo, mã mục trong vết do bộ chạy gán.
