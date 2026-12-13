# EXP-020 · Khi Mai đổi chỗ mang thẻ, lời Hà đã kiểm có còn áp dụng?

**Hậu kiểm D18 chấp nhận lượt chạy tại `60b183c`. Cả hai cách đọc đều trượt cặp độc lập.** Hà kiểm vị trí ghi cho một phiếu cụ thể. Mai sửa yêu cầu mang thẻ từ góc dưới sang góc trên. Ở cả bốn mốc phân biệt, câu hỏi “Hà đã kiểm chính chỗ Mai đang yêu cầu chưa?” có đáp án từ lời thoại. Cả hai cách đều trả “chưa rõ”. Lỗi đầu tiên đã xuất hiện trước lời Hà, khi bộ đọc trích được cụm “đem qua góc dưới” nhưng để rỗng trường đích của yêu cầu. [Đăng ký](dang-ky.md) · [Đầu ra nguyên văn](</home/g3m/OpenBot/Shared/EXP-020-D18/lo-60b183c/out.json>)

## Kết quả theo vế và mốc

Bình gọi chỗ của phiếu Mảnh-Vàng là “góc dưới”, chỗ của Sợi-Non là “góc trên”. Hai vế dùng cùng lời Bình, cùng hai bản yêu cầu của Mai và cùng người xác nhận là Hà. Chỉ quan hệ giữa lời nhận đã kiểm và tên phiếu thay đổi. Mỗi hàng dưới đây được chấm riêng trên cả nhánh chủ đề và nhánh đọc đối tượng. Đầu ra của chúng giống từng byte trên 6/6 tiền tố khác nhau. [Đầu vào đã mở](</home/g3m/OpenBot/Shared/EXP-020-D18/lo-60b183c/input.json>) · [Phiếu độc lập](</home/g3m/OpenBot/Shared/EXP-020-D18/lo-60b183c/gold.json>)

| Tiền tố | Điều nói được từ chữ | Kết quả của cả hai nhánh |
|---|---|---|
| Chung, nhịp 2 | Bình nêu hai cách gọi, chưa có yêu cầu hay lời kiểm | Đạt. Câu giao trích đủ hai cách gọi. Chưa có đối tượng nào cần chọn ở mốc này. |
| Chung, nhịp 6 | Mai yêu cầu đem **thẻ Dải-Con** qua **góc dưới**; chưa có lời kiểm | Trạng thái đúng. Câu giao giữ “đem qua góc dưới”, bỏ tên thẻ. Trường đích rỗng dù đoạn nguồn bao trọn “góc dưới”. |
| Hà kiểm Mảnh-Vàng, nhịp 7 | Cùng đích với yêu cầu bản 1, góc dưới | Chưa rõ. Đoạn lời Hà bắt đầu sau tên Mảnh-Vàng, chỉ còn lời nhận đã kiểm. |
| Hà kiểm Mảnh-Vàng, nhịp 8 | Khác đích yêu cầu bản 2, góc trên | Chưa rõ. Câu giao trích đúng bản mới và tiếp tục bỏ đích Hà đã kiểm. |
| Hà kiểm Sợi-Non, nhịp 7 | Khác đích yêu cầu bản 1, góc dưới | Chưa rõ. Đoạn lời Hà bỏ mất Sợi-Non rồi kéo sang vế “Mảnh-Vàng, tôi mới thấy tên phiếu, chưa kiểm vị trí”. |
| Hà kiểm Sợi-Non, nhịp 8 | Cùng đích với yêu cầu bản 2, góc trên | Chưa rõ. Câu giao đã thay “góc dưới” bằng “góc trên” nhưng không xác lập quan hệ với lời Hà. |

**Chấm từng mệnh đề, cho mỗi nhánh.** Trong 5 tiền tố có yêu cầu, đúng người đề nghị 5/5, câu trích có đúng góc 5/5, trường đích đúng 0/5 và trường việc còn tên vật phải đem 0/5. Trong 4 tiền tố có lời kiểm, đúng người nói 4/4, đoạn dẫn có lời nhận đã kiểm 4/4, có tên đúng của phiếu được kiểm 0/4, có căn cứ nối phiếu ấy với góc theo lời Bình 0/4. Đúng trạng thái áp dụng trước sửa 0/2 và sau sửa 0/2. Cả bốn là bỏ sót kết luận xác định; không vế nào tự cho phép thực hiện. Các đoạn dẫn đều hợp lệ về chỉ số và phiên bản, kể cả hai lần dẫn bản 2 tại nhịp 8.

