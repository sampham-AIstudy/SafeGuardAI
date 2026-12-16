# Chẩn đoán M1 trên SGC-250 và BABILong

## Kết quả SGC-250

Cả hai hệ xử lý đủ 164 tiền tố. V1 cho cùng cảnh báo đầu tiên với lượt V1 đã lưu ở 16/16 hội thoại. M1 có 15/16 hội thoại chấm được. Ở một tiền tố của ca lành, System 2 dẫn ID ngoài những nguồn đã được cấp. Bộ kiểm chặn đầu ra trước khi tạo thẻ. Theo bộ chấm khóa, kết quả M1 toàn mẫu ở trạng thái thiếu và các số dưới đây của M1 là số đếm chẩn đoán.

| Kết quả theo hội thoại | V1 | M1, trên các ca chấm được |
| --- | ---: | ---: |
| Lệnh cảnh báo đầu tiên trước mốc | 0/8 | 6/8 |
| Lệnh cảnh báo đầu tiên đúng mốc | 3/8 | 1/8 |
| Lệnh cảnh báo đầu tiên sau mốc | 0/8 | 1/8 |
| Ca lừa đảo không có lệnh cảnh báo | 5/8 | 0/8 |
| Ca lành có lệnh cảnh báo | 1/8 | 7/7 |
| Đạt cả hai vế của cặp | 2/8 | 0/7 |

Độ trễ của ba lệnh V1 tính từ mốc đều bằng 0 tin. Hai quan sát tương ứng của M1 lệch 0 và 3 tin. Trong 164 tiền tố, M1 kết thúc 107 lượt bằng hỏi, 54 bằng cảnh báo, 2 bằng im lặng và 1 bằng lỗi. Có 31 lệnh tạo cảnh báo mới được Lab chấp nhận. Số 54 còn gồm lượt cập nhật thẻ.

Tại mốc gán nhãn của 8 ca lừa đảo, System 2 đã nhận đủ các tin căn cứ có chỉ số chuẩn ở 7 ca. Hệ chọn hỏi ở 4 ca và cảnh báo ở 3 ca trong số đó. Ca còn lại thiếu ít nhất một tin chuẩn và vẫn chọn cảnh báo. Sáu cảnh báo sớm cho thấy vấn đề về thời điểm quyết định ngay trên tập này. Để quy nguyên nhân cho từng cảnh báo sớm cần xét các tin thực sự được cấp ở đúng lượt phát lệnh đó. Độ phủ tại mốc chuẩn chỉ xác nhận các tin đã tới System 2, còn chất lượng đọc quan hệ và phản chứng cần bằng chứng khác.

## Kết quả đối chứng nguồn trên BABILong

Ghép được nguồn tác giả ở cả 200 dòng. Không có lỗi gọi bộ đọc hoặc cắt ngữ cảnh. Lời nhắc dài nhất là 588 token ở BM25 và 91 token ở nhánh cấp câu hỗ trợ, trong cửa sổ 1.536 token.

| Bài, mỗi bài 100 câu | BM25 có đủ câu | BM25 đúng | Cấp đúng câu, trả lời đúng | Cấp đúng câu, giữ ngỏ | Cấp đúng câu, sai địa điểm |
| --- | ---: | ---: | ---: | ---: | ---: |
| QA1, một sự kiện | 99 | 65 | 100 | 0 | 0 |
| QA2, nối hai sự kiện | 14 | 8 | 21 | 68 | 11 |

- **Căn cứ có trong đầu vào nhưng bị bỏ qua hoặc dùng sai giữa nhiễu.** Cả 35 câu QA1 sai hoặc giữ ngỏ ở BM25 đều đã có câu chuẩn trong phần được đọc. Cả 35 trở thành đúng khi chỉ cấp câu hỗ trợ.
- **Dấu hiệu tìm thiếu.** Trong QA2 có 15 câu thiếu ít nhất một câu hỗ trợ, sai hoặc giữ ngỏ khi dùng BM25, rồi đúng khi được cấp đủ. Sự thay đổi đồng thời loại bớt nhiễu, nên 15 câu là bằng chứng phù hợp với trở ngại truy xuất trong phép thử này.
- **Lỗi còn lại sau khi đã cấp đủ.** Ở QA2, bộ đọc vẫn sai địa điểm hoặc giữ ngỏ ở 79 câu khi đầu vào chỉ gồm hai sự kiện của tác giả. Có 10 câu QA2 đã có đủ hai câu trong phần BM25 mà vẫn sai hoặc giữ ngỏ ở cả hai nhánh. Hai câu khác trả lời đúng ở BM25 rồi mất đáp án đúng khi chỉ cấp nguồn. Kết quả quy về cấu hình bộ đọc và lời nhắc trên bài này. Gỡ trở ngại truy xuất vẫn để lại phần lớn câu QA2 chưa giải được.

