# Nền tảng tri thức Safeguard

Safeguard là hệ thống được thiết kế để tích hợp vào các nền tảng nhắn tin. Hệ thống phát hiện nguy cơ lừa đảo từ hội thoại và các thông tin liên quan, rồi đưa ra cảnh báo có căn cứ. Thông tin có nhiều hình thức, như văn bản, hình ảnh, âm thanh, video và metadata. Cách phân loại chúng còn là vấn đề cần nghiên cứu. Không gian thông tin liên tục biến đổi theo thời gian. Xem giai đoạn và phạm vi công việc hiện hành tại [state.md](state.md).

Thư mục `docs/` là nơi hiểu biết về Safeguard được tích lũy, kết nối và phát triển. Nó không chỉ là nơi ghi lại những gì nhóm đã làm.

## Bắt đầu từ đâu

| Bạn cần | Mở |
|---|---|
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

## Cách tìm khi chưa biết tên tệp hay mã

1. Tìm toàn văn, bỏ qua tài liệu cũ:
   ```bash
   rg -i "<từ khóa>" docs --glob '!docs/legacy/**'
   ```
   Nên thử cả từ tiếng Việt có dấu và từ tiếng Anh. Tìm không dấu chỉ khớp với dòng `Bí danh:`, vì nội dung viết có dấu; người viết bài chủ đề cần thêm cách viết không dấu của các khái niệm chính vào dòng này.
2. Đọc phần tóm tắt ở đầu tài liệu tìm được, rồi mở đúng mục cần đọc. Đi theo liên kết khi cần đi sâu. Không cần đọc toàn bộ kho.
3. Liệt kê toàn bộ câu hỏi, giả thuyết và giả định:
   ```bash
   rg "^### (Q|HYP|ASM)-" docs/topics
   ```

## Cách tổ chức

- **Bài chủ đề** (`topics/<chủ-đề>/README.md`) là nơi hiểu biết về một vấn đề lớn dần. Bài tổng hợp những gì đã biết: chỗ đồng thuận, chỗ mâu thuẫn, hệ quả cho Safeguard và điều còn thiếu. Mỗi luận điểm dẫn tới căn cứ. Khi một câu hỏi con đủ lớn, nó được tách thành bài con trong cùng thư mục.
- **Căn cứ** gồm ghi chú nguồn, kết quả thực nghiệm và quyết định. Mỗi căn cứ chỉ ghi đầy đủ ở một nơi. Bài tổng hợp được tự do kết hợp nhiều căn cứ để tạo hiểu biết mới, miễn là dẫn về căn cứ, không chép lại nguyên văn.
- **Tầng đọc:** tổng thể → chủ đề → cơ chế → phương pháp → bằng chứng → chi tiết kỹ thuật. Có thể đi tắt hoặc đi ngược.
- **Chủ đề chỉ là điểm xuất phát.** Khi hiểu biết thay đổi, nhóm được thêm, tách, gộp hoặc tổ chức lại chủ đề. Khi làm vậy:
  - Chuyển tệp sao cho git giữ được lịch sử.
  - Sửa các liên kết bị ảnh hưởng (tìm bằng `rg`).
  - Ghi một dòng vào mục "Lịch sử hiểu biết" của [system/overview.md](system/overview.md).

Thiết kế và căn cứ của cách tổ chức này nằm trong [documentation-system/](documentation-system/README.md).

## Quy ước ngắn

Chỉ giữ những quy ước có công dụng rõ ràng.

- **Ngôn ngữ:** viết tiếng Việt có dấu. Thuật ngữ không dịch được chính xác thì ghi tiếng Anh trong ngoặc hoặc dùng thẳng tiếng Anh. Tên tệp và thư mục dùng tiếng Anh không dấu.
- **Đầu mỗi tài liệu** có tóm tắt hiểu biết hiện tại cùng điều kiện quan trọng. Bài chủ đề có thêm dòng `Bí danh:` và `Rà soát lần cuối:`.
- **Nhãn mức tin cậy:** đặt ngay tại khẳng định quan trọng. Các nhãn là: **Dữ kiện**, **Suy luận**, **Giả định**, **Giả thuyết**, **Đề xuất**, **Quyết định (D…)**, **Chưa biết**.
- **Mã ổn định** chỉ dùng cho những đơn vị được dẫn tới nhiều lần:
  - `Q-nnn` câu hỏi, `HYP-nnn` giả thuyết, `ASM-nnn` giả định. Chúng nằm trong mục "Câu hỏi và giả thuyết" của bài chủ đề.
  - `D<n>` quyết định, nằm trong [decisions.md](decisions.md).
  - `EXP-nnn` thực nghiệm, `MTH-nnn` phương pháp, `DS-nnn` bộ dữ liệu.
  - Mã không bao giờ dùng lại. Bài chủ đề và khái niệm dùng đường dẫn, không cần mã.
