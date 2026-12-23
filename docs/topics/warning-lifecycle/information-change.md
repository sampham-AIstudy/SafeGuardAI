# Khi thông tin và căn cứ thay đổi: năm loại thay đổi và hệ quả cho cảnh báo

**Phạm vi.** Phân tích nền tảng nói chung. V1 đến V8 ở mục 4 là mã tiêu chí vòng đời trong bài này, không chỉ phiên bản Core. Trong [Sessions](../../lab/session-contract.md), thu hồi tin mới giữ nội dung kèm trạng thái cho Core. Chat che phần trích và giữ thẻ. Phần từng bị chặn vẫn ẩn.

Tóm tắt: **Đề xuất, dựa trên tài liệu; chưa chạy thực nghiệm nào.** "Căn cứ bị xóa" là một nhóm sự kiện chứ không phải một sự kiện. Xóa, sửa, mất hiệu lực, mất hỗ trợ và phản chứng đổi bốn thứ khác nhau: điều đúng ngoài đời, điều hệ biết, quyền được dùng, và sức nặng của căn cứ. Vì vậy chúng không dẫn tới cùng một hành động với cảnh báo, và không thể chọn "gỡ" hay "giữ" cho cả nhóm. Luật xóa của Việt Nam và EU đặt thêm yêu cầu về quyền sử dụng, kể cả với thông tin vẫn đúng. Các hướng giải có sẵn (sửa đổi niềm tin, TMS, lập luận có phản bác, provenance, hai trục thời gian, duy trì khung nhìn, unlearning, luật xóa) mỗi hướng phủ một phần; chưa hướng nào phủ cả bốn trục. Bài nêu yêu cầu năng lực kiểm được, chỗ chúng xung đột, và quyết định nào không thuộc về kỹ thuật.
Bí danh: thay đổi căn cứ, căn cứ bị xóa, xóa theo yêu cầu, quyền xóa, mất hiệu lực, mất hỗ trợ, phản chứng, retraction, deletion, erasure, right to be forgotten, thay doi can cu, quyen xoa
Rà soát lần cuối: 2026-12-07

**Cách đọc.** Ba thứ được tách riêng: *năng lực* muốn có (mục 4), *cách biểu diễn* (mục 3), *cách đo* (mục 6). Mã R và Q lịch sử được giải thích tại `da80ad2:docs/topics/reasoning/evidence-forms-capabilities-methods.md`. Xem [các loại căn cứ](../reasoning/README.md) và [tìm liên kết mới](../information-network/incremental-review.md). Pháp luật chỉ là phân tích nghiên cứu, không phải ý kiến pháp lý.

## 1. Ngữ nghĩa: mỗi loại thay đổi đổi điều gì

**Suy luận (khung).** Bốn trục:
- **T, sự thật.** Mệnh đề về thế giới có còn đúng không.
- **K, điều hệ biết.** Hệ đã biết gì, từ lúc nào, và có biết về thay đổi không.
- **Q, quyền.** Hệ có còn được giữ và dùng mục này, và được hiện nó cho ai.
- **S, sức nặng.** Mục này còn ủng hộ kết luận bao nhiêu.

"Không còn đúng" là T. "Không còn được dùng" là Q. Hai thứ này không suy ra nhau (bảng dưới).

| Loại | T | K | Q | S | Ví dụ tổng hợp |
|---|---|---|---|---|---|
| **Xóa** | Không đổi: việc "đã có bản ghi nói X" vẫn từng xảy ra, và X không vì thế mà đúng hay sai. | Đã đọc thì đã biết; hệ có thể không nhận được sự kiện xóa ([HYP-004](../integration-privacy/README.md)). Xóa theo luật buộc hệ **coi như chưa biết**. | Đổi, nhưng tùy tác nhân (xem dưới). | Phụ thuộc: mất nếu là căn cứ duy nhất và không còn được dùng. | Bên gửi gỡ tin; chủ thể yêu cầu xóa; hết hạn lưu; nền tảng dọn dẹp. |
| **Sửa đổi** | Lời cũ và lời mới đều từng được nói. Nếu là sửa vì ghi sai, bản cũ không phản ánh điều đã nói. | Có phiên bản mới; phiên bản cũ có thể vẫn nằm trong lịch sử. | Bản cũ có thể thuộc diện phải sửa (Luật 91 Điều 13, GDPR Điều 16). | Đổi theo phần nào được sửa. | Người gửi đổi số tài khoản trong tin; chủ thể yêu cầu chỉnh sửa; trích xuất lại bằng mô hình mới. |
| **Mất hiệu lực** | Mệnh đề **đúng trong một khoảng**, nay hết khoảng đó; hoặc bị bản mới thay thế. | Biết lúc hết hạn (xác định theo thời gian) hoặc lúc nhận bản thay thế (có thể muộn). | Không đổi: vẫn được dùng như lịch sử. | Hết với kết luận về hiện tại; còn nguyên với kết luận về quá khứ. | Mã xác nhận hết hạn; ưu đãi hết hạn; tài khoản nhận tiền được thay bằng tài khoản khác. |
| **Mất hỗ trợ** | Không nói gì về kết luận; **không** bị bác. | Có thêm thông tin làm đứt mối nối từ căn cứ tới kết luận. | Không đổi. | Giảm hoặc mất, trong khi căn cứ vẫn nguyên và không có gì bác kết luận. | Điều kiện nền không còn; căn cứ thứ hai mà căn cứ này dựa vào đổi; hiểu lại căn cứ sau khi trích xuất khác. |
| **Phản chứng** | Có thông tin chống lại kết luận (bác kết luận) hoặc chống lại mối nối (làm yếu cách suy). | Thêm một mục mới, phải xét nguồn và độ độc lập. | Không đổi. | Rebutting: căn cứ cũ **còn nguyên** nhưng bị đối trọng, cần cân. Undercutting: căn cứ cũ hết ủng hộ. | Bản ghi độc lập nói người này đã xác minh danh tính; bên thứ ba báo lại tài khoản không đáng ngờ. |

