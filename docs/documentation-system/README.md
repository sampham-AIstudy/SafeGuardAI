# Hệ thống tài liệu: thiết kế và căn cứ

Tóm tắt: tài liệu của Safeguard được tổ chức như một nền tảng tri thức xoay quanh chủ đề. Mỗi bài chủ đề tổng hợp hiểu biết về một vấn đề và dẫn về từng căn cứ: nguồn, thực nghiệm, quyết định. Tài liệu đọc được ở nhiều tầng. Agent tìm thông tin bằng tìm toàn văn, bí danh và bản đồ chủ đề.  Đây là phương tiện phục vụ nghiên cứu Safeguard, không phải mục tiêu. Hướng dẫn sử dụng nằm ở [docs/README.md](../README.md).
Bí danh: information architecture, IA, knowledge management, quản lý tri thức, context engineering, tổ chức tài liệu, to chuc tai lieu
Rà soát lần cuối: 2026-12-04

## Tài liệu trong thư mục này

- [research-1-pstack-and-methods.md](research-1-pstack-and-methods.md): pstack, Diátaxis, ADR/MADR, arc42/C4, Zettelkasten, sổ thực nghiệm, `AGENTS.md`/`llms.txt`. Do Researcher viết ngày 2026-12-04.
- [research-2-ia-km-context.md](research-2-ia-km-context.md): Information Architecture, Knowledge Management và Context Engineering, kèm 6 yêu cầu thiết kế có căn cứ. Do Researcher viết ngày 2026-12-04.
- [proposal-v3.md](proposal-v3.md): bản đề xuất 3.1 mà người dùng đã duyệt về định hướng. Bản này còn ghi lại các quy ước trước khi sửa theo đợt kiểm tra thứ hai của Reviewer. Bản đồ hiện nay nằm ở [docs/README.md](../README.md).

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
5. Phản biện lần hai đề cập đến truy nguyên, riêng tư, cách phân biệt đề xuất với kết quả và cách loại tài liệu cũ khỏi tìm kiếm.

## Phân tích cho D4

Thiết kế năm 2026 từng tách phần phân tích theo chủ đề khỏi nhật ký chỉ ghi thêm. Từ 16/12, Git lưu lịch sử, phần phân tích nằm cạnh chủ đề và hiện trạng được cập nhật tại [state.md](../state.md). Hiệu quả tìm kiếm và độ phủ bí danh còn chưa được đo.