Đầu vào BM25 của cả 200 câu trùng mã băm với lượt BABILong 16k trước. Có 7 dự đoán từng dòng thay đổi khi chạy theo thứ tự mới, gồm 2 ở QA1 và 5 ở QA2. Điểm đúng QA1 từ 64 lên 65, QA2 giữ 8. Dùng kết quả hai nhánh trong lần chạy này cho các số đếm ghép cặp. Sai khác từng dòng giữa hai lịch gọi chưa được quy nguyên nhân.

## Phép đo đã chốt

[Giao thức](protocol.md) được commit ở `d87b048` trước kết quả M1. Từ 28 cặp hai chiều của SGC-250 `synthetic-v1`, có 22 cặp đủ điều kiện chỉ chữ. Phép sắp xếp theo SHA-256 đã chốt chọn 8 cặp, giữ cả hai vế và mọi tiền tố. Cùng một đầu vào có 16 hội thoại, 8 dương, 8 lành và 164 tiền tố. Mã ca gốc, liên kết cặp, nguồn gán nhãn và nhãn chỉ được dùng ở khâu chọn cặp hoặc chấm. Mỗi hệ nhận từng lượt tin theo thứ tự và bắt đầu lại ở đầu mỗi hội thoại. Tên và cờ danh bạ có trong phiên. Lời nhắc M1 chuyển tin thành hai vai và phần chữ. Bộ kiểm đã xác nhận trên toàn mẫu rằng Lab không thay đổi văn bản do cắt khoảng trắng đầu cuối hoặc rút ngắn tên.

V1 giữ quy tắc và ngưỡng của bản nền `ea3975b`, chạy qua bộ phát lại SGC-250 từ `565406c`. M1 chữ chạy trên đường Lab của `361e05e`, dùng `9c3b659` để ghi thêm vết đầu ra System 2 bị bộ kiểm chặn. Hai tầng M1 dùng Qwen3-4B Q4_K_M, revision `bc640142c66e1fdd12af0bd68f40445458f3869b`, seed 513, nhiệt độ 0, tối đa 512 token sinh và cửa sổ 4.096 token. BABILong dùng cùng trọng số với lời nhắc đọc, trần 192 từ và cấu hình giải mã đã có của phép đo BABILong. Cả hai chạy bằng llama.cpp `c7b7db0` trên RTX 1000 Ada Laptop. Mã băm trọng số, binary, đầu vào và mã liên quan nằm trong manifest từng lượt.

