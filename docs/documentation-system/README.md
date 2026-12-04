# Hệ thống tài liệu: thiết kế và căn cứ

Tóm tắt: tài liệu của Safeguard được tổ chức như một nền tảng tri thức xoay quanh chủ đề. Mỗi bài chủ đề tổng hợp hiểu biết về một vấn đề và dẫn về từng căn cứ: nguồn, thực nghiệm, quyết định. Tài liệu đọc được ở nhiều tầng. Agent tìm thông tin bằng tìm toàn văn, bí danh và bản đồ chủ đề. Quy ước chỉ giữ ở mức tối thiểu (D3, D4). Đây là phương tiện phục vụ nghiên cứu Safeguard, không phải mục tiêu. Hướng dẫn sử dụng nằm ở [docs/README.md](../README.md).
Bí danh: information architecture, IA, knowledge management, quản lý tri thức, context engineering, tổ chức tài liệu, to chuc tai lieu
Rà soát lần cuối: 2026-12-04

## Tài liệu trong thư mục này

- [research-1-pstack-and-methods.md](research-1-pstack-and-methods.md): pstack, Diátaxis, ADR/MADR, arc42/C4, Zettelkasten, sổ thực nghiệm, `AGENTS.md`/`llms.txt`. Do Researcher viết ngày 2026-12-04.
- [research-2-ia-km-context.md](research-2-ia-km-context.md): Information Architecture, Knowledge Management và Context Engineering, kèm 6 yêu cầu thiết kế có căn cứ. Do Researcher viết ngày 2026-12-04.
- [proposal-v3.md](proposal-v3.md): bản đề xuất 3.1 mà người dùng đã duyệt về định hướng. Bản này còn ghi lại các quy ước trước khi sửa theo đợt kiểm tra thứ hai của Reviewer. Quy ước hiện hành nằm ở [docs/README.md](../README.md).

## Phân tích cho D3

**Câu hỏi:** tổ chức tài liệu thế nào để người và agent tìm đúng thông tin, kết nối và tổng hợp được tri thức, và truy được căn cứ, mà không phải đọc hết kho?

Quá trình đi tới quyết định:

1. **Bản 1–2: bộ sổ ghi chép theo bảy loại nội dung.** Mỗi loại có một nơi riêng, mỗi mục có mã và front-matter bắt buộc. Reviewer kiểm tra lần 1 và chỉ ra 8 điểm cần sửa: ranh giới giữa các loại mục, trạng thái bị ghi trùng ở nhiều nơi, thiếu chỗ cho dữ liệu và phương pháp, và quy tắc riêng tư.
2. **Người dùng không chọn hướng đó** vì ba lý do:
   - Số lượng tệp không phải tiêu chí.
   - Nhóm cần kết nối và tổng hợp tri thức, không chỉ lưu trữ nó.
   - Agent phải tìm được thông tin khi chưa biết tên tệp hay mã.
   Người dùng cũng muốn tránh cả trùng lặp lẫn phân mảnh, và muốn bỏ các thủ tục thừa.
3. **Bản 3 dựa trên [nghiên cứu 2](research-2-ia-km-context.md):**
   - Bài tổng hợp (synthesis) tách riêng khỏi căn cứ nguyên tử.
   - Bản đồ chủ đề (Maps of Content) do nhóm biên tập.
   - Mở dần chi tiết (progressive disclosure).
   - Tìm toàn văn là cách tìm cơ bản. Tìm ngữ nghĩa, GraphRAG và tóm tắt nhiều tầng chỉ thêm khi đo thấy cần, vì ở quy mô vài chục đến vài trăm tài liệu chưa có bằng chứng về lợi ích của chúng.
4. **Người dùng duyệt bản 3** và bổ sung ba điểm:
   - Chủ đề chỉ là điểm xuất phát.
   - Mức hình thức hóa đi theo mức hiểu biết.
   - Việc đánh giá hệ thống tài liệu không chặn nghiên cứu.
5. **Reviewer kiểm tra lần 2** và đưa ra 6 điểm. Các điểm này đã được đưa vào [docs/README.md](../README.md) và skill `project-state`:
   - Phân tích của một quyết định nằm dưới tiêu đề cố định, không viết lại sau khi quyết định được ghi.
   - Một tài liệu chỉ thành căn cứ khi có quyết định chấp nhận.
   - Tài liệu cũ chuyển vào `legacy/` và được loại khỏi tìm kiếm mặc định.
   - Đề xuất chờ duyệt nằm trong bài chủ đề; quyết định bị bác bỏ vẫn được ghi vào nhật ký.
   - Quy tắc riêng tư được mở rộng.
   - Việc commit chưa có nhịp cố định; điểm này còn chờ người dùng quyết.

**Chưa kiểm chứng:**
- Hiệu quả tìm kiếm trên kho thật.
- Độ bao phủ của bí danh Việt–Anh–không dấu.

Hệ thống sẽ được cải thiện theo vấn đề thực tế gặp khi dùng (D3).

## Phân tích cho D4

- **Câu hỏi:** giữ skill `project-state`, với `state.md` và `decisions.md`, hay chuyển quyết định sang thư mục `decisions/`, mỗi quyết định một tệp?
- **Đánh giá:** skill đã đúng bản chất của hai loại nội dung.
  - Trạng thái được ghi đè.
  - Quyết định chỉ ghi thêm, và quyết định cũ được giữ lại.
- **Lý do bản 2 muốn chuyển:** cần chỗ cho phần so sánh phương án.
- **Cách giải quyết mà không cần chuyển:** tách bản ghi quyết định khỏi phần phân tích. Phần phân tích là tri thức, nên nằm trong bài chủ đề dưới tiêu đề `### Phân tích cho D<n>`.
- **Lợi ích:** không phải sửa chỉ dẫn kênh, và không thêm thủ tục.
- **Khi nào mới nên chuyển:** khi các quyết định cần thảo luận dài mà không bài chủ đề nào chứa được, hoặc khi nhật ký khó duyệt. Lúc đó cần người dùng duyệt.

## Lịch sử hiểu biết

- 2026-12-04: khởi tạo theo D3 và D4.
