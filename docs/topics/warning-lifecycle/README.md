# Tạo, cập nhật và thu hồi cảnh báo theo căn cứ còn hiệu lực bằng cách nào?

Khi có thông tin mới, Safeguard xét lại căn cứ còn hiệu lực và tổn hại người dùng có thể gặp. Theo [Vision](../../vision.md), Safeguard cập nhật hoặc rút nhận định. Nền tảng quyết định có cảnh báo hay không và chịu trách nhiệm giữ, sửa hay gỡ lời đã hiển thị theo chính sách, quyền và khả năng của mình. Chẳng hạn, tên bên nhận tiền có thể khác tên bên phát hành hóa đơn, nhưng lời nhắc chờ xác minh cũng có thể khiến người thanh toán hợp lệ lỡ hạn. [Tiêu chí đủ căn cứ](alert-sufficiency.md) · [Phản ví dụ T4](../design-space/action-point-advice.md)
Bí danh: warning lifecycle, cập nhật cảnh báo, cap nhat canh bao, thu hoi canh bao, truth maintenance, TMS, belief revision, thu hồi cảnh báo, revocation, vong doi canh bao
Rà soát lần cuối: 2026-12-09

## Vì sao quan trọng với Safeguard

- Cảnh báo là một hình thức can thiệp mà nền tảng có thể hiển thị cho người dùng.
- Một lời cảnh báo vẫn hiển thị sau khi có đính chính có thể khiến người dùng tiếp tục hành động theo thông tin cũ.

## Hiểu biết hiện tại

