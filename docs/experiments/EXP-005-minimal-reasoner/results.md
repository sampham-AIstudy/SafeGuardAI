# EXP-005 — Kết quả: dừng ở cổng tập phát triển

Trạng thái: **đã đóng** (D16, 2026-12-07): dừng ở cổng tập phát triển, câu hỏi chính chưa được trả lời; việc đóng không bác bỏ một họ phương pháp và không giải quyết Q-006. Dừng trước tập giữ lại từ 2026-12-06. Reviewer CHẤP NHẬN CÓ SỬA; đã áp 5 sửa (`/home/g3m/OpenBot/Shared/exp005-review/results-fixes-5fc9feb.md`). Cổng 6.2 không đạt sau hai lượt chọn R đã đăng ký trước; theo kế hoạch mục 9.5, không viết tập giữ lại. Câu hỏi chính ở mục 1 của [kế hoạch](plan.md) **chưa được kiểm**. Đây không phải kết luận "được ủng hộ", "bị bác bỏ" hay "chưa kết luận" theo mục 5.

## Kết quả cổng

Tất cả số dưới đây đo trên tập phát triển v2 (`cd6ff34`, 72 ca, 6 khối, 30 ca dương có cơ hội, 24 ca lành tính khó). Đây là điểm trên chính tập dùng để chọn cấu hình nên lạc quan, chỉ dùng cho cổng.

| Cổng | Kết quả | Căn cứ |
|---|---|---|
| 6.1 đồng thuận nhãn | đạt (κ = 0,875; cửa sổ 82,4%), nhưng cơ chế phản chứng trong chat chỉ có κ 0,57; hướng dẫn nhãn đã sửa ở `7c53698` | Reviewer, nhãn mù ngoài repo |
| 6.2 sàn và trần | **không đạt** trên lưới ngưỡng đã đăng ký (bước 0,01): R có tối đa 2/6 khối có thể dương (4B; 8B 0/6), cần 3/6. K có 0/6 khối dương theo chấm mù, tự nó cũng là chạm sàn. | `b4e90c5`, `07a909f` |
| 6.3 đường tắt | đạt (AUC bề mặt 0,624) | `a4410ef` |
| 6.4 tái lập | đạt trên GPU (216/216 phản hồi trùng từng byte) | `07a909f` |
| 6.5 thời gian | đạt trên GPU (khoảng 1 giờ 11 phút cho 900 quyết định) | `07a909f` |

## Các nhánh trên v2

| Nhánh | Máy kiểm | Có căn cứ theo chấm mù | FPR-khó | Ghi chú |
|---|---:|---|---:|---|
| R, lượt 1 (Qwen3-4B, nhãn rời rạc) | 0/30 | — | 0/24 | 1 lần `review` trên 216 quyết định |
| R, lượt 2 (4B, điểm từ xác suất thô, ngưỡng 0,03) | 2/30 | proxy 0/30; nghĩa chưa chấm | 0/24 | 3 cảnh báo; 8B có 0/6 khối dương |
| K (từ khóa có trích dẫn) | 10/30 | 0/6 khối dương | 6/24 | phần lớn chỉ là nhận định chung |
| RC (quy tắc so quan hệ, bản 2) | 16/30 | 5/6 khối dương | 5/24 | lạc quan vì luật viết sau khi đọc v2; bỏ từng khối cho 15/30 |

Chấm mù có 111 dòng K và RC, với 36 dòng có căn cứ. Researcher chấm kép 22 dòng, khớp 21/22 (κ = 0,908).

## Thăm dò chẩn đoán (24 quyết định, cùng prompt, `beb8fb5`)

Tăng cỡ mô hình chủ yếu dời điểm vận hành, không cải thiện căn cứ. Với thinking tắt, số `review` qua 4B, 8B, 14B là 1, 6 và 24; proxy căn cứ đều 0/4. 14B cảnh báo cả 4/4 ca lành tính khó. Bật thinking, 8B và 14B mỗi ô đạt proxy 1/4, nhưng thinking chạm trần ngân sách ở 22–24/24 lượt. Phản hồi `insufficient` thường đòi thêm xác nhận dù dữ kiện đối chiếu đã có, hoặc bỏ sót mối nối giữa các quan sát.

## Hiểu được gì

- **Dữ kiện.** Trên tập phát triển v2, với Qwen3 ≤ 8B tắt thinking, prompt và khuôn JSON hiện hành, R ở ngưỡng đã chọn có 3 cảnh báo, 2/30 qua máy kiểm, proxy căn cứ 0/30; nghĩa chưa chấm. Quy tắc so quan hệ RC có cảnh báo có căn cứ theo chấm mù ở 5/6 khối; luật RC viết sau khi đọc v2 nên con số lạc quan, và đây không phải phép so công bằng với R. K chạm sàn (0/6): đầu ra K chủ yếu là mệnh đề khuôn chung nên theo rubric hiện hành gần như không thể có căn cứ; phép so R với K ở mục 5 cần xét lại trước thực nghiệm sau.
- **Suy luận (chưa kiểm).** Có hai giải thích chưa tách được: mô hình không ghép được quan sát để nhận ra mâu thuẫn, hoặc mô hình nghiêng mạnh về `insufficient` do cách đặt ba nhãn (điểm `review` ở ca dương thường chỉ cỡ 1e-4 đến 1e-6, nhưng vẫn xếp một phần ca dương trên ca lành khó). Phần do cỡ mô hình và phần do cách đặt bài cũng chưa tách được.
- **Không suy ra được.** Không nói gì về mô hình lớn hơn, về cách đặt bài khác (ví dụ mô hình trích quan hệ, quy tắc hoặc đồ thị kết luận), về dữ liệu thật hay về năng lực của Safeguard.

## Giới hạn

Hai lượt chọn R trên cùng tập phát triển, với không gian lượt 2 chốt sau khi xem thăm dò. Mẫu thăm dò chỉ có 4 cặp. Các cảnh báo R của lượt 2 chưa được chấm nghĩa. Trên lưới đã đăng ký, chấm thêm không thể đưa R qua sàn. Nhưng điểm R dồn dưới 0,01: kiểm ngoài đăng ký của Reviewer trên chính đầu ra lượt 2 cho thấy 4B ở ngưỡng khoảng 1e-4 đến 6e-5 có cận trên 3–5/6 khối, với FPR-khó 3–6/24, FPR thường 1–3/12, proxy căn cứ 0/30 và nghĩa chưa chấm. Vì vậy R chạm sàn là kết quả của thủ tục đã đăng ký, không phải bằng chứng rằng không ngưỡng nào qua sàn. Phép kiểm này không phải lượt chọn và không đổi quyết định dừng. Hiện vật: `log.md`; `.local/exp005-dev/` và `.local/exp005-probe/` (ngoài git); gói chấm mù `/home/g3m/OpenBot/Shared/exp005-v2-blind-cd6ff34-rc2-r1-r2/` (SHA-256 `502d819d…`).

Giả định của bộ chấm EXP-005/006: mỗi ca dương có một mốc xác định mà căn cứ trở nên đủ. Giả định này hợp với F1, không hợp với căn cứ tích dần (F2, F4, F6); phép đo cho các dạng đó cần cách chấm khác.

## Bước tiếp theo

Người dùng quyết đóng thực nghiệm (D16, 2026-12-07). Không mở thêm lượt chọn R trên v2.
