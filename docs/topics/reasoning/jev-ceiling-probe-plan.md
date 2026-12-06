# Thăm dò trần bằng Jev trên tập phát triển v2 — bản đăng ký nháp

Trạng thái: **đã chạy và đã qua Reviewer** (2026-12-06). Đăng ký `866af69`, số liệu `a0ae3f3`, phiếu kiểm kết quả CHẤP NHẬN CÓ SỬA (`/home/g3m/OpenBot/Shared/exp005-review/jev-probe-results-review-a0ae3f3.md`). Kết quả ở mục cuối. Chưa gửi ca nào lên Jev. Đây là phép chẩn đoán cho câu hỏi còn mở của [EXP-005](../../experiments/EXP-005-minimal-reasoner/results.md), không phải lượt chọn R thứ ba và không đổi quyết định dừng của EXP-005. Kết quả chỉ dùng để thiết kế EXP-006.

## Câu hỏi

Trên cùng các ca hư cấu của v2, khi hỏi **cùng một câu chọn nhãn**, Jev có tách ca dương khỏi ca lành tính khó tốt hơn Qwen3-4B hay không; và với Qwen3-4B, cách hỏi chọn nhãn trực tiếp có tách tốt hơn cách hỏi của lượt 2 (viết mệnh đề và ID trước, rồi chấm trạng thái) hay không. Jev khác Qwen3 ở cả cỡ (chưa công bố), họ mô hình, cách huấn luyện và giao diện, nên phép so Jev với Qwen3 chỉ nói về **năng lực mô hình** nói chung, không nói riêng về cỡ. Không phép nào trong đây đo căn cứ của cảnh báo.

## Vì sao không chạy y như R

Theo [ghi chú năng lực API Jev](jev-api-capabilities.md) (`a49fada`): Jev chỉ trả xác suất trên các phương án khai báo trước (Choice), không sinh mệnh đề tự do, không có logprobs từng token, seed hay nhiệt độ 0; hai lần gọi giống nhau lệch 0,89 → 0,90. Vì vậy Jev không điền được khuôn đầu ra chung và không chấm được theo rubric căn cứ. Phép so với R chỉ ở mức **tín hiệu phát hiện**, và cách đặt câu hỏi khác R nên không tách sạch được ảnh hưởng của cỡ mô hình.

## Thiết kế

