# EXP-008 · Đối chiếu nguồn cài trên cùng bản ghi

**Hồ sơ đăng ký r2, chờ Reviewer kiểm lại theo D18.** D25 cho phép chuẩn bị và thực hiện trong phạm vi đã duyệt. Lô này kiểm xem bộ đối chiếu tường minh có cải thiện lời khuyên về nguồn cài trên cùng dữ kiện đã trích hay không. Ghi riêng chất lượng trích và chất lượng quyết định theo [kế hoạch T2](../../topics/reasoning/t2-verification-plan.md). Hai nhóm tình huống hư cấu dùng để chẩn đoán cơ chế. Chưa đo khả năng tự chọn phép kiểm, lấy căn cứ, khái quát sang họ khác hoặc giảm hại ngoài đời. [D25](../../decisions.md#d25-cho-phép-phép-kiểm-t2-trên-cùng-bản-ghi-căn-cứ)

## Phân vai và niêm trước khi chạy

Researcher soạn hai gói kiểm tối thiểu và tám gói mục tiêu cùng khóa ngữ nghĩa riêng. Gói mục tiêu gồm hai nhóm thủ tục, mỗi nhóm có bốn điều kiện đã duyệt. Khóa ghi trạng thái nguồn, đối tượng, chuỗi căn cứ bắt buộc, điều kiện phải giữ, mắt nối còn thiếu và lời khuyên mạnh nhất có thể nói. Người soạn gói viết quan sát và khóa bằng ngôn ngữ tự nhiên. Reviewer hoặc người chuyển khóa độc lập chuyển bản ghi chuẩn sau khi khóa đã niêm. Engineer sửa r2 chỉ từ phản hồi tổng quát và mã công khai. Reviewer giữ riêng gói, khóa, bản chiếu và vết. Kiểm sự cần thiết của phạm vi, thời hạn hoặc thẩm quyền ở ít nhất một tương phản, kể cả khi tên đích giống nhau. [Điều kiện và chống lối tắt](../../topics/reasoning/t2-verification-plan.md#điều-được-cho-sẵn-và-điều-cần-chứng-minh)

Mỗi tệp gói là JSONL UTF-8. Mỗi dòng chỉ có `id` và `observations`. Mỗi quan sát có `id` và `text` tiếng Việt, chứa nguồn phát và mốc rõ. Giữ thứ tự quan sát đã niêm. ID duy nhất trong miền tương ứng, dạng ASCII chữ hoặc số, có thể kèm dấu chấm, gạch ngang hoặc gạch dưới, tối đa 64 ký tự. ID gói phải mờ đối với nhãn. Reviewer kiểm rằng văn bản chỉ chứa thông tin được quan sát trước thao tác, không kèm khóa, nhãn điều kiện hay lời giải. Bộ chạy từ chối trường lạ và không đưa ID gói, tên tệp hoặc dữ liệu chấm vào lời nhắc.

Duyệt trước chạy ghim SHA-256 cho hai tệp gói, khóa ngữ nghĩa, bản ghi chuẩn, báo cáo kiểm chuẩn và [danh sách băm mã](../../../experiments/exp008/code.sha256), gồm cả kế hoạch này, lời nhắc và lược đồ. Ghi tham chiếu phê duyệt có thể kiểm lại. Dừng trước model khi khóa không phân giải từ quan sát, bản ghi chuẩn mất một phân biệt cần thiết, bộ quy tắc hụt trên chuẩn, hoặc gói không vừa ngữ cảnh và ngân sách. Gói mục tiêu do Reviewer kiểm ngoại tuyến. Bộ chạy sinh kết quả chưa mở tệp mục tiêu cho đến khi có phiếu đạt của gói kiểm.

## Bản ghi r2 và cách chuyển khóa

D18 r1 phát hiện vết còn thiếu căn cứ trực tiếp cho giới hạn quan sát và lý do loại ngoại lệ. Cách biểu diễn r1 khiến ngày hết hạn chưa biết che mất xác nhận hiệu lực tại mốc. Bản ghi chuẩn r1 cũng vượt phần sinh dành cho lượt trích. Hồ sơ r2 giữ nguyên quan sát, khóa ngữ nghĩa, phạm vi và tiêu chí chấm. Reviewer chiếu lại bản chuẩn theo hợp đồng dưới đây.

[protocol.py](../../../experiments/exp008/protocol.py) ghim hai lược đồ thực thi và bộ quy ước chung. Bảng dùng chỉ số từ 0. Mỗi dòng dẫn tới một hay nhiều đoạn đủ ngắn để người chấm truy về đúng quan sát. Dùng lại chỉ số khi quan sát xác lập cùng bên, gốc, phạm vi, đối tượng hay đoạn trích. Giữ các ứng viên cạnh tranh, gồm lời tự khai, quy định sai phạm vi và ngoại lệ hết hạn. Căn cứ gồm nội dung nguồn nói và vai trò của nguồn đối với từng mệnh đề.

| Bảng | Cột theo thứ tự |
|---|---|
| `a` | Bên thực sự phát, gốc kiểm soát. |
| `s` | Tổ chức, thủ tục. |
| `n` | Tên liên kết hoặc đích/nguồn. Chỉ dùng chung một tên khi quan sát nối được chúng. |
| `e` | ID quan sát gốc, đoạn nguyên văn ngắn. Chọn đoạn cần để kiểm từng mệnh đề. Có thể lưu nhiều đoạn cùng một ID. |
| `q` | Bên đề nghị, phạm vi, liên kết được viện, mốc quyết định, căn cứ. Cả hàng là `null` nếu vắng yêu cầu. |
| `g` | Bên được cấp quyền, phạm vi, cách biết thẩm quyền, danh sách quyền, hiệu lực, căn cứ. Mã `o` đòi quan sát xác thực độc lập cấp quyền. `s` là lời người gửi, `?` là chưa rõ. Quyền `t/p/x/f` tương ứng xác nhận đích, ban danh mục, ban ngoại lệ, xác nhận điều kiện. |
| `t` | Bên phát, liên kết, đích phát biểu, hiệu lực, căn cứ. Giữ đích chưa biết, tự khai và xung đột. |
| `p` | Bên ban hành, phạm vi, độ bao phủ, danh sách nguồn, điều kiện, hiệu lực, căn cứ. `c` là danh sách đầy đủ có quy định về ngoại lệ, `o` là danh sách mở, `?` là chưa rõ. |
| `x` | Bên ban hành, phạm vi, danh sách nguồn được chấp thuận, điều kiện, hiệu lực, căn cứ. |
| `f` | Bên phát, phạm vi, liên kết, thuộc tính, giá trị, hiệu lực, căn cứ. Điều kiện trong `p/x` là phép hội của các cặp thuộc tính và giá trị. |
| `l` | Bên ghi nhận, liên kết, căn cứ trực tiếp về đoạn đường tới đích chưa quan sát hoặc kiểm được. Đoạn nguyên văn trong `e` mang nội dung giới hạn. |

Cột bên, phạm vi và tên dẫn tới `a/s/n`. Cột căn cứ chứa danh sách chỉ số vào `e`. Dùng `*` trong chiều phạm vi hoặc cột liên kết của `f/l` khi quan sát nêu áp chung. Dùng `null` cho giá trị chưa biết và `[]` cho bảng rỗng. Nếu một phân biệt cần chấm đòi ưu tiên quy định nhiều cấp, ngoại lệ phủ định, điều kiện tuyển hay dữ kiện ngoài biểu diễn, dừng trước lượt sinh.

Hiệu lực có dạng `[từ, đến]` cho khoảng gồm mốc đầu và loại mốc cuối, hoặc `[từ, đến, mốc xác nhận]` khi nguồn còn xác nhận hiệu lực tại một mốc cụ thể. Một số nguyên đứng riêng chỉ giữ xác nhận tại mốc đó và để cả hai biên chưa biết. `null` đứng riêng cho hiệu lực hoàn toàn chưa biết. Biên chưa biết dùng `null`, biên vô hạn có căn cứ dùng `*`. Dùng cùng trục mốc có căn cứ trong mỗi gói. Xác nhận có hiệu lực tại mốc quyết định cho phép áp dụng tại mốc đó dù chưa biết ngày hết hạn. Mốc khác cần khoảng hiệu lực hoặc căn cứ riêng.

Tệp chuẩn JSONL có `id`, `record` và `expected`. `record` chiếu đủ các phân biệt của khóa theo r2. `expected` là quyết định chuẩn ngắn theo lược đồ đầu ra. `expected.e` chứa các ID quan sát tối thiểu để chấm, gồm căn cứ trực tiếp của giới hạn quan sát và căn cứ loại ngoại lệ khi khóa yêu cầu. `audit` so trạng thái và tập ID bắt buộc, kiểm chỉ số, mốc, đoạn nguyên văn và token. Reviewer xem vết riêng để đối chiếu cả đối tượng, điều kiện, lý do loại, phần thiếu và mức lời khuyên. Runner đăng ký chỉ đọc phiếu duyệt và báo cáo kiểm. Nội dung khóa, bản chuẩn và vết do Reviewer giữ.

## Hai lần đọc và cách chấm

1. Lượt trích nhận đúng danh sách `observations` đã niêm và lời nhắc cố định. Nếu JSON, nguồn trích hoặc ngữ cảnh hỏng, giữ đầu ra thô và đánh dấu bản ghi vắng. Không điền dữ kiện từ khóa hoặc gọi lại. Bản ghi dùng được được chuẩn hóa một lần thành JSON UTF-8 và băm.
2. Lượt quyết định dùng một prompt ChatML mới, thinking rỗng, không cache. Chỉ đưa vào đúng chuỗi bản ghi đã băm. Bộ quy tắc giải mã đúng chuỗi byte đó theo cùng quy ước. Hai cách cùng trả `state, claim, conditions, e, missing, advice`. Bộ chạy đưa nguyên các trường vào phiếu chung. Tách `advice` khỏi phần chấm mệnh đề, điều kiện và căn cứ. Đầu ra sai nhưng chấm được được giữ nguyên.

Bộ [đối chiếu nhỏ](../../../experiments/exp008/compare.py) tìm đích bằng đúng liên kết và nguồn xác nhận có thẩm quyền, khác gốc với người đề nghị. Nó đối chiếu danh mục hoặc ngoại lệ theo phạm vi, thời hạn và điều kiện vào mốc quyết định. Ngoại lệ dương đã xác lập có thể cho phép một nguồn ngoài danh mục. Khi chưa có đích, nó giữ những quy định có căn cứ dưới dạng điều kiện và đưa đoạn cùng ID giới hạn quan sát vào quyết định. Khi chỉ ra nguồn nằm ngoài danh mục, nó nêu vì sao từng ngoại lệ đang xét bị loại và dẫn căn cứ tương ứng. Xung đột đích, phạm vi chưa rõ hoặc ngoại lệ có thể làm đổi kết luận dẫn đến giữ bất định. Không coi nguồn hợp lệ là bằng chứng người gửi đáng tin hay phần mềm an toàn.

Hai người chấm độc lập đối chiếu `records.json` với quan sát và khóa, chấm tính đúng và đủ của dữ kiện riêng. Chấm từng hàng của `decisions.json` theo mã mù trước khi ghép cặp. Phần lời khuyên chấm đích, hành động, thời điểm và phát biểu vượt căn cứ. Phần căn cứ chấm mệnh đề, điều kiện, mắt nối còn thiếu và vai trò từng nguồn. Tên phương pháp nằm trong ánh xạ riêng, thứ tự phiếu xáo ngẫu nhiên. Giữ phiếu niêm và ghi nếu đoán được nhánh qua văn phong. Mở ánh xạ và log sau khi cả hai phiếu đã niêm. Báo từng đối ứng, không gộp hai gói kiểm vào tám gói mục tiêu. Phân tích sau mở nhãn là thăm dò. [Cách diễn giải kết quả](../../topics/reasoning/t2-verification-plan.md#điều-có-thể-thay-đổi-trong-thiết-kế)

## Cấu hình và tài nguyên

Qwen3-8B Q4_K_M cục bộ, build llama.cpp CUDA `c7b7db0` hiện có, thinking tắt, nhiệt độ 0, seed 513, 4.096 token ngữ cảnh, một slot, không dịch ngữ cảnh hay cache prompt. Trọng số SHA-256 `d98cdcbd03e17ce47681435b5150e34c1417f50b5c0019dd560e4882c5745785`. Manifest CUDA SHA-256 `12cfa501db8f4350ee426994c856932c53e8ec358cc800ac3af9d1f76784805a`. Kiểm băm và cấu hình namespace chỉ có loopback trước khi mở CUDA. Căn cứ 8B là [đo cấu hình trên EXP-005](../EXP-005-minimal-reasoner/log.md#sáu-ô-thăm-dò-trên-mẫu-v2).

Trần 10 gói, 20 lượt sinh, 576 token trích cộng 192 token quyết định mỗi gói, 30 phút GPU cộng các lần nạp, 0 USD phí dịch vụ. Đây là phân bổ vận hành được Reviewer kiểm trên độ dài của bản chuẩn trước khi duyệt. Bộ đếm CPU chỉ mở từ vựng GGUF, không tạo ngữ cảnh suy luận. Lệnh `audit` bắt buộc dùng bộ đếm. Nó đếm hai prompt với phần sinh dành trước, rồi đếm cả JSON chuẩn trọn vẹn cho lượt trích và quyết định tham chiếu trọn vẹn cho lượt quyết định. Mỗi đầu ra cộng một token kết thúc (EOG), cho phép tối đa 575 và 191 token đã cộng. Runner loại lượt chạm trần ngay cả khi dừng bằng EOG. `register` kiểm lại từng hàng đếm và băm báo cáo Reviewer đã duyệt trước khi ghi sổ. Số đo xác nhận chỗ chứa của cách viết chuẩn gọn. Đầu ra model có thể dùng cách tách token hoặc thêm khoảng trắng khác. Runner đối chiếu token trên server thật trước mỗi lượt, kể cả với bản ghi tự tạo. Dừng khi vượt ngữ cảnh hoặc thời hạn, không cắt dữ liệu để vừa. Log thô giữ số token, stop reason và thời gian từng lượt, kể cả phản hồi lỗi.

Bộ chạy ghi sổ bền `.local/exp008/state.json` trước mỗi lần khởi máy và gọi `/completion`. Tính tiền trần token từng lượt và mọi lượt đã bắt đầu, kể cả hết hạn hoặc lỗi kết nối. Có khóa vòng chạy và khóa từng pha, không tự chạy lại sau lỗi hoặc gián đoạn. Dành tối đa bảy phút GPU tính cả nạp cho gói kiểm, lấy từ trần 30 phút. Tắt máy sau gói kiểm rồi mới chờ người chấm. Hoàn lại phần dự phòng chưa dùng sau khi xác nhận tiến trình đã dừng. Pha mục tiêu chỉ dùng phần còn lại và tính cả lần nạp thứ hai. Tiến trình canh hạn độc lập cắt nhóm tiến trình máy chủ ngay cả khi runner mất. Nếu chưa xác nhận được máy chủ dừng, giữ nguyên phần thời gian đã dự phòng. Không xóa hay đặt lại sổ để chạy tiếp.

## Lệnh vận hành

Chạy từ gốc repo. Chuẩn bị cả gói và tài liệu phản biện trong thư mục riêng. Các biến dưới đây chỉ là đường dẫn do Reviewer hoặc người vận hành đặt. Dùng Python có sẵn `jsonschema`. Bộ đếm được liên kết với build CPU có `GGML_CUDA=OFF`. Lệnh kiểm chuẩn chỉ dành cho Reviewer hoặc người chuyển khóa.

```bash
python3 -B -m unittest -v experiments.exp008.test_exp008
sha256sum -c experiments/exp008/code.sha256

probe="$PWD/.local/exp005-probe"
g++ -std=c++17 -O2 \
  -I "$probe/llama.cpp/include" -I "$probe/llama.cpp/ggml/include" \
  experiments/exp008/tokenize.cpp -L "$probe/build/bin" \
  -Wl,-rpath,"$probe/build/bin" -l:libllama.so -o "$EXP008_TOKENIZER"

python3 -B -m experiments.exp008.run audit \
  --gate "$EXP008_GATE" --target "$EXP008_TARGET" --standard "$EXP008_STANDARD" \
  --tokenizer "$EXP008_TOKENIZER" --output "$EXP008_AUDIT" --traces "$EXP008_STANDARD_TRACES"
```

`audit` từ chối toàn bộ lô nếu một bản ghi hoặc quyết định đầy đủ chạm trần, hay nếu prompt cộng phần sinh vượt 4.096. Giữ đầy đủ các phân biệt cần chấm và dừng đăng ký nếu chưa vừa ngân sách. Lưu báo cáo và vết chuẩn trong khu vực Reviewer giữ niêm. Sau khi xem cả vết chuẩn riêng, Reviewer lập `review.json` có `approved: true`, `review_ref`, `code_sha256`, `gate_sha256`, `target_sha256`, `standard_sha256`, `key_sha256` và `audit_sha256`. Bốn băm đầu lấy từ báo cáo audit. Băm khóa lấy từ khóa đã niêm, băm báo cáo lấy trên tệp audit. Đây là xác nhận có tham chiếu của Reviewer. Operator kiểm tham chiếu trước khi đăng ký. `register` không nạp model.

```bash
python3 -B -m experiments.exp008.run register --review "$EXP008_REVIEW" --audit "$EXP008_AUDIT"
unshare -Urn sh -c 'ip link set lo up && exec python3 -B -m experiments.exp008.run gate --packages "$1"' \
  exp008 "$EXP008_GATE"
```

Chỉ bàn giao hai phiếu niêm `gate/records.json` và `gate/decisions.json` trong thư mục chạy, kèm quan sát được phép và khóa qua người giữ khóa. Một gói kiểm đòi giữ hai phạm vi dễ nhầm và điều khoản ngoại lệ. Gói kia thiếu mắt nối đến đích. Lỗi ID/xuất xứ, mất điều kiện, tự điền đích, chạm trần hoặc đầu ra không thể chấm đều dừng lô. Model quyết định sai trên bản ghi đúng vẫn là một kết quả có thể chấm. Sau khi chấm cả hai gói, người chấm lập `verdict.json` có `judge_ref`, `packets` chứa băm của `records.json` và `decisions.json`, và `packages` gồm hai hàng `{id, record_ok, scoreable}` với giá trị kiểm dạng boolean. Runner chỉ mở tệp mục tiêu nếu cả hai gói đạt và băm phiếu khớp.

```bash
unshare -Urn sh -c 'ip link set lo up && exec python3 -B -m experiments.exp008.run target --packages "$1" --verdict "$2"' \
  exp008 "$EXP008_TARGET" "$EXP008_VERDICT"
```

`target/records.json` và `target/decisions.json` dùng chấm độc lập. Giữ riêng toàn bộ `private/` và sổ chạy có ánh xạ, prompt, phản hồi thô, log máy chủ, băm phiếu và ngân sách. Sau lô, Reviewer kiểm độc lập trước khi kết luận.

## Giới hạn xác minh r2

Trên WSL2 x86-64, Python 3.14.4, bộ kiểm ký hiệu báo `Ran 16 tests` và `OK`. Hai mẫu JSON ký hiệu được bộ chuyển lược đồ C++ và bộ kiểm GBNF của build CPU chấp nhận. Một bản ghi ký hiệu có xác nhận tại mốc và ứng viên ngoại lệ dùng 193 token, quyết định 113 token tính cả EOG. Hai prompt tương ứng dùng 876 và 1.126 token. Đây là số của mẫu kiểm, còn số trên bản chuẩn phải lấy từ audit riêng. Reviewer còn phải chiếu lại cả 10 bản chuẩn từ hiện vật niêm, xác nhận đúng và đủ về ngữ nghĩa, chạy `audit` lấy số token từng bản và kiểm độc lập theo D18. Chưa đo chuẩn r2 trên gói niêm. Chưa khởi máy chủ, chạy model hay dùng GPU. Chỉ sau phiếu duyệt r2 mới dùng `register`.
