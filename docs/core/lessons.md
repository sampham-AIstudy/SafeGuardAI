# Những lỗi cần bắt trước khi tin vào điểm Core

Các phép thử dưới đây đã dừng. Kết quả chỉ áp dụng cho lô, cách chấm và cấu hình được dẫn. Nhiều lô là ca hư cấu đã mở. Không suy ra tỷ lệ ngoài đời hay lấy hạn cũ làm định nghĩa [cảnh báo kịp](../evaluation/temporal-evaluation.md).

Mỗi dòng dẫn về tag `archive/pre-clean-2026-12-22` tại `da80ad2`. Đọc bằng `git show` theo sau là phần mã và đường dẫn trong bảng. Dòng ghi riêng sau đường dẫn. [Cách khôi phục](../archive.md) chỉ lấy lại phần trong Git, không gồm vết chạy riêng.

## Chọn phép thử và mô hình

| Phép thử và điều phải tránh | Hồ sơ tại mốc lưu |
|---|---|
| **Nhìn lại 09/12.** Đội liên tiếp chọn hai phép thử (EXP-008 và 009) đều dừng đúng quy định ở bước trích dữ kiện, chưa tạo được lời khuyên để so hai thiết kế. Chọn phép thử có thể phân biệt các thiết kế và chọn mô hình theo năng lực đã đo trên nhiệm vụ, không vì tiện dùng. | `da80ad2:docs/project/retrospective-2026-12-09.md` dòng 24, 44<br>Tiêu chí chọn mô hình theo [Vision, mục 5](../vision.md) |
| **Phép dò sau EXP-005.** Với cùng câu hỏi chọn nhãn, Jev đạt AUC 0,81 và Qwen3-4B đạt 0,39 khi phân biệt 30 ca dương có cơ hội phát hiện với 24 ca lành khó trong 72 ca hư cấu của tập phát triển v2 đã dùng hai lần. Đổi mô hình làm tín hiệu phát hiện thay đổi rõ trên lô này. Phép dò lấy cực đại trên các mốc không đối xứng và có hai lần mất kết nối, nên chưa chứng minh năng lực mô hình là nút thắt chung, cũng chưa chứng minh Jev phát hiện lừa đảo tốt ngoài đời, nêu đúng căn cứ hay có lợi thế nhờ kích thước. | `da80ad2:docs/topics/reasoning/jev-ceiling-probe-plan.md` dòng 22, 53–59<br>Lấy cực đại trên các mốc khác nhau giữa hai nhóm (Qwen3-4B ở mức ngẫu nhiên khi so cùng mốc). |

## Đừng để điểm gộp che mất lỗi

| Phép thử và điều phải tránh | Hồ sơ tại mốc lưu |
|---|---|
| **EXP-001, 003.** Ghi riêng lệnh, lúc hiện thẻ và phiên bản. Lần đầu số gộp khớp nhưng chỉ 7/8 vết ẩn đúng vì sai mã bản sửa. Sau sửa đạt 8/8. Đây là kiểm bộ chấm. | `da80ad2:docs/experiments/EXP-001-lifecycle-scoring/results.md`<br>`da80ad2:docs/experiments/EXP-003-closed-loop-minimal/results.md` |
| **V1, EXP-017.** Hệ chú ý đúng tin trước hạn ở 6/9 ca nguy cơ. Chỉ 2/9 hiện cảnh báo đúng người, đúng căn cứ và đúng hạn cũ. | `da80ad2:docs/experiments/EXP-017-integrated-v1/results.md` |
| **V1 trên SGC-250.** Lô chữ tổng hợp đã lộ một phần, chỉ tham khảo. Bỏ sót 100/125 ca lừa, báo nhầm 12/125 ca lành. Tách hai loại lỗi và chấm cả hai vế của cặp dễ nhầm. | `da80ad2:experiments/sgc_v1/aggregate.json` |
| **M1.** Có cảnh báo lại thúc người nhận làm theo yêu cầu nguy hiểm. Cả 7/7 ca lành chấm được đều bị cảnh báo. Phải kiểm lời khuyên ở cả lần cập nhật. | `da80ad2:evaluation/audits/m1-2026-12-15/README.md` |
| **M2.** Mất cả bốn cảnh báo bảo vệ ở mẫu so chung. Cả 16 hội thoại có lỗi nên không có điểm chính thức. Tách im lặng, hỏi thêm, lỗi và thẻ cũ còn hiện. | `da80ad2:evaluation/audits/m2-2026-12-15/README.md`<br>`da80ad2:docs/experiments/m1-m3.md` dòng 19 |
| **M4.** Dừng khi có 205 bản ghi nhưng 207 lượt đã bắt đầu. Chưa có điểm cuối. Đối chiếu phía máy chủ trước khi tính ngân sách còn lại. | `da80ad2:docs/state.md` dòng 108<br>`da80ad2:docs/experiments/m4-lich-su.md` |

