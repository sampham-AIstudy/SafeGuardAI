# Thư viện nguồn theo câu hỏi

**Cảnh báo kịp** là đến trước khi người dùng giao thứ kẻ lừa đang nhắm tới. ICFD-31k có nhãn theo quy tắc, BothBosu lộ lớp qua loại ca và SGC-250 đã lộ một phần. [Xem giới hạn và bản kiểm trước khi chọn dữ liệu](../evaluation/datasets.md).

Ghi chú mô tả nguồn ở ngày khảo sát. Mỗi nhóm dẫn sang phần tổng hợp để phân biệt công bố của tác giả với kết quả trên Safeguard. Đối chiếu phiên bản, điều khoản và phạm vi áp dụng trước khi dùng, nhất là luật, API và dịch vụ.

## Cách đọc bằng chứng

Mỗi chủ đề tổng hợp một câu hỏi và trỏ tới nguồn. Ghi chú nguồn ghi điều tác giả công bố, ngày đọc, điều kiện và giới hạn. Ưu tiên bản kiểm đúng phiên bản khi nhận xét về dữ liệu. Tách điều quan sát được khỏi suy luận, đề xuất và câu hỏi chưa giải quyết.

Khi một kết quả đổi, ghi điều gì đã bác kết luận cũ, dùng trên mẫu nào và đường dẫn để kiểm lại. Ghi trạng thái hiện hành ở một nơi. Với mã quyết định D cũ, tra `git show 9d370ed:docs/decisions.md`. Tài liệu lịch sử không cấp quyền chạy thử, thu thập dữ liệu hay sử dụng dịch vụ.

## Đo thế nào và dữ liệu cho biết gì?

[Tổng hợp theo chủ đề](../evaluation/README.md)

- [Murray và cộng sự, Park và cộng sự](behavioral-agent-simulation.md) · Mô hình tác nhân, ảnh hưởng chéo và giới hạn dự đoán phản ứng
- [Hernán–Robins và Perdomo và cộng sự](causal-warning-interventions.md) · Thử nghiệm mục tiêu, kết cục theo chiến lược và dự báo có phản hồi
- [LoCoMo, LoCoMo-Plus và Laban](conversational-memory-and-multi-turn-benchmarks.md) · Mô hình dùng thông tin rải trên nhiều lượt; khoảng cách khi gợi ý và câu hỏi ít trùng từ
- [Hội thoại có sẵn về xác nhận và làm rõ cách hiểu](dialogue-clarification-corpora.md) · Bản ghi, lược đồ và quyền dùng của SEADialogues, ViWOZ, CoDraw và GMMT
- [eRisk 2017 và 2019](erisk-early-detection.md) · ERDE, F1 theo độ trễ và giao thức cảnh báo đầu tiên
- [Phương pháp thiết kế EXP-005](exp005-study-design-methods.md) · Tập đối sánh, nguy cơ ghi nhớ và cỡ mẫu so theo cặp
- [ICFD-31k](icfd-31k-2026.md) · Hội thoại tổng hợp có nhãn theo đoạn và nhóm lừa đảo giữ lại
- [Dudík và cộng sự, Jiang–Li](off-policy-evaluation.md) · Điều kiện và giới hạn khi đánh giá chính sách bằng log của chính sách khác
- [PreScam](prescam-2026.md) · Tiến trình tái cấu trúc từ báo cáo lừa đảo và mốc dự báo sớm
- [SCAMBENCH, Findings EMNLP 2026](scambench-messages-2026.md) · Đánh giá lừa đảo ở cấp tin nhắn
- [SCRIPTMIND, EACL 2026](scriptmind-scam-evaluation-2026.md) · Suy luận theo kịch bản và đánh giá cảnh báo trong mô phỏng
- [Şenol và cộng sự, 2025–2026](senol-conversational-fraud-drift-2026.md) · Phát hiện trong hội thoại và ảnh hưởng của việc dùng văn bản kiểm thử
- [Sargent, Tobin, RecSim và Sim2Rec](simulation-validity-and-transfer.md) · Xác nhận mô phỏng theo mục đích và thử chuyển giao
- [Tatbul và cộng sự, 2018](tatbul-range-precision-recall-2018.md) · Precision và recall theo khoảng thời gian
- [Nguồn đối chiếu cho khảo sát dữ liệu lừa đảo tiếng Việt](vietnamese-scam-data-source-audit-2026-12-07.md)
- [Các thử nghiệm cảnh báo của USENIX, SCRIPTMIND và CSA](warning-behavior-experiments.md) · Đo chú ý, tuân thủ, mức nghi ngờ và hành vi giả lập
- [Koh và cộng sự, WILDS](wilds-distribution-shifts-2021.md) · Đánh giá dịch chuyển phân phối theo miền và nhóm