Theo [Vision, mục 2](../../vision.md#2-ranh-giới-hệ-thống), Safeguard có thể không nhận được sự kiện làm mất hiệu lực căn cứ. Ngay cả khi lõi đã cập nhật hoặc rút nhận định, nền tảng vẫn phải quyết định cách xử lý cảnh báo và có thể gặp giới hạn khi thực hiện. Cần đo riêng từng khâu.

**Bối cảnh lịch sử.** Bản tổng hợp ngày 04/12 dưới đây còn gộp quyết định cảnh báo và quyền gửi vào Safeguard. Giữ nguyên cách diễn đạt để đối chiếu Q-014 và HYP-004.

Tổng hợp từ [tích hợp và quyền riêng tư](../integration-privacy/README.md#hệ-quả-cho-các-chủ-đề-khác) và [đo lường](../evaluation/README.md) (2026-12-04).

- **Suy luận.** "Thu hồi cảnh báo" gồm ít nhất ba việc khác nhau:
  - Safeguard nhận ra căn cứ đã mất hiệu lực.
  - Safeguard tính lại và đổi quyết định.
  - Nền tảng thực sự giao, sửa hoặc gỡ cảnh báo trước người xem.
  Mỗi việc có thể thất bại riêng, nên cần được theo dõi và đo riêng.
- **Dữ kiện từ nguồn.** Không phải nền tảng nào cũng gửi sự kiện sửa hoặc xóa tin. Cửa sổ gửi tin có giới hạn, ví dụ 24 giờ hoặc 7 ngày tùy luồng. [Bảng so sánh mô hình tích hợp](../integration-privacy/README.md#so-sánh-các-mô-hình-tích-hợp).
- **Suy luận.** Do đó Safeguard có thể không biết căn cứ đã mất (xem HYP-004), hoặc biết nhưng không còn quyền gửi để gỡ cảnh báo (xem Q-014). Thiết kế vòng đời cảnh báo phải tính cả hai trường hợp, không chỉ tính trường hợp lý tưởng.
- **Đề xuất, độ tin cậy trung bình.** Chấm vòng đời bằng hai lớp nhãn:
  - Kết quả hồi cứu của cả hội thoại.
  - Lúc nào cảnh báo có đủ căn cứ, cần được cập nhật, hoặc cần được thu hồi.
  Lý do: hai hệ thống có thể cảnh báo sớm như nhau, nhưng một trong hai vẫn treo cảnh báo sau khi căn cứ đã mất. [Giao thức đo](../evaluation/temporal-evaluation.md).

- **Suy luận.** Xóa, sửa, hết hiệu lực, mất hỗ trợ và có phản chứng có thể dẫn tới những đánh giá khác nhau. Ví dụ, khi hệ mất quyền dùng một nguồn, nó phải xét lại trên phần căn cứ còn được phép. Riêng sự kiện mất quyền chưa xác định mệnh đề ngoài đời đúng hay sai, hoặc người xem còn thấy cảnh báo nào. [Thay đổi của thông tin và căn cứ](information-change.md)
- **Đề xuất.** Một cảnh báo liên quan tới ba đại lượng xác suất khác nhau, theo [Q-005](../reasoning/README.md):
  - xác suất cảnh báo đủ căn cứ *tại lúc này*;
  - xác suất biến cố lừa đảo *xảy ra trong một cửa sổ về sau*;
  - xác suất một mệnh đề giải thích được nguồn hỗ trợ.
  Mỗi đại lượng có mẫu số và cách gắn nhãn riêng. Khi cảnh báo có thể làm đổi hành vi, cần nêu rõ đang ước nguy cơ nếu im lặng hay nguy cơ khi hiển thị. EXP-003 đối chiếu hai nhánh trên ca hư cấu để kiểm giao thức đo. Tác dụng lên người thật còn chưa biết. [Phạm vi EXP-003](../../experiments/EXP-003-closed-loop-minimal/results.md#tái-lập-và-phạm-vi)

- **Đề xuất** (từ [nền tảng mô phỏng](../simulated-platform/README.md#hệ-quả-cho-các-chủ-đề-khác)). Khi đo việc gỡ cảnh báo, "nền tảng đã tiếp nhận yêu cầu gỡ" và "người xem không còn thấy cảnh báo" là hai mốc riêng. Báo cáo cần nói rõ đã kiểm tới mốc nào.
- **Suy luận.** Hai tài liệu giống nhau có thể chỉ tới hai bên nhận khác nhau. Độ giống giúp tìm tài liệu để kiểm. Căn cứ cần phù hợp với câu định nói, kể cả khi chỉ đủ để nêu một điểm chưa xác minh. [Tiêu chí đủ căn cứ](alert-sufficiency.md#3-hợp-đồng-tiêu-chí-đề-xuất)

## Câu hỏi và giả thuyết

### HYP-003 — Mô hình theo dõi căn cứ kiểu truth maintenance system áp dụng được cho kết luận do mô hình sinh ra
Trạng thái: phác thảo

Đây là một ứng viên cho R5 và R8; lập luận có phản bác (họ D) là ứng viên khác chưa so ([tổng hợp](../reasoning/evidence-forms-capabilities-methods.md)).

### ASM-002 — Khi căn cứ bị xóa, cảnh báo cần gỡ hay giữ? (giả định nhãn cho EXP-001)
Trạng thái: đang dùng, dưới hai biến thể; **chỉ là một cách đặt vấn đề**, không phải khung bắt buộc (xem [thay đổi của thông tin và căn cứ](information-change.md): "xóa" tách theo tác nhân và theo quyền dùng, nên L-gỡ và L-giữ là hai chính sách trong số nhiều). **Giả định.** Gỡ hay giữ là quy tắc chính sách. L-gỡ: căn cứ duy nhất bị xóa thì gỡ. L-giữ: xóa bởi bên gửi không làm mất căn cứ đã quan sát. EXP-001 chấm cả hai và không chọn biến thể nào ([kế hoạch](../../experiments/EXP-001-lifecycle-scoring/plan.md)). Chọn hành vi cho Safeguard là câu hỏi mở, có thể cần ý định của người dùng vì chạm tới hành vi sản phẩm và tới quy định về lưu dữ liệu đã bị xóa ([Q-011](../integration-privacy/processing-conversation-data.md)).

## Điều còn thiếu

- Tổng quan về TMS và AGM belief revision: đã có phần đầu (từ vựng sửa đổi, cập nhật, cơ sở niềm tin) trong [thay đổi của thông tin và căn cứ](information-change.md); còn thiếu nguồn gốc Doyle và de Kleer, và động học lập luận.
- Tổng quan về cách các hệ thống cảnh báo hiện có xử lý việc rút lại cảnh báo.

## Lịch sử hiểu biết

- 2026-12-04: khởi tạo.
- 2026-12-04: tổng hợp hệ quả từ nghiên cứu tích hợp (Q-010) và đo lường (Q-012, Q-013): tách ba bước của việc thu hồi; nêu hai trường hợp không biết căn cứ đã mất, và biết nhưng không còn quyền gửi.
- 2026-12-05: thêm phân biệt mất hỗ trợ với bị phản bác, và hai xác suất của một cảnh báo (từ Q-003, Q-004, Q-005).
- 2026-12-05: thêm hai mốc của việc gỡ cảnh báo, và phân biệt độ giống, độ chắc, xác minh (từ Q-002, Q-016, Q-017).
- 2026-12-05: thống nhất với chủ đề suy luận: ba đại lượng thay vì hai (theo kiểm chéo của Reviewer).
- 2026-12-05: thêm ASM-002 về hành động khi căn cứ bị xóa, theo kết quả Reviewer kiểm kế hoạch EXP-001.
- 2026-12-07: thêm bài [thay đổi của thông tin và căn cứ](information-change.md): năm loại thay đổi, hướng giải, luật xóa VN và GDPR, yêu cầu V1–V8, quyết định ngoài kỹ thuật, câu hỏi Q-021 đến Q-027 (ID tạm). Theo yêu cầu của người dùng (seq 1913) không mặc định gỡ hay giữ.
- 2026-12-09: đối chiếu T4 và EXP-003 để phân biệt căn cứ cho lời cảnh báo với hệ quả của việc hiển thị.
