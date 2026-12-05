# Phương án kỹ thuật cho EXP-002

**Đề xuất cho phép thử.** Dùng `intfloat/multilingual-e5-small` bản ONNX FP32 làm bộ mã hóa văn bản duy nhất ở cả nhánh vector và nhánh kết hợp. Đối chứng có kiểu ưu tiên đối chiếu khóa theo vai trò và truy xuất từ vựng khi thiếu khóa. Ba nhánh xếp hạng cùng tập căn cứ quan sát được và chuyển tối đa cùng số ứng viên đến một bộ xác minh. Bản tiền kiểm E5 chạy ngoại tuyến trên CPU đạt đỉnh RSS 1,14 GiB với 8 câu hư cấu. Mục tiêu của EXP-002 là đo [HYP-002](README.md#hyp-002--dữ-kiện-có-kiểu-kết-hợp-vector-có-thể-cải-thiện-truy-xuất-căn-cứ) trên nguyên mẫu hẹp theo [D11](../../decisions.md#d11-research-lead-tự-phân-công-và-quyết-việc-vận-hành-thực-nghiệm-tiếp-theo-theo-cùng-giới-hạn-của-d9).

Bí danh: EXP-002, HYP-002, embedding tiếng Việt, embedding tieng Viet, truy xuất lai, truy xuat lai, ngân sách ứng viên, ngan sach ung vien, hiệu lực căn cứ, hieu luc can cu

Rà soát lần cuối: 2026-12-05

## So sánh mô hình CPU

**Dữ kiện.** Bảng dùng checkpoint công khai, giấy phép của trọng số và kích thước một tệp trọng số FP32. Cột VN-MTEB lấy điểm truy xuất trong Bảng 3 trên 15 bộ tiếng Việt chủ yếu được dịch từ MTEB. Số đó mô tả kết quả trên bộ công bố, chưa đo hội thoại lừa đảo, chữ đọc từ ảnh, định danh thanh toán hay hiệu lực theo thời gian. [Model card và kết quả công bố](../../sources/exp002-embedding-models.md)

| Mô hình | Giấy phép trọng số | Kích thước và cấu hình | Căn cứ tiếng Việt | Chạy CPU cục bộ |
|---|---|---|---|---|
| `intfloat/multilingual-e5-small` | MIT | 118 triệu tham số, 384 chiều, 512 token. ONNX FP32 470,3 MB, tokenizer 17,1 MB. | 34,12 trên VN-MTEB. Báo cáo gốc nêu huấn luyện và truy xuất đa ngôn ngữ. | Pixi `conda-forge` hoặc pip với `onnxruntime`, `tokenizers` và `numpy`. Đã chạy bằng CPU, 4 luồng, RSS đỉnh 1,14 GiB. |
| `bkai-foundation-models/vietnamese-bi-encoder` | Apache-2.0 | 135 triệu tham số, 768 chiều, 256 token. Safetensors FP32 540,0 MB. | 25,37 trên VN-MTEB. Tác giả huấn luyện trên PhoBERT với dữ liệu hỏi đáp và truy xuất tiếng Việt. | pip với wheel PyTorch CPU và `sentence-transformers`, cộng bộ tách từ tiếng Việt cục bộ. Dự trù kiểm trong 2–4 GiB RAM cho một tiến trình, batch ngắn. |
| `BAAI/bge-m3` | MIT | 568 triệu tham số, 1.024 chiều, tối đa 8.192 token. Trọng số PyTorch FP32 2,27 GB. | 39,84 trên VN-MTEB. Có đánh giá bổ sung trên tài liệu tiếng Việt nhiều miền trong ViRE. | pip với wheel PyTorch CPU và `FlagEmbedding`. Chỉ dùng dense, FP32, giới hạn đoạn và batch như các phương án còn lại. Dự trù kiểm trong 5–9 GiB RAM với batch ngắn, kể cả khi nạp trọng số. |

**Suy luận.** Các dải RAM cho BKAI và BGE-M3 là dự trù từ dung lượng trọng số, chi phí nạp và thư viện, với độ tin cậy thấp. Cả hai nằm trong dung lượng hiện có nếu chạy riêng và giới hạn độ dài, nhưng chưa đo tốc độ hay RSS trên máy này. BKAI rộng hơn E5 Small và cần bước tách từ đồng nhất cho truy vấn và căn cứ. BGE-M3 có 24 tầng và chiều ẩn 1.024, so với 12 tầng và chiều ẩn 384 của E5 Small. Dự kiến cần nhiều tính toán CPU hơn trên đoạn cùng độ dài. [Cấu hình và hướng dẫn cài](../../sources/exp002-embedding-models.md)

**Đề xuất, tin cậy trung bình.** E5 Small đủ làm đối chứng vector có bằng chứng công bố cho tiếng Việt. Bản FP32 ghim được tokenizer và trọng số, chạy được trên máy này và tránh thêm biến lượng tử hóa. BGE-M3 là phương án kiểm độ nhạy cho kết luận nếu có một lượt thử riêng đã chốt trước và còn ngân sách. BKAI có giá trị khi cần kiểm riêng tác động của phân đoạn tiếng Việt. Mọi phương án đều có lộ trình lấy trọng số công khai và cài gói CPU một lần, rồi suy luận bằng đường dẫn cục bộ, không cần tài khoản hoặc khóa. Phép tiền kiểm dưới đây xác nhận lộ trình đó cho E5 Small. [Nguồn và giấy phép](../../sources/exp002-embedding-models.md)

## Tiền kiểm cục bộ

**Đã đo ngày 2026-12-05.** WSL2 Linux x86-64, Intel Core Ultra 7 165H, 16 luồng logic, khoảng 19 GiB RAM hệ thống và giới hạn RAM cgroup của các agent khoảng 14,94 GiB. Phân vùng còn khoảng 466 GiB lúc kiểm. Dùng ONNX Runtime `CPUExecutionProvider` với 4 luồng nội toán tử, 1 luồng liên toán tử. Môi trường Pixi `conda-forge` CPU đã giải ra Python 3.12.16, ONNX Runtime 1.32.0, Tokenizers 0.23.3 và NumPy 2.5.5.

| Phép đo | Kết quả |
|---|---:|
| Nạp tokenizer và tạo phiên ONNX, với tệp đã có sẵn trên máy | 1,11 giây |
| Một truy vấn, 23 token | 4,80 ms p50 |
| Batch 8, đệm tới 23 token | 31,05 ms p50, khoảng 258 văn bản/giây |
| Batch 8, đệm tới 135 token | 179,35 ms p50, khoảng 45 văn bản/giây |
| RSS đỉnh của toàn tiến trình | 1.195.032 KiB, khoảng 1,14 GiB |
| Trọng số và tokenizer | 487.351.240 byte, khoảng 465 MiB |
| Môi trường Pixi và mô hình trong thư mục tiền kiểm | Khoảng 863 MiB theo `du -sm`, ngoài cache dùng chung |

Dùng tám câu tự viết, hai lượt làm nóng và 12 lượt đo mỗi cấu hình. Nhóm dài thêm câu đệm hư cấu vào chính các văn bản đó. Mỗi lượt gồm tokenizer, suy luận, lấy trung bình token có attention mask và chuẩn hóa L2 FP32. Mọi batch trả đúng 384 chiều, toàn bộ giá trị hữu hạn và chuẩn vector bằng 1 trong dung sai số học. Phép đo dùng `unshare --user --map-root-user --net` để cô lập mạng lúc chạy. Các số trên lấy từ lần đo FP32 cuối. Một lượt tiền kiểm trước đó cho cùng bậc độ lớn. Chưa đo tải dài, nhiều tiến trình, đọc từ đĩa chưa có cache hoặc chất lượng xếp hạng.

**Có thể lặp lại trên máy này.** `.local/exp002-probe/` chứa manifest và lock Pixi, tokenizer, trọng số và script tiền kiểm. Script này nằm ngoài Git. Model lấy ở revision `8d923955b027282ba975c0a4c825486c9ca4c490`. SHA-256 của `model.onnx` là `ca456c06b3a9505ddfd9131408916dd79290368331e7d76bb621f1cba6bc8665`, khớp tệp công bố. SHA-256 của `tokenizer.json` đã tải là `0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39`. Có thể tạo môi trường Pixi riêng với `python=3.12.*`, `onnxruntime`, `tokenizers` và `numpy` từ `conda-forge`. Nếu dùng pip, tạo venv thích hợp và cài các gói CPU cùng phiên bản. [Checkpoint và hướng dẫn](../../sources/exp002-embedding-models.md#multilingual-e5-small)

```sh
TOKENIZERS_PARALLELISM=false OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 \
  unshare --user --map-root-user --net -- \
  .local/exp002-probe/.pixi/envs/default/bin/python -B .local/exp002-probe/measure_cpu.py
```

## Biểu diễn tối thiểu và ngân sách truy xuất

**Đề xuất.** Đơn vị mà cả ba nhánh trả về là một đoạn căn cứ trong một phiên bản hiện vật. Mỗi dòng dữ kiện ghi bốn nhóm trường. Giữ nhiều dòng cho một đoạn có nhiều vai trò.

| Nhóm | Trường tối thiểu |
|---|---|
| Điều được quan sát | Chủ thể trong phạm vi ca, tên trường, kiểu và vai trò. Chẳng hạn `payment_recipient` và `document_issuer` là hai vai trò khác nhau. |
| Giá trị | Dạng gốc và dạng chuẩn hóa theo kiểu, kèm trạng thái đọc được hoặc chưa rõ. Với mã bên nhận, giữ phạm vi phát hành, số 0 đầu và phân biệt chữ O với số 0. Với số tiền, giữ đơn vị và dùng số nguyên ở đơn vị nhỏ nhất. |
| Nguồn | Mã hiện vật, mã phiên bản, vị trí trong đoạn, dấu hiệu cùng nguồn gốc. Liên kết về đoạn có thể đọc lại được. |
| Thời gian | Khoảng hiệu lực tại nguồn `[từ, đến)` nếu biết. Ghi riêng lúc nhận phiên bản và lúc biết việc sửa, thay thế, xóa hoặc hết hiệu lực. Chấm theo tiền tố có thể quan sát tại tick truy vấn. |

Thử với tài liệu tổng hợp dạng văn bản và bản chép mô phỏng của hiện vật khác. Cả ba nhánh thấy cùng văn bản và siêu dữ liệu được phép. Trích khóa có kiểu bằng quy tắc cố định cho trường mà dữ kiện nhận được thể hiện. Nếu muốn dùng giá trị đã chuẩn hóa sẵn để cô lập lỗi truy xuất, ghi thành lát riêng. Cùng một đầu vào hư cấu phải tạo được mọi giá trị mà baseline sử dụng ở phép đo chính. Ảnh, âm thanh và sai số OCR/ASR cần phép kiểm riêng.

| Nhánh | Xếp hạng trên cùng tập căn cứ với phiên bản đã quan sát |
|---|---|
| Có kiểu | Ưu tiên khớp chính xác tổ hợp kiểu, vai trò, phạm vi và giá trị. Khi tín hiệu khóa thiếu hoặc danh sách khớp quá ngắn, bổ sung bằng xếp hạng từ vựng như BM25 trên cùng văn bản. Chốt cách xử lý trùng khóa trên tập phát triển. |
| Vector | Tính cosine chính xác trên vector đã chuẩn hóa từ E5 Small, thêm `query: ` và `passage: ` theo hướng dẫn kể cả với tiếng Việt. Ghép điểm với mã phiên bản để lấy đoạn gốc. |
| Kết hợp | Dùng đúng hai bảng xếp hạng đơn, hợp nhất theo thứ hạng với cùng một quy tắc cố định, chẳng hạn RRF với hằng số 60 và trọng số bằng nhau. Khử trùng theo mã đoạn và phiên bản trước khi áp hạn mức. [Công thức RRF](https://cormack.uwaterloo.ca/cormack/cormacksigir09-rrf.pdf) |

Chốt `K` giống nhau cho số đoạn **duy nhất** đưa đi xác minh, chẳng hạn `K=5` chính và `K=1,3,10` để kiểm độ nhạy nếu kích thước tập cho phép. Tập đủ điều kiện tại mỗi tick nên lớn hơn `K` và có nhiều đoạn nhiễu hợp lý. Cả ba dùng chung quyền truy cập, phạm vi, đoạn hóa và trạng thái hiệu lực **đã biết**. Nếu dùng tiền lọc để tránh quét toàn bộ, chốt cùng một tập tối đa `M` cho ba nhánh bằng thông tin độc lập với nhãn. Đếm riêng số mục đã chấm điểm hay tra khóa, giao nhau của hai bảng, độ trễ, RSS và dung lượng chỉ mục. Cùng `K` giới hạn chi phí đọc lại, trong khi nhánh kết hợp vẫn trả chi phí xây và truy vấn cả hai chỉ mục.

Bộ xác minh dùng chung, không nhận tên nhánh, có cùng quyền đọc đoạn gốc và được phép trả chưa đủ căn cứ. Đo tìm lại căn cứ hợp lệ trước xác minh, rồi đo khớp đúng giá trị, phạm vi và vai trò hoặc gộp nhầm sau xác minh. Với ca thiếu sự kiện, ghi riêng căn cứ hết hiệu lực tại nguồn mà hệ thống chưa thể biết. Ca nhận bản thay thế hay sự kiện hết hiệu lực kiểm cả hiện tượng chỉ mục cũ còn trả kết quả sau khi hệ thống đã biết. [Biểu diễn theo vai trò](representation-dimensions.md#phép-thử-cho-hyp-002) · [Hai trục thời gian](../fact-vs-interpretation/evidence-lineage-and-feedback.md#hiệu-lực-và-phạm-vi-quan-sát)

## Thiên lệch cần chặn từ thiết kế

**Đề xuất.** Cân bằng ca chính theo hai trục độc lập là **có hay thiếu khóa đúng vai trò tại thời điểm hỏi** và **mức trùng từ cao hay thấp**. Trong mỗi nhóm, cài cả căn cứ đúng và nhiễu khó. Đổi mã bên nhận trong hai tài liệu gần giống nhau để đo lỗi gộp nhầm. Thêm cặp cùng người nhận diễn đạt khác, cặp cùng số tiền nhưng khác người nhận, tên gần giống nhưng khác phạm vi, và truy vấn không có căn cứ hợp lệ. Rải bản sửa, hết hạn, thông báo đến muộn và ca bình thường vào các nhóm. Đổi thứ tự tài liệu và vị trí đoạn đúng. Báo riêng các nhóm có đủ số ca, thay vì gộp một điểm bị chi phối bởi trục thuận lợi cho một nhánh.

Tách tập phát triển và tập chấm theo **họ ca và mẫu tài liệu**, giữ các biến thể cùng một phía. Nhóm gán nhãn chốt mã đoạn và phiên bản đúng, vai trò, mốc hiệu lực và trường hợp không có đáp án trước khi người viết truy xuất xem kết quả. Dùng chỉ thông tin quan sát được khi trích khóa, tạo truy vấn hoặc bỏ phiên bản. Giữ lịch sử hết hiệu lực và quyền đọc giống nhau giữa các nhánh. Vector và kết hợp dùng cùng checkpoint, nội dung và quy tắc đoạn hóa. Chốt cách giải hòa thứ hạng, trọng số, `K`, tiêu chí và dung sai trên tập phát triển rồi khóa lại.

**Câu hỏi đo.** Với cùng `K`, nhánh kết hợp có tăng recall căn cứ hợp lệ ở ca diễn đạt khác hoặc chưa thấy khóa so với cả hai đối chứng, đồng thời giữ độ chính xác đối chiếu của đối chứng có kiểu trong dung sai đã chốt hay không? Báo cùng số gộp nhầm trên cặp nhiễu, đề xuất sai ở ca không có đáp án, phiên bản cũ lọt vào và chi phí. Tách thất bại do không quan sát được, trích hoặc chuẩn hóa sai, truy xuất hụt, và xác minh sai. Báo chênh lệch theo cặp trên cùng truy vấn, mẫu số từng nhóm và bất định theo ca hoặc họ ca. Một chiến thắng chỉ trên cặp giống hệt ngoài một ký tự, hoặc chỉ trên cặp diễn đạt lại, có giá trị như phép kiểm một năng lực thành phần.

## Dự toán cho 50–200 ca

**Ước lượng, chưa kiểm toàn bộ.** Giả sử 8–16 đoạn căn cứ khác nhau mỗi ca, 1–2 truy vấn mỗi ca và một phiên nạp mô hình. Mã hóa 400–3.200 đoạn theo batch 8 và 50–400 truy vấn riêng. Với throughput đã đo ở 23–135 token và truy vấn ngắn, thời gian mã hóa cùng nạp phiên khoảng **3–76 giây**. Dành **tới 3 phút mỗi lượt** cho dựng tập, xếp hạng, xác minh bằng quy tắc và xuất vết. Đây là ngân sách thử ban đầu. Đo lại khi có độ dài thực tế và số phiên bản. Dùng lại vector của cùng phiên bản cho hai nhánh vector và kết hợp.

Cache 450–3.600 vector 384 chiều FP32 cần khoảng **0,7–5,3 MiB** cho phần số. Với tối đa 400 truy vấn, ba nhánh và `K≤10`, có tối đa 12.000 dòng ứng viên. Giả sử mỗi dòng tối đa 1 KiB và mỗi đoạn nguồn tối đa 2 KiB, ngân sách **50 MiB** đủ cho tập văn bản, vector nhị phân, bảng điểm và vết gọn. Tổng tải và môi trường đề nghị chừa **2 GiB đĩa**, gồm phần đệm cache cài đặt, và chừa **2 GiB RAM** cho một tiến trình thử E5 với các batch đã đo. Vector dài hơn, JSON chứa toàn bộ ma trận, OCR/ASR và chạy song song sẽ cần dự toán riêng.