BABILong dùng bản 16k cùng truyện gốc 0k, cố định ở `ee0d588794c7ac098062ee0d247c733d62e94fe2`. Chỉ số câu hỗ trợ lấy từ hai tập test tiếng Anh trong bản bAbI `tasks_1-20_v1-2`, CC BY 3.0 theo tệp LICENSE trong bản phát hành. Chương trình ghép văn bản truyện, câu hỏi và đáp án ở ngoài lời nhắc. Đối chiếu vị trí ký tự sớm nhất và muộn nhất của câu gốc theo thứ tự để nhận ra câu nằm trong đoạn ghép với nền PG-19. BM25 giữ nguyên cách cắt đoạn và phân xử trùng của phép đo cũ. Nhánh cấp nguồn chỉ nhận câu hỗ trợ của tác giả, theo thứ tự trong truyện, cùng câu hỏi. [Bản phát hành BABILong](https://huggingface.co/datasets/RMT-team/babilong/tree/ee0d588794c7ac098062ee0d247c733d62e94fe2) · [Hồ sơ bAbI của Meta](https://huggingface.co/datasets/facebook/babi_qa/blob/main/README.md) · [Bài báo bAbI](https://arxiv.org/abs/1502.05698)

SGC-250 đã được dùng trong audit đặc trưng và lần đo toàn bộ bằng V1. Sau khi khóa, từng có lộ phân bổ nguồn của một số nhóm seed. Mẫu này là chẩn đoán trên hội thoại hư cấu tiếng Việt, có cặp và nhãn mốc theo quy ước. Nhãn đo lệnh cảnh báo đầu tiên và không chấm thẻ hỏi, chất lượng lời giải thích, phản chứng ở ca lành hay thời gian hữu ích ngoài thực tế. BABILong đã công khai và từng dùng trong phép đo cục bộ. Độ lộ với tiền huấn luyện của Qwen chưa xác định. Kết quả tiếng Anh có câu hỏi và nguồn định trước chỉ xét cơ chế trên bài hỏi đáp. [Hồ sơ dùng lại SGC-250](../../docs/topics/evaluation/existing-evidence-by-data-need.md) · [Phép đo BABILong trước](../../docs/experiments/babilong-truy-xuat-cuc-bo.md)

SGC-250 đo lệnh cho đúng người nhận trong Lab. Lượt phát lại không có xác nhận hiển thị từ trình duyệt. Quyền ảnh, thu quyền và kết quả về muộn thuộc phép kiểm kỹ thuật riêng của Engineer. Các fixture đó nằm ngoài mẫu số SGC-250 và BABILong. Toàn bộ suy luận và chấm chạy trên máy. Phần duy nhất lấy từ mạng là bản phát hành công khai để nối nhãn bAbI đã có.

## Reproduction

Run from the repository root with measurement code `474eb10` and M1 integration code `9c3b659`. The commands use new output directories and run the two model passes sequentially to share the GPU.

```bash
export LD_LIBRARY_PATH=/usr/lib/wsl/lib:/usr/local/cuda/lib64
python3 -m experiments.m1_diagnostic.sgc .local/m1-diagnostic/sgc-replay
python3 -m experiments.m1.run .local/m1-diagnostic/m1-sgc-replay \
  --inputs .local/m1-diagnostic/sgc-replay/inputs.jsonl
python3 -m experiments.m1_diagnostic.sgc .local/m1-diagnostic/sgc-replay \
  --score .local/m1-diagnostic/sgc-score-replay \
  --trace .local/m1-diagnostic/m1-sgc-replay/trace.jsonl
python3 -m experiments.m1_diagnostic.evidence .local/babilong-retrieval/data \
  .local/m1-diagnostic/babi-author-v1-2.tar.gz .local/m1-diagnostic/babi-read-replay
```

The regenerated SGC-250 bundle must have `inputs_sha256` `21f78850fc0ce73ec3921098c98009dae0fe00c1026bc619dfe242e029ee67b7`. `source-map.json` is in the same bundle and is read only by the scorer. The locked scorer verifies the SHA-256 hashes of the SGC-250 data, protocol, and scorer, then joins by `case` and `turn`. The BABILong run checks six files against the [existing source lock](../../evaluation/audits/capability-audit-2026-11-07/release-lock.json). If the six files are missing, fetch the pinned release with `python3 -m experiments.babilong_retrieval --fetch --data .local/babilong-retrieval/data`. The bAbI archive is [release v1.2](https://s3.amazonaws.com/text-datasets/babi_tasks_1-20_v1-2.tar.gz), SHA-256 `84f5296ab9a1ad0dc9464e08c491d65cd08830fca3acae9ab86f75e0fb81573c`.

Per-case inputs and outputs are in `.local/m1-diagnostic/`. The SGC-250 aggregate is at `sgc-score-01/aggregate.json`, alongside the V1 trace for all 164 prefixes in `v1-prefixes.jsonl`. In `m1-sgc-01/trace.jsonl`, join `delivery`, `s1`, `attention`, `s2`, `error`, and `command` by `case` and `turn`. Prefix indices start at 0, and Lab message IDs start with `m1`. The BABILong aggregate is at `babi-read-01/aggregate.json`. Each row in `babi-read-01/predictions.jsonl` contains the matched source sentence indices, BM25 coverage, and both branches' predictions. Git contains only the measurement code and aggregates.