## Tìm được nguồn chưa đủ để hiểu đúng

| Phép thử và điều phải tránh | Hồ sơ tại mốc lưu |
|---|---|
| **EXP-002.** Trên ca hư cấu, kết hợp tăng 8,33 điểm phần trăm Recall@5 so với nhánh đơn tốt nhất ở phép so chính, nhưng không đạt mức tăng 10 điểm so với định tuyến. So cả hai đối chứng. | `da80ad2:docs/experiments/EXP-002-hybrid-retrieval/results.md` |
| **EXP-002, tách truy hồi khỏi xác minh.** Khi thiếu mã bên nhận nhưng có nhiều từ trùng, nhánh có kiểu tìm đúng căn cứ trong 5 kết quả đầu ở 24/24 ca hư cấu có đáp án. Bước xác minh vẫn lỗi cả 24 ca, nên phải chấm riêng bước này trước khi mở rộng tìm kiếm. | `da80ad2:docs/experiments/EXP-002-hybrid-retrieval/results.md` dòng 3–10, 58 |
| **BABILong QA2.** Được cấp cả truyện sạch, bộ đọc vẫn chỉ đúng 17/100 câu hai bước. Đây là kết quả của một bộ đọc với một lời nhắc, không phải trần năng lực. Đo trần của bộ đọc trên nguồn đầy đủ trước khi chỉ sửa truy xuất. | `da80ad2:docs/experiments/babilong-truy-xuat-cuc-bo.md` |
| **EXP-005 đến 007.** Hai thử nghiệm đầu dừng ở tập phát triển. Chưa loại được cả họ phương pháp. Ngay cả khi cấp đúng quan hệ, hệ vẫn áp quy định sai đối tượng. | `da80ad2:docs/experiments/EXP-005-minimal-reasoner/results.md`<br>`da80ad2:docs/experiments/EXP-006-relation-extraction/results.md`<br>`da80ad2:docs/experiments/EXP-007-s1-text-diagnostic/results.md` |
| **EXP-006, chấm cả phạm vi và căn cứ.** Trên 84 ca phát triển hư cấu đã dùng để sửa hệ, bộ sinh ứng viên phủ 123/126 mốc phân định nếu bỏ qua giá trị phạm vi, chỉ 44/126 nếu đòi đúng cả giá trị đó. Khi cấp quan hệ chuẩn, quy tắc cho đúng trạng thái ở 252/252 mốc (235 trước khi sửa bộ chuyển một lần sau khi xem kết quả) nhưng chỉ 6/36 cảnh báo đủ chuỗi căn cứ theo kiểm cấu trúc, chưa chấm nghĩa. | `da80ad2:docs/experiments/EXP-006-relation-extraction/results.md` dòng 7–9 |
| **EXP-008, 009.** Một lần sinh lặp đến giới hạn, lần khác JSON hợp lệ nhưng chỉ số vượt bảng. Kiểm từng tham chiếu và tính lỗi vào mẫu số. | `da80ad2:docs/experiments/EXP-008-t2/results.md`<br>`da80ad2:docs/experiments/EXP-009-reference-model/results.md` |
| **EXP-010, 011.** Ghi rõ quan hệ phạm vi vẫn đạt 0/4 lời giao ở mỗi nhánh. Ở thử nghiệm chọn nguồn, cả 6 lượt đã thấy đủ căn cứ vẫn hướng dẫn sai hoặc thiếu. | `da80ad2:docs/experiments/EXP-010-scope-link/results.md`<br>`da80ad2:docs/experiments/EXP-011-source-selection/results.md` |
| **EXP-013, 014.** Cùng mã có thể thuộc nhiều khoản, kể cả ngoài sổ. Chỉ khẳng định điều đúng với mọi cách gán còn phù hợp. Tách mâu thuẫn khỏi thiếu căn cứ. | `da80ad2:docs/experiments/EXP-013-certain-claims/results.md`<br>`da80ad2:docs/experiments/EXP-014-assignment-coverage/results.md` |
| **EXP-015, 016.** Cùng bộ suy luận đạt 17/17 với trường chuẩn, 3/17 khi tự đọc. Ở lô khác, cấp riêng loại tin đúng chỉ khôi phục 0/23 lời bỏ sót. | `da80ad2:docs/experiments/EXP-015-text-reading/results.md`<br>`da80ad2:docs/experiments/EXP-016-role-oracle/results.md` |

## Phải biết điều gì vừa đổi