## Nền tảng cho phép quan sát gì?

[Tổng hợp theo chủ đề](../topics/integration-privacy/README.md)

- [Garg và cộng sự, Cooper và cộng sự, Datomic](deletion-compliance-and-machine-unlearning.md) · Xóa không để lại dấu vết, giới hạn của machine unlearning, cắt dữ liệu khỏi kho có lịch sử
- [EU AI Act và Digital Omnibus về AI](eu-ai-act-2026-timeline.md) · Phạm vi, minh bạch, quyền giải thích và lịch áp dụng sửa đổi
- [GDPR, ePrivacy và phán quyết CJEU](eu-gdpr-communications-and-automated-decisions.md) · Cơ sở xử lý, bí mật liên lạc và quyết định tự động tại EU
- [GDPR Điều 16–19 và EDPB 28/2024](gdpr-erasure-restriction-and-edpb-ai-models.md) · Xóa, hạn chế, thông báo bên nhận, mô hình AI có ẩn danh không
- [Complement, SimulatorArena và ScamPilot](messaging-and-dialogue-testbeds.md) · Kiểm giao thức nhắn tin và mô phỏng hội thoại
- [E2EE và an toàn trong ứng dụng nhắn tin](messaging-e2ee-safety.md) · Metadata, báo cáo, chuyển tiếp và tra cứu URL có bảo vệ truy vấn
- [Meta Messenger Platform](meta-messenger-platform.md) · Quyền Page, webhook, đọc tin và cửa sổ trả lời
- [Meta WhatsApp Business Platform](meta-whatsapp-business-platform.md) · Cloud API, Groups API, media và điều kiện gửi
- [Cockburn và Microsoft](ports-and-integration-adapters.md) · Cổng tương tác, adapter và chuyển đổi ngữ nghĩa
- [Telegram Bot API và bot được cấp quyền](telegram-bot-api.md) · Phạm vi chat, tệp, sự kiện sửa/xóa và quyền gửi tin
- [Luật AI Việt Nam và văn bản thi hành](vn-ai-law-2026.md) · Phân loại, minh bạch và thử nghiệm AI có kiểm soát
- [Luật 116/2025/QH15 và Nghị định 333/2026/NĐ-CP](vn-cybersecurity-data-residency-2026.md) · Điều kiện đặt và lưu dữ liệu tại Việt Nam, thời hạn lưu theo diện áp dụng
- [Luật 91/2025 và Nghị định 356/2025: quyền xóa, hạn chế, chỉnh sửa](vn-erasure-rights-law91-nd356.md) · Điều kiện xóa, ngoại lệ, thời hạn 20 và 30 ngày, hồ sơ nhận dạng, không hồi tố
- [Luật 91/2025/QH15 và Nghị định 356/2025/NĐ-CP](vn-personal-data-protection-2026.md) · Quyền, vai trò, dữ liệu nhạy cảm, xử lý tự động và chuyển dữ liệu tại Việt Nam
- [Zalo OA OpenAPI](zalo-oa-openapi.md) · Quyền OA, webhook nhóm GMF và thời hạn gửi Tin Tư vấn

## Đọc và liên kết nguồn ra sao?

[Tổng hợp theo chủ đề](../topics/information-network/README.md)

