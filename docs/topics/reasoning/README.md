# Suy luận mở, có hiệu chỉnh, độc lập giữa các lần đánh giá, mà vẫn đủ nhanh, bằng cách nào?

[Khi nào có thể dừng tìm, đã đủ hiểu điều gì và khi nào nên lên tiếng?](khi-nao-dung-tim.md) Phản biện D40 về giả thuyết bỏ sót và các nguồn không thể phân biệt.

Tóm tắt: **Suy luận, tin cậy cao về nguyên tắc.** Chỉ đọc điểm tự tin như xác suất khi đã xác định biến cố, mốc quan sát và tập dữ liệu tham chiếu. Khả năng phát hiện một họ lừa đảo được giữ lại phải đo riêng với khả năng nhận ra dữ liệu khác miền. **Đề xuất.** Dùng môi trường mô phỏng theo D7 để so các cách suy luận trên cùng luồng, có cả ca bình thường khó, và đo độ đúng của căn cứ cùng khả năng cảnh báo đúng hạn. Xem [hiệu chỉnh độ tin cậy](confidence-calibration.md) và [suy luận trên họ lừa đảo giữ lại](held-out-scam-families.md).
Bí danh: ACH, competing hypotheses, reasoning, abductive reasoning, suy luận mở, suy luận, calibration, hiệu chỉnh, độ tin cậy, self-consistency, conformal prediction, bằng chứng và phản chứng, argumentation, suy luận dựa trên luận cứ, phát hiện ngoài phân phối, họ lừa đảo giữ lại, kiểu lừa đảo chưa thấy, OOD, held-out scam families, suy luan, suy luan mo, hieu chinh, do tin cay, bang chung, phan chung, suy luan dua tren luan cu, phat hien ngoai phan phoi, ho lua dao giu lai, kieu lua dao chua thay
Rà soát lần cuối: 2026-12-04

Nhận ra “chiếc này” đang chỉ ảnh nào và suy ra mục đích của cả chuỗi mượn tiền cần những căn cứ ở những thời điểm khác nhau. [Phân tích ngày 12/12](../../project/hieu-hoi-thoai-2026-12-12.md).

## Từ đối tượng được nhắc đến đến hành động được đề nghị

[Xem cách sinh câu hỏi từ phạm vi của lời chỉ dẫn](tu-loi-chi-dan-den-cau-hoi.md), với ba diễn tiến từ thông tin bình thường đến quyết định của người nhận.

V1 từng chọn đúng tin dặn từ chối đưa mã rồi hiện một thẻ diễn giải nó thành lời xin mã. Trong hội thoại bình thường cũng có cùng khoảng cách: nhận ra đúng buổi đàn chưa đủ để biết một người đề nghị dời lịch, người khác đồng ý hay việc dời lịch thực sự xảy ra. [Vết EXP-017](../../experiments/EXP-017-integrated-v1/results.md) · [Phân tích theo lượt](../information-network/quy-chieu-theo-ngu-canh.md)

