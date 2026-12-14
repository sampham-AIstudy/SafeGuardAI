# BABILong · Tìm lại căn cứ dưới ngân sách đọc

## Phạm vi và nguồn

Phép đo chẩn đoán hỏi đáp tiếng Anh có câu hỏi cho sẵn. QA1 hỏi vị trí hiện tại của người, với một sự kiện làm căn cứ. QA2 hỏi vị trí của vật, cần nối trạng thái vật với việc người mang nó di chuyển. Mỗi loại lấy toàn bộ 100 dòng đã phát hành ở các cấu hình 0k, 4k và 16k. Mốc độ dài là tên cấu hình của tác giả, còn số token Qwen sử dụng được ghi riêng. Chương trình xác minh 100/100 dòng ghép đúng ở mỗi cặp độ dài theo câu hỏi, nhãn và sự kiện bAbI đủ, cùng thứ tự. Tính theo 200 dòng truyện gốc cùng các bản ngữ cảnh dài tương ứng.

Dùng bộ [RMT-team/babilong](https://huggingface.co/datasets/RMT-team/babilong) khóa tại `ee0d588794c7ac098062ee0d247c733d62e94fe2`, giữ câu hỏi và nhãn nguyên bản. SHA-256 sáu tệp khớp [hồ sơ nguồn đã ghi](../../evaluation/audits/capability-audit-2026-11-07/release-lock.json). Tác giả ghi nguồn bAbI BSD cho sự kiện hư cấu và PG-19 Apache-2.0 cho văn chương công khai làm nền. Chỉ dùng bản phát hành công khai cục bộ, không lấy hội thoại thật hay liên hệ cá nhân, không phát hành lại tệp gốc. [Giấy phép và nguồn dữ liệu](https://github.com/booydar/babilong#license) · [Bài báo và datasheet](https://proceedings.neurips.cc/paper_files/paper/2024/hash/c0d62e70dbc659cc9bd44cbcf1cb652f-Abstract-Datasets_and_Benchmarks_Track.html)

## Phương pháp

- **Đoạn gần nhất.** Đưa 192 từ cuối của ngữ cảnh 4k hoặc 16k vào bộ đọc. Đây là đối chứng giữ thông tin mới nhất dưới ngân sách đọc hạn chế.
- **BM25 trên toàn văn.** Tách câu bằng dấu câu và khoảng trắng, truy xuất theo từ trong câu hỏi, dùng BM25 với `k1=1.2, b=0.75`, ưu tiên câu mới hơn khi bằng điểm. Chọn các câu còn vừa trần 192 từ, rồi trả về theo thứ tự gốc. Không truy vấn bằng nhãn, không lọc theo định dạng của câu bAbI. Đây là đối chứng có quyền tìm toàn văn, khác với cửa sổ gần nhất dù cả hai có cùng trần đầu vào bộ đọc.
- **Bản sạch 0k.** Cho cùng bộ đọc toàn bộ truyện gốc bAbI, đã loại nền PG-19 theo dữ liệu do tác giả phát hành. Đây là mốc chẩn đoán khi giảm nhiễu. Nó có ít từ hơn, và giữ cả những sự kiện bAbI không cần cho câu trả lời.

Cả ba dùng Qwen3-4B Q4_K_M, llama.cpp `c7b7db0`, giải mã tham lam, chỉ được trả một trong sáu địa điểm do tác giả công bố hoặc `unknown`. Chấm khớp chính xác một nhãn sau khi bỏ khoảng trắng. Đáp án giữ ngỏ, đầu ra sai khuôn và lỗi đều tính sai trong mẫu số. Giao diện nhãn chặt này tránh việc bộ chấm nhận một địa điểm chỉ vì từ đó xuất hiện trong đầu ra phủ định; không dùng để so trực tiếp với điểm công bố của BABILong. [Bộ chấm công khai lưu trong kho](../../evaluation/audits/capability-audit-2026-11-07/sources/babilong_metrics.py)

## Kết quả thực chạy

| Nhiệm vụ | Bản sạch 0k | 4k, đoạn gần nhất | 4k, BM25 | 16k, đoạn gần nhất | 16k, BM25 |
|---|---:|---:|---:|---:|---:|
| QA1, vị trí người | 80/100 | 21/100 | 61/100 | 4/100 | 64/100 |
| QA2, vị trí vật | 17/100 | 1/100 | 9/100 | 0/100 | 8/100 |

**QA1.** BM25 tăng 40 điểm phần trăm ở 4k và 60 điểm ở 16k với cùng trần đọc. So theo từng dòng, ở 4k có 47 dòng chỉ BM25 đúng và 7 dòng chỉ đoạn gần nhất đúng. Ở 16k là 62 và 2. Ở 16k, BM25 cũng chọn sai địa điểm **34/100** lần và giữ ngỏ **2/100** lần. Nhánh gần nhất chọn sai **1/100** lần và giữ ngỏ **95/100** lần. Nên theo dõi riêng việc trả lời sai dù điểm tổng tăng. Phần đầu vào thực tế của bộ đọc với hai nhánh 4k gần bằng nhau, trung bình 334 token cả lời nhắc. Nhánh BM25 cần quét toàn văn để tìm đoạn, còn đối chứng chỉ lấy phần cuối, nên mức tăng là chất lượng ở cùng trần đọc, chưa phải ở cùng chi phí truy xuất.

**QA2.** Bản sạch đúng 17/100, giữ ngỏ 44/100. Ngay cả khi bỏ nền sách và cấp toàn bộ truyện bAbI, cấu hình bộ đọc và lời nhắc hiện tại vẫn sai hoặc giữ ngỏ ở đa số câu cần nối người với vật. Kết quả BM25 8–9/100 cho thấy truy xuất từ khóa chưa đủ với bộ đọc này. Phép đo chưa tách được thiếu sự kiện, đọc sai sự kiện đã có và ảnh hưởng của lời nhắc hoặc giao diện trả lời. Muốn quy lỗi cho truy xuất đa bước cần xác lập trước một mốc đọc bản sạch tốt hơn hoặc dùng nhãn sự kiện hỗ trợ của bAbI để đo việc giữ đủ căn cứ.

Không ghi nhận lỗi gọi model hay đầu ra sai khuôn trong 1.000 yêu cầu. Đối chiếu bằng phép đếm riêng từ đầu ra thô và nhãn nguồn khớp 10/10 ô. Số đếm mô tả đúng bộ dòng đã chạy. Hai độ dài dùng lại các truyện gốc, độ khó còn phụ thuộc vị trí chen bAbI và nền PG-19. Truy xuất có câu hỏi sẵn và đọc toàn văn khác với việc Safeguard chủ động nhận biết hội thoại đang diễn tiến. Phép đo chưa đánh giá thu quyền, tiếng Việt, media, phản chứng, thời hạn can thiệp hay chất lượng cảnh báo. Việc xếp kiến trúc trí nhớ và đánh giá trên SGC-250 cần bằng chứng riêng.

Hai lượt ngày 14/12/2026 chạy đủ 1.000 yêu cầu mỗi lượt, đầu ra thô và bản tổng hợp trùng từng byte trên máy này. SHA-256 của `predictions.jsonl` là `d8200dfc635150d06ebc027315d8ffedfcf28227424eaa7be326991729d94390`; của `summary.json` là `ce1d13fbe980a638bb4ee72aa267c0bc5cb18f325bc0e51e03188e63a6eb8e41`. [Đầu ra từng yêu cầu](../../.local/babilong-retrieval/lan-1/predictions.jsonl) · [Điểm theo ô và chênh lệch theo cặp](../../.local/babilong-retrieval/lan-1/summary.json)

## Tái lập

Từ gốc kho, dùng Python 3.14.4 và GPU cục bộ RTX 1000 Ada 6 GB. Chương trình tự kiểm SHA-256 của trọng số và máy chủ llama.cpp cục bộ, yêu cầu 37/37 lớp trên GPU và lưu một dòng đầu ra cho mỗi yêu cầu. Các tệp kết quả cuối chứa nhãn, dự đoán, SHA-256 của ngữ cảnh đã chọn và số từ/token, không chứa văn bản truyện.

```sh
python3 -B -m experiments.babilong_retrieval --data .local/babilong-retrieval/data --fetch
python3 -B -m experiments.babilong_retrieval --data .local/babilong-retrieval/data --out .local/babilong-retrieval/lan-1
python3 -B -m experiments.babilong_retrieval --data .local/babilong-retrieval/data --out .local/babilong-retrieval/lan-2
cmp .local/babilong-retrieval/lan-1/predictions.jsonl .local/babilong-retrieval/lan-2/predictions.jsonl
```

Chỉ bước `--fetch` dùng mạng để tải dữ liệu công khai và không cần tài khoản. Hai lượt suy luận dùng HTTP trên loopback của máy cục bộ, không gọi dịch vụ ngoài. Dùng thư mục đầu ra mới cho từng lượt. [Chương trình](../../experiments/babilong_retrieval.py) · [Môi trường Qwen có sẵn](EXP-010-scope-link/plan.md)