**Dữ kiện nguồn, bốn điểm tựa.**
- SEP phân biệt *sửa đổi* (nhận tin mới về một thế giới không đổi) với *cập nhật* (thế giới đã đổi); hai logic khác nhau, và một cách làm là gắn mốc thời gian vào từng câu (mục 7.1). Vậy sửa vì ghi sai gần sửa đổi, còn bản thay thế của người gửi gần cập nhật. [AGM, SEP](../../sources/belief-revision-agm-sep.md).
- W3C PROV tách các lý do một thực thể ngừng có hiệu lực: bị phá hủy, bị tiêu thụ, hết hạn, bị giới hạn thời gian, đổi thuộc tính; ví dụ phiếu ưu đãi hết hạn vẫn còn đó nhưng không còn hợp lệ (§5.1.8). [PROV](../../sources/w3c-prov-data-model.md).
- Lập luận bác bỏ được tách *rebutting* (lý do cho rằng phủ định kết luận) khỏi *undercutting* (lý do nghi ngờ mối nối giữa tiền đề và kết luận). [SEP, defeasible reasoning](../../sources/argumentation-defeasible-and-claim-verification.md). **Suy luận:** undercutting là chỗ hai loại giao nhau, vì có một mục mới (phản chứng) và kết quả là căn cứ cũ hết ủng hộ (mất hỗ trợ). Rebutting để căn cứ cũ còn nguyên nhưng bị đối trọng.
- Trong mô hình cơ sở niềm tin, niềm tin chỉ do suy ra "mất hỗ trợ" thì tự bị bỏ (mục 5.1). Đó là mất hỗ trợ, khác với bị bác.

**Suy luận, "xóa" tách theo tác nhân.** Bốn việc có Q và K khác nhau:
1. *Bên gửi gỡ tin* sau khi bên nhận đã đọc. T không đổi; Q tùy nền tảng và luật; K tùy hệ có nhận sự kiện không. Đây là tình huống mà EXP-001 gọi là ca 13.
2. *Chủ thể yêu cầu xóa theo luật.* Luật VN và GDPR cho phép từ chối trong một số trường hợp (mục 3.2), và buộc xóa ở những trường hợp còn lại.
3. *Hết hạn lưu hoặc hết mục đích.* Luật 91 Điều 14(1)(b)–(c) buộc xóa; không do ai yêu cầu.
4. *Nền tảng hoặc nhà vận hành dọn dẹp.* Hệ chỉ biết nếu được báo.

**Suy luận, hai hệ quả của việc tách T và Q.**
- Một tin bị xóa vẫn có thể là bằng chứng *về sự việc đã xảy ra*; nhưng hệ có thể không còn được dùng hay hiện nó. Cảnh báo dựa vào nó vẫn có thể đúng mà không giải thích được nữa (xem ba trạng thái ở V4, mục 4).
- Ngược lại, thông tin hết hiệu lực vẫn được dùng đầy đủ, vì chỉ cần ngừng suy ra từ nó cho hiện tại.

## 2. Hệ quả lên năm khía cạnh

**Suy luận.** Bảng nêu *điều phải xử lý*, không chọn hành động.

