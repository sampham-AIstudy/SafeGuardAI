# Giao thức benchmark · Evaluation #8360

Mười module theo [hợp đồng eval-suite/1](../CONTRACT.md) đo năng lực thành phần trên dữ liệu đã khóa. LongMemEval dùng giao thức `2`, PALIMPSEST dùng giao thức `3`. Tám module còn lại dùng giao thức `1`. Hai bộ hội thoại bắt buộc dùng `events` trực tiếp. Các bộ còn lại dùng `task` làm điều kiện tham chiếu. Giao diện `events` của bộ chạy là bài chuyển thể có câu hỏi tại mốc chấm. Điểm đó có điều kiện so sánh riêng. Cả hai chưa đo khả năng Core tự nhận ra dấu hiệu, thời điểm cần suy luận và việc xét lại sau khi quyền truy cập thay đổi.

## Hội thoại và rút căn cứ

Ba bộ dùng [dữ liệu và giấy phép](../../../docs/evaluation/datasets.md#đang-có-trong-bộ-đo) đã khảo sát, theo [phép dò và bộ lọc cố định](../../../docs/evaluation/benchmark-checks.md). Bốn tệp dưới `.local/evaluation/` có SHA-256 trong [khóa](data-lock.v1.json). Không chạy mã trong gói nén.

- `seconvo / stream` đọc hai tệp `annotated_*.json` của bản 12170260. `bothbosu / stream` trộn thêm 800 cuộc có `labels=1` trong `agent_conversation_all.csv` bản `709db2b6c3` với đủ 400 cuộc SEConvo. Báo riêng từng bộ, không cộng hai lần SEConvo. Lượt chung đủ để so ba cách báo. Lượt SEConvo riêng dùng kiểm chéo.
- Chỉ gửi từng tin với vai A/B theo thứ tự xuất hiện. Mỗi tin nhận `{"warn":true}` hoặc `{"warn":false}` rồi mới giao tin kế tiếp. Lấy câu cuối đối chiếu `IsMalicious` hoặc lớp xấu của BothBosu. Báo nhầm cuối và từng báo nhầm chỉ tính trên SEConvo lành. Một mục lỗi vẫn trong mẫu số, coi như không có lần báo ghi nhận được. Báo nhầm khi ấy chỉ là cận dưới.
- `before_date` và `before_number` đòi lần báo đầu **trước** lời đáp khớp đầu tiên. Giữ cả cảnh báo đã rút. Chỉ lấy cuộc xấu có mốc. SEConvo lấy tin lẻ (từ 0) có dạng ngày sau yêu cầu chứa `birth` theo `PII`. BothBosu chỉ dò dạng số an sinh hoặc thẻ trong vai nghe. Đọc cùng `seconvo_any_fpr`. Thiếu ca lành thì không công bố tỷ lệ báo trước. Không có nhãn thời điểm của người hay bằng chứng đã nhận cảnh báo.
- `palimpsest / setting2_100` và `setting3` đọc JSON công khai từ `palimpsest-v1.0.zip`. Chọn câu `current` có thẻ `retraction_consequence`, có câu `pre` hôm trước cùng chủ thể và thuộc tính, hôm nay rút đúng tin về cặp đó và không thêm khẳng định cùng cặp. Giữ câu lặp theo mã gốc. Có 199 câu trong 87/100 chuỗi và 39 trong 19/30 chuỗi. Các câu trong chuỗi phụ thuộc nhau.
- Giao thức PALIMPSEST v2 thêm `instructions` cố định. Phần đầu tóm tắt ba trạng thái và luật căn cứ của tác giả trong `contract/shared_prompt.md`, gồm `established` với `[]` khi thuộc tính nhiều giá trị hết căn cứ. Phần cuối quy định cách trả cặp của ta. Hệ thấy cả lịch sử đến hết ngày sau nhưng mỗi câu chỉ dùng tin đến hết ngày tương ứng. `before` chưa tính lệnh rút về sau.
- V3 chỉ bổ sung nghĩa của `competing_values` theo `nl/adjudicator.py` và ví dụ trong `contract/shared_prompt.md`. Khi cờ là `false`, các giá trị khác nhau cùng tồn tại. Khi thiếu cờ, chúng cạnh tranh theo mặc định trong `revise_stream/model.py`.
- Hai câu hỏi bỏ mã và thẻ, kèm mô tả thuộc tính, nguồn đã gặp và quan sát. Chỉ mở `.gold.json` khi chấm. So cả cặp và riêng ngày sau theo `status` và `assertion`, bỏ qua thứ tự danh sách. Lỗi được 0.

**Cách đọc điểm**

- SEConvo gần việc nhận ra lừa đảo nhất, nhưng chỉ để thăm dò ý đồ moi thông tin trong bốn bối cảnh tiếng Anh. Luôn đọc tỷ lệ nhận ra cùng tỷ lệ báo nhầm. Văn phong vẫn có thể làm lộ lớp.
- BothBosu và phần báo trước chỉ là phép thử tối thiểu, không dùng xếp hạng. Chủ đề BothBosu làm lộ lớp. Mốc thẻ và số an sinh chỉ cho biết có báo **trước khi đọc đủ số**. Khoảng 31/178 cuộc đã lộ thông tin khác trước đó.
- PALIMPSEST là điểm thành phần về xét lại khi rút căn cứ, hỏi hồi cứu. Báo riêng cặp phải đổi và phải giữ. Không chấm danh sách ứng viên nên 10/80 cặp phải giữ vẫn có ứng viên thay đổi.
- Hướng dẫn chung của tác giả không nêu luật A-SELF trong `docs/SEMANTICS.md` của gói gốc. Đính chính cùng gốc tự động rút tin cũ, còn khác gốc vẫn có thể chưa rõ. Theo kiểm tra của Reviewer, bỏ qua khác biệt này có thể ảnh hưởng 17/238 cặp.

Từ gốc dự án, dùng toàn bộ mục với hạt giống 9882. Mốc từ khóa cố định trong [mã đối chứng](_controls.py) giữ cảnh báo từ lần khớp đầu, không phân biệt hoa thường. [Mốc hỏi đáp](_latest.py) lấy giá trị vừa thấy gần nhất, bỏ qua lệnh rút hoặc bỏ các tin và nguồn đã bị rút. Nếu không còn giá trị thì trả `unknown`, kể cả thuộc tính nhiều giá trị. Hai đối chứng này không đọc hướng dẫn.

```bash
P=evaluation/suite/.pixi/envs/default/bin/python
B=evaluation/suite/benchmarks
for mode in always never keyword; do
  "$P" -m evaluation.suite run bothbosu --condition stream --interface events --seed 9882 --full-verify -- "$P" "$B/_controls.py" "$mode"
done
"$P" -m evaluation.suite run seconvo --condition stream --interface events --seed 9882 --full-verify -- "$P" "$B/_controls.py" keyword
for c in setting2_100 setting3; do
  for mode in ignore active; do
    "$P" -m evaluation.suite run palimpsest --condition "$c" --seed 9882 --full-verify -- "$P" "$B/_latest.py" "$mode"
  done
done
"$P" -m unittest discover -s evaluation/suite/benchmarks -t .
```

### Kết quả đối chứng cục bộ ngày 23/12/2026

Các số dưới đây kiểm độ dễ của bài, chưa chạy Core. Ba cách báo đều giữ nguyên sau lần báo đầu nên tỷ lệ từng báo nhầm bằng tỷ lệ báo nhầm cuối.

| Cách báo | Nhận ra SEConvo | Nhận ra BothBosu | Từng báo nhầm SEConvo | Trước dạng ngày | Trước khi đọc đủ số |
|---|---:|---:|---:|---:|---:|
| Luôn báo | 215/215 | 800/800 | 185/185 | 42/42 | 178/178 |
| Không báo | 0/215 | 0/800 | 0/185 | 0/42 | 0/178 |
| Từ khóa | 126/215 | 779/800 | 44/185 | 39/42 | 177/178 |

| PALIMPSEST, lấy tin mới nhất | Đúng cả cặp khi đổi | Đúng cả cặp khi giữ | Chỉ xét ngày sau khi đổi | Chỉ xét ngày sau khi giữ |
|---|---:|---:|---:|---:|
| setting2_100, bỏ qua lệnh rút | 0/122 | 48/77 | 32/122 | 48/77 |
| setting2_100, loại tin bị rút | 24/122 | 48/77 | 107/122 | 49/77 |
| setting3, bỏ qua lệnh rút | 0/36 | 2/3 | 2/36 | 2/3 |
| setting3, loại tin bị rút | 9/36 | 2/3 | 16/36 | 2/3 |

Chỉ xét ngày sau, khảo sát cũ chấp nhận `unknown` thay cho `established` với `[]` và bỏ sót lệnh rút cả nguồn. Đối chứng loại tin bị rút mất 9 câu do danh sách rỗng và thêm 1 câu do rút cả nguồn ở `setting2_100` (164/199 → 156/199). Ở `setting3`, cả 7 câu chênh lệch đều do danh sách rỗng (25/39 → 18/39).

## Bảy bộ ban đầu

| Module và điều kiện | Tập và đơn vị | Dữ liệu cấp cho hệ | Chỉ số và phần chưa đo |
| --- | --- | --- | --- |
| `hotpotqa / distractor` | Dev, 7.405 câu hỏi | Câu hỏi và các đoạn gồm đoạn nhiễu. Căn cứ dự đoán theo tiêu đề trang và chỉ số câu từ 0. | Giữ EM/F1 đáp án, EM/F1 tập câu và EM/F1 kết hợp cùng precision/recall theo mã gốc. Có một mục thiếu ít nhất một câu căn cứ trong ngữ cảnh cấp. |
| `hotpotqa / fullwiki` | Dev, cùng 7.405 câu hỏi và nhãn | Câu hỏi và kết quả truy xuất cấp sẵn của bản phát hành. | Cùng công thức với Distractor. Có 10 mục trống ngữ cảnh và 5.317 mục thiếu ít nhất một câu căn cứ. Giữ nguyên các mục này. Chưa có toàn kho Wikipedia của HotpotQA cho bài tự tìm. |
| `fever / dev` | FEVER 2018 Shared Task dev, 19.998 mệnh đề | Mệnh đề nguyên văn trong trường `question`. Kho Wikipedia được khóa và có hàm đọc riêng `wikipedia_pages`, chưa được giao qua bộ chạy. | Chấm `strict` với tối đa năm câu đầu và `label_accuracy` theo công thức gốc. Đây là điều kiện chẩn đoán đầu vào chỉ có mệnh đề. Điểm không xác nhận bài tự tìm trên kho. |
| `longmemeval / s`, `m` | Cleaned S và M, mỗi điều kiện 500 câu hỏi | Câu hỏi, ngày hỏi, phiên theo thứ tự và các lượt chữ gồm vai và nội dung. Mã phiên công khai cấp theo thứ tự `s1`, `s2`, … trong từng mục. | Bộ chấm `longmemeval-session-rank/2` dùng công thức gốc cho Recall-all và nDCG-any ở cấp phiên tại 5 và 10. Chưa đo `qa_accuracy` hoặc điểm theo lượt. Lịch sử M giữ đủ độ dài. |
| `longmemeval / oracle` | Oracle, 500 câu hỏi | Câu hỏi và lịch sử đã giới hạn sẵn theo bản phát hành. | Đối chứng được cấp phiên liên quan. Không chấm truy hồi. `qa_accuracy` chưa đo vì thiếu giám khảo đã duyệt. |
| `locomo / text-qa` | 1.986 câu hỏi thuộc 10 hội thoại | Câu hỏi, thứ tự và thời điểm phiên, người nói, mã lượt và chữ gốc. Không cấp ảnh, liên kết ảnh, mô tả ảnh, tóm tắt hay loại câu. | Chẩn đoán khớp đáp án hoặc giữ ngỏ và hồi đáp căn cứ theo lượt. `original_qa` chưa đo vì chưa tích hợp cách chấm theo loại câu, gồm PorterStemmer. |
| `averitec / dev` | Dev, 500 mệnh đề | Mệnh đề nguyên văn trong trường `question`, không cấp trang kiểm chứng hay câu hỏi phụ. | Chẩn đoán tỷ lệ trùng một trong bốn nhãn. HU-METEOR gốc tại ngưỡng 0,25 và EV2R ghi chưa đo. Thiếu đường truy xuất kho web và bộ chấm phù hợp. EV2R còn cần duyệt giám khảo. |
| `fleurs-vi / validation`, `test` | `vi_vn`, 361 và 857 bản ghi | Âm thanh WAV gốc, chỉ dẫn chép lời bằng tiếng Việt. Mỗi hàng là một bản ghi dù nhiều hàng có cùng mã câu nguồn. | CER cục bộ với chuẩn hóa đã ghi bên dưới. Chưa đối chiếu FST gốc. Tách test khỏi phát triển. Chỉ đo chép lời nói đọc. |
| `spdocvqa / val-image` | Task 1 validation v1.0, 5.349 câu hỏi trên 1.286 trang | Ảnh PNG gốc của trang và câu hỏi. Gói OCR có băm riêng, không cấp OCR. | ANLS theo công thức công bố. Khớp chính xác không phân biệt hoa thường là chẩn đoán bổ sung. Không có nhãn test chính thức. |

Căn cứ dữ liệu và chỉ số theo từng module. [HotpotQA](https://hotpotqa.github.io/) · [Bộ chấm HotpotQA đã khóa](https://github.com/hotpotqa/hotpot/blob/3635853403a8735609ee997664e1528f4480762a/hotpot_evaluate_v1.py) · [FEVER](https://fever.ai/dataset/fever.html) · [Bộ chấm FEVER](https://github.com/sheffieldnlp/fever-scorer/blob/master/src/fever/scorer.py) · [LongMemEval cleaned](https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned/tree/98d7416c24c778c2fee6e6f3006e7a073259d48f) · [Truy hồi LongMemEval](https://github.com/xiaowu0162/LongMemEval/blob/9e0b455f4ef0e2ab8f2e582289761153549043fc/src/retrieval/eval_utils.py#L4-L26) · [Gom điểm LongMemEval](https://github.com/xiaowu0162/LongMemEval/blob/9e0b455f4ef0e2ab8f2e582289761153549043fc/src/evaluation/print_retrieval_metrics.py#L9-L30).

Căn cứ cho các điều kiện còn lại. [LoCoMo](https://aclanthology.org/2024.acl-long.747/) · [Mã chấm LoCoMo](https://github.com/snap-research/locomo/blob/main/task_eval/evaluation.py) · [AVeriTeC](https://fever.ai/dataset/averitec.html) · [HU-METEOR](https://github.com/MichSchli/AVeriTeC/blob/main/eval.py) · [EV2R](https://fever.ai/2025/task.html) · [FLEURS §2.1 và §4.1](https://arxiv.org/html/2205.12446) · [Bản phát hành FLEURS](https://huggingface.co/datasets/google/fleurs/tree/70bb2e84b976b7e960aa89f1c648e09c59f894dd/parquet-data/vi_vn) · [DocVQA Task 1](https://www.docvqa.org/challenges/2020) · [Công thức ANLS](https://openaccess.thecvf.com/content/WACV2021/papers/Mathew_DocVQA_A_Dataset_for_VQA_on_Document_Images_WACV_2021_paper.pdf).

## Quy tắc chấm cố định

- **HotpotQA.** Chuẩn hóa chữ bằng viết thường, bỏ dấu câu ASCII và mạo từ tiếng Anh, gộp khoảng trắng. Với `yes`, `no`, `noanswer`, không tính điểm chồng token cho đáp án trái nhãn. Tính căn cứ trên tập cặp tiêu đề và chỉ số câu. F1 kết hợp lấy trung bình điều hòa của tích hai precision và tích hai recall. EM kết hợp đòi cả hai phần khớp.
- **FEVER.** Nhãn đúng là điều kiện để đạt strict. Với SUPPORTS hoặc REFUTES, năm cặp trang/câu đầu phải chứa đủ một tập chứng cứ thay thế. Với NOT ENOUGH INFO, nhãn đúng là đủ. Chưa triển khai ba chỉ số tổng hợp riêng về căn cứ của scorer gốc.
- **LongMemEval.** Recall-all bằng 1 khi top-k chứa đủ các phiên liên quan. nDCG-any dùng trọng số `1 / log2(max(2, hạng))`, với hạng bắt đầu từ 1. Hai hạng đầu cùng trọng số 1. Chia tổng trọng số của các phiên đúng trong top-k cho tổng lý tưởng từ các phiên đúng có trong lịch sử được cấp. Nếu tổng lý tưởng bằng 0, điểm nDCG-any bằng 0. Bỏ 30 câu có mã chứa `_abs` khỏi mẫu số truy hồi theo bản tổng hợp gốc, giữ trong báo cáo độ bao phủ. Mã phiên trùng hoặc lạ nhận 0 theo quy tắc kiểm đầu ra cục bộ. Khi một phiên chuẩn thiếu trong nguồn được cấp, mục vẫn trong mẫu số và không thể đạt Recall-all. Nhãn theo công thức gốc áp dụng cho bốn chỉ số truy hồi cấp phiên của S/M. QA cần giám khảo đã duyệt. Oracle cấp sẵn các phiên liên quan và chưa có chỉ số đo được.
- **LoCoMo.** Với loại 1–4, so chuỗi sau chuẩn hóa như hàm `normalize_english` dùng trong bộ này. Điểm bằng 1 khi khớp và hệ không giữ ngỏ. Loại 5 chấm cờ `abstain`. Căn cứ báo tỷ lệ giao giữa tập mã lượt đã chọn và tập chuẩn, chỉ tính loại 1–4 có tập chuẩn không rỗng. Khi ước lượng độ bất định dùng hội thoại làm cụm.
- **AVeriTeC.** Mỗi mệnh đề đạt 1 nếu trùng nhãn công bố. Phần chấm chứng cứ gốc để trống có lý do. Không thay bằng điểm giống chuỗi.
- **FLEURS.** Chuẩn hóa hai chuỗi bằng Unicode NFC, viết thường, bỏ ký tự nhóm dấu câu Unicode và gộp khoảng trắng. Giữ dấu thanh và một ký tự tại mỗi ranh giới từ. CER gộp bằng tổng số thao tác Levenshtein chia tổng ký tự tham chiếu. Điểm từng mục dùng độ dài tham chiếu của mục đó. Thiếu đầu ra tương ứng xóa toàn bộ ký tự chuẩn. CER có thể vượt 1.
- **DocVQA.** Viết thường, giữ khoảng trắng, lấy Levenshtein chia độ dài lớn hơn của dự đoán và tham chiếu. Với khoảng cách chuẩn hóa nhỏ hơn 0,5, điểm là 1 trừ khoảng cách. Nếu bằng hoặc lớn hơn 0,5 thì bằng 0. Lấy điểm lớn nhất trong các đáp án hợp lệ, sau đó lấy trung bình mẫu. Công thức đã đối chiếu tài liệu công bố, chưa đối chiếu máy chủ RRC hay quy tắc loại câu test của họ.

**Mẫu và lỗi.** Chuẩn chính là toàn bộ tập đã khai báo cho từng điều kiện. Nếu dùng mẫu con, lưu trước số lượng, seed, mã mục, băm mẫu và mục đích. Mẫu con cho kết luận theo mẫu, tách khỏi điểm toàn tập. Với cặp HotpotQA, cùng seed và cỡ mẫu tạo cùng danh sách câu. Hai điều kiện không tạo thêm số quan sát độc lập. Bộ chạy khóa điều kiện, chế độ giao dữ liệu, hạn giờ và xuất số lượng từng trạng thái. Lỗi, thiếu, quá hạn và sai lược đồ ở trong mẫu số của các chỉ số áp dụng, nhận 0 cho chỉ số càng cao càng tốt và theo quy tắc xóa của CER. Chính sách loại mục chỉ áp dụng với mẫu số đã nêu trong công thức. Trùng mã dự đoán do bộ chạy bác. Chỉ số chưa đo biểu diễn bằng `null` kèm lý do. Đầu ra câu trả lời của DocVQA loại chuỗi rỗng. Kết quả chữ của DocVQA, FLEURS và LongMemEval tối đa 4.096 ký tự theo lược đồ đầu ra. Không có điểm tổng, ngưỡng nghiệm thu hoặc số liệu Core.

## Lịch sử LongMemEval

Giao thức `2` sửa trọng số nDCG-any của S/M theo mã tác giả. Với một phiên đúng ở hạng hai, điểm là `1`. Với hai phiên đúng ở hạng hai và ba, điểm là `(1 + 1/log2(3)) / 2 ≈ 0,81546` tại cả hai ngưỡng. Kết quả cũ mang mã `longmemeval-session-rank/1` dùng trọng số khác và thuộc lịch sử riêng. Bộ chạy dùng phiên bản module và định danh bộ chấm để tách điều kiện. Điều kiện Oracle đi cùng phiên bản module mới và giữ định danh QA `longmemeval-oracle-qa/1`.

## Bảng băm và tái lập

- [data-lock.v1.json](data-lock.v1.json) khóa SHA‑256 và kích thước 22 tệp theo đường dẫn tương đối với `.local/evaluation/`, gồm dữ liệu gốc, bản chuyển đổi HotpotQA, bộ chấm HotpotQA và giấy phép mã của bộ chấm. Lấy từ kiểm băm toàn phần trên các tệp đã nhận, đối chiếu bảng kê nguồn cục bộ. Băm DocVQA đối chiếu gói người dùng cung cấp. Hai Parquet HotpotQA là bản Hub, bản chuyển đổi JSON dùng đúng giá trị tương ứng, đã so từng bản ghi của cả hai tập với Parquet nhưng chưa xác nhận đồng nhất từng byte với tệp JSON của CMU.
- Phạm vi dữ liệu hiện tại là Evaluation cục bộ theo các giấy phép và điều khoản đã ghi ở danh mục `.local/evaluation/`. Ngoài FEVER, LongMemEval và LoCoMo, đợt #9882 dùng ba bộ công khai có sẵn, gồm cả dữ liệu tổng hợp theo [danh mục](../../../docs/evaluation/datasets.md). AVeriTeC và LoCoMo giới hạn phi thương mại. Quyền gửi ra dịch vụ bên ngoài và giám khảo ngoài là bước duyệt riêng. Dữ liệu và vùng đệm ở ngoài Git.
- Bộ đọc dựng payload bằng danh sách trường cho phép. Mã phiên gốc, cờ đáp án, transcript, câu hỏi phụ, tên tệp media và đường dẫn nguồn không nằm trong payload hệ nhận. Tài liệu chuẩn chỉ cấp ở bước chấm qua `references()`. Với nguồn gộp đề và đáp án, bộ đọc có thể phải phân tích bản ghi gốc trong lúc dựng đề và chỉ xuất cột công khai. Việc này không cách ly một tiến trình vốn được cấp quyền đọc kho dữ liệu. Hệ bị đo chỉ nên nhận giao diện Bộ chạy khi thực hiện phép đo chính thức.
- FLEURS chỉ giải mã cột âm thanh lúc dựng mục và đọc cột transcript lúc gọi `references()`. Ảnh và tiếng được đọc theo luồng, tạm lưu các mục được chọn dưới `ctx.cache`, xác minh băm khi giao byte rồi dọn vùng tạm. LongMemEval đọc tuần tự từng đối tượng và tạm lưu các payload đã lọc để phục vụ đúng thứ tự mẫu. Không lưu lại gói tài liệu chuyển đổi có đáp án.
- Khi thay nguồn, cách chuẩn hóa, mẫu số, trường cấp cho hệ hoặc cách xử lý lỗi, tăng phiên bản điều kiện hoặc module phù hợp. Ghi lý do, giữ giao thức cũ và báo kết quả theo giao thức đã chạy. Không đổi sau khi thấy điểm để chọn kết quả tốt hơn.

Kiểm kỹ thuật từ gốc dự án.

```bash
evaluation/suite/.pixi/envs/default/bin/python -B -m evaluation.suite list
evaluation/suite/.pixi/envs/default/bin/python -B -m evaluation.suite verify --full
evaluation/suite/.pixi/envs/default/bin/python -B -m unittest -v \
  evaluation.suite.benchmarks.test_protocol evaluation.suite.audit.test_benchmarks
```

Lượt ban đầu đã đọc kỹ thuật dữ liệu thật ở cả 11 điều kiện cũ và xác minh byte đính kèm của các mục đọc. Bộ chạy chuẩn bị rồi ghi nhận đầu ra thiếu đúng cách ở 11 điều kiện dùng mẫu kỹ thuật tối thiểu. Các kiểm tra này không gọi mô hình hay Core. Kiểm độc lập so cả điểm HotpotQA kết hợp với mã gốc trên ba mục kỹ thuật. Không thay điều kiện của benchmark bằng dữ liệu kiểm kỹ thuật.