- [Papadakis và cộng sự, Malkov và Yashunin](blocking-and-ann.md) · Blocking, meta-blocking và ANN
- [Buneman, Khanna và Tan, 2001](buneman-database-provenance-2001.md) · Nguồn của giá trị và nguồn làm kết quả truy vấn xuất hiện
- [Clef-omni](clef-omni-method-evidence.md) · Cơ chế chấm đa phương thức, đối chiếu tài liệu và mã, giới hạn của benchmark và độ trễ
- [Petukhova–Bunt và ISO 24617-2](dialogue-acts-iso-24617-2.md) · Đặc điểm bề mặt, hành vi hội thoại và quan hệ phụ thuộc
- [Cơ chế diễn ngôn, đồng tham chiếu và ngữ dụng](discourse-and-pragmatics-mechanisms.md) · DRT và khả tiếp cận, đồng tham chiếu có lựa chọn "không có tiền đề", RSA, nền chung của khẳng định
- [GPT4o-Receipt, IMDL-BenCo, DocQT](document-forgery-and-fake-receipt-detection.md) · Phát hiện biên lai giả và ảnh tài liệu bị sửa, độ bền khi đổi miền và nén lại
- [EMVCo QR người bán hiển thị](emvco-merchant-presented-qr.md) · Cấu trúc dữ liệu và CRC của mã QR thanh toán; giải mã QR
- [Học đặc trưng và khám phá quan hệ có nghĩa](feature-learning-and-meaningful-relation-discovery.md)
- [Gruenheid, Dong và Srivastava, 2014](gruenheid-incremental-record-linkage-2014.md) · Phân giải thực thể tăng dần: gộp và tách cụm cũ khi dữ liệu đổi
- [Motik và cộng sự, de Kleer](incremental-maintenance-and-truth-maintenance.md) · Duy trì quan hệ dẫn xuất và các tập căn cứ thay thế
- [Nguồn gốc cho nghiên cứu biểu diễn và mạng thông tin](information-representation-and-network-foundations.md)
- [Kschischang, Frey và Loeliger, 2001](kschischang-factor-graphs.md) · Factor graph và phép tính phân phối biên
- [ImageBind và thí nghiệm gắn thuộc tính của CLIP](multimodal-alignment-and-binding.md) · Tìm chéo phương thức và giới hạn gắn đúng thuộc tính hoặc quan hệ
- [W3C và StarE](n-ary-and-hyper-relational-graphs.md) · Quan hệ n-ngôi, qualifier, RDF có provenance
- [PhoWhisper](phowhisper-vietnamese-asr.md) · Nhận dạng tiếng nói tiếng Việt, kích cỡ, dữ liệu và WER
- [RFC 2046 và RFC 3986](rfc-media-and-uri.md) · Kiểu media, thông điệp ghép nhiều phần và các mức so URI
- [Rost và cộng sự, 2021](rost-bitemporal-property-graph.md) · Đồ thị thuộc tính hai trục thời gian và truy vấn as-of
- [Jensen và cộng sự, 1992](temporal-database-jensen-1992.md) · Thời gian hiệu lực và thời gian ghi
- [Lacroix, Poursafaei, Gastinger và cộng sự](temporal-knowledge-graph-prediction.md) · Dự đoán liên kết thời gian, baseline và mẫu âm
- [OCR tiếng Việt, MC-OCR, Vintern, Qwen2.5-VL](vietnamese-ocr-and-document-vlms.md) · Độ chính xác công bố của đọc chữ, trích trường biên lai và mô hình thị giác–ngôn ngữ nhỏ
- [Cụm chỉ người, vai và đồng tham chiếu tiếng Việt](vietnamese-request-roles.md) · Giao diện, ví dụ, miền và giấy phép của công cụ cú pháp, chia cụm, gán vai và tài nguyên đồng tham chiếu
- [DocVQA và ColPali](visual-document-representation.md) · Đọc cấu trúc và tìm trang dựa trên đặc trưng thị giác
- [W3C PROV-DM và PROV-CONSTRAINTS](w3c-prov-data-model.md) · Nguồn gốc của thực thể, hoạt động và dẫn xuất
- [Zep và Graphiti, 2025](zep-graphiti-temporal-memory-2025.md) · Đồ thị tri thức thời gian làm bộ nhớ hội thoại; hết hiệu lực cạnh khi tin sau mâu thuẫn

## Theo dõi thay đổi và kiểm luồng thế nào?

[Tổng hợp theo chủ đề](../topics/harness/README.md)

- [Sức mạnh căn cứ, thế giới mở và quyết định cảnh báo](alert-evidence-and-decision.md) · Bayes factor, ngữ nghĩa chấp nhận của luận cứ, giả thuyết dư và quy tắc quyết định
- [Sửa đổi niềm tin AGM, mục từ SEP](belief-revision-agm-sep.md) · Mở rộng, thu hẹp, sửa đổi và cơ sở niềm tin
- [CloudEvents và Pact](cloudevents-and-contract-testing.md) · Định danh, phiên bản sự kiện và kiểm hợp đồng tích hợp
- [Ecker và cộng sự, 2022](continued-influence-of-corrected-misinformation.md) · Ảnh hưởng kéo dài của thông tin sai sau đính chính (chỉ tóm tắt)
- [Eiter và Kern-Isberner, 2019](forgetting-in-knowledge-representation.md) · Phép "quên" trong biểu diễn tri thức, khác thu hẹp niềm tin
- [Zhou và cộng sự, FoundationDB](foundationdb-deterministic-simulation.md) · Mô phỏng xác định, tái hiện lỗi và tách phép đo hiệu năng
- [Fowler, Event Sourcing](fowler-event-sourcing.md) · Phát lại, hiệu chỉnh và tương tác bên ngoài
- [Điều phối năng lực khi thời gian và tài nguyên có hạn](harness-deliberation-and-coordination.md)
- [Tiến độ, phép tính có phiên bản và hợp đồng thay thế năng lực](harness-versioned-computation-and-contracts.md)
- [NIST SP 800-86](nist-forensic-process-sp800-86.md) · Thu giữ, toàn vẹn và phân tích chứng cứ số
- [OASIS CAP 1.2](oasis-cap-1-2.md) · Sự kiện phát, cập nhật và hủy cảnh báo có tham chiếu
- [Sculley và cộng sự, 2015](sculley-ml-feedback-2015.md) · Vòng phản hồi trực tiếp và gián tiếp trong hệ thống học máy