| Loại | Biểu diễn | Quan hệ | Đánh giá | Vòng đời cảnh báo | Quyền riêng tư |
|---|---|---|---|---|---|
| **Xóa** | Phân biệt "đã xóa tại nguồn" với "phải xóa khỏi hệ". Giữ dấu vết gì là tùy loại xóa. | Quan hệ dựa vào mục bị xóa phải biết để xét lại; nếu xóa theo luật, có thể phải bỏ cả quan hệ suy ra. | Tính lại trên các mục còn được dùng; xem có đường hỗ trợ độc lập khác không. | Nhiều hướng khả dĩ: giữ, hạ, gỡ, hay giữ nhưng ngừng viện dẫn mục đã xóa. | Chịu tác động mạnh nhất: xóa kéo theo bản trích, chỉ mục, vector, cache, nhật ký, sao lưu, bản gửi ra ngoài. |
| **Sửa đổi** | Phiên bản có liên kết, giữ mốc hiệu lực và mốc biết. | Quan hệ trỏ vào phiên bản nào cần được xác định; có thể một phần còn nguyên. | Tính lại phần bị đổi; xét sửa đến muộn. | Cập nhật nội dung căn cứ, hoặc đổi trạng thái nếu căn cứ không còn. | Bản cũ có thể thuộc diện phải sửa; lịch sử phiên bản có thể chứa dữ liệu sai về người. |
| **Mất hiệu lực** | Khoảng hiệu lực tường minh; "bây giờ" là tham số của phép tính. | Quan hệ có điều kiện thời gian; hết hạn tự động. | Đánh giá "tại thời điểm t" khác "tại thời điểm biết t". | Chấm dứt tự nhiên khác với bị hủy; thông điệp cảnh báo cũng có hạn và có hủy riêng (CAP). | Ít ảnh hưởng; vẫn dùng như lịch sử trong phạm vi được giữ. |
| **Mất hỗ trợ** | Cần ghi *vì sao* một căn cứ ủng hộ kết luận (tập hỗ trợ, điều kiện nền). | Phụ thuộc phải khai báo được; không có thì không phát hiện được. | Phép tính lại tập hỗ trợ; có thể còn đường khác. | Hạ về "chưa đủ căn cứ" khác với "bị bác"; không thể coi là kết luận ngược. | Không đổi; nhưng ghi phụ thuộc là thêm dữ liệu cần quản lý. |
| **Phản chứng** | Loại quan hệ riêng: bác kết luận, bác mối nối; ghi độc lập của nguồn. | Đồ thị có hai chiều ủng hộ và phản bác. | Cân căn cứ hai phía; xét nguồn của phản chứng. | Có thể giữ nhưng hạ mức, hoặc đổi nội dung; không mặc định gỡ. | Phản chứng có thể chứa dữ liệu của bên thứ ba; cùng quy tắc quyền dùng. |

**Dữ kiện, vòng đời của thông điệp cảnh báo.** CAP 1.2 phân biệt `Alert`, `Update` (thay thế các thông điệp được tham chiếu) và `Cancel` (hủy), và có thời điểm hết hiệu lực riêng ([ghi chú](../../sources/oasis-cap-1-2.md)). Đó là mẫu cho việc tách "gỡ" với "hết hạn"; nó không nói khi nào nên hủy.

## 3. Hướng giải đã có

### 3.1 Bảng so sánh các hướng

**Dữ kiện nguồn và suy luận.** "Y" là phủ được về nguyên tắc; "một phần" là cần thành phần khác. Mức đọc nguồn nằm ở ghi chú nguồn.

