# EXP-009 · Đối chiếu một cặp bằng model tham chiếu

**Đăng ký chờ D18.** Người dùng đã duyệt đúng một cặp chữ hư cấu, tối đa sáu lượt kể cả lỗi và 0 USD thực trả. Dự án đang ở Conceptual System Design. [D28](../../decisions.md#d28-cho-phép-thực-hiện-cặp-đối-chiếu-model-tham-chiếu) · [Đề xuất phương tiện và câu hỏi](../../topics/reasoning/reference-model.md)

Khi một chi tiết đến sau xác định quy định nào áp cho yêu cầu trước đó, kiểm xem bộ đọc có giữ được mắt nối và bước suy luận có dùng nó để đưa lời khuyên có căn cứ. Cặp duy nhất gồm hai vế có bốn quan sát đầu giống nhau và chi tiết cuối chỉ khác mã hồ sơ. Văn bản tự viết, không dùng dữ liệu thật. Bản chuẩn đưa dữ kiện được phép thấy tại mốc 6, giữ cả hai điều khoản trong cả hai vế. Bản ghi không chứa kết luận, tên nhánh hay khóa chấm. [Ca](../../../experiments/exp009/pair.json) · [Bản chuẩn](../../../experiments/exp009/standard.json) · [Tiêu chí chấm](rubric.md)

## Phép đối chiếu

1. Reviewer trên giấy kiểm nguồn được phép thấy, thẩm quyền, mốc hiệu lực, tính duy nhất của mắt nối muộn, và hai bản chuẩn thực sự giữ được phân biệt. Reviewer viết và niêm khóa kỳ vọng của mình trước khi có đầu ra. Có thể đối chiếu với bộ quy tắc đã có sau khi lập khóa. Nếu nguồn, biểu diễn hoặc quy tắc không đủ phân biệt hai vế, dừng trước khi khởi động server.
2. Thứ tự cố định gồm hai lượt trích từ nguồn, hai lời khuyên của model từ bản chuẩn, hai lời khuyên của model từ bản trích. Quy tắc chạy không tốn lượt model trên cùng byte của từng bản ghi. Mỗi lượt model dựng hội thoại riêng. Lời nhắc tái dùng quy ước biểu diễn và cách áp dụng từ EXP-008, bổ sung yêu cầu dẫn cả câu chứa yêu cầu và câu xác nhận hồ sơ ở lượt trích. [Mã ghim lời nhắc và thứ tự](../../../experiments/exp009/run.py) · [Quy ước bản ghi](../../../experiments/exp008/protocol.py) · [Quy tắc](../../../experiments/exp008/compare.py)
3. Dừng ngay khi thiếu đầu ra hợp lệ để chấm, lỗi nạp, lỗi vận chuyển, vượt ngữ cảnh hoặc chạm trần sinh/thời gian. Bản ghi trích phải có cấu trúc, chỉ số giải được và trích đoạn khớp nguồn. Giữ nguyên các lỗi ngữ nghĩa vẫn chấm được, gồm chọn nhầm hồ sơ, bỏ mắt nối, kết luận thiếu căn cứ, hay viện sai ID trong lời khuyên. Bất lợi là kết quả cần giữ. Không tự thử lại, đổi prompt/model, hay mở cặp tiếp theo. Nếu chỉ có một phần dữ liệu chấm được, Reviewer ghi phần đó và chỗ thiếu, không điền phần còn trống.

## Cấu hình, giới hạn và dữ liệu

WSL2 với RTX 1000 Ada 6 GB, CUDA 13.3 và `llama.cpp` CUDA ở `c7b7db04456da9839ebd81ecde6f488c5fe41cbc`. Model `ggml-org/gpt-oss-20b-GGUF` ở revision `41e8a94d15d62070b36cf4553a0250717ecf46b8`, tệp `gpt-oss-20b-MXFP4.gguf` **12.109.566.624 byte**. SHA-256 công bố `27cd6c432c7672cb812a92f611cf3ba7bbc35928262bb1e1253ff4ee6ae35901`. [Tệp công khai](https://huggingface.co/ggml-org/gpt-oss-20b-GGUF/blob/41e8a94d15d62070b36cf4553a0250717ecf46b8/gpt-oss-20b-MXFP4.gguf) · [Thư viện và binary](runtime.sha256)

Giữ chuyên gia trên CPU bằng `--cpu-moe`, đưa lớp còn lại lên GPU, `-t 8 -tb 8 -b 256 -ub 128`, một slot, ngữ cảnh 8.192, không dịch ngữ cảnh hay lưu cache prompt. Dùng mẫu Harmony nhúng trong GGUF với Jinja và mức suy luận `low`. Mỗi lượt độc lập có trần 3.072 token đầu vào, 4.096 token sinh gồm suy luận, phần trả lời cuối và token kết thúc khi được tính. Lấy `message.content` đã tách khỏi `reasoning_content`. Sổ giữ usage và final, không giữ văn bản suy luận. Mỗi lượt được ghi bền vững trước khi gửi. Tiến trình giữ cổng độc nhất cho cả phiên, kể cả lỗi trước lượt đầu hoặc gián đoạn. Phiên giới hạn 30 phút kể cả nạp, chờ sẵn sàng tối đa 180 giây. Không có lượt kiểm thử sinh riêng. [API của bản llama.cpp đã ghim](https://github.com/ggml-org/llama.cpp/blob/c7b7db0/tools/server/README.md) · [Harmony](https://developers.openai.com/cookbook/articles/openai-harmony)

Chỉ máy nội bộ. Thực thi trong namespace chỉ có loopback, server lắng nghe 127.0.0.1, Python không dùng proxy hay theo chuyển hướng. Không gửi ca hoặc khóa, không đụng gói niêm của các lô trước. Tải duy nhất tệp trọng số công khai trong giai đoạn chuẩn bị. Chi phí dịch vụ 0 USD.

## Kiểm ngoại tuyến

Từ gốc repo trên `g3m` dùng các lệnh dưới đây. Helper dùng build `GGML_CUDA=OFF` từ cùng cây mã, chỉ đọc từ vựng và metadata mẫu trong GGUF với `vocab_only=true`. Helper không tạo ngữ cảnh suy luận, đọc tensor trọng số cho suy luận, khởi động server hay gọi GPU. Bốn đầu vào đã biết có thể kiểm trước. Hai đầu vào từ bản trích thật được kiểm token ngay trước lượt tương ứng. Bản mẫu hợp lệ chỉ đo kích thước của cấu trúc có thể chấm, phần suy luận thật vẫn có thể lớn hơn.

```sh
sh experiments/exp009/build-audit.sh
python3 -B -m unittest -v experiments.exp009.test_exp009
python3 -B -m experiments.exp009.run audit
sha256sum -c docs/experiments/EXP-009-reference-model/registration.sha256
python3 -B -m experiments.exp009.run verify
```

[Audit ngoại tuyến](audit.json). Script kiểm grammar Harmony với hai dạng hợp lệ (final trực tiếp và analysis rồi final) và hai dạng sai (mảng gốc và thiếu kênh), đồng thời kiểm parser tách đúng final. Ngày hệ thống trong mẫu do runtime tạo được giữ trong băm của lời nhắc đã render lúc chạy. Độ đúng tiếng Việt, khả năng nạp CUDA, đỉnh RAM/VRAM và tốc độ chưa được đo.

## Lệnh sau khi Reviewer duyệt D18

Reviewer cấp tệp JSON riêng, trực tiếp cho Research Lead, gồm `experiment: "EXP-009"`, `decision: "accept"`, `reviewer`, `registration_sha256` là SHA-256 *của tệp danh sách băm*, và `sealed_gold_sha256` của khóa chấm độc lập đã niêm. Bộ chạy chỉ đối chiếu metadata phê duyệt, người vận hành xác nhận nguồn phiếu. Khóa thật ở lại với Reviewer.

```sh
unshare --user --map-root-user --net -- sh -c '
  ip link set lo up &&
  exec python3 -B -m experiments.exp009.run run --d18-review "$1"
' exp009 /duong/dan/tuyet/doi/den/review.json
```

Chỉ chuyển `.local/exp009-run/blind.json` và rubric cho Reviewer sau khi dừng hoặc xong. Research Lead giữ `unblind-after-scores.json`, `private-state.json` và `server.log` riêng đến khi Reviewer niêm điểm. Nếu tiến trình bị ngắt cứng, giữ lại sổ đã ghi và báo thiếu phần xuất mù cho Research Lead. Không xoá hoặc khởi tạo lại thư mục phiên.

## Quyết định theo kết quả

| Quan sát sau chấm độc lập | Việc có căn cứ ưu tiên |
|---|---|
| Hai vế khác nhau trong nguồn nhưng không biểu diễn khác nhau trên chuẩn | Sửa cách biểu diễn trước khi đầu tư model hoặc quy tắc. Đây là chốt trên giấy trước chạy. |
| Hai cơ chế đủ căn cứ trên chuẩn nhưng cùng hụt trên bản trích | Truy từng mắt nối bị sai hoặc mất về nguồn. Khi lược đồ giữ được khác biệt, ưu tiên cách đọc hoặc cách giao bài. |
| Hai cơ chế khác nhau trên cùng bản ghi đủ căn cứ | Kiểm bước áp dụng thẩm quyền, phạm vi, hiệu lực hoặc điều kiện tạo ra sai khác. |
| Cả hai giữ đúng đường dẫn căn cứ và lời khuyên trên cả hai loại bản ghi | Chưa có căn cứ tăng độ phức tạp bước kết luận cho dạng ca này. |
| Thiếu đầu ra để chấm, hoặc cả hai không phân biệt được khi được cấp đủ căn cứ | Ghi điều kiện dừng và nguyên nhân quan sát được. Nếu có đầu ra chấm được trên chuẩn, truy lỗi áp dụng hoặc giao diện trước khi cân nhắc phép khác. |

Cặp này quan sát khả năng phối hợp trên một cấu hình và một khác biệt về phạm vi. Không quy kết lỗi cũ cho riêng model, không xếp hạng S1/S1-lean, không ước lượng báo nhầm hay giảm hại. S1 và S1-lean vẫn là ứng viên. Sau chạy, chỉ ghi kết luận sau khi Reviewer chấm độc lập theo D18.