- **Mức hình thức hóa đi theo mức hiểu biết.** Câu hỏi hay giả thuyết được phép bắt đầu ở trạng thái `phác thảo`. Khi chúng đủ rõ để kiểm chứng, hoặc khi được dùng làm căn cứ, mới bổ sung tiêu chí trả lời hoặc điều kiện bác bỏ.
- **Trạng thái:**
  - Câu hỏi: `phác thảo | mở | đã trả lời | bỏ`.
  - Giả thuyết: `phác thảo | mở | được ủng hộ | bị bác bỏ | chưa kết luận | bỏ`.
  - Giả định: `đang dùng | đã xác nhận | sai`.
  - Mỗi lần đổi trạng thái, ghi một dòng ngay dưới mục: `<ngày>: <cũ> → <mới> (<căn cứ>)`.
- **Liên kết có nghĩa:** ghi rõ quan hệ, ví dụ "ủng hộ HYP-003", "phản bác …", "đo bằng MTH-001", "phụ thuộc …", "thay thế …".
- **Truy nguyên thay đổi:**
  - Từng dòng: git, theo các mốc commit.
  - Thay đổi về ý nghĩa: mục "Lịch sử hiểu biết" trong bài chủ đề.
  - Quyết định: [decisions.md](decisions.md), chỉ ghi thêm.
- **Phân tích dẫn tới một quyết định** nằm dưới tiêu đề cố định `Phân tích cho D<n>` trong bài chủ đề liên quan. Sau khi quyết định được ghi, phần này không viết lại. Bằng chứng mới ghi ở mục khác và dẫn ngược về nó.
- **Đề xuất đang chờ duyệt** nằm trong bài chủ đề, ghi rõ "đang chờ duyệt". Quyết định chấp nhận hay bác bỏ được ghi vào [decisions.md](decisions.md).
- **Ai sửa:**
  - `state.md`, `decisions.md`, `vision.md`: chỉ Research Lead, sau khi người dùng duyệt.
  - Các tài liệu còn lại: mọi thành viên. Mỗi bài chủ đề chỉ một người sửa tại một thời điểm, vì lịch sử git chỉ có tại các mốc commit.

### Riêng tư và an toàn

- Không đưa dữ liệu cá nhân thật vào tài liệu: số tài khoản, số điện thoại, tên người, nội dung hội thoại thật. Nếu cần nêu ví dụ, thay giá trị thật bằng giá trị đã che.
- Mẫu dữ liệu thật chỉ dẫn bằng mã bộ dữ liệu và mã mục, ví dụ `DS-001#<mã mục>`. Dữ liệu thô nằm ngoài git.
- Được dùng ví dụ do nhóm tự viết, nhưng phải gắn nhãn **ví dụ tổng hợp**.
- Đường dẫn lừa đảo ghi ở dạng vô hiệu, ví dụ `hxxp://example[.]com`. Không mở chúng.
- Không ghi token, khóa, mật khẩu hay thông tin truy cập.

## Tài liệu cũ

Thư mục [legacy/](legacy/) cùng các tệp `evaluation/datasets.md`, `README.md` ở gốc repo và mã nguồn hiện có là **chưa kiểm chứng, chỉ để tham khảo**. Thông tin trong đó, khi đã kiểm chứng, được ghi lại vào nơi phù hợp trong `docs/`. Nhận định đã kiểm về mã nguồn hiện có nằm ở [sources/g3m-codebase-2026-12-03.md](sources/g3m-codebase-2026-12-03.md).
