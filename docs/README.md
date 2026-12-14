# Nền tảng tri thức Safeguard

Safeguard là hệ thống được thiết kế để tích hợp vào các nền tảng nhắn tin. Hệ thống phát hiện nguy cơ lừa đảo từ hội thoại và các thông tin liên quan, rồi đưa ra cảnh báo có căn cứ. Thông tin có nhiều hình thức, như văn bản, hình ảnh, âm thanh, video và metadata. Cách phân loại chúng còn là vấn đề cần nghiên cứu. Không gian thông tin liên tục biến đổi theo thời gian. Xem giai đoạn và phạm vi công việc hiện hành tại [state.md](state.md).

Thư mục `docs/` là nơi hiểu biết về Safeguard được tích lũy, kết nối và phát triển. Nó không chỉ là nơi ghi lại những gì nhóm đã làm.

## Bắt đầu từ đâu

| Bạn cần | Mở |
|---|---|
| Hiểu vì sao cần nhận ra liên hệ trước khi nghi ngờ và Clef-omni đã giải được phần nào | [Mốc tri thức ngày 12/12](project/hieu-hoi-thoai-2026-12-12.md) |
| Xem phạm vi và cách nghiệm thu nhắn tin trực tiếp với V1 và Inspector | [Nền tảng nhắn tin nghiên cứu](project/interactive-messaging.md) |
| Biết Vision đã được kiểm đến đâu và phép kiểm nào có thể đổi hướng | [Từ Vision đến lời khuyên](project/vision-to-evidence.md) |
| Nhìn lại chặng nghiên cứu đến D31, giá trị thực nghiệm và mức sẵn sàng | [Hồi cứu ngày 09/12/2026](project/retrospective-2026-12-09.md) |
| Biết dự án đang ở đâu, được phép làm gì | [state.md](state.md) |
| Hiểu Safeguard nhằm tới điều gì | [vision.md](vision.md) |
| Cái nhìn tổng thể: năng lực, vấn đề, quan hệ giữa chúng | [system/overview.md](system/overview.md) |
| Hiểu sâu một vấn đề | Bài chủ đề trong [topics/](system/overview.md#các-chủ-đề) |
| Biết vì sao đã chọn một hướng | [decisions.md](decisions.md), rồi phần "Phân tích cho D…" mà quyết định đó dẫn tới |
| Xem một nguồn tham khảo nói gì | [sources/](sources/README.md) |
| Xem thực nghiệm, phương pháp đo, dữ liệu | [experiments/](experiments/README.md) |
| Tra thuật ngữ | [system/glossary.md](system/glossary.md) |

<a id="đọc-d1d34-theo-hiệu-lực-hiện-hành"></a>

<a id="đọc-d1d35-theo-hiệu-lực-hiện-hành"></a>

## Hiệu lực hiện hành

Xem [trạng thái](state.md) và [D41](decisions.md#d41-quyền-vận-hành-và-thực-nghiệm-nghiên-cứu) để biết quyền và điều kiện dừng hiện hành. [Nhật ký quyết định](decisions.md) lưu phạm vi, giới hạn và cách nghiệm thu của từng đợt.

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

## Tổ chức và truy nguyên

Viết tiếng Việt có dấu. Đặt hiểu biết có thể tái sử dụng ở bài chủ đề phù hợp, dẫn tới nguồn hoặc hiện vật gốc và nêu giới hạn kết luận. Lưu cấu hình, phiên bản, dữ liệu, lệnh và kết quả đủ để tái lập phép đo phù hợp. Dùng mã, bí danh, lịch sử thay đổi hoặc hồ sơ riêng khi có người cần truy lại. Bảo toàn nguồn, hồ sơ kiểm kín và lịch sử quyết định. Lead duy trì trạng thái và nhật ký quyết định. Các thành viên có thể cập nhật tài liệu thuộc nhiệm vụ của mình.

### Riêng tư và an toàn

- Không đưa dữ liệu cá nhân thật vào tài liệu: số tài khoản, số điện thoại, tên người, nội dung hội thoại thật. Nếu cần nêu ví dụ, thay giá trị thật bằng giá trị đã che.
- Mẫu dữ liệu thật chỉ dẫn bằng mã bộ dữ liệu và mã mục, ví dụ `DS-001#<mã mục>`. Dữ liệu thô nằm ngoài git.
- Được dùng ví dụ do nhóm tự viết, nhưng phải gắn nhãn **ví dụ tổng hợp**.
- Đường dẫn lừa đảo ghi ở dạng vô hiệu, ví dụ `hxxp://example[.]com`. Không mở chúng.
- Không ghi token, khóa, mật khẩu hay thông tin truy cập.

## Tài liệu cũ

Thư mục [legacy/](legacy/) và [danh mục dữ liệu cũ](../evaluation/datasets.md) lưu tư liệu tham khảo cần đối chiếu trước khi dùng. [Ghi chú khảo sát mã ngày 03/12/2026](sources/g3m-codebase-2026-12-03.md) và [hồ sơ lưu mã cũ](project/legacy-archive.md) ghi rõ phạm vi đã kiểm.
