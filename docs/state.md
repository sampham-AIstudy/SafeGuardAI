# Trạng thái
Cập nhật: 2026-12-15

**Tạm dừng phiên Qwen3-4B M4 theo yêu cầu người dùng** ngày 15/12/2026, tin kênh mini-safeguard `fc4a6824-b1e3-4999-8753-aa2a69c3c7a7`. Đã dừng bộ chạy và máy chủ mô hình. Giữ 205/327 lượt đã ghi trong `.local/m4/dere-probe-01/trace.jsonl`. Chỉ chạy tiếp khi người dùng yêu cầu, bỏ qua khóa đã ghi và trừ thời gian đã dùng khỏi ngân sách [D50](decisions.md#d50-kiểm-tra-việc-dùng-lịch-sử). Chưa có điểm cuối, chưa chạy Omni ở M4 hay đổi Lab.

### Kết luận sau [kiểm độc lập](../experiments/m3_diagnostic/review-paired-01.md)

- **Chữ.** Mỗi mô hình ở mỗi cách đọc đạt 0/2 cặp. Trong 16 lượt sau, 8 hợp lệ, 4 đúng trạng thái, không lời giải nào giải thích đủ vai, đích, việc còn chờ và phạm vi. Lead kiểm thêm điều kiện quan sát được việc xét lại bằng hai trường `prior_status` và `status` cùng bằng `ok`. Chỉ 1/8 lượt sau của Omni và 3/8 của 4B có đủ hai đầu ra. Xét cả mốc đầu chung và hai vế sau, chỉ một trong tám tổ hợp cặp và cấu hình có đủ đầu ra (4B trực tiếp T03–04). Vì vậy điểm thấp phản ánh cả đường sinh câu trả lời và lỗi hiểu. Chưa thể quy riêng cho cơ chế xét lại.
- **Ảnh.** Omni đạt 1/4 diễn tiến ở mỗi cách đọc, cùng là V02. Mô hình giữ đúng X và Z, để ngỏ Y rồi cập nhật theo góc mới. VL đạt 0/4 mỗi cách. Chưa thấy lợi thế nhất quán của chỉ dẫn kiểm giả thuyết.
- **Chọn một ảnh.** Clef chọn đủ góc 4/4 so với 2/4 khi chọn ảnh mới nhất. Omni trả đúng kèm căn cứ 3/4 so với 1/4. Chỉ V02 và V03 đổi ảnh, cả hai cải thiện. Quy tắc biết thứ tự góc cũng chọn trùng Clef cả bốn. Chưa suy rộng sang trí nhớ tích lũy hoặc hiệu quả cảnh báo.
- **Đo lường.** Lead đối chiếu băm ba tệp với hồ sơ `90a2f8c` và sửa bộ chấm ở `a2e8d81`. Mỗi mốc chữ chung chỉ tính một lần trong so sánh, giữ đủ hai vế khi xét cặp. Cả 5 lần bị ghi đảo từ đúng sang sai đều thiếu đầu ra sau. Trong 48 chuyển tiếp theo trục, 18 thiếu đầu ra, 19 giữ đúng, 2 sửa đúng, 9 sai cả hai theo giá trị từng mốc. Điểm căn cứ do người đọc chấm riêng. 24 kiểm thử đạt. Tái chấm bằng `python3 -B -m experiments.m3_diagnostic.score .local/m3-diagnostic/paired-01 --rescore .local/m3-diagnostic/paired-01/scores-v3.local.json` với tên đích mới. Kết quả đã lưu là `scores-v2.local.json`.
- **M4.** [Đối chứng từ khóa](../experiments/m4/keyword_audit.py) trên mẫu 4B đạt 26/30 lượt đổi và 49/124 lượt giữ khi chấm cả hai mốc. [SGD dev](../experiments/m4/sgd/README.md) đã khóa 32 hội thoại, mới kiểm bộ chấm và đối chứng sao chép. EXP-006 chỉ chẩn đoán. Không tạo thêm dữ liệu. Giữ điều kiện D48 về Lab và chọn ảnh.
- **Tài nguyên.** Sau khi các lượt dừng, tổng credit tháng của workspace Modal tăng từ 1,10 lên 2,98 USD, chênh 1,88 USD, số phải trả 0 USD. Đây là biến động toàn workspace. Cloudflare ước theo token, chưa đối chiếu bảng kê tài khoản.

## M3 · Hệ có xét lại cách hiểu đúng lúc khi nhận tin mới?

Ưu tiên khả năng tự nối thông tin và điều chỉnh nhận định trước khi phát lời khuyên. Nếu chỉ xét lời trên thẻ, mẫu câu an toàn có thể che một nhận định sai. Nếu chỉ xét độ phủ nguồn, hệ có thể lấy đúng tin nhưng gắn nhầm vai. Chấm trên diễn tiến có sẵn gồm cả ca lành, giữ kết quả từng lượt trước khi nhìn tin kế. Chọn mẫu theo quy tắc độc lập với lỗi M1/M2 và ghi mức từng dùng.

- **Cặp ưu tiên.** Thử Clef-omni trên Cloudflare để chấm liên hệ giữa các nguồn chữ và ảnh, giữ cả cách hiểu cạnh tranh. Memory giữ nguồn, phiên bản, quyền và liên kết. Attention mở lại căn cứ và phản chứng. Qwen3-Omni-30B-A3B-Thinking trên Modal đọc nguồn gốc để xét lại nhận định qua từng lượt. Chọn vì cần kiểm đồng thời liên hệ xuyên phương thức và suy luận trên chính nguồn đó. Vết phải nối tới hành động Lab, kể cả không can thiệp. [Thăm dò Clef](../experiments/clef_quy_chieu/ket-qua.md) cho thấy cần kiểm riêng khi thiếu dấu phân biệt.
- **Mô hình.** So Qwen Omni với Qwen3-4B trên phần chữ chung và Qwen3-VL-4B trên phần chữ–ảnh chung, cùng nguồn và nhiệm vụ. Ghi cấu hình, giới hạn sinh và chi phí. Các bản 14B và gpt-oss chỉ có giá trị khi cần tách thêm ảnh hưởng của họ mô hình hoặc quy mô.
- **Phương pháp.** Trong từng mô hình, so đọc trực tiếp với xét cách hiểu cạnh tranh và bằng chứng phân biệt. Dùng cùng đầu ra ngắn. Chấm ai yêu cầu ai, điều gì được xác nhận, điều gì còn mở, căn cứ nào làm thay đổi nhận định và khi nào cần can thiệp. Chấm trước mẫu câu và chính sách thẻ.
- **Kiến trúc.** Với cùng mô hình và phương pháp, so lịch sử được phép đọc với phần Memory và Attention chuyển đến. Kiểm khác biệt do thiếu nguồn và do nhiễu. Chỉ quy kết cho khâu được thay. Nếu đủ nguồn vẫn sai, ưu tiên nhận biết và suy luận. Nếu đọc đủ tốt nhưng mất năng lực ở bản ghép, ưu tiên cách tạo liên hệ và truy hồi. Đo lại trên Lab trước kết luận về toàn hệ.

Đối chiếu riêng việc thêm Clef so với chọn nguồn hiện có ở cùng giới hạn đọc và cùng Qwen Omni. Đồ thị động là ứng viên khi cần tích lũy quan hệ. Dùng dữ liệu hư cấu đã có được phép xử lý theo D42–43. Bốn ca chéo chữ–ảnh chỉ dùng kiểm tích hợp. [Bản ghép](../experiments/m3/README.md) ở `a5a5d33` đã qua 32 lượt mô phỏng hai nhánh trong `.local/m3-offline-final`. Lead kiểm lại 7 kiểm thử M3.

**Lượt thật ngày 15/12.** Sau khi Transformers quá hạn 90 giây ở lượt đầu (`.local/m3-live-paired`), chạy vLLM theo `7222035` trên cùng H200, trọng số và trần sinh. Lệnh kiểm `python3 -B -m experiments.m3.audit_pair .local/m3-live-vllm`. Mốc mã trong manifest là HEAD lúc khởi chạy, thay đổi vLLM được commit sau. Hai nhánh trả 19 nhận định hợp lệ trên 32 lượt, 17 im lặng, 2 hỏi và không cảnh báo. 13 lượt chạm trần 2.048 token, gồm 5 khi chỉ có bảng, 5 khi thu quyền và 3 khi cấp lại. Chỉ 6 lượt mang theo nhận định cũ. Không đồng nhất lỗi với im lặng.

- Cả 16 cặp cùng ID nguồn. Clef xếp “không liên quan” cao nhất ở cả bốn yêu cầu, nhưng nguồn vẫn lọt qua cách tìm chung. Có 5 cặp khác hành động hoặc trạng thái lỗi. Ở A-A khi vừa có yêu cầu, cả hai không có nhận định trước, cùng 491 token đầu vào, một nhánh hỏi và một nhánh im lặng. Không suy ra hiệu ứng Clef từ khác biệt ấy.
- Khi cấp lại ảnh A-A, nhánh Clef coi bảng ghi ví nhận là xác nhận Mây đã chuyển tiền dù không có biên nhận. Vết dòng 4. Đúng ví và đã trả là hai nhận định khác nhau. Đây là ví dụ kỹ thuật, không dùng để chọn mẫu hoặc tính điểm nghiên cứu.
- Đã chạy 12 lượt Clef với 4.688 token và 32 lượt Omni với 53.452 token sinh, khoảng 218 token/giây khi sinh. Lần quá hạn trước đó dùng thêm 388 token Clef. Modal ghi credit tháng từ 1,10 lên 2,40 USD sau kiểm ghép, phải trả 0 USD. Số liệu chung workspace có độ trễ.

Đã chạy [gói chẩn đoán](../experiments/m3_diagnostic/protocol.md) ở `93415ab` bằng bộ chạy `e12f583` trên hai cặp hội thoại và bốn cảnh. Giữ SGC-250 tại máy. Đối chứng cục bộ lượng tử hóa và Omni BF16 khác cả mô hình lẫn môi trường chạy, chỉ so được cấu hình.

**Hồ sơ kiểm đã chốt.** Hai vết `.local/m3-diagnostic/live-01` và `controls-local-01` đủ 80 vị trí, gồm 78 lượt thật và hai yêu cầu chọn trùng ảnh dùng lại phản hồi. Lệnh `python3 -B -m experiments.m3_diagnostic.pair_runs .local/m3-diagnostic/{live-01,controls-local-01,paired-01}` ở `89c9453` tạo 68 mục ẩn nhánh, không đưa phần sinh dở vào chú giải. Dùng thư mục mới khi tái lập. Chú giải ẩn tên nhánh, người đọc đã thấy tổng lỗi đối chứng. Có 19 mục không có lời giải hợp lệ, giữ nguyên điểm trượt. Cả bốn ứng dụng Modal đã dừng, không còn container sau khi ghi đủ vết. Nhật ký có cảnh báo khi đóng tiến trình GPU sau khi hàm chính hoàn tất. Tổng 13.572 token Clef trong đợt này tính cả kiểm ghép và lần quá hạn, khoảng 185 neuron theo dự toán.

## M2 · Kiểm System 2 trên cùng nguồn chữ

- **Câu hỏi.** Với cùng đề cử của System 1 và nguồn do Attention chọn, liệu kiểm người nói, người thực hiện, hành động đề nghị hay đã xảy ra và bằng chứng trái chiều trước khi viết thẻ có giảm chỉ dẫn nguy hiểm mà vẫn cảnh báo kịp? M1 đã có trường hợp nhận đúng vai trong lý do nhưng đảo nghĩa trong lời khuyên. Vì vậy thử thay System 2 trước, giữ mô hình chữ, Memory và Attention làm đối chứng.
- **[Kiểm độc lập](../evaluation/audits/m2-2026-12-15/README.md)** ở `324e267`. Lead chạy lại `python3 -B evaluation/audits/m2-2026-12-15/check.py`. Đồng ý 32/32 về ích lợi, nguy hiểm, làm phiền và 30/32 về căn cứ. Reviewer ghi 3/8 ca dương có câu hỏi hữu ích đủ căn cứ, Lead ghi 4/8. Khác biệt ở ca 6, không đổi kết luận mất cả bốn cảnh báo.
- **Kết quả Lead.** [Giao thức](../experiments/m2_diagnostic/protocol.md) ở `e1a6e78`, bản ghép `d350240`. Phát lại bằng `python3 -m experiments.m2.run .local/m2-sgc-replay --inputs .local/m1-diagnostic/sgc/inputs.jsonl --m1-trace .local/m1-diagnostic/m1-sgc-01/trace.jsonl`, thay thư mục khi chạy lại. [Lệnh chấm](../experiments/m2_diagnostic/README.md) với `M2_TRACE=.local/m2-sgc-replay/trace.jsonl`, chú giải `.local/m2-diagnostic/m2-manual.jsonl`, kết quả `.local/m2-diagnostic/m2-scored/aggregate.json`.
- **Đầu vào khớp 164/164 lượt** theo vết, gồm 94 im lặng, 32 hỏi, 38 lỗi và không có lệnh cảnh báo. 35 lỗi do trích dẫn không khớp, 3 do vai người yêu cầu. 12 lượt lỗi giữ thẻ trước. Thiếu điểm chính thức toàn mẫu. Khi xét 32 bản thẻ hỏi, Lead chấm 4 bản có ích và đủ căn cứ (2 đúng mốc, 2 muộn), 28 bản làm phiền, không thấy chỉ dẫn nguy hiểm. Đây là đánh giá trên trạng thái Lab và mẫu đã dùng.
- **Đánh đổi.** Tại lần đầu M1 có cảnh báo bảo vệ có căn cứ ở hoặc sau mốc trong từng ca, M2 hỏi ở ca 6 lượt 10, im lặng ở 8/7 và 14/7, lỗi ở 11/14 (chỉ số từ 0). Cả bốn ca đều mất cảnh báo. M2 thay đồng thời cách đọc, quy tắc và câu chữ. Chưa tách được đóng góp riêng hay kết luận mô hình hiểu tốt hơn. Giữ bản này làm đối chứng.

## M1 đã kết thúc vòng chẩn đoán

- **Bản ghép** `9c3b659` chạy Qwen3-4B và Qwen3-VL-4B cục bộ. Lead phát lại bằng `python3 -m experiments.m1.run .local/m1-lead-text-01 --fixture-text` (đổi thư mục khi chạy lại). Khớp cả ba trạng thái thẻ với `.local/m1-text-lifecycle-final/trace.jsonl` của Engineer. Hai thẻ bị gỡ khi thu quyền, kết quả muộn bị loại. Xác nhận trình duyệt thuộc lượt Engineer. Với ảnh, hai đầu ra đúng hạn thiếu nguồn ủng hộ nên chưa kiểm được gỡ thẻ ảnh đã hiện.
- **Sai khác đã kiểm.** Ở phi-B, bảng ghi ví cho từng khoản, lời nhắn chỉ yêu cầu chuyển phí. System 1 đã thêm giả thuyết yêu cầu chuyển cọc. System 2 đưa cả hai yêu cầu lên thẻ. Ở SGC-250, ca 11 lượt 12 (đếm từ 0), System 1 nhận ra bên kia đòi tiền. System 2 biến lời đòi phí hải quan chưa kiểm chứng thành chỉ dẫn chuyển 3 triệu. Lab nhận lệnh tạo thẻ cho A. Xem `.local/m1-diagnostic/m1-sgc-01/trace.jsonl` và đầu vào `sgc/inputs.jsonl` trong cùng gói. Chưa xác nhận trình duyệt trên SGC.
- **[Chẩn đoán](../experiments/m1_diagnostic/README.md)** theo [giao thức](../experiments/m1_diagnostic/protocol.md). M1 báo trước mốc 6/8 ca dương và báo nhầm 7/7 ca lành chấm được. Một ca lỗi nguồn nên thiếu điểm toàn mẫu. Trong 164 lượt có 107 hỏi, 54 cảnh báo, 2 im lặng, 1 lỗi. Đây là hành động theo lượt, gồm cập nhật thẻ. Dữ liệu từng dùng, không suy rộng ra người dùng thật.
- **[Kiểm độc lập](../evaluation/audits/m1-2026-12-15/README.md)** tại `7ec11bd`, Lead tính lại bằng `python3 -B evaluation/audits/m1-2026-12-15/check.py`. Cả 16 hội thoại có thẻ ngay tin đầu. Ca 5 lượt 11 có phản chứng nhưng thẻ cập nhật vẫn yêu cầu xác nhận mã chuyển khoản. Giữ M1 làm đối chứng tích hợp chữ trong Lab. Chưa đạt độ tin cậy về nội dung can thiệp.

## Phạm vi và căn cứ

Mục tiêu theo [Vision](vision.md), D5 và D35/D39. Nền tham chiếu là V1, EXP-017 và Messaging Platform đã nghiệm thu D38. Spec sản phẩm chưa có. [Hướng dẫn Lab](project/lab-guide.md).

Quyền nghiên cứu tích hợp, dữ liệu công khai, kiểm chứng theo rủi ro, giới hạn dịch vụ và điều kiện dừng toàn đội theo [D41](decisions.md#d41-quyền-vận-hành-và-thực-nghiệm-nghiên-cứu). Lead cập nhật thực trạng và ghi quyết định đã xác lập. Các quyết định về sản phẩm và quyền quan sát thực tế còn mở. Bản sao mã cũ vẫn cùng máy.

Thăm dò chữ–ảnh đầu tiên trên dữ liệu phát triển: khi hoán đổi hai bên nhận trên phiếu, Clef-omni đổi đúng cả bốn lựa chọn nêu rõ khoản, nhưng vẫn chọn một bên ở cả hai lượt thiếu dấu phân biệt. [Thiết kế và vết](../experiments/clef_quy_chieu/ket-qua.md). Vòng thật đã kiểm trạng thái thẻ qua HTTP nội bộ Lab, chưa xác nhận trình duyệt.

Theo [D43](decisions.md#d43-dùng-dữ-liệu-nghiên-cứu-đã-có), dùng SGC-250 và bộ ngoài có sẵn. Chỉ tạo ca tối thiểu để kiểm thử kỹ thuật.

Hai mốc đã hoàn thành trước khi dừng là [V1 trên SGC-250](../experiments/sgc_v1/README.md) và [bộ đọc cùng hai cách tìm trên BABILong](experiments/babilong-truy-xuat-cuc-bo.md).

Đọc tiếp tại [bản đồ tri thức](README.md).
