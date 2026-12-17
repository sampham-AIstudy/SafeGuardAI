# Phần nào của biểu diễn là dữ kiện, phần nào đã là diễn giải?

Tóm tắt: **Suy luận, tin cậy cao về nguyên tắc.** Điều Safeguard quan sát, điều một nguồn khẳng định và kết luận Safeguard rút ra có địa vị khác nhau. Đánh phiên bản và tái tạo giúp kiểm tra phép biến đổi. Để kiểm tra tự củng cố, phải truy được cả nguồn gốc lẫn ảnh hưởng qua cấu hình, truy xuất và bộ nhớ. **Đề xuất.** Giữ vai trò, phạm vi quan sát, thời gian và căn cứ bên cạnh mỗi thông tin trọng yếu. Kiểm tra bằng cách giữ đầu vào cố định và chỉ thay lịch sử đánh giá. Xem [mô hình và phép thử](evidence-lineage-and-feedback.md).
Bí danh: fact vs interpretation, provenance, data lineage, bitemporal, event sourcing, confirmation bias, trích xuất, dữ kiện, diễn giải, nguồn gốc dữ liệu, phạm vi quan sát, hiệu lực, hai trục thời gian, vòng tự củng cố, trich xuat, du kien, dien giai, nguon goc du lieu, pham vi quan sat, hieu luc, hai truc thoi gian, vong tu cung co, thien kien xac nhan
Rà soát lần cuối: 2026-12-04

[Khi nhiều tin cùng nói một điều, điều gì đã được xác nhận?](loi-ke-va-xac-nhan.md) đối chiếu bằng chứng về quy lời, sao chép, xác nhận độc lập và lời phản đối có chung một phần nguồn (D40, 14/12/2026).

## Vì sao quan trọng với Safeguard