## Phân biệt bằng chứng và giả thuyết nào?

[Tổng hợp theo chủ đề](../topics/reasoning/README.md)

- [Bhagavatula và cộng sự, ART](abductive-commonsense-reasoning-art.md) · Sinh và chọn lời giải thích cho quan sát
- [Đối thủ thích nghi, nhiều danh tính và phụ thuộc giữa nguồn](adversary-evasion-and-dependence.md) · Né phát hiện, Sybil, tiêm chỉ thị, huấn luyện nạn nhân và phát hiện sao chép giữa nguồn
- [Heuer và kiểm chứng của Dhami](analysis-of-competing-hypotheses.md) · Giả thuyết cạnh tranh, căn cứ phân biệt và giới hạn thực nghiệm
- [Chandola và cộng sự, 2009](anomaly-detection-survey-chandola-2009.md) · Bất thường điểm, theo ngữ cảnh, tập thể; giả định của các họ kỹ thuật
- [SEP, ArgLLM và FEVER](argumentation-defeasible-and-claim-verification.md) · Suy luận bác bỏ được, lập luận có phản bác, kiểm chứng tuyên bố với nhãn không đủ thông tin
- [Angelopoulos–Bates và Quach](conformal-prediction-coverage.md) · Độ phủ của tập dự đoán và giả định hoán đổi
- [Logic chủ quan và hình thức hóa tích lũy căn cứ](evidence-accumulation-and-uncertainty-formalisms.md) · Ý kiến có độ không chắc chắn, hợp nhất nguồn, kiểm định tuần tự
- [Butavicius và cộng sự, Auton–Sturman](persuasion-in-phishing-experiments.md) · Thủ pháp thuyết phục và phán đoán liên kết trong thí nghiệm email
- [Vòng đời phishing và né tránh](phishing-lifecycle-and-evasion.md) · Độ trễ phát hiện của danh sách chặn và việc kẻ gian thử trang
- [SEP về hành vi ngôn ngữ, hàm ý, suy diễn giả thuyết; giá trị thông tin; chiến lược kiểm dương](pragmatics-abduction-and-information-value.md) · Lực ngôn trung, hàm ý hủy được, "cái tốt nhất trong một mớ tồi", giá trị thông tin không âm, tìm kiếm theo giả thuyết (hai mục cuối qua nguồn thứ cấp)
- [Stajano–Wilson và Whitty](scam-persuasion-and-process-models.md) · Bảy nguyên lý bị khai thác và mô hình giai đoạn của lừa đảo hẹn hò
- [OASIS STIX 2.1 và FBI IC3](stix-and-ic3-observations.md) · Quan sát, mẫu chỉ dấu và trường thông tin báo cáo sự việc
- [Tian và cộng sự, 2023](tian-verbalized-confidence-2023.md) · Điểm tự tin bằng lời so với xác suất token
- [Loại bất định, phụ thuộc căn cứ, nguyên lý khả năng, ghép mô hình mờ với logic](uncertainty-dependence-and-neurosymbolic.md) · Aleatoric và epistemic, hiệu chỉnh khi dịch chuyển, entropy ngữ nghĩa, EIG, dừng tùy ý, covariance intersection, DeepProbLog, Markov logic, lời giải thích không trung thực
- [Nguồn danh tiếng URL và RDAP](url-and-domain-reputation-sources.md) · Safe Browsing, Web Risk, URLhaus, PhishTank, OpenPhish, RDAP và tên miền `.vn`
- [Nguồn về quy trình hợp lệ và cách khai thác trong suy luận](vietnam-legitimate-processes-and-conformance.md)
- [Dịch vụ tra cứu lừa đảo và tên chủ tài khoản ở Việt Nam](vietnam-scam-lookup-services.md) · tinnhiemmang.vn, API tra tên chủ tài khoản, NAPAS FastFund 247
- [Xiong và cộng sự, 2024](xiong-confidence-elicitation-2024.md) · Lấy điểm tự tin, độ quá tự tin và tổng hợp nhiều mẫu
