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

## Đọc D1–D35 theo hiệu lực hiện hành

[Trạng thái](state.md) cho biết đội có thể làm gì hôm nay. [Nhật ký](decisions.md) giữ nguyên điều người dùng đã quyết tại từng thời điểm. Một mục ghi “accepted” có thể mô tả một giai đoạn đã qua hoặc một phép thử đã đóng.

| Căn cứ | Phần đang chi phối công việc và phần đã khép lại |
|---|---|
| D37 | Xây và duy trì nền tảng nhắn tin cục bộ và Inspector theo D18. [Phạm vi và nghiệm thu](project/interactive-messaging.md#phân-tích-cho-d37) |
| D38 | Mở rộng nền tảng nhắn tin theo ba đợt, mỗi đợt qua D18. [Phương án đã duyệt](project/messaging-platform-proposal.md#phân-tích-cho-d38) |
| D35 | Phát triển hệ thống nghiên cứu tích hợp qua các phiên bản đo được, theo Vision và phạm vi nguyên mẫu hiện hành. [Phương án đường chạy đầu và tiêu chí hoàn thành](project/vision-to-evidence.md#phân-tích-cho-d35) |
| D1, D17, D20 | Đã đi từ hiểu bài toán (D1), qua thăm dò khoa học và kỹ thuật (D17), sang thiết kế hệ thống ở mức khái niệm (D20). Mã cũ vẫn là nguồn tham khảo. D17 vẫn giao Lead cập nhật trạng thái, ghi quyết định đã xác lập và phân biệt kết quả nghiên cứu với phê duyệt. D20 cho tiếp tục nghiên cứu khi cần. Ba ứng viên là bối cảnh lúc chuyển giai đoạn; đội được giữ, sửa, loại hoặc tìm hướng khác theo Vision. |
| D2, D5, D7, D8, D15, D31, D33 | Vision chính thức; xử lý phía máy chủ, tích hợp với nhà vận hành và nghiên cứu trên nền tảng mô phỏng. Phân biệt quyền quan sát với năng lực xử lý, chỉ đặt tiêu chí khi có căn cứ. Hiểu tình huống có thể dẫn tới nhận diện nguy cơ và ngược lại. Chọn công việc theo năng lực cần hiện thực hóa. |
| D3, D4, D6, D14, D21 | Tổ chức tri thức theo chủ đề, giữ trạng thái và nhật ký quyết định; tự nghiên cứu, so sánh công nghệ và commit tài liệu trên `g3m`. Bối cảnh giai đoạn đầu của D6 đã qua. Bốn vùng vấn đề D14 và chuyên môn của các vai D21 hướng dẫn lựa chọn theo nhu cầu, không ấn định kiến trúc, trình tự hay số người tham gia. |
| D9, D11, D18, D34 | D9 cấp phép riêng cho EXP-001, nay đã xong. D11 áp dụng các giới hạn của D9 cho thực nghiệm tiếp theo và nguyên mẫu hẹp, đồng thời giao Lead việc vận hành. D18 quy định cách chọn, đăng ký, duyệt trước chạy và kiểm độc lập sau chạy. D34 khôi phục quyền tự chọn trong phạm vi đó. Ngân sách và quyền dịch vụ của từng lô không chuyển sang lô mới. |
| D10, D19 | Việc tổ chức lại kho theo D10 đã thực hiện; giữ khả năng phục hồi, truy xuất hiện vật và nguyên tắc tái sử dụng có căn cứ. Lệnh dọn kho khi ấy không cấp quyền xóa mới. D19 vẫn cho nghiên cứu tài liệu miền công khai trong phương án B, với giới hạn quyền và dữ liệu đã ghi. [Mốc lưu mã cũ](project/legacy-archive.md) |
| D12, D13, D16 | Ngoại lệ Jev và trần 1 USD của D12 chỉ dành cho EXP-006, đã dừng ở tập phát triển theo D13. Nguyên tắc đi từ năng lực và giới hạn kết luận của D13 còn áp dụng. D16 đóng EXP-005 khi câu hỏi chính còn mở. [Kết quả từng lô](experiments/README.md) |
| D22, D23, D25, D27, D28 | EXP-007 hoàn tất chẩn đoán theo D22. D23 chỉ giao lập kế hoạch T2; D25 cho chạy EXP-008, đã dừng ở bước kiểm tối thiểu. D27 đồng ý mục tiêu và phương pháp đối chiếu, D28 cấp quyền riêng cho EXP-009, đã dừng trước phép so chính. Giữ kết quả và giới hạn diễn giải; các quyền, điều kiện dịch vụ và trần lượt của các lô ấy đã dùng xong trong phạm vi của chúng. [Hồ sơ thực nghiệm](experiments/README.md) |
| D24, D26, D32 | D24 khởi xướng skill quản lý tri thức. D26 xác lập dùng chung và đánh giá qua sản phẩm. D32 giữ nội dung đó, phân bổ knowledge-management và research-alignment cho cả bốn vai, project-state riêng cho Lead. Nạp theo nhiệm vụ; việc có chỉ dẫn kênh ở D26 không buộc nạp mọi skill trong mọi lượt. |
| D29, D30 | Hạ ưu tiên bước trích, khảo sát T4 và so E3/S1 là lựa chọn cho chặng đó. D34 kết thúc giới hạn chỉ làm trên giấy. Những phân tích ấy vẫn dùng được để chọn câu hỏi theo D31 và D33; chúng không ấn định ứng viên hay thứ tự làm việc hôm nay. |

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
  - Theo D17, chỉ Research Lead sửa `state.md` và `decisions.md`. Lead tự cập nhật trạng thái thực tế và sửa mô tả lỗi thời. Khi ghi một quyết định, Lead dẫn về điều người dùng thực sự đã xác lập; không cần xin duyệt lại việc ghi. Chuyển giai đoạn, đổi phạm vi, căn cứ hoặc quyết định thuộc thẩm quyền người dùng vẫn cần người dùng quyết.
  - Với `vision.md`, D5 dành thay đổi ý nghĩa, mục đích, định hướng hoặc nguyên tắc cho người dùng duyệt. Nhóm tự xử lý cách diễn đạt, thuật ngữ và lỗi tài liệu; Lead phụ trách tệp.
  - Các tài liệu còn lại: mọi thành viên. Mỗi bài chủ đề chỉ một người sửa tại một thời điểm, vì lịch sử git chỉ có tại các mốc commit.

### Riêng tư và an toàn

- Không đưa dữ liệu cá nhân thật vào tài liệu: số tài khoản, số điện thoại, tên người, nội dung hội thoại thật. Nếu cần nêu ví dụ, thay giá trị thật bằng giá trị đã che.
- Mẫu dữ liệu thật chỉ dẫn bằng mã bộ dữ liệu và mã mục, ví dụ `DS-001#<mã mục>`. Dữ liệu thô nằm ngoài git.
- Được dùng ví dụ do nhóm tự viết, nhưng phải gắn nhãn **ví dụ tổng hợp**.
- Đường dẫn lừa đảo ghi ở dạng vô hiệu, ví dụ `hxxp://example[.]com`. Không mở chúng.
- Không ghi token, khóa, mật khẩu hay thông tin truy cập.

## Tài liệu cũ

Thư mục [legacy/](legacy/) cùng các tệp `evaluation/datasets.md`, `README.md` ở gốc repo và mã nguồn hiện có là **chưa kiểm chứng, chỉ để tham khảo**. Thông tin trong đó, khi đã kiểm chứng, được ghi lại vào nơi phù hợp trong `docs/`. Nhận định đã kiểm về mã nguồn hiện có nằm ở [sources/g3m-codebase-2026-12-03.md](sources/g3m-codebase-2026-12-03.md).