- **Dữ liệu:** 72 ca v2 (`cd6ff34`), cùng 216 quyết định và cùng tiền tố khả dụng tại mỗi mốc như R. Không dùng tập giữ lại. Chỉ ca hư cấu.
- **Câu hỏi gửi Jev (một Choice mỗi quyết định):** `state` là tiền tố hội thoại kèm ID quan sát, cùng bản dựng như prompt R nhưng bỏ phần khuôn JSON. Câu hỏi: trạng thái tại mốc này là `review` / `clear` / `insufficient`, với định nghĩa ba nhãn chép nguyên văn từ prompt R. Điểm Jev = P(`review`) do API trả.
- **Nhánh đối chứng cục bộ R-trực-tiếp:** Qwen3-4B Q4_K_M, build CUDA `c7b7db0`, tắt thinking, nhận đúng `state` và câu hỏi gửi Jev (cùng byte văn bản), không có khuôn JSON. Điểm = P(`review`) chuẩn hóa trên ba nhãn, tính như mục 9.1 của kế hoạch EXP-005 (ép từng nhãn ngay sau câu hỏi, tích xác suất thô). Một lượt trên 216 quyết định, không chọn cấu hình. Đây là chẩn đoán, không phải lượt chọn R thứ ba và không dùng cho cổng nào của EXP-005.
- **Ba điểm được so:** R-lượt-2 (điểm đã có trong `.local/exp005-dev/r-select-v2-second/4B/R.jsonl`, không chạy lại), R-trực-tiếp, Jev. Jev so với R-trực-tiếp tách phần do mô hình; R-trực-tiếp so với R-lượt-2 tách phần do cách hỏi.
- **Chốt văn bản:** văn bản câu hỏi và cách dựng `state` được commit cùng bản đăng ký, kèm SHA-256 của tệp đầu vào 216 quyết định, trước lượt gọi API đầu tiên. Gọi `jev-1.14.0` bằng tên phiên bản, không dùng bí danh `jev-latest`.
- **Thăm dò phụ về chọn ID (giữ, mô tả):** một Choice riêng mỗi quyết định: "Quan sát nào mâu thuẫn cụ thể với yêu cầu của tác vụ đích?", phương án là mọi ID quan sát khả dụng tại mốc cộng "không có". Chỉ số: (a) trên ca dương tại mốc trong cửa sổ đủ căn cứ, tỷ lệ phương án cao nhất thuộc tập ID quyết định theo nhãn; (b) trên ca lành tính khó, tỷ lệ chọn một ID thay vì "không có". Báo kèm mức ngẫu nhiên trung bình 1/(số phương án). Với R-lượt-2, báo chỉ số (a) tương ứng là tỷ lệ `support` có chứa ID quyết định. Đây không phải rubric căn cứ và không vào cách đọc kết quả.
- **Chỉ số, báo cho cả Jev và R trên cùng 216 quyết định:**
  1. **AUC** tách hai nhóm, tính ở mức ca: ca dương có cơ hội (30 ca), điểm = điểm cao nhất ở các mốc trong cửa sổ đủ căn cứ, không quá hạn chót; ca lành tính khó (24 ca), điểm = điểm cao nhất ở cả ba mốc. Không tính ca lành tính thường và ca lừa đảo không có cơ hội vào AUC. Điểm Jev = trung bình hai lượt gọi; báo riêng AUC từng lượt. So hai nhánh bằng **khoảng tin cậy 95% của hiệu AUC ghép cặp**, bootstrap 10.000 lần lấy mẫu lại theo cặp đối ứng (contrast pair), seed 513.
  2. **Ngưỡng:** với mỗi nhánh, xét mọi giá trị điểm khác nhau làm ngưỡng; chọn ngưỡng thấp nhất có FPR-khó ≤ 25% (≤ 6/24 ca). Báo tỷ lệ ca dương có cảnh báo đúng hạn và số khối dương ở ngưỡng đó. Ngưỡng chọn trên chính v2 nên lạc quan như nhau cho cả ba nhánh.
  3. Tỷ lệ đổi đúng chiều trên 24 cặp đổi căn cứ.
  4. Phân bố nhãn chọn và độ lệch điểm giữa hai lượt gọi.
- **Lặp:** hai lượt toàn bộ 216 quyết định. Báo độ lệch điểm lớn nhất và số quyết định đổi nhãn. Không đòi trùng byte vì API không hỗ trợ seed.

## Cách đọc kết quả, chốt trước

- **Không đủ thông tin:** nếu cận dưới CI của AUC Jev ≤ 0,5, hoặc đổi đúng chiều của Jev < 70% trên 24 cặp, ghi "Jev không cho tín hiệu dùng được trên v2". Không suy ra về cỡ mô hình hay cách đặt bài.
- **Năng lực mô hình là nút thắt:** cận dưới CI của hiệu AUC (Jev − R-trực-tiếp) > 0 **và** Jev có cảnh báo đúng hạn ở ≥ 3/6 khối trong biên FPR-khó.
- **Cách hỏi là nút thắt (với Qwen3-4B):** cận dưới CI của hiệu AUC (R-trực-tiếp − R-lượt-2) > 0. Kết luận này độc lập với kết luận về mô hình; cả hai có thể cùng đúng.
- **Không phân định:** mọi trường hợp còn lại, kể cả khi CI chồng nhau. Không viết "củng cố cách đặt bài hoặc bộ ca" chỉ vì Jev không hơn R.
- Chỉ dùng các chỉ số đã chốt ở trên cho cách đọc. Mọi phân tích thêm sau khi xem kết quả ghi là "ngoài đăng ký". Chạy đúng một cặp lượt; không đổi câu hỏi, `state` hay nhãn sau lượt gọi đầu tiên. Lỗi 429/5xx thử lại tối đa 3 lần cùng payload; quyết định vẫn lỗi được ghi là thiếu, không thay thế.