| Hướng | Loại thay đổi xử lý được | Không xử lý | Đánh đổi chính | Nguồn |
|---|---|---|---|---|
| **Sửa đổi niềm tin** (AGM; cập nhật; thu hẹp; thay thế) | Sửa đổi (T không đổi), cập nhật (T đổi, có mốc thời gian), thu hẹp (bỏ một niềm tin) | Quyền dùng; sức nặng định lượng; cách hiển thị. Định đề phục hồi gây tranh cãi (mục 2.3 SEP). | Cho từ vựng chính xác, không cho chi phí. Trên tập niềm tin đóng kín, "đã suy ra" và "do quan sát" không tách. | [AGM](../../sources/belief-revision-agm-sep.md) |
| **Duy trì phụ thuộc** (cơ sở niềm tin, TMS, ATMS) | Mất hỗ trợ (bỏ kết luận mất cơ sở), phản chứng qua tập không nhất quán | Quyền dùng; sức nặng xác suất. Giả định phụ thuộc đã khai báo. | Nhãn ATMS là tập giả định tối tiểu, không phải xác suất; có thể lớn khi nhiều đường độc lập. **Suy luận:** nhãn chứa định danh giả định nên có thể là dấu vết của mục bị xóa. | [ATMS và DRed](../../sources/incremental-maintenance-and-truth-maintenance.md), [AGM mục 5.1](../../sources/belief-revision-agm-sep.md) |
| **Lập luận có phản bác** | Hai kiểu phản chứng (bác kết luận, bác mối nối); mất hỗ trợ ở dạng công kích mối nối | Xóa, quyền dùng, mất hiệu lực. Động học khi thêm hay bớt luận cứ **chưa đọc được nguồn gốc**. | Sức mạnh gốc của luận cứ phải có nguồn; ArgLLM do mô hình ngôn ngữ ước lượng. | [SEP](../../sources/argumentation-defeasible-and-claim-verification.md) |
| **Provenance** (PROV, why-provenance) | Mất hiệu lực (Invalidation với các lý do), sửa đổi (phiên bản), truy được "dựa trên gì" | Ghi lịch sử, không quy định hành động với kết luận. Không có khái niệm xóa theo luật. | Chính ghi nguồn gốc về mục đã xóa cũng là dữ liệu cần xét. | [PROV](../../sources/w3c-prov-data-model.md), [Buneman 2001, 2002](../../sources/buneman-database-provenance-2001.md) |
| **Hai trục thời gian** (hiệu lực và ghi nhận) | Mất hiệu lực, sửa muộn, "hệ biết gì tại t" | Xóa theo luật: lịch sử vốn để giữ. Datomic phải có thao tác cắt riêng và nói nên dùng rất hiếm, không dùng để sửa sai, không hoàn tác được. | Tái hiện được quá khứ đổi lấy khó xóa sạch. | [Jensen](../../sources/temporal-database-jensen-1992.md), [Rost](../../sources/rost-bitemporal-property-graph.md), [Datomic](../../sources/deletion-compliance-and-machine-unlearning.md) |
| **Duy trì khung nhìn tăng dần** (DRed, đếm) | Xóa hoặc mất hỗ trợ trên kết quả dẫn xuất xác định theo luật đã cho | Kết luận do mô hình sinh (không có luật suy diễn); quyền dùng. | Chi phí tái suy diễn; đệ quy tự hỗ trợ cần xử lý riêng. | [Motik](../../sources/incremental-maintenance-and-truth-maintenance.md) |
| **"Quên" trong biểu diễn tri thức** | Xóa không dấu vết ở mức logic: bỏ một ký hiệu mà giữ các hệ quả không nhắc nó | Dữ liệu hội thoại, vector, mô hình học. Khác với thu hẹp niềm tin. | Có logic mà kết quả không tồn tại hoặc rất khó tính; quan hệ với thu hẹp "cần nghiên cứu thêm". | [Eiter và Kern-Isberner](../../sources/forgetting-in-knowledge-representation.md) |
| **Tuân thủ xóa** (định nghĩa "không để lại dấu vết") | Xóa theo yêu cầu, kể cả xóa dữ liệu phụ thuộc | Mô hình lý thuyết, chỉ một số khía cạnh của hệ. Đòi không chia sẻ ra ngoài trừ khi thông báo xóa cho bên nhận. | Rất chặt: nhiều hệ không đạt nếu có đường dữ liệu ra ngoài. Khác GDPR ở chỗ đòi xóa cả cái suy ra. | [Garg và cộng sự](../../sources/deletion-compliance-and-machine-unlearning.md) |
| **Machine unlearning** | Xóa ảnh hưởng của một mẫu lên tham số mô hình học | Mọi dữ liệu không nằm trong tham số (chỉ mục, cache, prompt). Cooper và cộng sự: loại dữ liệu huấn luyện không bảo đảm chặn đầu ra, và ngược lại. | Chi phí tính toán; mô hình có sẵn có thể không tương thích. | [Cooper, Bourtoule](../../sources/deletion-compliance-and-machine-unlearning.md) |

**Suy luận, hai nhận xét.**
- Không hướng nào có sẵn trục Q và S cùng lúc. Hướng pháp lý chỉ có Q; hướng logic và xác suất chủ yếu có S và T; hướng thời gian có K.
- Hệ nào chỉ dùng mô hình *đọc ở lúc suy luận* và không huấn luyện lại trên hội thoại thì machine unlearning không phải là yêu cầu đầu tiên; xóa nằm ở kho dữ liệu, chỉ mục, nhật ký, bản gửi ra ngoài. Nếu về sau có huấn luyện hay tinh chỉnh trên hội thoại, yêu cầu này mở lại. EDPB 28/2024 nói mô hình huấn luyện bằng dữ liệu cá nhân không phải lúc nào cũng ẩn danh, phải xét từng trường hợp ([ghi chú](../../sources/gdpr-erasure-restriction-and-edpb-ai-models.md)).

### 3.2 Luật xóa: Việt Nam đối chiếu GDPR

**Dữ kiện, đọc nguyên văn.** [Ghi chú Việt Nam](../../sources/vn-erasure-rights-law91-nd356.md), [ghi chú GDPR](../../sources/gdpr-erasure-restriction-and-edpb-ai-models.md).

