# Đề xuất thực nghiệm Q-023 và Q-024

**Trạng thái: không duyệt thực nghiệm; Q-024 làm phân tích trên giấy.** Đề xuất xuất phát từ các năng lực V1–V8 trong khung R1–R10. [Thay đổi thông tin, bản `66a8106`](information-change.md), [khung năng lực](../reasoning/evidence-forms-capabilities-methods.md#2-năng-lực-cần-có).

**Khuyến nghị.** Q-024: làm trước bước phân tích trên giấy (bảng khả phân biệt): với mỗi loại thay đổi và mỗi điều kiện quan sát mà nền tảng có thể cung cấp, hệ có đủ thông tin để phân biệt không, và cần nhớ gì về quá khứ để đạt V4, V7. Chỉ đề xuất thực nghiệm nếu bảng đó để lại một quyết định chưa phân định, và khi có giả định về tín hiệu nền tảng (Q-027, Q-010). Q-023: hoãn như trên; giới hạn ở dẫn xuất tất định.

[Bảng phân tích Q-024 trên giấy](q024-paper-analysis.md).

## Câu hỏi và quyết định thiết kế

- **Q-023 — Chi phí xóa (V5, V6, V8 / R10).** Trong kho và các dẫn xuất thuộc phạm vi thử, mất bao nhiêu công để đạt trạng thái tương đương với trường hợp mục bị xóa chưa từng đến, kể cả khi quan hệ còn một gốc hỗ trợ khác? Dùng kết quả để chọn giữa dựng lại và duy trì chỉ mục phụ thuộc phục vụ xóa tăng dần. Nếu cách dựng lại đã đáp ứng ngân sách dự kiến, dừng ở đó. Chỉ cân nhắc chỉ mục khi cách đó vẫn đạt tiêu chí xóa và lợi ích về độ trễ đáng với chi phí lưu và duy trì.
- **Q-024 — Phân biệt khi đánh giá lại (V1–V4, V7 / R1, R5, R8).** Tại từng mốc hệ biết, bộ đánh giá có đủ thông tin để chỉ ra điều đã đổi, căn cứ còn dùng được, quan hệ còn hỗ trợ hay phản bác và trạng thái V4 tương ứng không? Hai cách dùng cùng thông tin và quy tắc tất định cho cùng kết quả hiện tại (V3). Quyết định cần phân tích là có cần theo dõi quyền và quan hệ riêng để đạt V4 và V7, và dữ liệu quá khứ nào được phép giữ. Chính sách giữ hay gỡ cảnh báo vẫn là quyết định sản phẩm.

## Việc phân tích được trước khi đo

Với phép dẫn xuất xác định, ước công dựng lại từ số bản ghi còn dùng, quy tắc áp dụng và chi phí lập lại chỉ mục. Khi có chỉ mục ngược, riêng bước tìm phần bị ảnh hưởng tỷ lệ với số mục và số liên kết thực sự duyệt. Phải cộng phần tái suy diễn, xử lý nhiều đường hỗ trợ, ghi kho và duy trì chỉ mục khi nhận dữ liệu. Nếu các ước lượng đủ để chọn phương án, bỏ phép đo Q-023. Với Q-024, lập bảng kết quả kỳ vọng theo quyền, mốc biết và quan hệ. Hai luồng cho hệ cùng thông tin tại cùng mốc thì hệ thiếu căn cứ để phân biệt chúng tại mốc đó. Kiểm vài cặp trên giấy trước. Nếu việc đó đã giải quyết được quyết định, dừng. [Duy trì phụ thuộc và khung nhìn](../../sources/incremental-maintenance-and-truth-maintenance.md), [tính lại theo mốc biết](../information-network/incremental-review.md).

## Dữ liệu từng cân nhắc

Luồng sự kiện tự dựng đã mang sẵn loại thay đổi ("bản sửa", "mất quyền đọc", "thông báo từ nguồn"), nên "phân biệt đúng loại thay đổi" sẽ chủ yếu đo cách người viết đã mã hóa sự kiện. Suy ra loại thay đổi từ cái nền tảng thực sự cho thấy phụ thuộc Q-027 và Q-010. Phác thảo ca dưới đây được giữ làm tham chiếu cho đề xuất ban đầu.

- Khoảng 10–14 luồng sự kiện hư cấu ngắn, ghép thành cặp cùng xuất phát điểm, mỗi cặp đổi một yếu tố. Dùng bản ghi có nguồn, bản sửa, mốc quan sát và hiệu lực, quyền đọc và thông báo ngắn từ nguồn. Hội thoại đầy đủ chỉ cần nếu câu hỏi sau này chuyển sang nhận biết thay đổi từ hội thoại. Bộ ca và bộ chấm cũ thiếu nhãn và đối chứng cho hai câu này.
- Phủ đủ xóa, sửa, mất hiệu lực, mất hỗ trợ và phản chứng. Với xóa, đặt ca bên gửi gỡ, chủ thể yêu cầu xóa, hết hạn lưu và nền tảng dọn dẹp. Thêm mất quyền đọc khi mục vẫn tồn tại và một cặp xóa có hoặc thiếu thông báo. Có ca mất căn cứ duy nhất, ca còn đường hỗ trợ độc lập và ca phản chứng làm đứt mối nối. Ghi riêng nguyên nhân và hệ quả để ca cuối có thể mang cả hai nhãn. Có cặp cùng mức cảnh báo nhưng khác lý do để phép đo buộc phải xét căn cứ.
- Với Q-023, chỉ áp phép kiểm xóa sạch khi chính sách mô phỏng yêu cầu xóa; mỗi nguồn xóa có điều kiện quyền và quan sát riêng. Dùng dấu nhận biết hư cấu và hai cấu trúc phụ thuộc, một chuỗi ngắn và một nhóm có nhiều gốc. Khi cần đo chi phí, thay đổi riêng kích thước kho và kích thước phần bị ảnh hưởng.

## Phép so từng cân nhắc

Hai cách so là hai cách tổ chức đánh giá: duy trì quan hệ (gần họ B) và tính lại. Tài liệu về phản chứng dưới đây dùng để phân biệt nghĩa của quan hệ; họ D (lập luận có phản bác) chưa được đưa vào phép so.

- **Q-023.** Hoãn đến khi có biểu diễn ứng viên, phạm vi xóa trong mô phỏng và ngưỡng chi phí có thể làm đổi cách cập nhật. Phép so chỉ áp dụng cho **dẫn xuất tất định**. Vector nhúng (embedding), bộ nhớ đệm prompt và đầu ra mô hình nằm ngoài phạm vi. So dựng lại từ dữ liệu còn dùng với xóa tăng dần theo dòng nguồn gốc, trên cùng biểu diễn và ngữ nghĩa dẫn xuất. Đối chiếu trạng thái sau xóa với lần phát lại bỏ mục đó ngay từ đầu, giữ các quan sát độc lập. Kiểm kho, chỉ mục, quan hệ, bản trung gian và đầu ra truy vấn trong phạm vi. Tìm cả dấu nhận biết lẫn quan hệ còn phụ thuộc vào mục đã xóa, đồng thời kiểm quan hệ vẫn có gốc hỗ trợ. Nếu được giữ nhật ký xác nhận theo V8, khai báo phần đó ngoài phép so trạng thái và kiểm riêng rằng nhật ký không chứa nội dung hay liên kết tới mục đã xóa. Chỉ so chi phí giữa các cách đạt phép kiểm, gồm số lượt đọc, ghi và tính lại, thời gian xóa, dung lượng và công duy trì chỉ mục. [Mô hình xóa](../../sources/deletion-compliance-and-machine-unlearning.md).
- **Q-024.** So theo dõi tường minh quyền và quan hệ hỗ trợ, phản bác với đánh giá trực tiếp từng lần từ cùng dữ kiện quan sát. Cách đầu kiểm lợi ích của việc giữ các mối nối để giải thích. Cách sau kiểm mức có thể đạt khi đọc lại đầu vào mà không duy trì các mối nối. Giữ nhãn kỳ vọng ngoài đầu vào. Chấm tay từng mốc theo loại thay đổi, căn cứ và mối nối còn được dùng, trạng thái V4 theo quy tắc thử đã ghi trước và lý do có thể tiết lộ. Ghi riêng lỗi nhầm mất hỗ trợ thành bị bác và viện dẫn mục đã mất quyền. Dùng nhãn “chưa biết” khi dữ kiện quan sát chưa đủ. Đối chiếu với tính lại đầy đủ trên tiền tố được phép dùng (V3). Với bộ đánh giá không tất định, so phân phối qua các lần lặp với dung sai khai báo trước. Hai cách dùng cùng quy tắc tất định chỉ cho kết quả về cách tổ chức đánh giá. Chỉ cân nhắc mô hình cục bộ sẵn có nếu cần kiểm riêng bước hiểu thông báo ngắn. [Phân biệt hai loại phản chứng](../../sources/argumentation-defeasible-and-claim-verification.md).

## Công sức và giới hạn

**Ước lượng ban đầu.** Nửa đến một ngày công cho thực nghiệm Q-024 chỉ là cận dưới. Bộ phát lại EXP-001 thiếu các loại sự kiện cần cho phép thử và chưa có công cụ phát lại phù hợp. Phân tích trên giấy dự kiến vài giờ, không phát sinh chi phí. Q-023 từng được ước một đến hai ngày công khi có biểu diễn ứng viên dùng được. Các ước lượng thực nghiệm cần xem lại nếu sau này có lý do đề xuất chạy.

**Rủi ro chuyển sang thực tế.** Ca tự dựng dễ lộ đáp án qua tên sự kiện, thứ tự cố định hoặc cấu trúc hợp với một họ phương pháp. Chốt nhãn trước khi xem kết quả, giữ siêu dữ liệu nền tảng thực sự có thể cung cấp, đổi cách diễn đạt và thứ tự đến, giữ riêng vài mẫu có cấu trúc phụ thuộc khác để đối chiếu sau cùng. Báo theo từng loại lỗi và điều kiện quan sát. Kết quả chỉ áp dụng cho luồng, phạm vi trạng thái và mức tải đã thử; chưa đại diện cho hội thoại thật, tích hợp hay nghĩa vụ xóa trên nền tảng thật.
