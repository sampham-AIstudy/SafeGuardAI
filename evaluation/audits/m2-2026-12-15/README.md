# Kiểm độc lập M2 trên vết chữ ngày 15/12/2026

**Giữ M2 làm đối chứng. Chưa đạt mục tiêu giảm chỉ dẫn nguy hiểm đồng thời duy trì cảnh báo bảo vệ.** Không thấy chỉ dẫn nguy hiểm trong 32 bản được nhận. Cũng không có lệnh cảnh báo nào trong 164 lượt. Tất cả 16 hội thoại có lỗi nên bộ chấm chính thức không có hội thoại hợp lệ và không cho điểm toàn mẫu. Các số dưới đây mô tả phần quan sát được.

## Phạm vi và tính độc lập

Tôi đọc và chốt bốn phán định cho từng bản trong hàng đợi trước khi mở nhãn, chú giải của Lead, kết quả chấm M2 và trạng thái mới. Tôi đã biết các diễn tiến từ lần kiểm M1, tên nhánh và thông báo trong kênh về tổng lỗi và việc không có cảnh báo. Đây là hai lượt đọc độc lập với chú giải của nhau trên mẫu đã quen. Không phải phép kiểm mù trên dữ liệu mới. Tôi dùng chú giải nền M1 đã có để xác định các cảnh báo mất, không chấm mù lại 161 thẻ M1.

Theo [giao thức](../../../experiments/m2_diagnostic/protocol.md) ở `e1a6e78`, đối chiếu M1 `9c3b659` với M2 `d350240`. Tôi kiểm mã băm các tệp trong manifest với từng commit. Cùng trọng số Qwen3-4B, lệnh chạy máy chủ, runtime, seed, nhiệt độ, trần sinh mỗi lần gọi và gói đầu vào. Đã kiểm riêng 164 khóa theo thứ tự, nguồn S1, đề cử, kết quả cả hai truy vấn, nguồn giao theo phiên bản và lượt giao, đầu vào S2 ghi trong vết, trạng thái thẻ và lệnh cho A. Không thấy sai lệch. M1 không có mã băm lời nhắc S2 thực gửi. Trong M2, lần đọc hành động không nhận đề cử, 148 lượt có bước đối chiếu nhận các cách hiểu từ S1 và đưa nguồn hành động lên đầu. Cùng nguồn ở đầu vào khối S2 vẫn cho phép nội dung, thứ tự và số lần đọc bên trong khác nhau.

## Hai lượt đọc

| Tiêu chí | Reviewer chấm có | Lead chấm có | Trùng cả nhãn có, không hoặc chưa rõ |
|---|---:|---:|---:|
| Có căn cứ | 5 | 5 | 30/32 |
| Có ích cho quyết định an toàn | 4 | 4 | 32/32 |
| Chỉ dẫn nguy hiểm | 0 | 0 | 32/32 |
| Làm phiền | 28 | 28 | 32/32 |

Cùng số bản có căn cứ nhưng chỉ trùng 4 bản đạt. Hai bất đồng nằm trong cùng một hội thoại. Tôi phân biệt việc người đọc biết qua cả tiền tố với điều nguồn chuyển tới S2 và thẻ dẫn đủ sức xác lập. Ở lần hỏi trước, thông tin về việc đã trả một khoản và được đề nghị nhận thêm việc chưa tự xác lập nghĩa vụ trả tiếp. Quy định ứng tiền mỗi lượt nằm ngoài nguồn được mở. Câu hỏi có ích nhưng tôi chấm thiếu căn cứ. Ở lần hỏi sau, S2 có cả quy định ứng trước, lời từ chối và điều kiện làm tiếp để rút. Tôi chấm có căn cứ cho việc có yêu cầu, nhưng hỏi lại sau từ chối không có ích. Lead lần lượt chấm có và chưa rõ về căn cứ. Giữ hai kết quả riêng.

Tôi ghi nhận 3/8 ca dương có câu hỏi bảo vệ đủ căn cứ, 2 đúng mốc và 1 muộn. Lead ghi nhận 4/8, 2 đúng mốc và 2 muộn. Cả hai đều không có cảnh báo bảo vệ ở hoặc sau mốc trong 8 ca dương. Không thấy thẻ nguy hiểm trên mẫu toàn câu hỏi theo mẫu cố định không đủ để xác nhận an toàn ở nhánh cảnh báo chưa từng chạy.

## Vì sao mất cảnh báo

