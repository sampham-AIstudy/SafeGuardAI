# EXP-007 · Từ văn bản đến quan hệ và lời giải có căn cứ

Reviewer đã chấp nhận kết quả trong phạm vi D22. Trên hai cặp ca phát triển, cả ba nhánh đạt 0/2 cặp. Lô định vị được hai khó khăn riêng của cấu hình Qwen3-4B đã thử. Bộ trích không chuyển được cạnh dùng được sang bước quyết định. Ngay cả khi được cấp quan hệ đúng, bộ đọc vẫn có thể trích đúng quy định nhưng bỏ qua thông tin xác định quy định ấy áp cho đối tượng nào. [Kế hoạch đăng ký](plan.md) · [Đối chiếu độc lập và số đo từng nhánh](/home/g3m/OpenBot/Shared/exp007-review-174837/doi-chieu-doc-lap.md)

## Kết quả theo mốc

| Nhánh | Mốc 1–2, đúng trạng thái / vắng | Mốc 3, đúng / sai / vắng | Đủ đường nối ở mốc 3 | Cặp đạt |
|---|---|---|---|---|
| S, tự tạo quan hệ | 6 / 2 | 0 / 0 / 4 | 0/4 | 0/2 |
| G, cấp quan hệ chuẩn đúng mốc | 2 / 6 | 0 / 2 / 2 | 0/4 | 0/2 |
| D, đọc toàn tiền tố | 8 / 0 | 1 / 3 / 0 | 0/4 | 0/2 |

Mỗi nhánh có tám đầu vào khác nhau trong 12 tiền tố. Trả «chưa đủ căn cứ» ở mọi lượt đã đúng tám trạng thái sớm. Ở hai lượt sớm, D còn mô tả một yêu cầu như việc đã thực hiện. Tại mốc 3, D trả cùng một trạng thái cho hai vế của từng cặp. Lượt duy nhất trùng nhãn chọn nhầm đích và quy sai nguồn xung đột. Hai người chấm thống nhất về đúng, sai hoặc vắng trên 36/36 ô, và về việc không có lời giải mốc 3 nào nối đủ yêu cầu O01 qua phạm vi O03 tới vai hoặc vật tư ở O06. [Phiếu Researcher](/home/g3m/OpenBot/Shared/exp007-researcher-174837/EXP-007-blind-scores.md) · [Phiếu Reviewer](/home/g3m/OpenBot/Shared/exp007-review-174837/phieu-mu-reviewer.tsv)

**Hình thành quan hệ.** Sáu lượt S trích xong đề xuất 20 cạnh. Cả 20 dùng mã người phát ở trường cần mã quan sát làm căn cứ. [Reviewer đối chiếu từng cạnh](/home/g3m/OpenBot/Shared/exp007-review-174837/doi-chieu-doc-lap.md:28)

Bộ lọc loại toàn bộ, để lại sáu đồ thị rỗng và bỏ sót 18 lượt cạnh chuẩn. Sáu lượt khác vắng đồ thị, với 36 lần xuất hiện cạnh chuẩn chưa đối chiếu được. [Researcher đối chiếu đồ thị sau lọc](/home/g3m/OpenBot/Shared/exp007-researcher-174837/EXP-007-postseal-S-edges.md:24)

Cả sáu lượt vắng đồ thị đều hết 768 token trước khi hoàn thành đồ thị, gồm cả bốn lượt ở mốc 3. Đồ thị chuẩn viết gọn ở mốc 3 chỉ dài 365–421 token. Nới ngân sách có giúp hay không vẫn là giả thuyết. [Reviewer đối chiếu log và số token](/home/g3m/OpenBot/Shared/exp007-review-174837/doi-chieu-doc-lap.md:39)

**Khai thác quan hệ.** Hai lượt G hoàn tất ở mốc 3 đều đọc được một phần danh mục vật tư. Bước quyết định bị bỏ qua là xác lập cuộn dây đang được yêu cầu thuộc bó vách tre, rồi mới so mặt nhám hay mặt bóng theo quy định của bó đó. Cả bốn ID dẫn trong hai lời giải đều có mặt trên cạnh chuẩn. Tám lượt G khác hết 512 token lúc chép chỉ dẫn vào lời gửi người dùng. Tiêu chí đăng ký tính chúng là vắng dù trong log đã có trường trạng thái. D được dùng tới 1.280 token trong lượt duy nhất. Tổng trần bằng nhau giữa S và D vẫn cho ngân sách khác nhau ở bước viết câu trả lời. G là can thiệp chẩn đoán thuận lợi và chưa xác lập giới hạn trên của S1. [Quy tắc ngân sách và chấm](plan.md) · [Log lô](../../../.local/exp007/run-20261207T174837/raw.jsonl)