- [Vision, căn cứ và khả năng xét lại](../../vision.md#căn-cứ-và-khả-năng-xét-lại) cho phép dùng suy luận khi xây dựng biểu diễn. Ranh giới cần kiểm tra là ảnh hưởng của giả thuyết và kết luận đánh giá tới biểu diễn dùng lại và tới lần đánh giá độc lập sau.
- Luồng tích hợp có thể chỉ thấy một đoạn hội thoại, hoặc không nhận được sự kiện sửa/xóa. Vì vậy, một bản ghi quan sát được cần cho biết điều gì đã nhận, ở đâu, lúc nào và qua quyền nào. [Hệ quả từ nghiên cứu tích hợp](../integration-privacy/README.md#hệ-quả-cho-các-chủ-đề-khác), [hiểu biết xuyên chủ đề](../../system/overview.md).

## Hiểu biết hiện tại

- **Dữ kiện từ nguồn.** W3C PROV ghi thực thể, hoạt động, tác nhân và quan hệ dẫn xuất. Nghiên cứu về nguồn gốc truy vấn còn phân biệt *lấy giá trị từ đâu* và *những đầu vào nào giải thích vì sao kết quả xuất hiện*. Hai góc này giúp kiểm một kết quả trích xuất và phát hiện căn cứ bị lặp qua nhiều bản sao. [W3C PROV](../../sources/w3c-prov-data-model.md), [Buneman, Khanna và Tan](../../sources/buneman-database-provenance-2001.md).
- **Dữ kiện từ nguồn.** Điều tra số phân biệt thu thập, kiểm tra/trích xuất và phân tích. Hồ sơ quản lý chứng cứ ghi ai giữ hoặc thao tác, còn kiểm tra toàn vẹn so các bản thu được. **Suy luận, tin cậy cao.** Có thể xác nhận “đã nhận ảnh có nội dung X” mà vẫn chưa xác nhận “X đúng”. Một bản chuyển tiếp là bản gốc *đối với lần Safeguard tiếp nhận*, còn nguồn ban đầu có thể chưa kiểm được. [NIST SP 800-86](../../sources/nist-forensic-process-sp800-86.md), [C2PA Explainer, §7.2](https://spec.c2pa.org/specifications/specifications/2.4/explainer/Explainer.html).
- **Suy luận, tin cậy cao.** Mốc nguồn nói thông tin có hiệu lực và mốc Safeguard có thể biết là hai câu hỏi riêng. Cần ghi thêm ý nghĩa timestamp và trạng thái phạm vi quan sát. Không thấy thay đổi chỉ cho biết chưa quan sát được thay đổi trong phạm vi đó. [Thời gian hai trục](../../sources/temporal-database-jensen-1992.md), [ví dụ nhận bản sửa muộn](evidence-lineage-and-feedback.md#hiệu-lực-và-phạm-vi-quan-sát).

## Các hướng và đánh đổi

| Hướng | Dùng để kiểm gì | Giới hạn |
|---|---|---|
| Truy nguyên theo phiên bản | Đi từ kết quả về đoạn nguồn, biến đổi và tác nhân. Nhận diện nhiều tín hiệu cùng một nguồn. [PROV](../../sources/w3c-prov-data-model.md) | Chất lượng phụ thuộc phần lịch sử được ghi. Lịch sử hợp lệ về cấu trúc chưa xác nhận nội dung đúng hay mọi ảnh hưởng đã được ghi. |
| Thời gian hai trục và phát lại | So bức tranh hệ thống thấy lúc đánh giá với bức tranh đã hiệu chỉnh sau đó. Có thể tái dựng từ các sự kiện đã thu. [Thời gian hai trục](../../sources/temporal-database-jensen-1992.md), [event sourcing](../../sources/fowler-event-sourcing.md) | Không tái dựng được sự kiện nguồn chưa nhận. Nhật ký đầy đủ tăng chi phí lưu giữ, xử lý đến muộn và quản lý dữ liệu hết quyền dùng. |
| So giả thuyết với căn cứ và phản chứng | So nhiều lời giải thích trên cùng tập căn cứ, chú ý chứng cứ có khả năng phân biệt. [Heuer và kiểm chứng của Dhami](../../sources/analysis-of-competing-hypotheses.md) | Nghiên cứu thực nghiệm về ACH cho kết quả pha trộn. Đây là thao tác phân tích bổ trợ, cần kiểm soát luồng dữ liệu để chặn việc kết luận cũ quay lại. |
| Kiểm soát đầu vào và phép thử đối chứng | Gắn vai trò và quyền sử dụng cho bản ghi, lọc trước khi truy xuất, kiểm cả các đường gián tiếp. So hai lần chạy chỉ đổi kết luận trước. [Giao thức đề xuất](evidence-lineage-and-feedback.md#ngăn-vòng-tự-củng-cố) | Cần kiểm tra độ bao phủ của dấu vết và các đường qua cache, chỉ mục hoặc chính sách thu thập. Kết quả trên tập thử có phạm vi giới hạn. |

## Câu hỏi và giả thuyết

### Q-001 — Nên phân tầng thông tin từ bản gốc tới diễn giải như thế nào?

Trạng thái: mở, đã trả lời một phần. **Tin cậy cao** về nhu cầu phân biệt vai trò. **Tin cậy trung bình** về phân tầng cụ thể cho Safeguard.

**Đề xuất.** Ghi riêng bốn vai trò lôgic gồm hiện vật quan sát, mệnh đề do nguồn hoặc bộ chuyển đổi đưa ra, liên kết suy diễn dùng chung có căn cứ, và kết luận rủi ro theo lần đánh giá. Một hiện vật có thể sinh nhiều mệnh đề. Lưu bền vững kết quả suy diễn dùng chung là khả thi về mặt mô hình nếu truy được đầu vào và kiểm được tính độc lập với kết luận đánh giá. [Bảng vai trò và điều kiện sử dụng](evidence-lineage-and-feedback.md#phân-tầng-theo-vai-trò).

2026-12-04: phác thảo → mở (đối chiếu PROV, nguồn gốc truy vấn và NIST).

### HYP-001 — Nếu mọi kết quả trích xuất có phiên bản và tạo lại được từ bản gốc, thì kiểm chứng được rằng giả thuyết không chi phối biểu diễn bền vững

Trạng thái: bị bác bỏ với tư cách điều kiện đủ. **Tin cậy cao** nhờ phản ví dụ lôgic. **Chưa kiểm** trên một triển khai Safeguard.

**Ví dụ tổng hợp.** Một bộ OCR xác định có hai cấu hình. Cấu hình được chọn dựa trên kết luận rủi ro cũ và chỉ giữ cách đọc phù hợp với kết luận đó. Với ảnh và cấu hình đã lưu, chạy lại luôn ra cùng kết quả. Ngay cả khi OCR luôn tạo cùng hai khả năng từ ảnh, việc dùng kết luận cũ để chọn khả năng nào được lưu vẫn làm đổi biểu diễn. Tái tạo từng kết quả trích xuất vì vậy chưa kiểm được quy tắc chọn và lưu. [Tái tạo và kiểm tra phụ thuộc](evidence-lineage-and-feedback.md#tái-tạo-và-kiểm-tra-tính-độc-lập).

2026-12-04: phác thảo → bị bác bỏ (phản ví dụ cho điều kiện đủ, chưa đo sản phẩm).

### Q-015 — Làm sao phát hiện và chặn việc kết luận cũ đi vào biểu diễn hoặc đánh giá độc lập qua đường gián tiếp?

Trạng thái: mở. **Đề xuất, tin cậy trung bình.** Kiểm soát đường ghi và tập đầu vào được phép, theo dõi ảnh hưởng gián tiếp qua cấu hình, sắp hạng, chỉ mục, cache và truy vấn. Tách tín hiệu dùng để tìm thêm bằng chứng khỏi nguồn của nội dung tìm được. Chỉ dùng kết quả cũ sau lần đánh giá mới khi so trạng thái cảnh báo cần hiển thị. [Cơ chế và phép thử](evidence-lineage-and-feedback.md#ngăn-vòng-tự-củng-cố).

2026-12-04: mở (cụ thể hóa điều kiện của tầm nhìn và HYP-001).

### HYP-005 — Giữ nguyên đầu vào được phép và thay kết luận cũ không làm đổi biểu diễn dùng chung hoặc tập căn cứ cho đánh giá độc lập

Trạng thái: **được ủng hộ trong phạm vi hẹp** (EXP-004: ba đường ghi/đọc đã thử, vòng hở, ca hư cấu; còn lỗ hổng khi kết luận được ghi lại thành gốc quan sát mới, và chưa kiểm thiên lệch do chọn chỗ tìm hay vòng kín qua người dùng). Phát biểu gốc: **Giả thuyết cho phạm vi thử nghiệm.** Với cùng dữ liệu quan sát, quyền, chính sách, cấu hình được phép và trạng thái bắt đầu tương đương, cài các lịch sử đánh giá cũ khác nhau. Nếu kết luận cũ làm đổi đầu vào hữu hiệu, tập căn cứ hoặc biểu diễn ngữ nghĩa ngoài sai số đã định, cơ chế đang thử thất bại. Kiểm cả hiệu ứng sắp hạng, cache, bản tóm tắt và nhãn nối lại từ chỉ mục. Phép thử bổ sung việc truy đường ảnh hưởng. Kết quả chỉ có giá trị trên những tình huống đã thử.

2026-12-04: mở (phép thử đối chứng cho Q-015).

**Phạm vi của HYP-005 (bổ sung 2026-12-05).** Phép thử giữ nguyên luồng quan sát, nên chỉ kiểm được đường ảnh hưởng bên trong Safeguard, trong vòng hở. Nó không kiểm đường ảnh hưởng qua phản ứng của người dùng hay kẻ gian trước cảnh báo cũ. Đường đó cần thử vòng kín ([nền tảng mô phỏng](../simulated-platform/README.md#bổ-sung-sau-kiểm-chéo-2026-12-05)).

2026-12-05: mở → được ủng hộ trong phạm vi hẹp ([EXP-004](../../experiments/EXP-004-assessment-independence/results.md); Reviewer đã chạy lại, tính tay một họ và chấp nhận).

**Kết quả EXP-004 (Dữ kiện, phạm vi: nguyên mẫu nghiên cứu vòng hở, 24 họ ca hư cấu, ba đường rò đã cài).**
- Cơ chế chặn theo **chuỗi nguồn gốc** (lần ngược mọi bước dẫn xuất tới gốc) giữ nguyên chỉ mục, cache, thứ hạng, ngữ cảnh và kết luận ở 48/48 cặp khi chỉ đổi kết luận cũ, kể cả 6 cặp `review/review` đổi trích dẫn.
- Cả ba đối chứng rò đều bị bắt: ghi vào chỉ mục 23/23 họ, ghim căn cứ khi đọc cache 12/12, rò gián tiếp qua bản ghi trung gian 23/23. Phép dò ngoài kế hoạch của Reviewer: chặn được cả chuỗi bốn bước và chuỗi có cha hỗn hợp.
- **Suy luận.** Chặn theo nhãn trực tiếp là không đủ; cần lưu và lần ngược chuỗi nguồn gốc. Đây là căn cứ đầu tiên cho thấy nguyên tắc ở [Vision, mục 5 về căn cứ và khả năng xét lại](../../vision.md#căn-cứ-và-khả-năng-xét-lại) có thể hiện thực hóa được bằng cơ chế cụ thể.

**Giới hạn phải đọc kèm:**
- **Cơ chế chỉ đúng khi mọi phép dẫn xuất đều được ghi vào sổ nguồn gốc.** Một đường không ghi nguồn gốc, hoặc "rửa" kết luận cũ thành một gốc quan sát mới, sẽ lọt qua. Cần đối chiếu gốc quan sát với vết sự kiện thật (chưa làm).
- Tập ẩn không có đề xuất sạch; việc cho qua đề xuất sạch mới được kiểm trên ca công khai và phép dò.
- 12/36 lượt có đáp án trả "chưa đủ căn cứ" vì căn cứ đúng nằm ở hạng 4, ngoài K = 3 (theo thiết kế); 3/6 cặp `review/review` chỉ được kiểm ở dạng này.
- Chưa kiểm: tóm tắt, embedding, chính sách thu thập, nhãn nối lại từ chỉ mục, viết lại truy vấn từ kết luận cũ, cache hình thành qua nhiều lần đánh giá, vòng kín.

## Hệ quả cho các chủ đề khác

- **Biểu diễn.** Ghi giá trị do bộ trích xuất tạo cùng phiên bản, vị trí và độ không chắc chắn. Dữ kiện nguồn khai báo, kết quả nhận dạng và liên kết thực thể cần giữ vai trò riêng kể cả khi dùng chung mô hình hoặc kho. [Biểu diễn thông tin](../representation/README.md).
- **Mạng thông tin.** Mỗi quan hệ suy ra cần căn cứ, thời gian, phạm vi định danh và loại liên kết. Quan hệ từ ảnh chuyển tiếp và OCR của chính ảnh đó có gốc chung. Khi một căn cứ mất hiệu lực, kiểm lại các quan hệ phụ thuộc và xét đường hỗ trợ còn hiệu lực. [Mạng thông tin](../information-network/README.md).
- **Suy luận và vòng đời.** Tái sử dụng biểu diễn đủ điều kiện và chấm lại từ đầu vào ở mốc mới. Tách việc tính nguy cơ mới với việc so trạng thái để gửi cập nhật hoặc thu hồi. Thiếu quan sát là điều kiện bất định khi cân nhắc làm gì tiếp. [Suy luận](../reasoning/README.md), [vòng đời cảnh báo](../warning-lifecycle/README.md).
- **Đo lường.** Phát lại cùng luồng với hai lịch sử cảnh báo cũ đối lập, rồi so căn cứ và diễn biến cảnh báo. Thử riêng bản sửa đến muộn, không nhận được bản xóa và mất quyền đọc. [Đo lường](../evaluation/temporal-evaluation.md).

## Điều còn thiếu

- **Chưa biết.** Mức chi tiết truy nguyên nào đủ để bắt lỗi trong OCR, nhận dạng thực thể, truy vấn chủ động và truy xuất ngữ nghĩa với chi phí chấp nhận được.
- **Chưa biết.** Khi mất quyền hoặc mất sự kiện, cần làm rõ thời hạn tái kiểm, chính sách dữ liệu và điều kiện đưa cảnh báo sang trạng thái chưa đủ căn cứ.
- **Chưa kiểm.** Chưa thử trên hệ thống hay luồng nền tảng thật. Chưa đo độ đầy đủ của dấu vết, độ ổn định khi phát lại mô hình hay lợi ích của từng cơ chế lọc. Chưa chọn công nghệ.

## Lịch sử hiểu biết

- 2026-12-04: khởi tạo.
- 2026-12-04: phân biệt tái tạo với độc lập, thêm vai trò và thời gian của căn cứ, mở Q-015 và HYP-005.
- 2026-12-05: ghi rõ phạm vi vòng hở của HYP-005 (từ kiểm chéo của Reviewer).
- 2026-12-05: ghi kết quả EXP-004 cho HYP-005 và các giới hạn mà Reviewer yêu cầu.