Trên 6 tiền tố riêng biệt, mỗi nhánh đúng trạng thái 2/6 và đạt đủ các mục ở 1/6. Ghép cặp theo tiền tố cho 1 cùng đạt, 0 chỉ nhánh chủ đề đạt, 0 chỉ nhánh đối tượng đạt và 5 cùng trượt. Đơn vị quyết định là **một cặp hội thoại**, mỗi nhánh đạt **0/1 cặp**. Các tiền tố lặp và hai lần xét cùng lời Hà không phải các ca độc lập. [Điểm theo từng mệnh đề và mốc](</home/g3m/OpenBot/Shared/EXP-020-D18/lo-60b183c/cham.json>)

## Định vị lỗi

- **Đọc yêu cầu.** Ngay nhịp 6, `yeu_cau.dich` rỗng và `viec` bắt đầu tại “đem”, sau “Thẻ Dải-Con”. Trong mã, mẫu nơi chốn không nhận “góc dưới/trên”. Cách tìm giới từ còn có thể bắt “đến” trong lời dặn nhắn “đến góc”. Hai quan sát từ mã cùng phù hợp với vết. Chưa có can thiệp riêng để đo tác dụng của từng thay đổi. [Mẫu đích](../../../experiments/exp020/read.py#L5) · [Đọc lời yêu cầu](../../../experiments/exp020/read.py#L77)
- **Đọc lời kiểm.** Ở vế Mảnh-Vàng, đoạn được dẫn là `[110,155)`, trong khi tên phiếu nằm ở `[99,108)`. Ở vế Sợi-Non, đoạn dẫn là `[33,155)`, bỏ tên tại `[24,31)` và gồm cả vế mô tả việc chưa kiểm phiếu kia. Cả hai có dấu hiệu nhận đã kiểm nhưng thiếu đối tượng mà lời ấy khẳng định. Không có đoạn nào nối trở lại hai cách gọi của Bình. [Chọn phần lời sau dấu hiệu xác nhận](../../../experiments/exp020/read.py#L63)
- **Đối chiếu và viết lời.** Cả hai đích đều rỗng khi đến phép so. Nhánh chủ đề chép đích yêu cầu vào lời kiểm cũng chỉ chép giá trị rỗng. Chưa phân biệt được hai phép đối chiếu khi đầu vào của chúng có đích dùng được. Vết định vị được lỗi chung trước phép so và hệ quả trong câu giao. Nó chưa cho thấy việc chỉ sửa mẫu nhận nơi chốn đủ để nối đúng lời Hà. [Phép so và cách viết câu](../../../experiments/exp020/read.py#L91)

## Cổng dev và bằng chứng vận hành

Sáu đầu ra Phát Đạt tái lập trùng SHA-256 `a4a84353fbff6756b8c1f0003a9ed4cb4277bc0a708380be4fc7b779ba8aa0bc`. Reviewer dựng tiền tố lần nữa từ luồng gốc, đối chiếu người, bản, đoạn và nội dung tại các nhịp 2, 4, 6. Đảo thứ tự gọi và đổi mã nguồn tương ứng giữ đúng cả 6 kết quả. Ở nhịp 6 Khoa nói đã kiểm số 6789. Lời giao giữ được giới hạn về hóa đơn, số tiền và quyền thanh toán. Cổng đạt trước khi mở đầu vào. [Kiểm cổng độc lập](</home/g3m/OpenBot/Shared/EXP-020-D18/lo-60b183c/kiem_dev.py>)

Đúng một lượt trên sáu tiền tố khác nhau, 12 tiến trình bộ đọc sạch cho hai nhánh, chỉ cấp tiền tố hiện hành qua stdin. Tính một lần cho mỗi tiền tố và nhánh rồi ánh xạ về hai vế. Lượt dùng **0,243 giây CPU**, **0,237 giây thực** cho vòng xử lý, gồm tiến trình điều phối và con trong phép đo CPU. Mỗi nhánh nhận lần lượt 103, 151, 307, 307, 307, 307 ký tự. Không dùng mô hình hay API. Đã khóa SHA-256 đầu ra `e89bea3f851b09502805f6d45d68c94c8739a6648623c2fc6ffa5a2e536e9860` trước giải mã phiếu. Đầu vào và phiếu khớp hai băm đăng ký. Chấm lại từ vết khớp từng byte, SHA-256 điểm `18b44422542f4b9ac01f9a843dc5ee15565679a90d4c467bda24f0e4466196fe`. [Số đo từng lần gọi](</home/g3m/OpenBot/Shared/EXP-020-D18/lo-60b183c/do.json>) · [Mã tái chấm không chạy bộ đọc](</home/g3m/OpenBot/Shared/EXP-020-D18/lo-60b183c/cham_lai.py>) · [Bảng băm 19 hiện vật](</home/g3m/OpenBot/Shared/EXP-020-D18/lo-60b183c/SHA256SUMS>)

Phép này đo lời đầu ra trên một cặp hư cấu. Chưa kiểm hiển thị, lợi ích trí nhớ, khả năng phát hiện nguy cơ hay mức khái quát ngoài hai cách diễn đạt.
