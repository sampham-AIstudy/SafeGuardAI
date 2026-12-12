# 05 — Các xác lập, phương án và câu hỏi mở

Các mã `K` và `Q` dưới đây **chỉ là nhãn tra cứu cục bộ của bộ hồ sơ**, không phải mã quyết định/câu hỏi chính thức trong repository. Không tự cấp số D38 hoặc đổi trạng thái những quyết định trước đó. D17 trong repo giao Research Lead ghi những gì người dùng thực sự xác lập, không biến nhận định tích cực thành phê duyệt.

## 1. Những điều người dùng đã xác lập trong cuộc trao đổi

| Mã | Nội dung | Lý do / căn cứ | Phạm vi |
|---|---|---|---|
| K01 | Xuất phát từ bản chất rồi mới tới phương pháp; hạn chế thuật ngữ phức tạp. | Các detour về embedding, framework/context engineering không làm rõ cơ chế. | Phương pháp nghiên cứu; không cấm công nghệ cụ thể. |
| K02 | Phân biệt System 1 nhận biết điều “đập ngay vào mắt là thấy” và System 2 suy luận ý nghĩa sâu hơn từ thông tin và quan hệ. | Ví dụ ảnh xe/“Chiếc này” so với diễn tiến mượn tiền; không cần dùng suy luận sâu cho mọi nhận biết. | Khái niệm chức năng, chưa chọn số lượng model hoặc module. |
| K03 | Hướng graph: node là tin nhắn, tin mới chấm liên hệ với mọi tin trước; liên tưởng qua chuỗi cạnh. | Không bỏ mất thông tin liên quan gián tiếp, tích lũy liên hệ thay vì chỉ truy xuất một lần theo query. | Đề xuất do người dùng nêu để nghiên cứu, chưa phê duyệt kiến trúc sản phẩm. |
| K04 | Chuyển audio/vision thành bản mô tả/chép lời text chắc chắn làm mất thông tin. | Các đặc điểm vốn hiện diện trong tín hiệu gốc không thể được coi là bảo toàn đầy đủ trong mô tả. | Không xem text là thay thế đầy đủ; không cấm OCR/transcript bổ trợ. |
| K05 | Nhiều model chấm quan hệ có năng lực khác nhau, không mặc định có thang điểm đáng tin chung. | Cùng số điểm có thể không đồng nghĩa; ảnh hưởng trực tiếp đến đường liên tưởng. | Là vấn đề cần giải quyết, không phải yêu cầu cấm mọi hệ nhiều model. |
| K06 | Phân tích thông tin từ bản chất thị giác/thính giác; video là tín hiệu theo thời gian, có thể kèm tiếng. | Nhìn rõ bản chất các phương thức mà người dùng tiếp nhận. | Không tự suy ra chỉ cần hai encoder. |
| K07 | Trong câu hỏi năng lực đang xét, xử lý toàn bộ thông tin được cung cấp trong hội thoại, gồm link/tài liệu. | Các ví dụ web dọa ma và DOC báo cáo; không lạc sang vấn đề quyền tiếp cận. | Giả định nghiên cứu đầy đủ nội dung, không cấp quyền truy cập vượt D8. |
| K08 | “Biết” bài toán khác “hiểu”; hiểu cần nắm cách giải. | Phân rã/đặt tên khái niệm không giải quyết được cơ chế. | Nghiên cứu phải đi tới giải thích phương pháp và giới hạn. |
| K09 | Clef-omni đã tháo gỡ phiền toái lớn nhất về xử lý đa phương thức; link/document cũng chứa các phương thức ấy. | Có một decision model chung nhận text/image/audio/video, không bắt buộc text hóa hay nhiều scorer. | Xác lập giá trị của phương pháp; không tuyên bố đủ tốt, không phê duyệt chọn model sản phẩm. |
| K10 | Bảo toàn toàn bộ tri thức và lý do từ trao đổi vì tác động lớn tới Vision. | Không được để mất quá trình hình thành tư tưởng hoặc chỉ ghi lại kết quả cuối. | Yêu cầu lập hồ sơ này; chưa có yêu cầu sửa Vision chính thức, cấp quyền triển khai hay push. |

Nguồn: các phát biểu nguyên văn ở [08](08-discussion-record.md); K01 và K03 dựa thêm trên hồi dựng phần trước trong [01](01-research-evolution.md). K09 là trạng thái sau phát hiện Clef-omni, thay cho kết luận tạm thời trước đó rằng chưa có phương pháp thỏa đáng cho đa phương thức. Không xóa kết luận cũ khỏi lịch sử.

## 2. Các hướng được xét và tình trạng hiện tại

