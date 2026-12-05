# Phương án kỹ thuật cho EXP-005

Bí danh: EXP-005, suy luận nguy cơ, LLM cục bộ, Qwen3, Sailor2, GGUF, JSON, baseline theo số lượt

Rà soát lần cuối ngày 2026-12-06.

**Đề xuất cho phép thử.** Dùng Qwen3-4B Q4_K_M ở chế độ non-thinking làm nhánh LLM một lượt, cùng hai đối chứng đơn giản theo số lượt và theo từ khóa. Kiểm JSON, định danh căn cứ và mức hỗ trợ của căn cứ thành ba bước riêng. Chốt checkpoint, mẫu prompt, quy tắc và ngưỡng trên tập phát triển trước khi mở tập chấm. Phép tiền kiểm dùng văn bản tiếng Việt hư cấu, phạm vi [D11](../../decisions.md#d11-research-lead-tự-phân-công-và-quyết-việc-vận-hành-thực-nghiệm-tiếp-theo-theo-cùng-giới-hạn-của-d9).

## Ba ứng viên CPU

| Ứng viên | Giấy phép trọng số | Tệp và kích thước | Bằng chứng công bố về tiếng Việt và suy luận |
|---|---|---|---|
| **Qwen3-4B** | Apache-2.0 | 4,0 tỷ tham số, GGUF Q4_K_M do Qwen phát hành, 2,50 GB | Bảng 33 Qwen3 non-thinking, tiếng Việt, MLogiQA 48,8 và INCLUDE 65,5. Có tiền kiểm CPU dưới đây. |
| **Qwen3-1.7B** | Apache-2.0 | 1,7 tỷ tham số, GGUF Q4_K_M do Unsloth phát hành, 1,11 GB | Cùng bảng và chế độ với 4B, MLogiQA 36,2 và INCLUDE 60,0. Có tiền kiểm CPU dưới đây. |
| **Sailor2-1B-Chat** | Apache-2.0 | Xấp xỉ 1 tỷ tham số, Safetensors 1,98 GB. Có thể dùng Transformers CPU với tokenizer đi kèm. | Sailor2 hỗ trợ tiếng Việt. Bản **base** đạt XCOPA 68,0 và Belebele 36,78 bằng tiếng Việt. Chưa có số riêng của bản Chat 1B trong hai bảng SEA-WildBench chính và chưa đo CPU tại đây. |

MLogiQA đo suy luận logic và INCLUDE đo kiến thức đa ngôn ngữ. Các benchmark khác nhiệm vụ và checkpoint công bố khác tệp lượng tử hóa đo ở đây. Cỡ GB là theo byte thập phân, còn RSS tính theo GiB. [Model card, báo cáo gốc, revision, SHA-256 và giấy phép](../../sources/exp005-local-language-models.md)

## Tiền kiểm CPU cô lập mạng

**Cấu hình ngày 2026-12-06.** WSL2 x86-64, Intel Core Ultra 7 165H với 16 luồng logic và giới hạn cgroup 16.042.921.984 byte (14,94 GiB). Dùng llama.cpp `c7b7db04456da9839ebd81ecde6f488c5fe41cbc` biên dịch Release bằng GCC 15.2.0, CPU native/OpenMP và `LLAMA_CURL=OFF`. Một tiến trình mỗi mô hình, 4 luồng suy luận và 4 luồng xử lý prompt, không GPU, context 2.048 token và batch/microbatch 512. Lệnh đặt `-np 1`, bản dựng tự cấu hình bốn vị trí trên KV cache chung. Mỗi thời điểm chỉ gửi một yêu cầu. Mỗi lần gọi có nhiệt độ 0, seed 513, tối đa 96 token sinh, template GGUF với `enable_thinking=false`, không dịch cửa sổ ngữ cảnh và `cache_prompt=false`.

**Ca và cách đo.** Ba hội thoại viết tay về một bên nhận mâu thuẫn, một bên nhận hợp lệ có câu chữ tương tự, và một lịch hẹn có bản cập nhật. Mỗi hội thoại có ba tiền tố với 2, 3 và 4 bản ghi, cùng bản dài có 14 bản ghi trung tính chèn thêm. Trên mỗi mô hình, bỏ một lượt làm nóng, rồi đo 12 lượt chỉ yêu cầu JSON bằng lời và 12 lượt dùng cùng prompt có thêm ràng buộc schema tại bộ sinh. Chạy tuần tự. Tính thời gian tường từ gửi đến nhận hết phản hồi trên loopback, nạp tính từ khởi động tiến trình đến lúc health báo sẵn sàng, và RSS đỉnh từ `VmHWM` của tiến trình llama-server. Không ép xóa cache đĩa hay dành riêng máy cho phép đo.

Cả hai tiến trình chỉ lắng nghe trên `127.0.0.1` trong namespace mạng riêng có duy nhất loopback. Lệnh gọi cục bộ bên dưới tái lập tiền kiểm với trọng số và bộ chạy đã có sẵn. Việc tải trọng số và mã nguồn công khai thực hiện riêng trước lúc chạy.

```sh
unshare --user --map-root-user --net -- sh -c 'set -eu
  ip link set lo up
  exec python3 -B .local/exp005-probe/measure_cpu.py "$1"
' probe Qwen3-4B-Q4_K_M.gguf
```

Thay đối số cuối bằng `Qwen3-1.7B-Q4_K_M.gguf` để chạy mô hình nhỏ. Giữ đầu ra lần đo trước khi chạy lại, vì helper mở log theo chế độ tạo mới. `.local/exp005-probe/` chứa helper đo, dữ liệu hư cấu, JSON kết quả từng lượt, log, cấu hình build và `SHA256SUMS`, đều ngoài Git. SHA-256 tarball llama.cpp là `c5f9dccc7a5cf27c1b16e5d1ffdf4c30adfbc9d6a1e51bcfc2ad95c04c264460`. CMake ghi nhầm mã commit của repo bao ngoài vào chuỗi phiên bản khi build từ tarball. Vì vậy định danh nguồn bằng URL commit và SHA-256 của tarball, định danh bản chạy bằng SHA-256 binary trong manifest. [Nguồn build MIT và hai GGUF](../../sources/exp005-local-language-models.md)

| Mô hình | Nạp đến sẵn sàng | RSS đỉnh | Chỉ yêu cầu bằng prompt, p50 và khoảng | Ràng buộc schema, p50 và khoảng | p50 có schema, ngắn / dài |
|---|---:|---:|---:|---:|---:|
| Qwen3-4B | 1,75 s | 4,47 GiB | 8,08 s [7,25–16,93] | 7,96 s [7,17–17,75] | 7,67 s / 17,22 s |
| Qwen3-1.7B | 0,85 s | 2,16 GiB | 3,23 s [2,77–7,50] | 3,24 s [2,79–7,35] | 3,16 s / 6,95 s |

| Mô hình và chế độ | JSON đọc được | Đúng ba trường, kiểu và giới hạn mảng | Đúng schema và mọi mã đều có trong tiền tố |
|---|---:|---:|---:|
| 4B, chỉ prompt | 12/12 | 9/12 | 9/12 |
| 4B, có schema | 12/12 | 12/12 | 12/12 |
| 1.7B, chỉ prompt | 12/12 | 8/12 | 3/12 |
| 1.7B, có schema | 12/12 | 12/12 | 7/12 |

Đã đối chiếu 48/48 bản ghi đo bằng khóa mô hình × hội thoại × tiền tố × chế độ. Các khóa đều duy nhất và không thiếu bản đo. `cache_n` bằng 0 ở cả 48 lượt, mọi lượt kết thúc trước trần 96 token. Tiền tố ngắn có 205–275 token và tiền tố dài có 530–544 token, tính cả prompt và template. Với schema, 4B sinh 23–38 token và 1.7B sinh 23–36. Hai mức độ dài là chủ ý của phép đo. Cỡ mẫu nhỏ và các tiền tố cùng hội thoại phụ thuộc nhau, nên chỉ dùng số này cho dự toán và kiểm đường chạy.

**Vấn đề thấy được.** Ở chế độ chỉ prompt, 4B có hai lượt dùng số thay cho chuỗi ID và một lượt đưa quá hai mục. Bốn lỗi schema của 1.7B đều do mảng vượt hai mục. Ở 1.7B có schema, mô hình vẫn có lúc trích mã bên nhận `C4` thay cho ID bản ghi và gán `review` cho 12/12 tiền tố, kể cả ca đã xác nhận hợp lệ. 4B có schema trả `review` một lần, `clear` một lần và `insufficient` 10 lần. Ở ca xác nhận hợp lệ cuối B, 4B đưa bản ghi phản bác nguy cơ vào trường `support`. ID tồn tại vẫn có thể bị gán sai vai trò. Đây là lý do chọn 4B để thử trước và đo từng loại lỗi trên tập độc lập. Chất lượng suy luận, độ trễ vận hành và giới hạn context trên hội thoại dài hơn vẫn cần đo.

## Đối chứng và cách chấm cho phép thử

1. **Số lượt đã quan sát.** Dùng số lượt ở tiền tố làm điểm xếp hạng, chốt chiều và ngưỡng trên tập phát triển. Đối chứng này đo tín hiệu vô tình có trong vị trí hoặc độ dài. PreScam từng cho thấy số lượt thắng các LLM zero-shot ở tác vụ cuối cuộc, với thứ hạng khác ở bài toán cảnh báo sớm. [Nguồn PreScam](../../sources/prescam-2026.md)
2. **Từ khóa có thể kiểm.** Chuẩn hóa NFC và chữ hoa/thường, giữ dấu và ranh giới từ. Cho điểm theo số nhóm tín hiệu trong tiền tố, chẳng hạn yêu cầu chuyển tiền, đổi bên nhận, thúc giục và xác nhận độc lập có thể giảm điểm. Giới hạn mỗi nhóm được tính một lần, ghi mã các lượt kích hoạt, cố định danh sách, trọng số, ngưỡng và quy tắc hòa điểm trên tập phát triển. So thêm một quy tắc khớp khác bên nhận theo định danh nếu đầu vào của mọi nhánh đều cung cấp trường này. Giữ kết quả quy tắc quan hệ riêng để đo liệu LLM có lợi ở ca cần nối nhiều quan sát.
3. **LLM một lượt, có trích căn cứ.** Mỗi lần gọi nhận cùng tiền tố và tập quan sát được phép tại mốc đó. Trả trạng thái `review`, `clear` hoặc `insufficient` và ID hỗ trợ, phản bác. Có thể giới hạn trường căn cứ theo tập ID hữu hiệu tại mốc bằng enum hoặc kiểm cứng sau sinh. Ghi riêng lỗi JSON, ID ngoài tiền tố, sai phiên bản, thiếu phản chứng và suy luận sai dù có đủ căn cứ. Đầu ra sai cấu trúc hoặc không có căn cứ cần giữ trong mẫu số, ghi riêng trường hợp hoãn kết luận. Tách việc ID tồn tại khỏi việc nội dung thực sự hỗ trợ kết luận. Mỗi ID thử nghiệm có thể ánh xạ về sự kiện, phiên bản và quyền gốc ở phía bộ chạy.

Chọn mốc đủ căn cứ và thời hạn cảnh báo trước khi đọc đầu ra. Cùng cửa sổ, nhãn, quan sát, mẫu số và mục tiêu cảnh báo sai cho mọi nhánh. So cảnh báo đúng hạn có căn cứ, FPR trên ca bình thường khó, thời gian cảnh báo đầu tiên, mức chấp nhận đúng từ đầu tới cuối và tỷ lệ hoãn. Nếu muốn so tại nhiều mức cảnh báo sai, định nghĩa thang điểm hoặc các mức quyết định và khóa trước cách chọn ngưỡng. Chỉ thực hiện phép hiệu chỉnh nếu đã định nghĩa biến cố tại mốc và có tập hiệu chỉnh riêng. Trạng thái ba mức của tiền kiểm là nhãn quyết định. [Hiệu chỉnh độ tin cậy](confidence-calibration.md) · [Đo theo thời điểm](../evaluation/temporal-evaluation.md)

Để giữ lần đánh giá độc lập, dựng tiền tố từ các sự kiện đã khả dụng và còn quyền tại mốc. ID nguồn trỏ tới bản ghi sự kiện thực sự dùng. Lần gọi mới không nhận nhãn, lời giải thích, tóm tắt từ đánh giá cũ hoặc log cảnh báo. Phần so với cảnh báo cũ chạy sau khi đã có đánh giá mới. Có thể kiểm bằng một cặp cùng quan sát, đổi lịch sử cũ và đối chiếu byte prompt cùng danh sách căn cứ hữu hiệu. EXP-004 đã kiểm ba đường trên nguyên mẫu vòng hở. Kết quả đó phụ thuộc sổ nguồn gốc đầy đủ và chưa kiểm trường hợp kết luận cũ được ghi thành gốc quan sát. [HYP-005 và giới hạn](../fact-vs-interpretation/README.md#hyp-005--giữ-nguyên-đầu-vào-được-phép-và-thay-kết-luận-cũ-không-làm-đổi-biểu-diễn-dùng-chung-hoặc-tập-căn-cứ-cho-đánh-giá-độc-lập)

## Dự toán cho 100–300 hội thoại

**Ước lượng cho một mô hình 4B, một tiến trình, một lần sinh có schema mỗi tiền tố.** Dùng xấp xỉ 8 giây cho tiền tố ngắn và 17 giây cho tiền tố dài cỡ đã đo. Tổng thời gian suy luận là tổng số tiền tố mỗi hội thoại nhân thời gian theo nhóm độ dài, rồi nhân số hội thoại. Tính lại khi có phân bố độ dài thật của tập hư cấu, vì thay đổi token đầu vào hoặc giới hạn sinh đều ảnh hưởng chi phí.

| Lịch đánh giá lại | Giả định mỗi hội thoại | 100 hội thoại | 300 hội thoại |
|---|---|---:|---:|
| Ba mốc chốt trước | 2 ngắn, 1 dài, 33 giây | 55 phút | 2 giờ 45 phút |
| Tám tiền tố | 6 ngắn, 2 dài, 82 giây | 2 giờ 17 phút | 6 giờ 50 phút |
| Mười hai tiền tố | 9 ngắn, 3 dài, 123 giây | 3 giờ 25 phút | 10 giờ 15 phút |

Các số là chi phí suy luận tuần tự, chưa gồm làm nhãn, đọc tay, chạy mô hình thứ hai hay chạy lại. Nếu cả tám tiền tố đều dài, 300 hội thoại cần khoảng 11 giờ 20 phút theo giả định trên. Chừa thêm khoảng 20% cho dao động máy và xuất vết. Dự trù đĩa khoảng 4 GiB nếu giữ hai tệp GGUF và bộ chạy như tiền kiểm. Cần đo lại một lô phát triển trước khi khóa kế hoạch để phát hiện đoạn vượt context và tải kéo dài.

Nếu ngân sách hẹp, ưu tiên **100 hội thoại với cả tám tiền tố** để giữ độ phân giải thời gian. Nếu cần đủ 300 hội thoại, có thể chốt ba mốc theo vị trí hoặc loại sự kiện có thể quan sát, cùng một lịch cho mọi nhánh và độc lập với nhãn. Khi đó báo cảnh báo sớm theo các mốc đã lấy, ghi nhận độ trễ chỉ biết trong khoảng giữa hai mốc. Giữ tập ẩn theo họ và các ca âm khó khi thu hẹp. Dùng 1.7B như đối chứng tốc độ tùy ngân sách sau khi đã khóa phạm vi, vì đặc tính đầu ra của 1.7B khác 4B.

## Giảm rủi ro kết quả định sẵn

- **Tách trùng kịch bản và quen cơ chế.** Viết ca mới sau khi ghim checkpoint, tránh sao lại ví dụ và tập công khai. Cách này giảm khả năng trùng nguyên văn, còn cơ chế hoặc kiểu diễn đạt thường gặp có thể đã xuất hiện trong dữ liệu huấn luyện. Chỉ gọi họ “giữ lại” đối với dữ liệu, prompt, quy tắc và tri thức mà nhóm kiểm soát. [Nghiên cứu về nhiễm tập thử](../../sources/exp005-local-language-models.md#công-cụ-và-nguy-cơ-nhiễm-tập-thử)
- **Tách theo cơ chế, mẫu sinh và nguồn.** Giữ các ca cùng họ, bản diễn đạt lại, cặp phản thực và gần trùng ở cùng phía phép chia. Chốt họ giữ lại và nhãn trước lượt chấm, để người phát triển chỉ xem tập phát triển. Cân bằng dấu vết của người hoặc bộ sinh, độ dài, cách viết, vị trí mốc đủ căn cứ và lớp dương/âm. Dùng nguồn viết độc lập cho một lát nếu đủ mẫu. [Giao thức Q-006](held-out-scam-families.md#thiết-kế-tập-thử-q-006)
- **Giữ bề mặt, đổi căn cứ.** Cho ca dương và ca lành tính chia sẻ từ ngữ và độ dài. Thay xác nhận có kiểm chứng, quan hệ giữa các mã hoặc mốc bản sửa để kỳ vọng đổi, rồi đảo tên, trật tự và cách diễn đạt khi kỳ vọng cần giữ. Chấm riêng các cặp cần đổi kết luận, ca thiếu dữ liệu, ca phản chứng đến muộn và ca bình thường giống bề mặt. So với đối chứng theo số lượt và từ khóa để phát hiện khi một tín hiệu đơn giản có thể giải thích kết quả.
- **Báo sai theo lớp và nhóm.** Báo phần lợi so với đối chứng trên ca giữ lại, gánh nặng cảnh báo sai và tỷ lệ hoãn trên ca khó. Xem chất lượng căn cứ theo mốc thay vì tên họ mà mô hình tự đặt. Tính bất định theo hội thoại hoặc họ, vì các tiền tố cùng hội thoại phụ thuộc nhau. Chưa kiểm phân phối thật, họ thực sự vắng khỏi tiền huấn luyện, FPR trên dữ liệu có đại diện, hiệu chỉnh xác suất hay hiệu quả cảnh báo vòng kín.
