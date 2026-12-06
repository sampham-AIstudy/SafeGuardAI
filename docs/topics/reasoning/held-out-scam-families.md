# Suy luận có căn cứ trên họ lừa đảo giữ lại

Tóm tắt: **Đề xuất.** Để trả lời [Q-006](README.md#q-006--đo-khả-năng-phát-hiện-lừa-đảo-chưa-từng-thấy-bằng-cách-nào), khóa các họ tình huống và quan sát được phép trước lần chấm cuối. So cảnh báo đúng hạn và căn cứ có hiệu lực ở cùng mục tiêu cảnh báo sai. Đo riêng khả năng báo tín hiệu khác miền và khả năng đặt tên kiểu mới.

Ở EXP-005/006, 'họ' và 'khối' chia theo cơ chế nối (vai, bản sửa, tham chiếu …), không theo loại lừa đảo (đầu tư, giả danh, hẹn hò …). Kết luận về 'họ mới' theo loại lừa đảo chưa được kiểm.

## Tách ba đích đánh giá

| Đích | Điều gì được tính là thành công |
|---|---|
| Phát hiện nguy cơ trong họ giữ lại | Cảnh báo đúng lúc và có căn cứ trên ca dương thuộc họ giữ lại, có tính cả lỗi trên ca bình thường khó. Đặt tên đúng họ không phải điều kiện cho cảnh báo chung. |
| Phát hiện dữ liệu khác miền (OOD) | Nhận ra mẫu lệch khỏi tập tham chiếu đã định, ví dụ khi đổi quy ước giao tiếp hay nguồn đầu vào. Ca bình thường cũng có thể khác miền. Một ca dương trong họ mới vẫn có thể giống họ đã biết về tín hiệu. |
| Nhận dạng tập mở (open-set) | Trả tên thuộc nhóm đã biết khi có căn cứ hoặc trả “chưa xác định” cho nhãn họ. Hoãn gán tên khác với bỏ cảnh báo hay nhận ra rủi ro. |

**Dữ kiện từ nguồn.** WILDS tách một số dạng dịch chuyển và chấm riêng hiệu năng trong và ngoài phân phối. Hendrycks và Gimpel dùng xác suất softmax cao nhất làm đối chứng phát hiện sai phân loại hoặc dữ liệu OOD. Bendale và Boult nghiên cứu nhận ra lớp chưa biết thay vì luôn gán một lớp đã biết. **Suy luận.** Một điểm OOD, entropy hoặc độ xa trong không gian biểu diễn có thể hỗ trợ điều hướng xem thêm dữ liệu. Chưa có căn cứ để dùng điểm này như xác suất lừa đảo. [WILDS](../../sources/wilds-distribution-shifts-2021.md), [Hendrycks và Gimpel, ICLR 2017](https://arxiv.org/abs/1610.02136), [Bendale và Boult, CVPR 2016](https://www.cv-foundation.org/openaccess/content_cvpr_2016/papers/Bendale_Towards_Open_Set_CVPR_2016_paper.pdf).

## Nghiên cứu hội thoại và giới hạn áp dụng

| Nguồn đã mở | Dữ kiện tác giả báo cáo | Hàm ý đề xuất |
|---|---|---|
| [Şenol và cộng sự, 2025–2026](../../sources/senol-conversational-fraud-drift-2026.md) | Thử bộ lọc kết hợp bộ phán đoán LLM và đối chứng hai LLM. Bản v2 báo chênh lớn khi dùng hoặc không dùng văn bản chưa nhãn của tập kiểm thử để khớp biểu diễn trên thiết lập ít nhãn. Tập giữ lại vẫn cùng bộ sinh tiếng Anh. | Ghi rõ phương án có được nhìn văn bản kiểm thử hay phải chấm từng ca độc lập. Tách trường hợp đổi họ khỏi ca khác nhưng cùng bộ sinh. |
| [SCRIPTMIND, EACL 2026](../../sources/scriptmind-scam-evaluation-2026.md) | Thử hệ LLM học từ cấu trúc kịch bản với ca Hàn Quốc và đo thêm mức nghi ngờ trong mô phỏng cuộc gọi. Tác giả ghi nhận lợi ích ở thiết lập này. | Có thể đo riêng chất lượng căn cứ và tác động cảnh báo. Điểm tốt trên kịch bản đã xây dựng chưa xác nhận tổng quát sang họ lừa đảo giữ lại. |
| [PreScam, 2026](../../sources/prescam-2026.md) | Ca nhiều lượt tái cấu trúc từ báo cáo thực tế. Trong tác vụ dự đoán giai đoạn cuối, các LLM zero-shot thử nghiệm đứng dưới đối chứng theo số lượt ở AUC và AUPR. Thứ hạng theo cảnh báo sớm khác đi. | Luôn thử đối chứng theo số lượt. Thay đổi vị trí mốc đủ căn cứ giữa các ca. Chốt ngưỡng ngoài tập chấm cuối để đo FPR ở vận hành giả lập. |
| [ICFD-31k, IJCAI 2026](../../sources/icfd-31k-2026.md) | Hội thoại cuộc gọi tổng hợp có nhãn theo mốc, năm nhóm lừa đảo giữ lại và chênh kết quả giữa trong và ngoài miền. Kho dùng quy trình lấy mẫu đoạn bất đối xứng. | Hữu ích làm tiền lệ giữ lại theo họ. Cần ca bình thường có độ phủ đầy đủ và nguồn sinh khác nếu muốn kết luận vượt khỏi thiết kế bộ sinh. |
| [SCAMBENCH, Findings EMNLP 2026](../../sources/scambench-messages-2026.md) | 1.836 tin lừa đảo và 1.834 tin lành tính được tuyển, có nhãn nhiều chiều. Đơn vị công bố là tin nhắn. | Có thể tham khảo kiểm tra ở mức mẩu bằng chứng. Không dùng điểm từ đây để suy ra thời điểm cập nhật hoặc thu hồi cảnh báo trong hội thoại. |

## So sánh cách suy luận

**Dữ kiện từ nguồn.** Bhagavatula và cộng sự tách sinh lời giải thích khỏi chọn lời giải thích hợp lý hơn trong tác vụ ART. Dung xét các luận cứ và quan hệ công kích để quyết định tập luận cứ có thể được chấp nhận. Kết quả này phụ thuộc đồ thị đầu vào và ngữ nghĩa được chọn. Gao và cộng sự đánh giá chất lượng dẫn chứng của văn bản do LLM sinh bằng cách tách câu trả lời khỏi mức trích dẫn thực sự hỗ trợ nó. ACH là một cách so giả thuyết cạnh tranh, với bằng chứng thực nghiệm pha trộn về giảm thiên kiến. [ART](../../sources/abductive-commonsense-reasoning-art.md), [Dung, Artificial Intelligence 1995](https://cse-robotics.engr.tamu.edu/dshell/cs631/papers/dung95acceptability.pdf), [Gao và cộng sự, ALCE, EMNLP 2023](https://aclanthology.org/2023.emnlp-main.398/), [ACH](../../sources/analysis-of-competing-hypotheses.md).

**Đề xuất, tin cậy trung bình.** Thử một phương án LLM đề xuất số nhỏ lời giải thích gồm cả cách diễn giải lành tính phù hợp. Với từng lời giải thích, ghi mệnh đề, căn cứ theo phiên bản, quan hệ ủng hộ hoặc phản bác, và điều còn thiếu. Khi một mẩu căn cứ hết hiệu lực, rút cạnh phụ thuộc rồi xem lại các đường khác. Có thể so cách chấm có cấu trúc với cách chọn lời giải thích một lượt. Quan hệ hợp lệ về hình thức vẫn cần kiểm xem trích dẫn thật sự hỗ trợ và có phản chứng trọng yếu bị bỏ qua không.

- **Đối chứng.** So quy tắc đơn giản, số lượt, bộ phân loại văn bản, LLM một lượt có trích nguồn và phương án sinh rồi đối chiếu nhiều giả thuyết. Giữ chung nhãn, mốc đọc và đầu vào được phép. Khi đo thu thập chủ động, ghi riêng quyền truy cập, ngân sách, quan sát thực thu và phần bị thiếu. Nếu có hiệu chỉnh xác suất, đo điểm thô và điểm sau hiệu chỉnh trên cùng lát.
- **Kiểm gốc lỗi.** Đo lại trên tập căn cứ được phép mà người chấm xác nhận trong môi trường mô phỏng, rồi so với tập được truy xuất bình thường. Chấm riêng lỗi không lấy được căn cứ, lỗi đọc sai, lỗi suy luận hoặc bỏ phản chứng, và lỗi chính sách ngưỡng. Dùng các cặp ca có cùng bề mặt nhưng khác căn cứ để thử tính nhất quán theo nghĩa. [Giao thức Q-015 và HYP-005](../fact-vs-interpretation/evidence-lineage-and-feedback.md#ngăn-vòng-tự-củng-cố).

## Thiết kế tập thử Q-006

**Đề xuất, tin cậy trung bình.** Trong môi trường mô phỏng theo D7, thiết kế các lát dưới đây. Dữ liệu chuẩn và nhãn giữ bên phía thực nghiệm, ngoài ngữ cảnh và ngoài luồng tra cứu mà Safeguard được phép dùng.

| Lát | Thiết kế để trả lời được gì |
|---|---|
| Kiểu đã biết, kịch bản khác | Giữ ca, mẫu sinh, câu diễn đạt và chiến dịch liên quan cùng phía của phép chia. Đây là mốc biết họ và dự báo trên hội thoại mới. |
| Họ cơ chế giữ lại | Định nghĩa họ theo cấu trúc mục đích, quan hệ và chuỗi bằng chứng, phân biệt với tên chủ đề hay biến thể câu chữ. Chọn trước họ được giữ lại. Bổ sung ca lành tính có bề mặt hoặc tín hiệu tương tự để đo cảnh báo sai. |
| Khác nguồn, mức quan sát hoặc giai đoạn | Đổi từng yếu tố có thể kiểm, gồm nguồn sinh độc lập, ngôn ngữ, loại dữ liệu, thời điểm và quyền quan sát. Ưu tiên so hai chiều họ × nguồn khi đủ mẫu để tách dấu vết bộ sinh khỏi yếu tố mới của lừa đảo. |

1. **Khóa sự phân chia.** Rà trùng chữ và gần trùng theo nghĩa, mã mẫu, chiến dịch và nguồn sinh. Giữ ngoài phần phát triển cả ví dụ gợi ý, tri thức truy xuất, quy tắc, cấu hình, tập hiệu chỉnh và ngưỡng liên quan các họ kiểm thử. Cố định phiên bản mô hình. Ghi rõ họ chưa thấy *trong cấu hình và dữ liệu phát triển mà nhóm kiểm soát*. Dữ liệu tiền huấn luyện không minh bạch chỉ cho phép kết luận trong phạm vi này. Kịch bản tổng hợp mới giúp giảm trùng trực tiếp, yếu tố cơ chế vẫn có thể đã xuất hiện ở nơi khác. [Oren và cộng sự, ICLR 2024](https://arxiv.org/abs/2310.17623).
2. **Kiểm ảnh hưởng của thời gian và bộ nhớ.** Giá trị thay đổi trong tập thử chỉ khả dụng tại mốc mô phỏng tương ứng. Đảo thời điểm chìa khóa giữa các ca tương ứng, đổi quyền đọc hoặc bổ sung phản chứng. Phát lại cùng quan sát với lịch sử đánh giá cũ đối lập theo HYP-005. Chấm cả trường hợp dữ liệu chưa đủ để cảnh báo.
3. **Chốt cách đọc kết quả.** Chọn ngưỡng trên tập phát triển hoặc hiệu chỉnh theo một mức cảnh báo sai đã định. Sau đó giữ nguyên và báo tỷ lệ cảnh báo đúng hạn cùng FPR và gánh nặng thực đạt, độ trễ, mức hỗ trợ của căn cứ, tỷ lệ hoãn hoặc bỏ sót và hiệu chỉnh. Báo theo họ, trung bình đều giữa họ, nhóm thấp nhất nếu đủ mẫu và khoảng bất định theo hội thoại hoặc chiến dịch. Chỉ số OOD hay độ đúng khi gọi tên họ ghi riêng. Nhóm thiếu mẫu cần ghi mẫu số, tránh suy rộng từ cực trị dao động. [Bộ chỉ số vòng đời](../evaluation/temporal-evaluation.md#bộ-chỉ-số-cho-q-013).

**Ví dụ tổng hợp.** Một bộ phân loại có recall 80% và FPR 5% ở cùng ngưỡng. Nếu tỷ lệ dương là 50%, khoảng 94% cảnh báo là dương tính thật. Nếu tỷ lệ dương là 1% và giữ nguyên recall cùng FPR, khoảng 14% cảnh báo là dương tính thật. Tỷ lệ ở đây chỉ minh họa ảnh hưởng của tỷ lệ nền. Một lượt thử cân bằng phù hợp để so lỗi trong môi trường kiểm soát, còn ước lượng gánh nặng cảnh báo cần tỷ lệ nền được xác định hoặc nhiều kịch bản tỷ lệ nền.

**Chưa kiểm.** Chưa chạy các lát thử, chưa xác nhận họ nào thực sự mới đối với mô hình nền và chưa kiểm tra độ đại diện ngoài mô phỏng. Các bài hiện có khác nhau về nhãn, mốc, nguồn và mục tiêu, nên chưa có căn cứ để xếp hạng một phương pháp cho Safeguard.