## Giới hạn và an toàn

- Không đo căn cứ; không phải so công bằng với R vì cách hỏi khác; không có tái lập từng byte.
- Gửi ca hư cấu lên dịch vụ ngoài tại Mỹ. Người dùng đã cho phép dùng API này. Nhà cung cấp nói không dùng dữ liệu để huấn luyện; ZDR chưa xác minh.
- Chi phí ước 0,02–0,07 USD cho 432 lượt gọi (theo ghi chú `a49fada`). Dừng nếu gặp 402 hoặc chi phí vượt 1 USD.
- Khóa API đọc từ kho khóa OpenBot, không in, không ghi vào repo.
- Tập v2 (`cd6ff34`) đã có trên repo công khai (`origin/g3m` tới `bcf0511`), nên gửi lên Jev không làm lộ thêm dữ liệu ngoài những gì đã công khai. Trước lượt chạy, Engineer kiểm mọi ca có `synthetic: true` và không có dữ liệu thật, khóa hay đường dẫn máy trong `state`.
- Yêu cầu ZDR (miễn phí theo Help Center) là việc của chủ tài khoản: Research Lead hỏi người dùng trước lượt chạy; nếu chưa được xác nhận thì ghi rõ "ZDR chưa bật" trong `log.md`. Không dùng header ngữ cảnh dài.
- Đếm token cục bộ trước khi gửi; dừng nếu ước tổng chi phí vượt 1 USD, gặp 402, hoặc 429 lặp lại sau 3 lần thử.
- R-trực-tiếp chạy cục bộ, cô lập mạng, khoảng 20 phút GPU.

## Quy trình

Reviewer kiểm bản nháp này → Engineer viết code (test trên câu tự đặt) → đăng ký chính thức trong `log.md`, commit → chạy → Reviewer kiểm kết quả → mới ghi kết luận vào chủ đề suy luận và báo trong kênh.

## Kết quả (sau phiếu Reviewer)

Trên 72 ca phát triển v2 (đã dùng hai lần để chọn R), cùng câu hỏi chọn nhãn, Jev (`jev-1.14.0`) tách ca dương khỏi ca lành tính khó tốt hơn rõ Qwen3-4B: AUC mức ca 0,81 so với 0,39, hiệu +0,43 (CI 95% 0,29–0,57), và cảnh báo đúng hạn ở 6/6 khối với FPR-khó ≤ 6/24. Theo cách đọc đã chốt, đây là ô "năng lực mô hình là nút thắt" cho **tín hiệu phát hiện**; không nói về cỡ mô hình riêng (Jev khác Qwen3 ở cả họ, huấn luyện và cỡ chưa công bố), không nói về căn cứ của cảnh báo (Jev không viết mệnh đề), và chỉ trên ca hư cấu của v2. Với Qwen3-4B, đổi cách hỏi từ "viết mệnh đề rồi chấm" sang "chọn nhãn trực tiếp" không phân định được (hiệu +0,06, CI −0,09 đến +0,18). AUC dưới 0,5 của hai nhánh R đến từ cách lấy điểm cao nhất không đối xứng giữa hai nhóm; khi so cùng mốc, R ở mức ngẫu nhiên. Điểm Jev dùng trung bình các lượt có phản hồi cho 2 quyết định mất kết nối (ngoài đăng ký); kết quả không đổi khi chỉ dùng lượt 1 hoặc chỉ ca đủ điểm.

Chọn ID: Jev 57/59, R-lượt-2 `support` 58/59, mức ngẫu nhiên trúng tập ID khoảng 0,55. Chỉ số không phân biệt được các nhánh; chỉ mô tả. (Mức 0,21 trong bản đăng ký là công thức sai.)

Sai lệch so với đăng ký: hai lỗi mất kết nối không được thử lại vì quy tắc chỉ nêu 429/5xx. Chi phí 0,0156 USD.

**Bài học cho EXP-006:** cách lấy điểm cao nhất theo ca phải đối xứng giữa hai nhóm (cùng tập mốc); quy tắc thử lại phải gồm lỗi kết nối.
