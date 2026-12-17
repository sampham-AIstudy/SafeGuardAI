# Liên kết thông tin đến muộn: đã có gì và còn cần đo gì

Tóm tắt: **Suy luận từ tài liệu.** Các cơ chế đã biết cho phép biểu đạt quan hệ lộ muộn và cập nhật kết quả theo căn cứ. EXP-006 dùng ba mốc trên tập phát triển văn bản hư cấu và dừng trước tập giữ lại. Phạm vi xem lại đủ để tìm chi tiết cũ và chi phí khi hội thoại dài vẫn chưa được đo. [Kết quả EXP-006](../../experiments/EXP-006-relation-extraction/results.md#giới-hạn).
Bí danh: liên kết muộn, late linking, thông tin đến muộn, bác bỏ muộn, sửa lại liên kết cũ, phân giải thực thể tăng dần, incremental entity resolution, belief revision, temporal knowledge graph memory, lien ket muon, thong tin den muon
Rà soát lần cuối: 2026-12-09

Phạm vi: [Vision, câu hỏi mở về biểu diễn](../../vision.md#các-câu-hỏi-mở-về-biểu-diễn) nêu hai chiều. Chi tiết sớm chỉ thành căn cứ khi gặp thông tin sau (**ủng hộ muộn**), và dấu hiệu có thể bị thông tin sau bác bỏ (**bác bỏ muộn**). Tình trạng EXP-006 được đối chiếu với kế hoạch và báo cáo gốc.

## 1. Bài toán gồm năm phần (suy luận)

1. **Biểu diễn:** giữ quan hệ cùng hai mốc thời gian ([Q-003](README.md#q-003--cấu-trúc-nào-chứa-được-quan-hệ-nhiều-chiều-có-thời-gian-và-có-độ-không-chắc-chắn)).
2. **Sinh ứng viên:** chi tiết cũ nào cần xem lại khi có tin mới ([Q-004](README.md#q-004--sinh-ứng-viên-quan-hệ-tiềm-ẩn-thế-nào-và-khi-nào-cần-xem-lại-một-chi-tiết-cũ), [Q-018](README.md#q-018--giới-hạn-phạm-vi-xem-lại-nào-giữ-được-liên-kết-có-căn-cứ-đến-muộn-với-chi-phí-phù-hợp)).
3. **Nhận ra quan hệ:** cặp ứng viên có thật sự liên quan không, theo kiểu nào (ủng hộ, bác bỏ, cùng thực thể, ủy quyền).
4. **Duy trì hệ quả:** kết luận dựa trên quan hệ cũ đổi theo ra sao, kể cả khi quan hệ mất hỗ trợ.
5. **Hành động:** cảnh báo phát ra sớm có rút, hạ hay giữ ([vòng đời cảnh báo](../warning-lifecycle/README.md)).

## 2. Các hướng đã có

Cột “nguồn” ghi phần đã mở. Chi tiết trong các ghi chú nguồn.

| Hướng | Dữ kiện từ nguồn | Giải được | Không giải được | Chi phí khi hội thoại dài ra |
|---|---|---|---|---|
| Phân giải thực thể tăng dần | Gom cụm cập nhật khi thêm, xóa, đổi bản ghi, gộp và tách cụm cũ khi có bằng chứng mới; kết quả tương tự chạy lại toàn bộ, thời gian giảm 76,7–95,7% hoặc nhiều bậc độ lớn tùy cách gom cụm ([Gruenheid 2014](../../sources/gruenheid-incremental-record-linkage-2014.md), mở PDF; [blocking](../../sources/blocking-and-ann.md)). | “Hai mẩu cùng chỉ một thực thể” và sửa lại gom cụm sai ở bước trước. | Quan hệ có hướng hoặc vai trò (bác bỏ, ủy quyền, xác nhận). Không có bước nhận ra bằng mô hình ngôn ngữ. | Chỉ động vào phần liên thông với phần mới. Chi phí hàm so cặp không được đo. |
| Bộ nhớ đồ thị tri thức thời gian | Bốn mốc mỗi cạnh; LLM so cạnh mới với cạnh cũ liên quan để đặt hết hiệu lực; ưu tiên tin mới ([Zep 2025](../../sources/zep-graphiti-temporal-memory-2025.md), mở HTML). | Tìm “as-of”; đánh dấu bác bỏ mà không xóa; lý luận thời gian trên LongMemEval tăng 62,4% so với 45,1% (gpt-4o). | Tin sau mâu thuẫn do kẻ gian cố ý. “Ưu tiên tin mới” không phân biệt nguồn có thẩm quyền. Tìm trùng chỉ giữa cùng cặp thực thể, nên chưa thấy cách nối hai cách gọi khác nhau. Mục “cập nhật tri thức” cải thiện ít hoặc giảm (74,4% so với 76,9%, gpt-4o-mini). | Truy vấn nhanh (khoảng 3 giây). Chi phí nạp mỗi tin không được báo. |
| Duy trì khung nhìn và TMS | DRed, ATMS giữ kết quả dẫn xuất khi tiền đề đổi ([Motik; de Kleer](../../sources/incremental-maintenance-and-truth-maintenance.md)). | Rút kết luận khi mất hỗ trợ; nhiều đường hỗ trợ. | Không tìm quan hệ mới; cần phụ thuộc khai báo sẵn. | Phụ thuộc luật và đồ thị phụ thuộc; ATMS có thể lớn khi có nhiều tập độc lập. |
| Lý thuyết sửa đổi niềm tin | Mở rộng, thu hẹp, sửa đổi; cơ sở khác bao đóng ([SEP](../../sources/belief-revision-agm-sep.md), mở một phần). | Từ vựng: bác bỏ muộn là sửa đổi, không phải thêm. | Không nói cách nhận ra quan hệ hay chi phí. | Không thấy trong phần đã đọc. |
| Dự đoán liên kết thời gian | Xếp hạng cạnh còn thiếu hoặc cạnh tương lai ([TComplEx, EdgeBank, TGB](../../sources/temporal-knowledge-graph-prediction.md)). | Đề cử ứng viên trong đồ thị lớn. | Nhận ra quan hệ quá khứ nhờ tin đến muộn (nguồn tự nêu không đo). | Cần huấn luyện và đồ thị đủ lớn. |
| LLM đọc lại hội thoại dài | LoCoMo, LoCoMo-Plus, Laban ([ghi chú](../../sources/conversational-memory-and-multi-turn-benchmarks.md), mở bản HTML). | Làm đường chuẩn “đọc cả tiền tố”. | Điểm giảm mạnh khi gợi ý cũ và câu sau ít trùng từ (gemini-2.5-pro 71,78 xuống 26,06). Mô hình đưa đáp án sớm và ít sửa giả định cũ. | Đọc lại cả tiền tố ở mỗi mốc có tổng mẩu đọc `n(n+1)/2` (tính số học, chưa đo). |

**Suy luận.** Không hướng nào giải trọn vẹn. Nhận ra quan hệ có kiểu (phần 3) là phần chỉ LLM hoặc người mới làm được ở dữ liệu hội thoại, còn duy trì (phần 4) và gom cụm (phần 2–3 ở mức định danh) đã có thuật toán. Bằng chứng về LLM đều từ dữ liệu sinh hoặc mô phỏng, không phải hội thoại lừa đảo.

## 3. Ngữ nghĩa, chi phí và phạm vi bằng chứng

- **Suy luận.** Với luật xác định và cùng tập đầu vào hợp lệ tại một mốc, tính lại toàn phần cho kết quả đối chiếu để kiểm bản cập nhật tăng dần. Khớp kết quả chỉ xác lập tính nhất quán với luật đã chọn. Đúng quan hệ trong hội thoại và kịp thời vẫn là các câu hỏi riêng. [Phép đo đề xuất](incremental-review.md#đề-xuất-phép-đo-trên-nền-tảng-mô-phỏng).
- **Suy luận.** Bác bỏ muộn làm đổi hiệu lực hoặc sức hỗ trợ của dẫn xuất cũ. Mất hỗ trợ và có phản chứng là hai tình trạng khác nhau. Thứ tự mới hơn chưa xác lập thẩm quyền của nguồn đính chính. Hướng này cùng ý với khuôn quan hệ của EXP-006, nơi vai “đã xác minh” cần căn cứ độc lập.
- **Suy luận về số phép xử lý.** So mọi cặp không hướng trong 500 mẩu cần 124.750 phép so. Đọc lại trọn tiền tố sau mỗi tin là `n(n+1)/2` lượt đọc mẩu. Nếu mỗi tin chỉ xét tối đa `k` ứng viên thì có nhiều nhất `n·k` lượt xét ứng viên, chưa tính công tìm ứng viên, đọc lại nguồn hay rà các dẫn xuất cũ. Các số đếm này chưa cho biết công đoạn nào chi phối độ trễ.
- **Dữ kiện, giới hạn.** LLM kém ở việc nối gợi ý cũ không trùng từ và ít sửa giả định sớm (LoCoMo-Plus, Laban). Có thể lấy làm lý do thiết kế: không trông vào mô hình tự nhớ lại, mà dùng ứng viên do quy tắc sinh và câu hỏi tường minh. Bằng chứng chưa phải trên lừa đảo.

## 4. Điều còn mở sau EXP-006

Kế hoạch EXP-006 nêu tham chiếu gián tiếp, nối nhiều hiện vật, vai tự khai và phản chứng ở ba mốc cắt. Các nhánh nhận cùng tiền tố ở mỗi mốc. EXP-006 không thay đổi có kiểm soát khoảng cách giữa hai căn cứ hay độ dài hội thoại, và chưa kiểm việc rút một cảnh báo đã phát khi nhận phản chứng muộn. Việc viện dẫn một ca đổi kết luận giữa các mốc chỉ minh họa dạng bài toán. [Kế hoạch EXP-006](../../experiments/EXP-006-relation-extraction/plan.md) · [Kết quả trên tập phát triển](../../experiments/EXP-006-relation-extraction/results.md).

**Giá trị sử dụng còn lại của đề xuất đo.** Chú giải thứ tự đến, khoảng cách và chiều ủng hộ hay bác bỏ giúp tách lỗi bỏ sót ứng viên khỏi lỗi kiểm ứng viên. Ba đối chứng từng nêu là toàn tiền tố, cửa sổ gần, và cửa sổ gần cộng tra theo khóa. Có thể đối chiếu độ phủ của bước sinh ứng viên theo quy tắc mà chưa cần gọi mô hình. Kết quả từ chèn đoạn đệm trung tính chỉ có giá trị chẩn đoán. Tập giữ lại của EXP-006 chưa được viết. [HYP-006 và Q-018](README.md#q-018--giới-hạn-phạm-vi-xem-lại-nào-giữ-được-liên-kết-có-căn-cứ-đến-muộn-với-chi-phí-phù-hợp).

## 5. Liên hệ với hiểu biết hiện có

- **Q-003.** Đủ về biểu diễn: hai trục thời gian và căn cứ đã đủ để ghi “bị bác bỏ lúc nào, ta biết lúc nào”. Bổ sung từ Zep: giữ cạnh cũ kèm mốc hết hiệu lực thay vì xóa.
- **Q-004 và Q-018.** Gruenheid và cộng sự cho thấy có thể sửa cụm khi có bằng chứng mới bằng các thao tác cục bộ trong bài toán liên kết bản ghi. Chi phí còn phụ thuộc vào cách chọn và chấm các ứng viên xét lại. Phạm vi định danh chỉ là một cách chọn ứng viên cho Safeguard. Q-018 vẫn mở.
- **Lỗ hổng EXP-004 (“rửa” thông tin thành gốc quan sát mới).** **Suy luận, giả thuyết chưa kiểm.** Liên kết muộn nới đường này: tìm lại lịch sử có thể trả về các mẩu do chính Safeguard phát (cảnh báo hiển thị trong luồng) hoặc câu trả lời của người dùng phản ứng với cảnh báo, nếu chúng quay lại luồng như quan sát mới có gốc riêng. Khi đó một kết luận cũ trở thành “căn cứ” cho liên kết sau. Biện pháp đề xuất: đánh dấu nguồn gốc mọi mẩu Safeguard tạo ra và đối chiếu gốc quan sát với vết sự kiện thật (điều EXP-004 để lại). Phép thử tương ứng có thể là phát lại tất định không cần mô hình, gộp vào công việc mô phỏng và vòng kín sau này; không đề xuất làm riêng bây giờ.

## 6. Giới hạn của ghi chú

Đã mở: Gruenheid (PDF, phần đầu và mô tả kết quả), Zep (HTML, mục 1–5), LoCoMo, LoCoMo-Plus, Laban (HTML, phần đầu và một phần bảng), SEP (đến mục 5.1). Chỉ thấy trích đoạn kết quả tìm kiếm: Papadakis và cộng sự về phân giải thực thể tiến dần, các khảo sát blocking; chưa dùng làm căn cứ. Không kiểm lại số trong bảng gốc hoặc chạy thử. Chưa tìm nghiên cứu về lừa đảo hoặc hội thoại đối kháng có bác bỏ muộn. Bản rà soát ngày 2026-12-09 đối chiếu báo cáo EXP-006, chưa kiểm mã, ca hay đầu ra từng lượt.

2026-12-06: phác thảo ghi chú, chưa chính thức hóa câu hỏi mới.
2026-12-09: cập nhật việc dừng EXP-006 và tách số phép xử lý khỏi kết luận về độ trễ.
