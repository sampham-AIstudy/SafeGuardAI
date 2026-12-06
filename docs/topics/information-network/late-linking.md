# Liên kết thông tin đến muộn: đã có gì và còn cần đo gì

Tóm tắt: **Khuyến nghị (đề xuất): chưa cần thực nghiệm riêng.** Ngữ nghĩa của việc nhận ra quan hệ muộn đã có lời giải hình thức trong tài liệu, và [EXP-006](../../experiments/EXP-006-relation-extraction/plan.md) đã dùng các cơ chế đó ở ba mốc cắt. Phần chưa có câu trả lời là hành vi khi chi tiết cũ nằm xa và chi phí khi hội thoại dài, cả hai đều có thể đo gần như không tốn tiền. Chỉ dựa tài liệu; chưa chạy gì.
Bí danh: liên kết muộn, late linking, thông tin đến muộn, bác bỏ muộn, sửa lại liên kết cũ, phân giải thực thể tăng dần, incremental entity resolution, belief revision, temporal knowledge graph memory, lien ket muon, thong tin den muon
Rà soát lần cuối: 2026-12-06

Phạm vi: [tầm nhìn mục 3](../../vision.md#5-ý-tưởng-cần-nghiên-cứu) nêu hai chiều. Chi tiết sớm chỉ thành căn cứ khi gặp thông tin sau (**ủng hộ muộn**), và dấu hiệu bị thông tin sau bác bỏ (**bác bỏ muộn**). Với EXP-006 chỉ dùng kế hoạch; chưa đọc mã, đầu ra hay ca.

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

## 3. Điều đã đủ để không cần thực nghiệm

- **Suy luận.** Tính đúng về ngữ nghĩa: tính lại quan hệ dẫn xuất trên toàn tiền tố ở mỗi mốc cho đáp án đúng theo định nghĩa. Cập nhật tăng dần chỉ cần khớp với nó, như Gruenheid và DRed làm trong phạm vi luật của mình. Vì vậy không cần đo riêng chuyện hai cách tính cho cùng kết quả khi luật xác định; chỉ cần kiểm đối chiếu khi cài đặt (đã có trong [phép đo đề xuất](incremental-review.md#đề-xuất-phép-đo-trên-nền-tảng-mô-phỏng)).
- **Suy luận.** Bác bỏ muộn không thể là phép thêm: cần giữ tách căn cứ, bị bác bỏ và mất hỗ trợ, cùng nguồn của bản sửa. “Ưu tiên tin mới” của Zep an toàn cho trí nhớ trợ lý, không an toàn cho Safeguard, vì lời “đính chính” có thể do chính kẻ gian gửi. Hướng này cùng ý với khuôn quan hệ của EXP-006, nơi vai “đã xác minh” cần căn cứ độc lập.
- **Suy luận.** Chi phí đồ thị không phải nút thắt ở quy mô một hội thoại. So mọi cặp trong 500 mẩu là khoảng 125 nghìn phép so, nhỏ so với cuộc gọi mô hình. Chi phí chủ yếu là số lần đọc của mô hình: tính lại cả tiền tố ở từng tin mới tốn `n(n+1)/2` lần đọc mẩu; trích mỗi mẩu một lần rồi chỉ xét `k` ứng viên cho tin mới tốn khoảng `n·k`. Đây là phép tính số học, không cần thực nghiệm.
- **Dữ kiện, giới hạn.** LLM kém ở việc nối gợi ý cũ không trùng từ và ít sửa giả định sớm (LoCoMo-Plus, Laban). Có thể lấy làm lý do thiết kế: không trông vào mô hình tự nhớ lại, mà dùng ứng viên do quy tắc sinh và câu hỏi tường minh. Bằng chứng chưa phải trên lừa đảo.

## 4. Còn mở, và phiên bản nhỏ nhất nếu cần

Kế hoạch EXP-006 nêu tham chiếu gián tiếp, nối nhiều hiện vật, vai tự khai và phản chứng, ba mốc cắt và các cặp chỉ đổi quan hệ. Phần “nhận ra quan hệ muộn rồi cảnh báo, hoặc bị bác bỏ rồi không cảnh báo” đã nằm trong thiết kế. Phần **chưa** được đo theo kế hoạch: (a) khoảng cách giữa hai căn cứ, vì kế hoạch cho mọi nhánh đọc cùng tiền tố tại mốc và không nêu giới hạn cửa sổ gần ([HYP-006](README.md#hyp-006--tra-lại-theo-khóa-ngoài-cửa-sổ-gần-sẽ-tìm-được-thêm-liên-kết-lần-đầu-khi-căn-cứ-đến-muộn)); (b) chi phí theo độ dài; (c) rút lại cảnh báo đã phát khi có bác bỏ muộn.

**Đề xuất, theo thứ tự rẻ đến đắt:**

1. **Không tốn gì: chú giải khi viết tập giữ lại.** Mỗi ca dương ghi thêm thứ tự đến và khoảng cách (số lượt) giữa căn cứ quyết định đầu và cuối, cùng hướng (ủng hộ muộn, bác bỏ muộn). Sau EXP-006, chia kết quả có sẵn theo các thẻ này, không gọi thêm mô hình. Mỗi tầng khoảng 50 ca dương nên chỉ để mô tả, không để kết luận. Việc này là thay đổi chú giải trên kế hoạch đã duyệt nên cần Research Lead đồng ý; không đổi ca nào.
2. **Chỉ đo độ phủ ứng viên theo khoảng cách, không gọi mô hình.** Chèn đoạn đệm trung tính vào các ca phát triển, rồi chạy riêng bộ sinh ứng viên bằng quy tắc với ba cấu hình: cả tiền tố (như kế hoạch EXP-006), cửa sổ `W` lượt, và cửa sổ cộng tra theo khóa. Đối chứng: cùng ca không đệm. Câu hỏi: độ phủ quan hệ quyết định có tụt dưới ngưỡng 90% mà EXP-006 đã dùng khi khoảng cách vượt `W`, và tra theo khóa có kéo lại không. Quyết định thiết kế bị đổi: mạng thông tin có cần chỉ mục tra khóa ngoài cửa sổ (HYP-006, Q-018) hay đủ giới hạn phạm vi và tính lại. Chi phí gọi Jev bằng không; cần Engineer chạy và tôi viết đoạn đệm trên tập phát triển, không phải tập giữ lại. Giới hạn: đệm trung tính chưa phản ánh phân bố hội thoại thật.
3. **Chỉ nếu bước 2 cho thấy khoảng trống:** chạy lại câu hỏi A và C với đệm trên một tập con nhỏ để xem độ chính xác của mô hình có giảm theo khoảng cách như LoCoMo-Plus gợi ý. Việc này tốn lượt Jev nên cần xin phép lại theo quy định ngân sách; không đề xuất lúc này.

## 5. Liên hệ với hiểu biết hiện có

- **Q-003.** Đủ về biểu diễn: hai trục thời gian và căn cứ đã đủ để ghi “bị bác bỏ lúc nào, ta biết lúc nào”. Bổ sung từ Zep: giữ cạnh cũ kèm mốc hết hiệu lực thay vì xóa.
- **Q-004 và Q-018.** Gruenheid cho thấy sửa lại cụm cũ khi có bằng chứng mới là bài toán đã được nghiên cứu, chi phí tỷ lệ với phần liên thông bị chạm. Với Safeguard phần đó là các mẩu cùng phạm vi định danh. Chưa có số đo cho hội thoại. Q-018 vẫn mở, vì nguồn nào cũng không đo giới hạn phạm vi xem lại trên hội thoại.
- **Lỗ hổng EXP-004 (“rửa” thông tin thành gốc quan sát mới).** **Suy luận, giả thuyết chưa kiểm.** Liên kết muộn nới đường này: tìm lại lịch sử có thể trả về các mẩu do chính Safeguard phát (cảnh báo hiển thị trong luồng) hoặc câu trả lời của người dùng phản ứng với cảnh báo, nếu chúng quay lại luồng như quan sát mới có gốc riêng. Khi đó một kết luận cũ trở thành “căn cứ” cho liên kết sau. Biện pháp đề xuất: đánh dấu nguồn gốc mọi mẩu Safeguard tạo ra và đối chiếu gốc quan sát với vết sự kiện thật (điều EXP-004 để lại). Phép thử tương ứng có thể là phát lại tất định không cần mô hình, gộp vào công việc mô phỏng và vòng kín sau này; không đề xuất làm riêng bây giờ.

## 6. Giới hạn của ghi chú

Đã mở: Gruenheid (PDF, phần đầu và mô tả kết quả), Zep (HTML, mục 1–5), LoCoMo, LoCoMo-Plus, Laban (HTML, phần đầu và một phần bảng), SEP (đến mục 5.1). Chỉ thấy trích đoạn kết quả tìm kiếm: Papadakis và cộng sự về phân giải thực thể tiến dần, các khảo sát blocking; chưa dùng làm căn cứ. Không kiểm lại số trong bảng gốc hoặc chạy thử. Chưa tìm nghiên cứu về lừa đảo hoặc hội thoại đối kháng có bác bỏ muộn. Chưa đọc mã, ca hay đầu ra EXP-006.

2026-12-06: phác thảo ghi chú, chưa chính thức hóa câu hỏi mới.