| Hướng | Tình trạng / lý do |
|---|---|
| RAG → LLM → Warning | Hình dung khởi đầu; mô tả quá tổng quát, chưa giải thích nhận biết và liên tưởng. Không kết luận mọi RAG không phù hợp. |
| ELKG/embedding và cosine | Ý tưởng trước; không đủ cơ sở để đồng nhất cosine với quan hệ. Giữ tri thức về bản chất biểu diễn, không bắt buộc dùng tên ELKG. |
| Obsidian/Second Brain | Phép so sánh cho mạng hỗ trợ suy luận; không phải sản phẩm hay giải pháp tự động hiểu quan hệ. |
| Dynamic Graph từng tin nhắn | Hướng ứng viên cụ thể từ người dùng; chưa quyết định thuật toán duyệt và cập nhật liên hệ. |
| Jev System 1, GPT/Claude/Qwen System 2 | Các ứng viên ban đầu. Phân tích đa phương thức làm phát sinh Clef-omni; không mặc định loại Jev ở mọi nhiệm vụ. |
| Chuyển tất cả về text | Không phù hợp nếu mục đích bảo toàn đầy đủ thông tin có thể hữu ích. |
| Nhiều model chấm riêng và calibration | Assistant đề xuất; chưa được chọn, chưa giải được phần thiếu năng lực. Không bắt buộc xây thêm cơ chế này. |
| Tự huấn luyện System 1 | Từng được nghĩ tới vì chưa có ứng viên chung. Clef-omni cho thấy không nhất thiết phải tự huấn luyện từ đầu. |
| Clef-omni | Ứng viên mạnh về phương pháp nhận biết/đánh giá đa phương thức. Có nguồn kỹ thuật, chưa có kết quả Safeguard. |
| d1-Omni-2B, Qwen3-VL-Reranker, WeMM-Embedding-Omni | Đầu mối kỹ thuật từng nhắc; chưa lựa chọn, chưa kiểm lại chi tiết trong lần bảo toàn. |

## 3. Câu hỏi mở thực sự ảnh hưởng cách giải

Các câu hỏi này là danh mục tri thức cần tiếp tục, không phải một kế hoạch thực nghiệm bắt buộc, không xếp ưu tiên thay người dùng.

| Mã | Câu hỏi | Điều đã biết / điều chưa hiểu |
|---|---|---|
| Q01 | “Liên quan” giữa hai tin nhắn nghĩa là gì, khác tương đồng ra sao? | Có các ví dụ trực tiếp, yếu, liên quan theo chuỗi; chưa có tiêu chí vận hành chung. |
| Q02 | System 1 dựa trên những gì để cho điểm? | Clef-omni có cơ chế chấm theo schema, nhưng chưa xác định tiêu chí, bối cảnh đầu vào hay định nghĩa score cho hội thoại. |
| Q03 | Một model chung có cho điểm đủ nhất quán giữa các phương thức không? | Một cơ chế chung giải quyết việc không bắt buộc ghép nhiều scorer; chất lượng/hiệu chỉnh thực tế chưa biết. |
| Q04 | Làm sao đi qua graph để liên tưởng, chọn nhánh và dừng? | Đề xuất khai thác chuỗi liên kết; chưa có thuật toán hoặc tiêu chí chọn. |
| Q05 | Cạnh cũ có cần thay đổi sau tin mới? | Graph append-only là phương án tối thiểu; Vision yêu cầu có khả năng khám phá liên hệ mới và thay đổi. Chưa hiểu cơ chế cập nhật hợp lý. |
| Q06 | Xử lý tài liệu/website thế nào để giữ cấu trúc, bố cục và thời gian? | Bản chất phương thức đã có cách tiếp nhận; còn vấn đề biểu diễn, đóng gói/segment đầu vào. Không phải nút thắt phải học thêm giác quan. |
| Q07 | Tổ chức đánh giá tất cả tin trước trong hội thoại dài thế nào? | Tổng cặp bậc hai, Clef có batch questions nhưng giới hạn media/context; chưa biết cost/latency. |
| Q08 | System 2 khai thác và bổ sung gì cho mạng? | Vai trò suy luận sâu đã rõ, nhưng chưa xác định vòng phản hồi, tìm liên hệ bị bỏ sót hay tích hợp Decision/Policy. |
| Q09 | Tác động của sửa/xóa/thay quyền/thay nội dung nguồn? | Vision và nghiên cứu cũ đã đặt yêu cầu về version, hiệu lực; hướng graph hiện tại chưa giải. |
| Q10 | Tích hợp tri thức mới vào Vision và lộ trình D35 thế nào? | Hồ sơ đã đối chiếu các nguyên tắc hiện hành; còn cần Research Lead và người dùng xác định thay đổi nào phải duyệt. |

## 4. Những điều không được tự coi là đã quyết định

- Chọn Clef-omni chính thức, dùng Workers AI, tự host, fine-tune hay mở thực nghiệm mới; chọn cụ thể GPT/Claude/Qwen cho System 2.
- Thang điểm 0–100, `score`/`noul`, calibration, ngưỡng cạnh, số hop, thuật toán traversal, lưu embedding, lưu toàn bộ edge, chu kỳ chấm lại.
- Biến hai vai trò System 1/System 2 thành các module bắt buộc tách vật lý; biến Perception/Memory/Attention thành đường chạy tuyến tính duy nhất.
- Bỏ V1, tuyên bố V2 được duyệt, sửa các quyền D1–D37, cấp quyền truy cập thông tin ngoài hợp lệ, chi phí dịch vụ hoặc triển khai sản phẩm.
- Tuyên bố benchmark Clef-omni chứng minh đã nhận biết lừa đảo trong hội thoại, chất lượng ngang người hoặc đảm bảo mọi trọng số đáng tin.

Câu hỏi mở không nhất thiết đòi một giải pháp mới cho từng mục. Giữ hướng tiếp cận từ bản chất, tìm hiểu cơ chế và đọc những kết quả công bố trước khi quyết định cần thực nghiệm hay phát triển thêm.
