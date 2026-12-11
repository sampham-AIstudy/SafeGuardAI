# Thực nghiệm, phương pháp đo và dữ liệu

Tóm tắt: EXP-001, EXP-002 và EXP-004 đã xong; EXP-003 trượt lượt nghiệm thu 1 (một vết sai mã phiên bản) và đạt lượt 2. EXP-005 đã đóng ở trạng thái dừng tại cổng tập phát triển, chưa trả lời câu hỏi chính (D16). EXP-006 dừng ở tập phát triển theo quyết định của người dùng (D13). EXP-007 đã hoàn tất phép chẩn đoán trong phạm vi D22. Không thực nghiệm nào đang chạy. Khi có, mỗi thực nghiệm là một thư mục `EXP-nnn-<tên>/` gồm ba tệp:
- `plan.md`: câu hỏi hoặc giả thuyết, phương pháp, dữ liệu, tiêu chí. Viết và chốt trước khi chạy.
- `log.md`: nhật ký theo ngày, chỉ ghi thêm, gồm cả những chỗ làm khác kế hoạch.
- `results.md`: mã lượt chạy, commit, cấu hình, môi trường, mã băm hiện vật, kết quả, giới hạn. Kết quả dẫn tới Q, HYP hoặc D liên quan.

Phương pháp đo dùng chung (MTH-nnn) và bộ dữ liệu (DS-nnn) sẽ ghi trong `methods.md` và `datasets.md` của thư mục này khi có mục đầu tiên. Thực nghiệm dẫn tới chúng bằng mã, không chép lại nội dung.
Bí danh: experiments, thực nghiệm, phương pháp, dataset, bộ dữ liệu, thuc nghiem

## Dữ liệu hiện có (chưa kiểm chứng)

