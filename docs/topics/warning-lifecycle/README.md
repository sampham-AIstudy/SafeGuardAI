# Tạo, cập nhật và thu hồi cảnh báo theo căn cứ còn hiệu lực bằng cách nào?

Tóm tắt: khi thông tin thay đổi, cảnh báo phải được đánh giá lại, cập nhật hoặc thu hồi, và phải truy được nó dựa trên căn cứ nào. Đã có lời giải ở dạng khác: hệ duy trì tính nhất quán (truth maintenance system) và điều chỉnh niềm tin (belief revision) theo dõi căn cứ và hủy các kết luận phụ thuộc khi căn cứ mất hiệu lực (**Suy luận**). Câu hỏi còn lại là chúng có hợp với kết luận do mô hình sinh ra hay không. Từ 2026-12-07, bài [thay đổi của thông tin và căn cứ](information-change.md) tách năm loại thay đổi (xóa, sửa, mất hiệu lực, mất hỗ trợ, phản chứng) và trục quyền dùng, và không mặc định gỡ hay giữ; chưa Reviewer kiểm.
Bí danh: warning lifecycle, cập nhật cảnh báo, cap nhat canh bao, thu hoi canh bao, truth maintenance, TMS, belief revision, thu hồi cảnh báo, revocation, vong doi canh bao
Rà soát lần cuối: 2026-12-07

## Vì sao quan trọng với Safeguard

- Cảnh báo là đầu ra mà người dùng nhìn thấy.
- Cảnh báo sai mà không được rút lại sẽ làm mất niềm tin của người dùng.

## Hiểu biết hiện tại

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

- **Đề xuất, cập nhật 2026-12-07.** Bài [thay đổi của thông tin và căn cứ](information-change.md) phân tích sâu hơn năm loại thay đổi và bốn trục (sự thật, điều hệ biết, quyền dùng, sức nặng căn cứ), kèm các hướng giải có sẵn, luật xóa của Việt Nam đối chiếu GDPR, yêu cầu V1–V8 và các quyết định không thuộc kỹ thuật. Bullet kế tiếp (hai lý do) đúng nhưng gộp xóa, hết hiệu lực và mất quyền vào "mất hỗ trợ"; bài mới tách chúng.
- **Đề xuất, tin cậy trung bình** (từ [mạng thông tin](../information-network/README.md#hệ-quả-cho-các-chủ-đề-khác) và [suy luận](../reasoning/README.md#hệ-quả-cho-các-chủ-đề-khác)). Có hai lý do khác nhau để thay đổi một cảnh báo, và chúng có thể cần hành động hiển thị khác nhau:
  - Căn cứ **mất hỗ trợ**: bị xóa, mất hiệu lực, hoặc không còn được phép dùng.
  - Căn cứ **bị phản bác**: có phản chứng.
  Trình tự đề xuất: rà các căn cứ đã mất ở biểu diễn, đánh giá mới bằng những căn cứ còn được phép, rồi mới so với cảnh báo cũ để chọn thao tác hiển thị.
- **Đề xuất.** Một cảnh báo liên quan tới ba đại lượng xác suất khác nhau, theo [Q-005](../reasoning/README.md):
  - xác suất cảnh báo đủ căn cứ *tại lúc này*;
  - xác suất biến cố lừa đảo *xảy ra trong một cửa sổ về sau*;
  - xác suất một mệnh đề giải thích được nguồn hỗ trợ.
  Mỗi đại lượng có mẫu số và quy trình gắn nhãn riêng, nên hiệu chỉnh của từng đại lượng phải đo riêng. Xác suất "xảy ra về sau" bị chính cảnh báo tác động, nên chỉ đo được đúng nghĩa trong thử vòng kín.

- **Đề xuất** (từ [nền tảng mô phỏng](../simulated-platform/README.md#hệ-quả-cho-các-chủ-đề-khác)). Khi đo việc gỡ cảnh báo, "nền tảng đã tiếp nhận yêu cầu gỡ" và "người xem không còn thấy cảnh báo" là hai mốc riêng. Báo cáo cần nói rõ đã kiểm tới mốc nào.
- **Đề xuất** (từ [biểu diễn](../representation/README.md#hệ-quả-cho-các-chủ-đề-khác)). Độ giống giữa hai bằng chứng, độ chắc của kết quả trích xuất và việc đã xác minh được mệnh đề là ba đại lượng khác nhau. Một cảnh báo chỉ nên dựa vào loại thứ ba. Ví dụ: hai tài liệu gần như giống nhau vẫn có thể chỉ tới hai người nhận tiền khác nhau.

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