| Phép thử và điều phải tránh | Hồ sơ tại mốc lưu |
|---|---|
| **EXP-004.** Giữ dữ kiện, đổi nhận định cũ và kiểm cả đối chứng có chủ ý gây ảnh hưởng. Nhánh cô lập giữ nguyên 48/48 cặp trong phạm vi thử. | `da80ad2:docs/experiments/EXP-004-assessment-independence/results.md` |
| **EXP-012.** Cập nhật và tính lại khớp 73/73 trạng thái có nhãn tay trên mã đã định kiểu. Chưa kiểm đọc hội thoại. Giữ cả mốc biết và thời gian hiệu lực. | `da80ad2:docs/experiments/EXP-012-late-linking/results.md` |
| **EXP-018, chấm riêng đoạn chữ và danh tính.** Ở tin đầu của 20 hội thoại hư cấu, bộ đọc chỉ tìm đúng đoạn chữ ở 28/40 vai nhưng được điểm danh tính ở 36/40 vai (gồm 8 vai để ngỏ đúng dù bỏ sót cả mệnh đề). Khi cập nhật, hệ chỉ điền đúng 1/11 danh tính mới đủ căn cứ. | `da80ad2:docs/experiments/EXP-018-contextual-memory/hau-kiem-6760c72.md` dòng 3, 21 |
| **EXP-019, 020.** Chép lại lời đoán khác với xác nhận. Dù thấy từ xác nhận, vẫn có thể mất đích mà lời ấy áp dụng sau khi yêu cầu đổi. | `da80ad2:docs/experiments/EXP-019-clarification/hau-kiem-6ef6a18.md`<br>`da80ad2:docs/experiments/EXP-020-confirmation-scope/hau-kiem-60b183c.md` |
| **Đọc lại quy ước.** Đảo thứ tự hai câu hướng dẫn vẫn trượt 8/8 lời giao ở mỗi nhánh. Nên dừng chỉnh lời hỏi trên họ ca đã mở này. Thiếu quan hệ giữa đích yêu cầu và vị trí đã kiểm. | `da80ad2:docs/experiments/doc-lai-quy-uoc/doi-thu-tu-hau-kiem.md` |
| **EXP-021.** Bám phạm vi lời trước đạt 2/3 cặp, hỏi chung 0/3. Ghi sớm và đọc lại hiện thẻ giống nhau. Chưa chứng minh ưu thế của cách lưu. | `da80ad2:docs/experiments/EXP-021-instruction-scope/hau-kiem-fbaf47f.md` |
| **M3.** Sau cập nhật, 8/16 đầu ra chữ hợp lệ, 4 đúng trạng thái, không lời nào giải thích đủ. Chỉ 1/8 tổ hợp có đủ đầu ra cả diễn tiến, nên không thể quy hết lỗi cho việc xét lại. Mọi cấu hình trượt cả hai cặp. Quy tắc thứ tự cũng chọn trùng cả bốn ảnh với bộ chọn. | `da80ad2:docs/experiments/m1-m3.md` dòng 47–49<br>`da80ad2:experiments/m3_diagnostic/review-paired-01.md` |

## Dẫn đúng ảnh chưa chứng minh đã đọc ảnh

| Phép thử và điều phải tránh | Hồ sơ tại mốc lưu |
|---|---|
| **Clef.** Trên cùng một mẫu phiếu, bốn lượt rõ khoản đổi đúng theo ảnh. Cả hai lượt mơ hồ vẫn chọn bên nhận thay vì để ngỏ. Chưa biết có do vị trí dòng hay không. | `da80ad2:experiments/clef_quy_chieu/ket-qua.md` |
| **V2 và V2.1.** V2 chỉ nêu khác tài khoản. V2.1 được xem ảnh gốc vẫn cho rằng 12 triệu khác 12.000.000 đồng. Tách đọc số, đơn vị và ghép đúng tài khoản. | `da80ad2:docs/state.md` dòng 86 |
| **V3 đến V4.1.** V3 suy diễn ý đồ sau sửa. V4.1 loại được suy diễn trong một ca nhưng bỏ sót lời hủy còn hiệu lực sau khi mất ảnh. Cần chấm từng ý và phản chứng. | `da80ad2:docs/experiments/v3-lab.md`<br>`da80ad2:docs/experiments/v4-lab.md`<br>`da80ad2:docs/state.md` dòng 63 |
| **#8144, mô hình thật trên NHC r2 phát triển.** Cấp mọi nguồn, kết luận trực tiếp đúng kèm căn cứ 56/72, trích rồi so bằng mã 48/72. Cách sau giảm quyết định sai từ 7 xuống 3 nhưng để ngỏ 21 lần dù đủ căn cứ. Cả hai trượt 4/4 khi chỉ còn ảnh. | `da80ad2:docs/state.md` dòng 65<br>`da80ad2:experiments/study_8144/R2.md` |
| **#8144, đối chứng sau khi xem đề.** r1 đạt 36/36 bằng vai câu, số bản tin và vị trí. r2 đoán đúng 72/72 nhãn chỉ từ câu hỏi và số nguồn, không đọc nguồn nào. Cách khác đọc chữ, bỏ qua điểm ảnh vẫn qua kiểm căn cứ 72/72. Kiểm cả thứ tự đọc và quyết định. | `da80ad2:experiments/study_8144/R2.md` dòng 5<br>`da80ad2:evaluation/audits/8144/RECHECK.md` dòng 47–50 |