| Điểm | Việt Nam (Luật 91, Nghị định 356) | GDPR |
|---|---|---|
| Xóa | Điều 4(1)d, Điều 14; khi chủ thể yêu cầu **và chấp nhận rủi ro, thiệt hại có thể xảy ra** với mình, khi xong mục đích, hết hạn lưu, quyết định cơ quan, thỏa thuận | Điều 17(1): sáu căn cứ, không có điều kiện "chấp nhận rủi ro" |
| Không phải xóa | Điều 14(2): không thực hiện khi thuộc Điều 19 hoặc khi việc xóa vi phạm Điều 4(3). Điều 19 gồm bảo vệ quyền, lợi ích chính đáng một cách cần thiết và phòng chống tội phạm, vi phạm pháp luật. Theo Điều 19(1)(a), bên kiểm soát, bên xử lý, bên kiểm soát và xử lý, bên thứ ba có trách nhiệm chứng minh. | Điều 17(3): nghĩa vụ pháp lý, lợi ích công, nghiên cứu, **yêu sách pháp lý**, v.v. |
| Hạn chế xử lý | Luật 91 Điều 10: có thể yêu cầu hạn chế khi nghi ngờ phạm vi, mục đích hay tính chính xác. Theo khoản 4, việc rút lại đồng ý hoặc hạn chế xử lý không áp dụng cho hoạt động xử lý trước thời điểm có yêu cầu. Điều này nói về rút đồng ý và hạn chế, không nói về xóa. | Điều 18: đang xác minh, hoặc muốn hạn chế thay vì xóa; còn **lưu trữ**, hạn chế dùng |
| Chỉnh sửa | Điều 13; Điều 3(3) | Điều 16; Điều 5(1)(d) |
| Thời hạn | Phản hồi 2 ngày làm việc; **xóa 20 ngày, 30 ngày nếu cần bên xử lý hoặc bên thứ ba**; gia hạn một lần đến 20 ngày (NĐ 356 Điều 5). Với hạn xóa, văn bản không ghi rõ ngày làm việc hay ngày lịch. | Không chậm trễ, trong một tháng, gia hạn thêm hai tháng (Điều 12(3)) |
| Bên nhận, bên thứ ba | Điều 14(3): yêu cầu bên xử lý, bên thứ ba xóa; không xóa được vì lý do chính đáng thì thông báo chủ thể (khoản 5) | Điều 19: thông báo cho từng bên nhận, trừ khi không thể hoặc nỗ lực không tương xứng |
| Dữ liệu suy ra | Điều 2(6): "xử lý" gồm phân tích, tổng hợp. NĐ 356 Điều 10 (bảo vệ dữ liệu trong hệ thống trí tuệ nhân tạo, vũ trụ ảo): khoản 2, dữ liệu từ kết quả suy luận AI có thể giúp xác định một người phải được bảo vệ như dữ liệu cá nhân; khoản 6, chủ thể có quyền chỉnh sửa, ẩn danh, xóa "hồ sơ nhận dạng", kể cả khi nền tảng lưu lịch sử hành vi. | Không nói thẳng; Garg và cộng sự đọc là chỉ đòi xóa dữ liệu, không đòi xóa cái suy ra |
| Ẩn danh | Khử nhận dạng thì không còn là dữ liệu cá nhân; không được tái nhận dạng (Điều 2(1), 14(6)) | Mở đầu 26: thông tin ẩn danh ngoài phạm vi; xét mọi phương tiện hợp lý |

