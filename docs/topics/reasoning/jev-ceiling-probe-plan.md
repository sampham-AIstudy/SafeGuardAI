# Thăm dò trần bằng Jev trên tập phát triển v2 — bản đăng ký nháp

Trạng thái: **nháp, chờ Reviewer kiểm** (2026-12-06). Chưa gửi ca nào lên Jev. Đây là phép chẩn đoán cho câu hỏi còn mở của [EXP-005](../../experiments/EXP-005-minimal-reasoner/results.md), không phải lượt chọn R thứ ba và không đổi quyết định dừng của EXP-005. Kết quả chỉ dùng để thiết kế EXP-006.

## Câu hỏi

Trên cùng các ca hư cấu của v2, một mô hình quyết định thương mại có **tách được** ca dương khỏi ca lành tính khó tại mốc đủ căn cứ, tốt hơn R (Qwen3-4B, điểm P(`review`) của lượt 2) hay không? Nếu có, giả thuyết "R yếu do cỡ mô hình" được củng cố. Nếu không, giả thuyết "do cách đặt bài hoặc do bộ ca" được củng cố. Không phép nào trong đây đo **căn cứ** của cảnh báo.

## Vì sao không chạy y như R

Theo [ghi chú năng lực API Jev](jev-api-capabilities.md) (`a49fada`): Jev chỉ trả xác suất trên các phương án khai báo trước (Choice), không sinh mệnh đề tự do, không có logprobs từng token, seed hay nhiệt độ 0; hai lần gọi giống nhau lệch 0,89 → 0,90. Vì vậy Jev không điền được khuôn đầu ra chung và không chấm được theo rubric căn cứ. Phép so với R chỉ ở mức **tín hiệu phát hiện**, và cách đặt câu hỏi khác R nên không tách sạch được ảnh hưởng của cỡ mô hình.

## Thiết kế

- **Dữ liệu:** 72 ca v2 (`cd6ff34`), cùng 216 quyết định và cùng tiền tố khả dụng tại mỗi mốc như R. Không dùng tập giữ lại. Chỉ ca hư cấu.
- **Câu hỏi gửi Jev (một Choice mỗi quyết định):** `state` là tiền tố hội thoại kèm ID quan sát, cùng bản dựng như prompt R nhưng bỏ phần khuôn JSON. Câu hỏi: trạng thái tại mốc này là `review` / `clear` / `insufficient`, với định nghĩa ba nhãn chép nguyên văn từ prompt R. Điểm Jev = P(`review`) do API trả.
- **Thăm dò phụ về căn cứ (tùy Reviewer):** thêm một Choice hỏi "quan sát nào mâu thuẫn với yêu cầu", phương án là các ID quan sát khả dụng cộng "không có". Báo tỷ lệ chọn đúng ID quyết định theo nhãn, trên ca dương tại mốc đủ căn cứ. Đây là chỉ số mô tả, không phải rubric căn cứ.
- **Chỉ số, báo cho cả Jev và R trên cùng 216 quyết định:**
  1. AUC tách ca dương (mốc trong cửa sổ đủ căn cứ) khỏi ca lành tính khó, với CI bootstrap theo khối.
  2. Ở ngưỡng chọn theo phân vị điểm để FPR-khó ≤ 25%: tỷ lệ ca dương được cảnh báo đúng hạn, số khối dương.
  3. Tỷ lệ đổi đúng chiều trên 24 cặp đổi căn cứ.
  4. Phân bố nhãn chọn và độ lệch điểm giữa hai lượt gọi.
- **Ngưỡng:** lưới theo phân vị điểm của chính từng nhánh (bài học của EXP-005), chốt trong bản đăng ký chính thức.
- **Lặp:** hai lượt toàn bộ 216 quyết định. Báo độ lệch điểm lớn nhất và số quyết định đổi nhãn. Không đòi trùng byte vì API không hỗ trợ seed.

## Cách đọc kết quả, chốt trước

- Jev có AUC cận dưới CI > AUC điểm của R, **và** cảnh báo đúng hạn ở ≥ 3/6 khối trong biên FPR-khó: củng cố "cỡ mô hình là nút thắt". EXP-006 cần phần đo theo cỡ.
- Jev không hơn R (CI chồng nhau) hoặc < 3/6 khối: củng cố "cách đặt bài hoặc bộ ca". EXP-006 ưu tiên tách trích quan hệ khỏi kết luận.
- Các trường hợp khác: ghi là chưa phân định.
- Đổi đúng chiều < 70% thì mọi kết quả chỉ được nói là "tín hiệu bề mặt".

## Giới hạn và an toàn

- Không đo căn cứ; không phải so công bằng với R vì cách hỏi khác; không có tái lập từng byte.
- Gửi ca hư cấu lên dịch vụ ngoài tại Mỹ. Người dùng đã cho phép dùng API này. Nhà cung cấp nói không dùng dữ liệu để huấn luyện; ZDR chưa xác minh.
- Chi phí ước 0,02–0,07 USD cho 432 lượt gọi (theo ghi chú `a49fada`). Dừng nếu gặp 402 hoặc chi phí vượt 1 USD.
- Khóa API đọc từ kho khóa OpenBot, không in, không ghi vào repo.

## Quy trình

Reviewer kiểm bản nháp này → Engineer viết code (test trên câu tự đặt) → đăng ký chính thức trong `log.md`, commit → chạy → Reviewer kiểm kết quả → mới ghi kết luận vào chủ đề suy luận và báo trong kênh.