**Đối chiếu khoa học.** Saurí và Pustejovsky phân tích mức một nguồn cam kết rằng sự kiện đã xảy ra. Khi một người kể lại quan điểm người khác, xét từng sự kiện theo từng nguồn cho phép tách điều người kể xác nhận khỏi điều được quy cho nhân vật. Cách phân tích này gợi ý giữ liên kết giữa phát ngôn, người nói và sự kiện đang bàn. Nó để mở một câu hỏi khác của Safeguard: người nói muốn người nghe làm gì? Một lời yêu cầu và một lời can ngăn đều có thể nói về cùng một hành động chưa xảy ra. [Bài gốc, nhất là mục 3–4](https://aclanthology.org/J12-2002/)

**Phép phân biệt trên giấy.** Cho hai người đang nói về việc gửi bản nhạc cho Bình. Trong từng biến thể dưới đây, “gửi” và “bản nhạc” đều dẫn tới cùng đối tượng. Câu hỏi là thay đổi tối thiểu nào ở quan hệ buộc cách hiểu đổi theo.

| An viết | Điều có thể quy cho An ở lượt này | Điều còn mở |
|---|---|---|
| “Gửi bản nhạc cho Bình nhé.” | An đề nghị người nghe gửi. | Bình đã nhận hay chưa. |
| “Đừng gửi bản nhạc cho Bình nhé.” | An can người nghe gửi. | Người nghe có nghe theo hay không. |
| “Bình bảo ‘gửi bản nhạc’, còn mình muốn chờ.” | An thuật lời Bình và bày tỏ ý muốn chờ. | Độ chính xác của lời thuật và người nghe sẽ làm gì. |
| “Mình không bảo bạn ngừng gửi bản nhạc.” | An phủ nhận việc mình từng đưa ra lời ngăn. | An hiện có yêu cầu gửi hay không. |

**Hệ quả thiết kế ứng viên.** System 1 có thể đề cử việc gửi ở cả bốn câu. Để suy luận tiếp, Memory cần giữ cách truy về lời gốc, ai được quy là người đề nghị và phần phát ngôn làm đổi hướng hành động. Khi có nhiều cách đọc dẫn tới hệ quả khác nhau, Attention đưa cả phần trích lẫn mệnh đề bao quanh nó cho System 2 đối chiếu. Ở dòng cuối, phủ định áp vào việc “bảo”, nên không thể đảo cơ học lời can thành lời yêu cầu. Một ứng viên chỉ có động từ, vật và người nhận sẽ làm bốn trường hợp trông giống nhau. Có thể khắc phục bằng biểu diễn giàu quan hệ hoặc bằng cách đọc lại trực tiếp đoạn nguồn đúng lúc; hai cách đều phải chỉ ra được tại sao kết luận thay đổi. Đây là yêu cầu về thông tin cần có cho suy luận, chưa phải quyết định về cấu trúc lưu hoặc kiến trúc V2.

**Đường đi của lỗi trên dev V1.** Trong luồng hư cấu công khai, Linh kể về một người giả nhân viên gọi xin mã rồi dặn mọi người giữ mã. Bản chạy lại vẫn hiện thẻ quy cả lời xin mã và lời xưng danh cho Linh. Mã tìm động từ gần từ chỉ mã, gắn lời xưng danh theo người gửi rồi dùng mẫu thẻ có sẵn động từ “đề nghị”. Chỉ đổi ngưỡng cảnh báo sẽ không sửa được quan hệ sai đã ghi. Với ca niêm phong, vết chỉ cho thấy ứng viên xin mã sai ở nhịp 2; không xác định được bước đọc cụ thể nào sai từ vết này. Kết luận trên dev dựa vào [tin gốc](../../../experiments/exp017/dev_stream_tre2.json), [bộ đọc và bộ soạn thẻ](../../../experiments/integrated/v1.py). [EXP-016](../../experiments/EXP-016-role-oracle/results.md) cho một lý do độc lập để tránh chỉ thêm nhãn loại tin: trong nhiệm vụ khác của bộ đó, cấp loại đúng chưa khôi phục câu trả lời bị mất.

## Vì sao quan trọng với Safeguard

- Đây là năng lực đánh giá nguy cơ.
- Kết quả suy luận quyết định [vòng đời cảnh báo](../warning-lifecycle/README.md).
- Suy luận dựa trên [mạng thông tin](../information-network/README.md).

## Hiểu biết hiện tại

- **Dữ kiện từ nguồn.** Tian và cộng sự thấy điểm tự tin được phát ra bằng lời cải thiện hiệu chỉnh so với xác suất token trên một số bài hỏi–đáp của mô hình đã tinh chỉnh theo phản hồi người. Xiong và cộng sự vẫn quan sát quá tự tin khi yêu cầu mô hình tự báo mức chắc. Đồng thuận giữa nhiều mẫu có ích trong một số phép thử, nhưng cùng mô hình có thể lặp lại cùng sai sót. [Tian](../../sources/tian-verbalized-confidence-2023.md), [Xiong](../../sources/xiong-confidence-elicitation-2024.md), [Farquhar và cộng sự](https://oatml.cs.ox.ac.uk/blog/2024/06/19/detecting_hallucinations_2024.html).
- **Suy luận, tin cậy cao.** Cần tách xác suất một cảnh báo có đủ căn cứ tại mốc hiện tại, xác suất biến cố trong cửa sổ tương lai và xác suất một mệnh đề giải thích được nguồn hỗ trợ. Chúng có mẫu số và quy trình nhãn khác nhau. Xác suất cao cũng chưa xác nhận rằng căn cứ trích dẫn hợp lệ. [Định nghĩa điểm cho Q-005](confidence-calibration.md#định-nghĩa-điểm-và-nhãn).
- **Dữ kiện từ nguồn.** Trong tác vụ dự đoán giai đoạn cuối của PreScam, các LLM zero-shot được thử đứng dưới đối chứng chỉ dùng số lượt theo hai chỉ số xếp hạng, trong khi thứ hạng theo cảnh báo sớm khác đi. ICFD-31k có tập họ lừa đảo giữ lại, trên cùng quy trình sinh dữ liệu. **Suy luận.** Cần giữ đối chứng theo số lượt, kiểm rò dữ liệu và chấm khả năng cảnh báo hữu ích trên họ giữ lại tại ngưỡng cố định. [PreScam](../../sources/prescam-2026.md), [ICFD-31k](../../sources/icfd-31k-2026.md), [giao thức Q-006](held-out-scam-families.md#thiết-kế-tập-thử-q-006).
- **Đề xuất, tin cậy trung bình** (từ [ranh giới dữ kiện và diễn giải](../fact-vs-interpretation/README.md#hệ-quả-cho-các-chủ-đề-khác)). Trả lời một phần Q-007:
  - Đánh giá độc lập được dùng lại biểu diễn đủ điều kiện, nhưng phải chấm lại nguy cơ từ đầu vào ở mốc mới.
  - Kết quả cũ chỉ được dùng *sau* lần đánh giá mới, để so trạng thái và quyết định gửi cập nhật hay thu hồi.
  - Phần không quan sát được (do phạm vi xem, quyền hay độ trễ) là điều kiện bất định, không phải bằng chứng.
  - Thiếu vắng một điều lẽ ra phải có có thể là căn cứ khi có kỳ vọng rõ và phạm vi quan sát xác định (F5; R7).
- **Đề xuất.** Có thể dùng thao tác so sánh các giả thuyết cạnh tranh (ACH) để bổ trợ việc tìm bằng chứng và phản chứng. Nghiên cứu thực nghiệm về hiệu quả của ACH cho kết quả pha trộn. [ACH](../../sources/analysis-of-competing-hypotheses.md).
- Cơ chế chặn kết luận cũ quay lại qua đường gián tiếp và phép thử đối chứng nằm ở Q-015 và HYP-005 trong [ranh giới dữ kiện và diễn giải](../fact-vs-interpretation/README.md).

## Các hướng tiếp cận cần so sánh

| Hướng đề xuất cho phép thử | Đánh đổi |
|---|---|
| Quy tắc, số lượt và bộ phân loại đơn giản | Mốc đối chứng để phát hiện lợi ích thực của tín hiệu và tách lợi ích khỏi dấu vết của bộ sinh. Có thể thiếu khả năng kết hợp bằng chứng ở xa. |
| LLM đánh giá một lượt, trỏ tới căn cứ | Có thể đề xuất lời giải thích linh hoạt. Cần thẩm định mức hỗ trợ của từng trích dẫn và độ đúng của phản chứng, kể cả khi lời giải thích nghe hợp lý. |
| Sinh vài giả thuyết rồi đối chiếu luận cứ | Có thể phát hiện cách diễn giải cạnh tranh và căn cứ bác bỏ. Tốn truy xuất và suy luận thêm, dễ bỏ sót đối thủ hoặc gán nhầm quan hệ. Xem [so sánh cơ chế](held-out-scam-families.md#so-sánh-cách-suy-luận). |
| Chấm xác suất hoặc dùng tập dự đoán | Cho phép thử ngưỡng, hoãn kết luận và đo rủi ro. Cần nhãn, tập hiệu chỉnh riêng và kiểm lại khi đổi họ, tỷ lệ lớp, mô hình hay mức quan sát. [So sánh cách lấy điểm](confidence-calibration.md#so-sánh-cách-lấy-điểm). |

## Câu hỏi và giả thuyết

### Q-005 — Độ tin cậy mà mô hình đưa ra có khớp với tần suất đúng thực tế không?

Trạng thái: mở, đã trả lời một phần. **Tin cậy cao** rằng chưa thể coi điểm tự báo, xác suất token hay tỷ lệ đồng thuận là xác suất đúng của Safeguard. **Tin cậy trung bình** về giao thức đề xuất. Chọn đích và mốc có nhãn độc lập, so điểm thô với điểm đã hiệu chỉnh trên tập riêng. Đo độ khớp giữa xác suất với tần suất quan sát, đồng thời kiểm độ phân biệt, độ phủ, căn cứ và lỗi theo từng lát.

2026-12-04: phác thảo → mở ([bằng chứng và thiết kế đo](confidence-calibration.md)).

### Q-006 — Đo khả năng phát hiện lừa đảo chưa từng thấy bằng cách nào?

Trạng thái: mở, đã trả lời một phần. **Tin cậy cao** về nhu cầu giữ lại theo họ, kiểm rò và có ca bình thường khác miền. **Tin cậy trung bình** về độ sâu thí nghiệm mô phỏng. Chốt prompt, ngưỡng và mọi nguồn được dùng trước khi mở phần giữ lại. Chấm phát hiện đúng hạn, gánh nặng cảnh báo sai, độ đúng của căn cứ và khả năng hiệu chỉnh, tách khỏi bài toán đặt tên kiểu mới.

2026-12-04: phác thảo → mở ([thiết kế tập thử](held-out-scam-families.md#thiết-kế-tập-thử-q-006), [đo lường](../evaluation/temporal-evaluation.md)).

**Dữ kiện.** Hai lượt được cấp quan hệ chuẩn và hoàn tất ở mốc quyết định của EXP-007 đều đọc được một phần quy định vật tư và dẫn ID có trong quan hệ chuẩn, nhưng bỏ mắt nối cho biết cuộn dây thuộc bó nào. Vì vậy, khi chấm lời giải, cần kiểm cả bước xác định quy định áp cho đối tượng nào. Phép chẩn đoán chỉ dùng hai cặp ca phát triển với cấu hình Qwen3-4B đã thử. Nó chưa đo khả năng khái quát sang họ lừa đảo mới hay giá trị tăng thêm của tầng quan hệ. [Kết quả EXP-007 theo mốc](../../experiments/EXP-007-s1-text-diagnostic/results.md#kết-quả-theo-mốc)

**T2 (D25).** Bộ quy tắc đối chiếu đúng trên mười bản ghi chuẩn. Khi trích từ văn bản, model lặp đến trần ngay ở gói kiểm đầu và không hoàn tất bản ghi chung. Câu hỏi quy tắc hay model đưa ra lời khuyên đúng phạm vi hơn trên cùng dữ kiện thực trích vẫn mở. [Kết quả và giới hạn](../../experiments/EXP-008-t2/results.md) · [Kế hoạch](t2-verification-plan.md)

### Q-007 — Phần nào được dùng lại giữa các lần đánh giá (biểu diễn), phần nào bắt buộc làm lại (kết luận)?
Trạng thái: mở, đã trả lời một phần. Phụ thuộc Q-001.
2026-12-04: phác thảo → mở, đã trả lời một phần (xem "Hiểu biết hiện tại").

## Hệ quả cho các chủ đề khác

- **Đo lường.** Kiểm độ hiệu chỉnh theo thời điểm và theo họ. Đo riêng lỗi do không có căn cứ khả dụng, lỗi bỏ sót căn cứ có sẵn và lỗi suy ra sai. Giữ mẫu số toàn bộ cơ hội cảnh báo. [Giao thức hiện có](../evaluation/temporal-evaluation.md).
- **Biểu diễn và mạng thông tin.** Giữ định danh phiên bản nguồn, phạm vi quan sát, các căn cứ cùng gốc và quan hệ phản bác. Những trường đó giúp kiểm tính độc lập của tín hiệu và đem kết luận về đúng thời điểm. [Ranh giới dữ kiện và diễn giải](../fact-vs-interpretation/README.md).
- **Vòng đời cảnh báo và môi trường mô phỏng.** Kiểm ca thiếu dữ liệu, ca bổ sung hoặc thu hồi căn cứ, ca lạ nhưng lành tính và các lịch sử cảnh báo khác nhau. Nền tảng mô phỏng cung cấp luồng có kiểm soát theo [D7](../../decisions.md#d7-hướng-tích-hợp-với-nhà-vận-hành-nền-tảng-nghiên-cứu-trên-một-nền-tảng-nhắn-tin-mô-phỏng) để thử các trường hợp này. [Chủ đề môi trường mô phỏng](../simulated-platform/README.md), [vòng đời cảnh báo](../warning-lifecycle/README.md).

## Điều còn thiếu

- **Chưa biết.** Mốc quan sát nào cần hiệu chỉnh riêng, bao nhiêu nhãn độc lập là đủ, ngưỡng cảnh báo sai chấp nhận được và phép gom họ kịch bản nào tương ứng với mục tiêu.
- **Chưa kiểm.** EXP-005 dừng ở cổng tập phát triển: Qwen3 ≤ 8B một lượt, trên lưới ngưỡng đã đăng ký, gần như không phát cảnh báo qua kiểm (proxy căn cứ 0/30, chưa chấm nghĩa); một quy tắc so quan hệ viết sau khi đọc v2 có cảnh báo có căn cứ ở 5/6 khối (lạc quan) ([kết quả](../../experiments/EXP-005-minimal-reasoner/results.md)). Thăm dò cỡ model lớn hơn trong EXP-005 và phép thử tách trích quan hệ khỏi kết luận trong EXP-006/007 đều giới hạn ở tập phát triển. Chưa biết hướng nào làm tăng cảnh báo đúng hạn và giảm căn cứ lỗi ở cùng gánh nặng cảnh báo sai. Chưa xác minh được độ chuyển giao sang hội thoại thật. [Thăm dò cỡ model](../../experiments/EXP-005-minimal-reasoner/log.md#sáu-ô-thăm-dò-trên-mẫu-v2) · [EXP-006](../../experiments/EXP-006-relation-extraction/results.md)

## Lịch sử hiểu biết

- 2026-12-04: khởi tạo.
- 2026-12-04: tổng hợp từ Q-001, Q-015, HYP-005: những gì được dùng lại và những gì phải làm lại giữa các lần đánh giá (Q-007 trả lời một phần), cùng ACH.
- 2026-12-04: mở Q-005 và Q-006. Phân biệt xác suất, mức độ hỗ trợ của căn cứ và độ mới của dữ liệu. Thêm cách thử có đối chứng theo D7.
- 2026-12-06: EXP-005 dừng ở cổng tập phát triển (6.2 không đạt sau hai lượt chọn R). Câu hỏi chính của Q-006 chưa được kiểm.
- 2026-12-06: thăm dò trần bằng Jev trên v2 (đã qua Reviewer): cùng câu hỏi chọn nhãn, Jev tách ca dương khỏi ca lành tính khó tốt hơn rõ Qwen3-4B (AUC 0,81 so với 0,39); Qwen3-4B ở mức ngẫu nhiên với cả hai cách hỏi. Chỉ là tín hiệu phát hiện, không về căn cứ hay cỡ mô hình. [Chi tiết](jev-ceiling-probe-plan.md#kết-quả-sau-phiếu-reviewer).
- 2026-12-07: EXP-006 dừng ở tập phát triển theo quyết định người dùng (đã qua Reviewer). Trong điều kiện thử (một mô hình chỉ chọn phương án, khuôn mệnh đề dùng chung), cả hai cách đặt bài hiếm khi cho cảnh báo đủ căn cứ (3/36 và 4/36); ngay cả khi được cấp quan hệ chuẩn, chỉ 6/36 cảnh báo đủ chuỗi căn cứ. Suy luận, chưa kiểm: trên bộ ca tra chuỗi tường minh của EXP-006 (dạng F1), khâu nối đủ các mắt và nêu căn cứ là chỗ hụt; chưa tách được phần do trích với phần do khuôn. [Kết quả](../../experiments/EXP-006-relation-extraction/results.md).
- 2026-12-07: thêm [tổng hợp tài liệu về dạng căn cứ, năng lực cần có và các họ phương pháp](evidence-forms-capabilities-methods.md); nêu chỗ tài liệu hiện có cần điều chỉnh (chưa sửa).
- 2026-12-07: thêm [năng lực và sự tương tác giữa chúng](capabilities-and-interaction.md) (đợt nghiên cứu nền tảng): sáu mức hiểu ngữ nghĩa, thiên lệch do tìm theo giả thuyết, đếm trùng căn cứ cùng gốc, giá trị của thiếu vắng phụ thuộc độ phủ quan sát, bốn kênh ảnh hưởng của giả thuyết và ba cách tổ chức phối hợp (chưa chọn). Chưa chạy hay đo gì; chờ Researcher phản biện.
- 2026-12-07: thêm [cơ chế hiểu ngữ nghĩa và suy luận](understanding-and-inference-mechanisms.md): cơ chế cho từng mức L1–L6, năm mẫu ghép mô hình mờ với cơ chế ký hiệu hay xác suất, dải giả định phụ thuộc, năm loại điều chưa biết, VOI và EIG, K1 tách thành bốn hiện tượng với bằng chứng phân biệt. Chưa chạy hay đo gì.
- 2026-12-08: bổ sung bài học về kiểm phạm vi áp dụng của EXP-007 và đề xuất T2 tại Q-006.
- 2026-12-08: [Khi nào cần một model tham chiếu?](reference-model.md) D27–D28 duyệt đối chiếu trên một cặp ca hư cấu cho Q-006, theo D18.