**Suy luận từ bảng.**
- Ba chỗ Việt Nam khác GDPR có ảnh hưởng thiết kế: thời hạn ghi theo số ngày và dài hơn khi cần bên xử lý hoặc bên thứ ba; điều kiện chấp nhận rủi ro; điều khoản về "hồ sơ nhận dạng" trong ngữ cảnh hệ thống trí tuệ nhân tạo, vũ trụ ảo có thể phủ cả hồ sơ rủi ro của một người, nếu Safeguard lập chúng (chưa xác định).
- Văn bản không trả lời: phải xóa điểm số và quan hệ suy ra khi xóa dữ liệu gốc không; luồng chống lừa đảo của nhà cung cấp tư nhân có thuộc Điều 19 không; bản sao lưu; bản đã gửi nhà cung cấp mô hình ngoài; yêu cầu xóa của một người trong hội thoại có nhiều bên.
- **Đối chiếu [integration-privacy](../integration-privacy/README.md#dữ-liệu-nhạy-cảm-bản-gốc-và-lịch-sử).** Phù hợp với đề xuất ở đó về ba nhóm dữ liệu và dò từ bản gốc tới dẫn xuất. Bài đó nêu thêm thời hạn, phạm vi của yêu cầu rút lại đồng ý hoặc hạn chế xử lý, điều kiện xóa và hồ sơ nhận dạng trong ngữ cảnh hệ thống trí tuệ nhân tạo, vũ trụ ảo.

## 4. Yêu cầu năng lực kiểm được

**Đề xuất.** Viết theo năng lực, không gắn phương pháp; mỗi yêu cầu nêu điều một phép thử phải quan sát. R1–R10 trong bài [dạng căn cứ](../reasoning/README.md) là khung năng lực chung và V1–V8 là phần chi tiết về vòng đời cảnh báo.

| R (khung chung) | V (chi tiết vòng đời) |
|---|---|
| R1 phân vai và truy nguồn | V1 |
| R5 phân biệt loại thay đổi | V2, V4 |
| R8 giải thích và phản biện | V1, V3, V7 |
| R10 chi phí, độ trễ, quyền riêng tư | V5, V6, V8 |

- **V1. Truy được cảnh báo dựa trên gì.** Với mỗi cảnh báo, liệt kê được các mục đang ủng hộ và các phản chứng đã xét, cùng mốc biết. *Kiểm:* bỏ một mục trong tập thử thì chỉ ra đúng các cảnh báo bị ảnh hưởng, không thừa, không sót.
- **V2. Phân loại sự kiện thay đổi.** Mỗi sự kiện gán được một loại, kèm ai gây ra (bên gửi, bên nhận, chủ thể, nền tảng, hệ) và hiệu ứng trên T, K, Q, S, kể cả mất quyền đọc (chỉ đổi trục Q). *Kiểm:* bộ thử có đủ năm loại và các tác nhân; hiệu ứng khai báo trước khi chạy.
- **V3. Đánh giá lại tương đương.** Với bộ đánh giá tất định, sau mỗi thay đổi, kết quả bằng kết quả tính lại từ đầu trên các mục còn được dùng, tại mốc biết đó. *Kiểm:* so với phép tính lại đầy đủ làm mốc ([tìm liên kết mới](../information-network/incremental-review.md)). Với bộ đánh giá không tất định, so phân phối kết quả trên các lần chạy lặp, kèm dung sai khai báo trước.
- **V4. Ba trạng thái khác nhau cho cảnh báo mất căn cứ.** (a) *chưa đủ căn cứ* (mất hỗ trợ), (b) *bị bác* (phản chứng), (c) *còn tin nhưng không còn giải thích được* (căn cứ không còn được dùng). *Kiểm:* ca thử cho ra ba trạng thái khác nhau từ ba loại thay đổi khác nhau.
- **V5. Xóa theo yêu cầu không để lại dấu vết trong phạm vi định nghĩa.** Sau xóa, các nơi lưu và quan hệ suy ra thuộc phạm vi tương đương trạng thái nếu mục đó chưa từng đến. *Kiểm:* chạy hai lần, một lần có mục và yêu cầu xóa, một lần không có mục; so trạng thái và đầu ra trong phạm vi đã khai báo. Đây là cách đọc yêu cầu theo định nghĩa của Garg và cộng sự; **phạm vi** (có gồm điểm số, vector, bản gửi ra ngoài, sao lưu) là quyết định pháp lý, xem mục 5.
- **V6. Dò ngược để xóa.** Từ một mục dữ liệu, tìm được mọi bản sao, bản trích, chỉ mục và quan hệ dẫn xuất, và bên nhận đã được gửi. *Kiểm:* chèn mục có dấu hiệu nhận biết vào dữ liệu thử, xóa, rồi quét mọi nơi lưu. Hoàn thành trong thời hạn luật (20 hoặc 30 ngày, mục 3.2).
- **V7. Nội dung hiển thị khi cảnh báo đổi.** Nói được cái gì đổi và lý do ở mức người xem được phép biết; không lộ nội dung đã xóa hoặc dữ liệu của bên khác; "đã tiếp nhận yêu cầu gỡ" và "người xem không còn thấy" là hai mốc riêng ([vòng đời](README.md)). *Kiểm:* rà nội dung hiển thị trên bộ thử; kiểm người đọc hiểu đúng thì cần thử với người, xem Q-025.
- **V8. Chứng minh đã xử lý mà không giữ nội dung.** Giữ được nhật ký tối thiểu cho thấy có yêu cầu, loại, mốc, phạm vi đã xử lý, mà nhật ký không chứa nội dung bị xóa. *Kiểm:* quét nhật ký tìm dấu hiệu nhận biết từ V6.

### 4.1 Chỗ các yêu cầu xung đột

**Suy luận.**
1. **Giải thích và kiểm toán với xóa (V1, V4 với V5).** Muốn giải thích phải giữ căn cứ; xóa theo luật buộc bỏ. Phương án: giữ căn cứ nhưng hạn chế dùng (Điều 10, Điều 18), giữ trích đoạn tối thiểu, hoặc cho phép cảnh báo "không còn giải thích được". Đánh đổi: mỗi phương án giảm một trong hai.
2. **Lịch sử với xóa không dấu vết (hai trục thời gian, provenance với V5).** Kho chỉ thêm vào và ghi nguồn gốc là thế mạnh với tái hiện, nhưng chính chúng giữ dấu vết. Datomic tách riêng thao tác cắt vì lý do này. Metadata nhiều lên là hệ quả được đo trong hệ cơ sở dữ liệu tuân thủ GDPR (Shastri, chỉ tóm tắt).
3. **Ổn định của cảnh báo với lan truyền xóa.** Xóa một mục có thể làm cảnh báo đổi; nếu bên xấu yêu cầu hoặc gây ra xóa thì đó là cách vô hiệu hóa phát hiện (giả thuyết, chưa có dữ liệu). Mặt khác nếu không lan truyền, hệ giữ dấu vết ngoài ý muốn.
4. **Đo lường với xóa.** Phát lại để đo (EXP-001, EXP-003) cần lịch sử; xóa làm không tái hiện được cảnh báo cũ, nên bộ đo phải quy định cách xử lý mục đã xóa.
5. **Giữ làm chứng với quyền xóa.** GDPR Điều 17(3)(e) và Điều 19 Luật 91 cho phép giữ để bảo vệ yêu sách hoặc quyền lợi; nhưng người yêu cầu xóa có thể chính là bên bị nghi lừa đảo, và hội thoại chứa dữ liệu của nhiều bên. Ai quyết là vấn đề pháp lý và sản phẩm (mục 5).
6. **Chi phí đánh giá lại với thời hạn.** Mỗi xóa kéo theo đánh giá lại tiền tố; nếu đọc lại toàn bộ thì tốn thêm theo độ dài (theo bài [dạng căn cứ](../reasoning/README.md), đọc lại toàn bộ tiền tố tốn n(n+1)/2 lần đọc), trong khi hạn pháp lý là ngày.
7. **Gỡ cảnh báo với điều người xem đã đọc.** Người xem đã thấy cảnh báo thì gỡ không xóa được ảnh hưởng. Tâm lý học nhận thức mô tả "ảnh hưởng kéo dài" của thông tin sai sau đính chính ([ghi chú, chỉ tóm tắt](../../sources/continued-influence-of-corrected-misinformation.md)). Nguồn nói về tin tức, không về cảnh báo lừa đảo; là giả thuyết cần thử, không là kết luận.

## 5. Quyết định thuộc về ai

**Đề xuất.** Chỉ nêu phương án và đánh đổi; không chọn thay. "Sản phẩm" là người dùng hoặc nhà vận hành nền tảng; "pháp lý" cần xác nhận pháp lý; "kỹ thuật" nhóm tự quyết sau khi hai loại trên chốt đầu vào.

| Quyết định | Loại | Phương án | Đánh đổi |
|---|---|---|---|
| Tin do bên gửi gỡ có còn là căn cứ không? | Sản phẩm, pháp lý | (a) coi như mất căn cứ; (b) giữ trong một cửa sổ; (c) coi việc gỡ là tín hiệu riêng | (a) dễ bị lợi dụng; (b) cần cơ sở giữ; (c) thêm một dạng căn cứ chưa được kiểm |
| Xóa theo luật bỏ căn cứ duy nhất thì cảnh báo ra sao? | Sản phẩm | gỡ; hạ về chưa đủ; giữ nhưng không viện dẫn; hỏi người dùng | Tin cậy vào cảnh báo, rủi ro bỏ sót, rủi ro cảnh báo không giải thích được |
| Phạm vi xóa: có gồm điểm số, quan hệ suy ra, vector, nhật ký, bản gửi ngoài, sao lưu | Pháp lý (chính), kỹ thuật (chi phí) | chỉ dữ liệu gốc; thêm dẫn xuất xác định; thêm mọi dẫn xuất | Phạm vi rộng hơn an toàn pháp lý hơn nhưng đắt, và có thể phá khả năng giải thích |
| Căn cứ giữ lại dù có yêu cầu xóa (Điều 19, GDPR 17(3)) | Pháp lý, nhà vận hành | không dựa; dựa với hạn chế dùng; dựa với thời hạn | Chưa xác định luồng chống lừa đảo thuộc điều nào; các bên xử lý dữ liệu phải chứng minh (Điều 19(1)(a)) |
| Ai được yêu cầu xóa trong hội thoại nhiều bên, kể cả bên bị nghi lừa đảo | Pháp lý, sản phẩm | theo người gửi; theo từng chủ thể; theo nền tảng | Có thể bị lợi dụng; hoặc cản quyền hợp pháp của chủ thể |
| Hạn lưu mặc định và cửa sổ phát lại | Pháp lý, nhà vận hành | không lưu bản gốc; lưu ngắn; lưu theo diện | Tái hiện và đo lường với hạn lưu tối thiểu |
| Nội dung hiển thị khi cảnh báo đổi; có thông báo "đã gỡ" không | Sản phẩm, pháp lý (giải thích theo NĐ 356 Điều 10(3), trong ngữ cảnh hệ thống trí tuệ nhân tạo, vũ trụ ảo) | im lặng; thông báo ngắn; thông báo có lý do | Ảnh hưởng kéo dài; tin cậy; lộ thông tin |
| Gửi nội dung tới nhà cung cấp mô hình ngoài | Nhà vận hành, pháp lý | không gửi; gửi có thỏa thuận xóa; gửi sau khi khử nhận dạng | Mất khả năng xóa khỏi bên ngoài nếu không có thỏa thuận (Garg, NĐ 356 Điều 12) |
| Biểu diễn lịch sử: chỉ thêm kèm thao tác cắt, hay kho không giữ lịch sử | Kỹ thuật | chỉ thêm với cắt riêng; kho hiện tại; hỗn hợp theo loại dữ liệu | Tái hiện với xóa sạch |
| Đánh giá lại: tính lại đầy đủ hay tăng dần | Kỹ thuật | tính lại tiền tố; duy trì tăng dần có kiểm tương đương (V3) | Chi phí với rủi ro sai lệch |

## 6. Câu hỏi mở và khả năng đo

**Suy luận.**

- **Q-021.** Tin bị bên gửi gỡ có nên được coi là căn cứ? Không có đáp án khách quan: là chính sách. Thực nghiệm chỉ đo hệ quả của từng chính sách, không chọn đúng sai.
- **Q-022.** Luật VN có buộc xóa dữ liệu dẫn xuất (điểm số, quan hệ) khi xóa gốc không, và "hồ sơ nhận dạng" có gồm hồ sơ rủi ro không? Pháp lý; không thể thực nghiệm.
- **Q-023.** Đạt V5 với chi phí nào trên một biểu diễn cụ thể (kho, chỉ mục, vector, cache, bản gửi ngoài)? **Có thể thực nghiệm** trên ca hư cấu có dấu nhận biết, sau khi có biểu diễn ứng viên.
- **Q-024.** Mô hình sinh có phân biệt được mất hỗ trợ, phản chứng và xóa khi đánh giá lại không? **Có thể thực nghiệm** trên ca hư cấu nếu mỗi ca gắn nhãn loại thay đổi và trạng thái V4.
- **Q-025.** Cảnh báo đổi hiển thị thế nào để người xem không giữ niềm tin cũ? Cần thử với người, vượt ngoài dữ liệu hư cấu; không có nguồn trực tiếp.
- **Q-026.** Tần suất và phân bố thực tế của từng loại thay đổi (bên gửi gỡ tin, sửa, hết hạn) trên nền tảng thật. Không có dữ liệu; không thể đo bằng dữ liệu hư cấu.
- **Q-027.** Quyền của bên nhận với bên gửi và E2EE: hệ chỉ thấy phần người dùng cung cấp thì sự kiện xóa và quyền dùng được biết thế nào? Gắn [Q-010 và Q-014](../integration-privacy/README.md).

**Bộ chấm EXP-001 có đại diện được năng lực này không?** **Dữ kiện** từ kế hoạch (`da80ad2:docs/experiments/EXP-001-lifecycle-scoring/plan.md`), mô tả bộ dữ liệu (`da80ad2:experiments/fixtures/exp001/README.md`) và [Kết quả EXP-001](../../core/lessons.md#đừng-để-điểm-gộp-che-mất-lỗi): 13 ca hư cấu (11 có thời điểm đủ căn cứ, 2 ca bình thường), mỗi ca có hai điều kiện giao sự kiện xóa; loại sự kiện trong luồng gồm tin nhắn, xóa (13), quyền (2) và sửa (2); nhãn là mức đủ căn cứ theo tiền tố và hành động tạo, giữ, cập nhật, gỡ; có hai chính sách nhãn.

**Suy luận.** Nó đại diện cho một **cách đặt vấn đề**: thời điểm và độ chính xác của hành động hiển thị khi căn cứ đổi, với nhãn nhị phân đủ hay chưa đủ căn cứ. Nó có ích để kiểm bộ chấm vòng đời và cho thấy kết quả phụ thuộc chính sách nhãn. Nó **không đại diện** cho:
- mất hiệu lực và thay thế (không có loại sự kiện riêng);
- mất hỗ trợ khi căn cứ vẫn còn, và việc cân phản chứng ngoài ca đính chính độc lập;
- V4 (ba trạng thái), V5 và V6 (không dấu vết và dò ngược), V7 (nội dung hiển thị), V8 (nhật ký);
- hội thoại nhiều bên và nhiều tác nhân xóa.

Vì vậy kết quả EXP-001 không được đọc như đo năng lực của mục 4, chỉ như đo của một chính sách nhãn trên một bộ ca đã đưa vào. Bộ ca và bộ chấm cũ không đại diện được Q-023 và Q-024. Bộ chấm EXP-001 và bộ ca EXP-005/006 không có nhãn loại thay đổi và trạng thái V4 cần cho Q-024.

## 7. Giới hạn của bài

- Chỉ đọc tài liệu; không chạy mã, không dùng dữ liệu dự án, không gửi gì lên web.
- Nguồn chỉ mở được tóm tắt: Bourtoule (SISA), Shastri (GDPR và cơ sở dữ liệu), Ecker (ảnh hưởng kéo dài). Chưa đọc: bài gốc của Doyle và de Kleer ngoài ghi chú đã có; Katsuno và Mendelzon (qua mục 7.1 của SEP); động học lập luận (Researcher cũng chưa mở được).
- Phần luật đã đọc nguyên văn ở các điều nêu trong ghi chú; chưa đọc thông tư hướng dẫn, án lệ, hay hướng dẫn riêng của EDPB về dữ liệu dẫn xuất. Không phải ý kiến pháp lý; cần xác nhận.
- Bảng ở mục 1–2 là khung suy luận của người viết.
- Chưa kiểm: nền tảng thực tế có gửi sự kiện xóa của bên gửi không; điều này thuộc [Q-010](../integration-privacy/README.md).