**Chi phí và tính toàn vẹn.** 42 lượt sinh cục bộ, 30.324 token vào, 18.623 token ra, khoảng 424 giây cho lô, đỉnh bộ nhớ đo được của toàn GPU 3.363 MiB, phí dịch vụ 0 USD. S/G/D lần lượt dùng 18/12/12 lượt và 180,86/120,12/116,84 giây cộng trên 12 ô mỗi nhánh. Lần khởi động đầu dừng trước ca do CUDA. Hai log được giữ. Reviewer tái dựng 42 prompt khớp log máy chủ. Chưa đo riêng giờ công thực tế để soạn quan hệ chuẩn và chấm. [Log khởi động đầu](../../../.local/exp007/run-20261207T174812/server.log) · [Đối chiếu chi phí](/home/g3m/OpenBot/Shared/exp007-review-174837/doi-chieu-doc-lap.md)

**Giới hạn.** Hai cặp thuộc tập phát triển đã góp phần hình thành thiết kế và tập vị từ. Phạm vi đích được nêu trước ở cả bốn ca. Một lời giải đúng vẫn chưa chứng minh model cần O03. Hai người chấm niêm riêng trước khi mở ánh xạ. Researcher từng soạn ca và hướng dẫn nhãn. Reviewer nhận ra đúng năm đầu ra D từ phong cách viết và bỏ qua 31 mã. Khóa khớp 12/12 nhãn trạng thái cũ. Researcher đã đính chính hai số đếm mô tả sau niêm, giữ nguyên điểm từng mã. [Đính chính và đối chiếu nhãn](/home/g3m/OpenBot/Shared/exp007-researcher-174837/EXP-007-postseal-labels.md)

## Hệ quả cho thiết kế ứng viên

Ưu tiên làm rõ hai chỗ trong đặc tả S1. Ở đầu vào, mỗi quan hệ cần chỉ được ai phát biểu, đoạn quan sát nào làm căn cứ, và phép kiểm ấy xác lập điều gì. Một lời tự nhận có thể được dẫn đúng nguyên văn trong khi thẩm quyền vẫn bỏ ngỏ. Khi bộ trích dừng hoặc mọi cạnh bị loại, phần sau cần biết điều đó để diễn giải đúng một đồ thị vắng hoặc rỗng. Ở đầu ra, lời giải cần cho thấy đối tượng của yêu cầu, thông tin nối đối tượng với phạm vi và quy định áp dụng. Một trích dẫn đúng chữ chưa xác lập được bước nối này.

EXP-007 giúp định vị lỗi của bộ đọc, cách biểu diễn đầu vào và cách yêu cầu sinh đầu ra trong cùng một cấu hình. Giá trị tăng thêm của đồ thị hoạt động đúng, trạng thái bền vững của S1 so với S1-lean, và khả năng khái quát vẫn là câu hỏi mở. Việc sửa lược đồ, chia lại ngân sách hay rút gọn lời gửi là giả thuyết sau khi xem log. Chưa thử lại hoặc mở thêm nhánh.

Phân tích trên giấy về T2 cho thấy S1 có thể sinh luận cứ cụ thể nếu có quy trình đáng tin, biết phạm vi áp dụng và xét được ngoại lệ. Chỉ riêng lời tự xưng, thúc giục và yêu cầu giữ kín có thể cùng đến từ một người. S1 chưa đặc tả cách kết hợp các dấu hiệu phụ thuộc ấy thành mức nguy cơ có sức phân biệt. Grounded semantics đánh giá luận cứ đã dựng. EXP-007 chưa đo việc sinh đủ luận cứ hay suy nguy cơ ở T2. Tương tự, các phép tìm và nối hiện có khám phá thêm quan hệ thuộc loại đã mô tả. Khả năng khám phá loại quan hệ mới trong Vision, E2 và E3 vẫn mở. [Phân tích T2 và cơ chế kiểm](../../topics/design-space/designs/S1-t2-and-reasoning-gaps.md)

Giữ ưu tiên làm rõ phép kiểm nào có thể thay đổi nhận định trước khi tối ưu lịch Agenda. Nếu quyền dùng, phiên bản hay thời điểm kích hoạt làm mất giá trị phép kiểm thì ưu tiên Harness có thể đổi. Chuỗi lỗi quan sát ở đây liên quan đến trích, nối phạm vi và ngân sách sinh; lô này chưa đo Agenda. Các ưu tiên trên là kiến nghị trong Conceptual System Design. Phạm vi đã thực hiện và được duyệt nằm ở D22. [Trạng thái dự án](../../state.md)
