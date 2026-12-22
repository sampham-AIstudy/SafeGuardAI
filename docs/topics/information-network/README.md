# Một tin mới có thể đổi liên hệ giữa hai tin cũ

Theo [định hướng Core](../../project/dinh-huong-core-2026-12-20.md), mỗi tin trọn vẹn là một nút trong hội thoại. Có thể trỏ tới một vùng ảnh hoặc đoạn âm thanh trong tin. Hai tin liên quan chặt khi tin sau **hủy** yêu cầu trước. Trọng số liên quan giúp tìm, chưa nói hai tin đồng ý.

## Tìm ứng viên

Xét đường trả lời, thời gian, khóa hiếm, cụm cùng chỉ người hoặc sự việc, và tín hiệu [đa phương thức](../representation/non-text-information.md). Hợp theo thứ hạng từng đường khi thang điểm chưa so được. So nguồn gần giống với nguồn đúng. Ghi riêng chưa đề cử, bị cắt khỏi danh sách, không đọc được và đã đọc nhưng còn mơ hồ. Khi cần, tìm ngoài danh sách đã xếp hạng.

[ImageBind](https://arxiv.org/pdf/2305.05665#page=5) gợi cách đối sánh khác phương thức. [RRF](https://cormack.uwaterloo.ca/cormack/cormacksigir09-rrf.pdf) gợi cách hợp thứ hạng. Đối sánh tốt không bảo đảm đúng vật được chỉ hoặc đúng quan hệ. [Clef-Omni](../../sources/clef-omni-method-evidence.md) là ứng viên, chưa được chọn.

## Đúng đối tượng và phạm vi

Nối đúng ảnh vẫn có thể sai người, dòng, đợt giao dịch hay nghĩa vụ. Tách người yêu cầu, người cần làm, đích, vật, lý do viện dẫn và lần xảy ra. Giữ nhiều ứng viên hoặc để trống từng vai. Phân biệt một việc lặp lại với hai lần nhắc cùng một việc. Gắn mỗi cách đọc với phần nguồn phân biệt được chúng. Không ép quan hệ nhiều vai thành các cặp rời mất phạm vi.

- [Tham chiếu khi hội thoại chưa kết thúc](https://arxiv.org/pdf/2205.10670) và [đối chiếu sự kiện](https://aclanthology.org/2022.emnlp-main.58.pdf#page=7) gợi cách giữ khả năng sửa. [Vai tiếng Việt](../../sources/vietnamese-request-roles.md) cần kiểm riêng. Ở thử nghiệm đã mở, thu hẹp cụm người giúp một số cách gọi lặp lại, chưa giải quyết cập nhật danh tính mới (`da80ad2:docs/experiments/EXP-018-contextual-memory/ket-qua-bien-S.md`).
- [QUDSELECT](https://aclanthology.org/2024.emnlp-main.76.pdf#page=3), [QUDeval](https://aclanthology.org/2023.emnlp-main.325.pdf#page=6) và [TED-Q](https://aclanthology.org/2020.lrec-1.141.pdf#page=7) gợi cách dùng câu hỏi ngầm để tìm tiếp. Phải dựng câu hỏi từ thông tin đã có, không đưa chi tiết chỉ xuất hiện ở câu trả lời vào tiền đề. Lời mới có thể độc lập hoặc chỉ làm rõ một vai. So tìm lặp [IRCoT](https://aclanthology.org/2023.acl-long.557/) với [truy hồi qua đồ thị](https://arxiv.org/abs/2405.14831) trên cùng nguồn.

## Cập nhật và truy hồi

Một phương án là giữ cạnh có hướng từ mới về cũ, cùng chỉ mục ngược cho việc xét lại. Khi một nguồn đổi, duyệt cả quan hệ phụ thuộc **và các ứng viên chưa từng nối**. Đính chính có thể làm một ứng viên cũ phù hợp trở lại. Ghi lý do, hướng, mốc biết, hiệu lực, phiên bản và phạm vi từng lần đổi. Quan hệ giúp tìm khác với [căn cứ của kết luận](../fact-vs-interpretation/README.md).

**Cách dùng đồ thị.** Trên LongMemEval-S và M, SimGraph mở rộng một bước theo cạnh gần nghĩa và tìm lại ít phiên đúng hơn chỉ mục phẳng trong 5 và 10 kết quả đầu. Trong phép so hai cấu hình tốt nhất không dùng văn bản gốc làm khóa tìm, đồ thị thực thể (có mô tả, không mở rộng) tìm lại phiên tốt hơn chỉ mục phẳng, dù trả lời kém hơn nếu chỉ đọc khóa ([Does Memory Need Graphs?](https://aclanthology.org/2026.acl-long.1232.pdf), bảng 4 và 7).

**Đối chứng cho đồ thị.** Trên [LongMemEval-M, mục 5.2–5.3](https://proceedings.iclr.cc/paper_files/paper/2025/file/d813d324dbf0598bbdc9c8e79740ed01-Paper-Conference.pdf), thêm dữ kiện trích được vào khóa tìm và giữ nguyên lượt để đọc giúp cải thiện cả truy hồi lẫn trả lời. Thay nội dung gốc bằng dữ kiện trích ra làm giảm điểm trả lời chung, dù có lợi cho câu hỏi cần nối nhiều phiên.

So trên cùng tiền tố với tính lại toàn bộ. Đo số cạnh bỏ sót, số ghép nhầm, chi phí duy trì, độ trễ và ảnh hưởng tới kết luận. Để chứng minh hiểu trước câu hỏi, cần vết cập nhật trước lúc hỏi. [Hiểu diễn tiến](hieu-dien-tien-khi-chua-co-cau-hoi.md) · [Liên hệ muộn](late-linking.md) · [Xét lại tăng dần](incremental-review.md).

## Tự nhận ra lúc cần chú ý

- Ở bài theo dõi trạng thái của [TriggerBench, bảng 4](https://arxiv.org/html/2606.23459), GPT-4.1 đạt 57,4% khi ràng buộc chỉ được ngầm hiểu và 100% khi được giao rõ (ngữ cảnh cơ sở, lượt cần nhắc, không có việc chen ngang). Nhớ được khi có người hỏi chưa chứng minh hệ tự nhận ra lúc cần nhắc.
- Trong phép thử trên 150 video của MemoProBench ([MemoProAgent, bảng 4](https://arxiv.org/html/2610.22671)), GPT-5.3-Chat nhắc đúng nội dung, đúng lúc và đúng một lần ở 96% số video khi căn cứ chuẩn chỉ hiện trong khoảng cần nhắc và 38% khi luôn hiện. Với kết quả truy hồi, tỷ lệ là 15,3% khi vẫn được gợi đúng khoảng và 8% khi truy hồi ở mọi bước, nên cần đo riêng khả năng tìm căn cứ và chọn thời điểm.