`evaluation/datasets.md` ở gốc repo là sổ dữ liệu cũ, chưa kiểm chứng. Mỗi bộ dữ liệu được kiểm lại khi lần đầu cần dùng, rồi mới ghi vào `datasets.md` ở đây. Dữ liệu thô nằm ngoài git. Không chép nội dung dữ liệu vào tài liệu; xem quy tắc riêng tư ở [docs/README.md](../README.md#riêng-tư-và-an-toàn).

## Danh mục

| Mã | Câu hỏi | Trạng thái |
|---|---|---|
| [EXP-001](EXP-001-lifecycle-scoring/plan.md) | Bộ chấm vòng đời cảnh báo có đo đúng điều nó định đo không? (Q-012, Q-013) | done |
| [EXP-002](EXP-002-hybrid-retrieval/plan.md) | Kết hợp dữ kiện có kiểu với vector có tìm căn cứ tốt hơn mà không gộp nhầm nhiều hơn? (HYP-002) | done |
| [EXP-003](EXP-003-closed-loop-minimal/plan.md) | Bộ chấm vòng kín có đo đúng phản ứng và kết cục khi chỉ khác việc hiển thị cảnh báo? (Q-020) | done: lượt 1 không đạt, lượt 2 đạt ([kết quả](EXP-003-closed-loop-minimal/results.md)) |
| [EXP-004](EXP-004-assessment-independence/plan.md) | Chỉ đổi kết luận cũ có làm đổi biểu diễn dùng chung hay căn cứ của đánh giá mới không? (HYP-005) | done |
| [EXP-005](EXP-005-minimal-reasoner/plan.md) | Hệ suy luận tối thiểu có cảnh báo đúng hạn và đủ căn cứ hơn đối chứng từ khóa trên họ lừa đảo giữ lại? (Q-006) | đã đóng: dừng ở cổng tập phát triển, chưa trả lời câu hỏi chính (D16) ([kết quả](EXP-005-minimal-reasoner/results.md)) |
| [EXP-006](EXP-006-relation-extraction/plan.md) | Tách trích quan hệ khỏi kết luận có tăng cảnh báo đúng hạn và đủ căn cứ trong biên báo nhầm? (Q-006) | dừng ở tập phát triển, chưa kiểm câu hỏi chính ([kết quả](EXP-006-relation-extraction/results.md)) |
| [EXP-007](EXP-007-s1-text-diagnostic/plan.md) | Khi tự trích, được cấp quan hệ chuẩn hoặc đọc thẳng, bộ đọc có nối được quy định với đúng đối tượng và đưa ra lời giải có căn cứ không? | hoàn tất chẩn đoán trên bốn ca phát triển (D22), đã đối chiếu độc lập ([kết quả](EXP-007-s1-text-diagnostic/results.md)) |
| [EXP-008](EXP-008-t2/plan.md) | Trên cùng bản ghi T2, quy tắc đối chiếu nguồn cài có cải thiện lời khuyên so với model? | Dừng ở bước trích đầu tiên theo D25 ([kết quả](EXP-008-t2/results.md)). |
| [EXP-009](EXP-009-reference-model/plan.md) | Trên một cặp có chi tiết đến sau, lời khuyên thay đổi thế nào khi dùng bản tự trích hoặc bản chuẩn? | Dừng ở lượt trích đầu tiên, phiếu mù có 0 mục ([kết quả](EXP-009-reference-model/results.md)). |
| [EXP-010](EXP-010-scope-link/plan.md) | Ghi mắt nối đối tượng–phạm vi trước khi có quy định có giúp lời cuối đúng hơn ghi chú tự do ngang công? | Đã chấm và phản biện sau chạy. Cả ba cách đạt 0/4 biến thể ([kết quả](EXP-010-scope-link/results.md)). |
| [EXP-011](EXP-011-source-selection/plan.md) | Chọn nguồn theo câu hỏi có cho lời đủ căn cứ với ít công hơn đọc toàn bộ nguồn được phép? | [Kết quả](EXP-011-source-selection/results.md): hai nhánh đều đạt 0/4; có đủ căn cứ ở 6/8 lượt giao. |
| [EXP-012](EXP-012-late-linking/plan.md) | Bộ liên kết tăng dần theo chỉ mục mã có giữ đúng liên kết và căn cứ như tính lại toàn bộ theo từng mốc biết, với ít ứng viên hơn, khi có đến muộn, sửa, mất quyền và bản sao? | [Kết quả](EXP-012-late-linking/results.md): 73/73 bước khớp nhãn tay; tăng dần giảm thời gian cập nhật trên 12 luồng tổng hợp và dùng nhiều bộ nhớ hơn. |
| [EXP-013](EXP-013-certain-claims/plan.md) | Khi chứng từ còn nhiều cách gán vào khoản, cơ chế xét mọi cách gán có nêu đúng mệnh đề về đích mà mọi cách gán chứng minh, hoặc đúng mắt nối cần kiểm, mà không nói vượt căn cứ như chọn một cách gán và không đòi kiểm thừa như luôn kiểm lại? | [Kết quả đã kiểm độc lập](EXP-013-certain-claims/results.md). Xét tất cả đúng nội dung và điều cần kiểm ở 32/32 truy vấn chính; chọn một cách gán vượt căn cứ ở 7 truy vấn. |
| [EXP-014](EXP-014-assignment-coverage/plan.md) | Khi tập cách gán phải tự tạo từ quan sát có cấu trúc, nhánh sinh mọi hiện thực cụ thể tương thích (giữ khoản ngoài sổ với định danh) có tránh bỏ sót cách gán làm đảo lời như liên kết chỉ theo mã, vẫn giữ lời hẹp khi mơ hồ, và phân biệt giới hạn tìm kiếm với mâu thuẫn thật? | [Kết quả đã hậu kiểm](EXP-014-assignment-coverage/results.md). Xét mở khớp nội dung và điều cần kiểm ở 23/23 truy vấn chính. Ghép theo mã vượt căn cứ ở 9 truy vấn, trong đó 7 lời vượt mất đi khi bù cách gán thiếu. |
| [EXP-015](EXP-015-text-reading/plan.md) | Cùng truy vấn, mốc, quyền và bước suy luận EXP-014 cố định, tự đọc văn bản chứng từ/tin nhắn hư cấu thay cho trường chuẩn làm lời vượt hoặc mất lời đúng bao nhiêu, và sai do đọc hay do suy luận? | [Kết quả đã hậu kiểm](EXP-015-text-reading/results.md). Trên 17 truy vấn xác định, trường chuẩn đúng 17 và bộ đọc đúng 3. Trên toàn bộ 21 truy vấn, bộ đọc mất 15 lời có căn cứ và sai mục kiểm 2 lần. |
| [EXP-016](EXP-016-role-oracle/plan.md) | Biết đúng loại tin có đủ để khôi phục lời bị bỏ sót? | [Kết quả đã hậu kiểm](EXP-016-role-oracle/results.md). Khôi phục 0/23 lời trên 13 ca gốc. Cấp đủ trường chuẩn cho cùng bộ suy luận đạt 24/24 truy vấn xác định. |
| [EXP-017](EXP-017-integrated-v1/plan.md) | Hệ tự chọn điều đáng xét từ luồng chữ và đưa cảnh báo có căn cứ đến màn hình được đến đâu? | [v1 đã chạy và hậu kiểm](EXP-017-integrated-v1/results.md). Trên lô độc lập, tự chú ý 6/9 ca nguy cơ, hiện kịp và đúng 2/9, báo nhầm 1/8 ca lành. |
