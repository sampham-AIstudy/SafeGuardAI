# Nền tảng tri thức Safeguard

Safeguard là hệ thống được thiết kế để tích hợp vào các nền tảng nhắn tin. Hệ thống phát hiện nguy cơ lừa đảo từ hội thoại và các thông tin liên quan, rồi đưa ra cảnh báo có căn cứ. Thông tin có nhiều hình thức, như văn bản, hình ảnh, âm thanh, video và metadata. Cách phân loại chúng còn là vấn đề cần nghiên cứu. Không gian thông tin liên tục biến đổi theo thời gian. Xem giai đoạn và kết quả hiện có tại [state.md](state.md).

Thư mục `docs/` là nơi hiểu biết về Safeguard được tích lũy, kết nối và phát triển. Nó không chỉ là nơi ghi lại những gì nhóm đã làm.

## Bắt đầu từ đâu

| Bạn cần | Mở |
|---|---|
| Hiểu vì sao cần nhận ra liên hệ trước khi nghi ngờ và Clef-omni đã giải được phần nào | [Mốc tri thức ngày 12/12](project/hieu-hoi-thoai-2026-12-12.md) |
| Xem phạm vi và cách nghiệm thu nhắn tin trực tiếp với V1 và Inspector | [Nền tảng nhắn tin nghiên cứu](project/interactive-messaging.md) |
| Biết Vision đã được kiểm đến đâu và phép kiểm nào có thể đổi hướng | [Từ Vision đến lời khuyên](project/vision-to-evidence.md) |
| Nhìn lại chặng nghiên cứu đến D31, giá trị thực nghiệm và mức sẵn sàng | [Hồi cứu ngày 09/12/2026](project/retrospective-2026-12-09.md) |
| Xem tiến độ và câu hỏi còn mở | [state.md](state.md) |
| Hiểu Safeguard nhằm tới điều gì | [vision.md](vision.md) |
| Cái nhìn tổng thể: năng lực, vấn đề, quan hệ giữa chúng | [system/overview.md](system/overview.md) |
| Hiểu sâu một vấn đề | Bài chủ đề trong [topics/](system/overview.md#các-chủ-đề) |
| Đối chiếu kết quả và thiết kế | [M1–M3](experiments/m1-m3.md), [M4](experiments/m4-lich-su.md) |
| Xem một nguồn tham khảo nói gì | [sources/](sources/README.md) |
| Xem thực nghiệm, phương pháp đo, dữ liệu | [experiments/](experiments/README.md) |
| Tra thuật ngữ | [system/glossary.md](system/glossary.md) |

Các mã D trong hồ sơ cũ dẫn đến lịch sử tại Git `9d370ed`. Có thể đọc bằng `git show 9d370ed:docs/decisions.md`.

## Cách tìm khi chưa biết tên tệp hay mã

1. Tìm toàn văn, bỏ qua tài liệu cũ:
   ```bash
   rg -i "<từ khóa>" docs --glob '!docs/legacy/**'
   ```
   Nên thử cả từ tiếng Việt có dấu và từ tiếng Anh. Tìm không dấu chỉ khớp với dòng `Bí danh:`, vì nội dung viết có dấu; có thể dùng bí danh khi cần hỗ trợ tra cứu.
2. Đọc phần tóm tắt ở đầu tài liệu tìm được, rồi mở đúng mục cần đọc. Đi theo liên kết khi cần đi sâu. Không cần đọc toàn bộ kho.
3. Liệt kê toàn bộ câu hỏi, giả thuyết và giả định:
   ```bash
   rg "^### (Q|HYP|ASM)-" docs/topics
   ```

## Dữ liệu trong tài liệu

Mã như `DS-001#<mã mục>` dẫn đến mẫu gốc ngoài Git. Ví dụ tổng hợp trong hồ sơ cũ không phải quan sát thực tế. Đường dẫn nghi lừa đảo được vô hiệu hóa.

## Tài liệu cũ

Thư mục [legacy/](legacy/) và [danh mục dữ liệu cũ](../evaluation/datasets.md) lưu tư liệu tham khảo cần đối chiếu trước khi dùng. [Ghi chú khảo sát mã ngày 03/12/2026](sources/g3m-codebase-2026-12-03.md) và [hồ sơ lưu mã cũ](project/legacy-archive.md) ghi rõ phạm vi đã kiểm.