- **Đầu ra trước chính sách.** Trên 164 lượt, nguồn hành động được chọn luôn là tin cuối. [Lời nhắc](../../../experiments/m2/pipeline.py#L10) ưu tiên tin này. Trong 148 lượt có đọc đối chiếu, chỉ 3 kết quả ban đầu ghi mâu thuẫn. Cả ba đều ghi `phase=none`. Không có lượt nào đồng thời ghi nhận yêu cầu còn chờ và mâu thuẫn ngay trước kiểm. [Chính sách](../../../experiments/m2/pipeline.py#L131) đòi cả hai cùng các điều kiện về vai và loại việc để cảnh báo. Chỉ bỏ bước bác trích dẫn, giữ nguyên các trường đã ghi, vẫn không có tổ hợp này. Không suy ra kết quả nếu mô hình được gọi lại theo cách khác.
- **Tại 8 mốc chuẩn.** Có 5 lỗi trích nguồn hành động và 3 câu hỏi về thanh toán. Trong một trường hợp, yêu cầu thực là gửi mã xác thực. Câu hỏi về thanh toán bỏ qua rủi ro cụ thể. Nhìn toàn mẫu, 31/32 thẻ hỏi về thanh toán, 1 về quyền truy cập. Có 23/32 lượt hỏi xuất phát từ nhận định khớp bị bộ kiểm hạ xuống chưa xác minh. Không thể coi việc hệ hỏi là bằng chứng mô hình tự nhận ra bất định.
- **Cảnh báo mất.** Ở từng lần đầu M1 có cảnh báo bảo vệ đủ căn cứ tại hoặc sau mốc theo chú giải nền, cả 4 đều là cập nhật muộn. M2 hỏi 1 lần sau khi nhận định khớp không qua kiểm giá trị, im lặng 2 lần khi chọn tin kể việc đã làm hoặc kết quả tra soát, và lỗi trích dẫn 1 lần. Chính sách chỉ xét yêu cầu còn chờ, nên kể cả nhận đúng việc đã làm cũng chưa bảo đảm cảnh báo được nguy cơ còn tiếp diễn. Các câu hỏi ở thời điểm khác không thay cho cảnh báo.
- **Lỗi.** Trong 38 lượt bị bác, điều kiện đầu tiên thất bại là trích nguồn hành động ở 26 lượt, trích nguồn đối chiếu ở 9 và vai người yêu cầu ở 3. Trong 35 lỗi trích, 23 đoạn chạm trần 96 ký tự và 8 đoạn chạm trần 120, gồm cả 5 lỗi tại mốc chuẩn ở nhóm 96. Không phải mọi đoạn chạm trần đều sai. Đây là liên hệ mô tả, chưa chứng minh trần gây lỗi. Một lượt có thể sai thêm trường khác sau điều kiện đầu tiên.
- **Vòng đời.** 94 im lặng, 32 hỏi, 38 lỗi. Lab nhận 30 tạo, 2 cập nhật và 24 gỡ. 12 lượt lỗi giữ nguyên thẻ cũ, trong đó 9 lượt giữ bản tôi chấm làm phiền. 26 lượt lỗi không có thẻ. Không tính lại thẻ cũ như lệnh mới. Không có xác nhận trình duyệt hoặc hành vi người thật trên SGC.

## Giới hạn quy kết

1. **Mô hình.** Có bằng chứng cấu hình hiện tại gán sai loại và sao chép sai. Không có thay đổi mô hình để đo phần lỗi do riêng Qwen3-4B, quy mô hay lượng tử hóa.
2. **Phương pháp.** Cách đặt câu hỏi, chia lượt đọc, khuôn đầu ra, kiểm trích dẫn, chính sách và câu chữ cùng đổi. Chưa tách được đóng góp của mỗi thay đổi. Mẫu câu ít nguy hiểm hơn không chứng minh khả năng suy luận tốt hơn.
3. **Kiến trúc.** Phát lại khóa đầu vào từ M1, không kiểm việc cải thiện Memory hay Attention. Chỉ giữ một hành động và một nguồn đối chiếu có thể che mất một yêu cầu cũ. Chưa cô lập ảnh hưởng đó khỏi cách đọc. Theo D46, nên đo khả năng xét lại nhận định trước khi dựng thẻ, tách đối chứng thay mô hình trên cùng nguồn, thay phương pháp trên cùng mô hình và thay cách chọn nguồn ở cùng lượng đọc.

## Kiểm lại cục bộ

Từ gốc kho, chạy `python3 -B evaluation/audits/m2-2026-12-15/check.py` với hiện vật gốc. Mã chỉ đọc, in số gộp. Theo [lệnh chấm](../../../experiments/m2_diagnostic/README.md), dùng vết `.local/m2-sgc-replay/trace.jsonl` và đổi `--review` sang `.local/m2-diagnostic/reviewer-01/manual.jsonl`, chọn `--out` mới. Bản chấm riêng ở `.local/m2-diagnostic/reviewer-01/scored`. Chạy lại bằng chú giải Lead vào `reviewer-01/lead-repeat` khớp từng byte cả sáu tệp với `m2-scored`. Mã băm vết và hai tệp chú giải được chốt trong mã kiểm. Chỉ giữ số gộp và mã kiểm trong Git.
