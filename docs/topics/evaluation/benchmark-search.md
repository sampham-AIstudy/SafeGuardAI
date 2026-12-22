# Nhật ký khảo sát nguồn mở

Ngày 23/12/2026 giờ Việt Nam (22/12 UTC). Đọc trước [danh mục đã kiểm](../../../evaluation/datasets.md), [các kiểm toán](../../../evaluation/audits/), hồ sơ PreScam, [nguồn tiếng Việt](vietnamese-scam-data-sources.md), [thời điểm](temporal-evaluation.md) và bảy bài đang có. Chỉ khảo sát, không đăng nhập, xin quyền, liên hệ tác giả, nhận điều khoản hay gửi dữ liệu dự án. Không tải hội thoại thật có người nhận diện được. Không sao chép nguyên văn mẫu vào báo cáo.

**Cách lọc.** Bước một xét vai người nhận, đơn vị nhãn, khả năng xem từng lượt và ca âm. Giữ cả phép đo khác miền có thể dùng riêng. Bước hai ưu tiên bản công khai đọc được có quyền rõ, đối chứng gần và mốc hoặc căn cứ. Với bản hạn chế chỉ đọc hồ sơ, ví dụ công bố và điều kiện. [Danh mục](benchmark-catalog.md) phân biệt rõ nguồn đã đọc với mô tả. [Kết quả trực tiếp](benchmark-checks.md) dùng phép đếm, so trường và đối chứng đơn giản. Không kiểm định chất lượng nhãn bằng cách tự tạo đáp án.

## Nhật ký tìm web

139 truy vấn, **724 lượt tiêu đề** theo cách đếm bảo thủ, có lặp giữa các truy vấn. Mỗi truy vấn lọc bằng máy và xem tối đa sáu tiêu đề đầu, tính các dòng có tiêu đề và URL nhận diện được, không vượt số mục trích dẫn trả về. Số 0 nghĩa là không ghi nhận được tiêu đề theo cách đó. Không coi 724 lượt này là 724 bài đã đọc toàn văn. Không tính các lần mở bài sâu, tệp hay API. Bảng ghi cụm từ chính đã rút gọn, số trong mỗi hàng theo đúng thứ tự truy vấn từ trái sang phải. Cột cuối tổng hợp cả bước lần nguồn sau tìm kiếm.

| Lượt | Nơi tìm và từ khóa | Đã xem | Đầu mối hoặc kết quả |
|---|---|---|---|
| 0–3 | arXiv, GitHub, Mendeley · TeleAntiFraud 2.0 ChiFraud 反诈 多轮 正常, ConScamBench-278 Fraud-R1 LoveFraud02, PreScam early detection | 6+5+6+6 | TeleAntiFraud 2.0, ChiFraud, LoveFraud02, PreScam |
| 4–7 | AI-Hub, Nhật, Ấn, Việt · 보이스피싱 정상 통화, 特殊詐欺 通話 コーパス, Hindi Hinglish vishing, hội thoại cuộc gọi lừa đảo Việt Nam | 6+6+6+5 | Nguồn Hàn, CEJC, ICFD, PhishVN |
| 8–12 | Zenodo, Mendeley, Kaggle, ACL, arXiv · scam conversation multi turn vishing benign transcripts, early scam detection | 6+4+6+6+6 | Scam Conversation Corpus, ASLC-448, ScriptMind, SentinelEdge, SCAMBENCH |
| 13–18 | GitHub, HF, Zenodo · frozen audio, LoveFraud02 github, ICFD-31k BothBosu release, PhishVN, chat screenshot fraudulent receipt | 6+6+6+6+6+6 | ScamTrap, ScamWeb. Rà lại quyền và bản |
| 19–23 | GitHub, HF, arXiv · MemLens update deletion, ConflictProbe, retraction, TriggerBench MemoProBench, when to speak silent | 6+2+6+6+4 | MEMLENS, ConflictProbe, TriggerBench, MemoProBench, TactBench, ProVoice |
| 24–26 | PAN, Cornell, CLEF · early grooming eSPD PANC, Conversations Gone Awry, latency ERDE | 5+6+6 | Giao thức PAN12, PANC, CGA và eRisk |
| 27–31 | ACL, HF, GitHub · rationale span RECCON, attribution, BIPIA benign, BANKING77 dialogue, family payment paired vishing | 6+6+6+6+6 | RECCON, DialFact, BIPIA, Talkmap, FraudRecon |
| 32–37 | ACL, GitHub, USENIX, NDSS, IEEE S&P · SROIE CORD, image caption conflict, ConScamBench, early speech detection, robocall, SemEval ECF | 6+6+0+6+6+6 | NewsCLIPpings, StreamFraudNet, SnorCall, ECF |
| 38–44 | Zenodo, HF, arXiv · 诈骗 电话 正常 对话, India scam Hindi, ConScamBench download, PreScam github, TeleAntiFraud ICFD citations, FraudRecon matched pair | 6+6+6+6+6+5+4 | Xác minh cấu trúc FraudRecon. Chưa thấy tệp ConScamBench |
| 45–52 | GitHub, HF, Kaggle, Zenodo · 보이스피싱 정상, 特殊詐欺 音声, Vietnamese scam conversations, synthetic non-scam, ASLC-448, fraudulent call transcript | 6+4+6+6+6+6+6+1 | K-FinancialSpeech, adamtc. Kaggle chủ yếu thảo luận, bài dự thi và giao dịch dạng bảng |
| 53–58 | HF, GitHub · memory correction forget edited, DocTamper, chat screenshot OCR, overdefense NotInject, retail banking customer service | 6+6+6+5+5+6 | MemoryCtrl, ScreenQA, DocTamper, NotInject, RetailBanking |
| 59–66 | arXiv, ACL, GitHub · ConScamBench OSF, PreScam TeleAntiFraud citations, ModelScope FraudRecon, Fraud-R1 诈骗, paired near-domain vishing, persuasion trajectory | 6+6+5+3+6+6+6+6 | MiLTL, HIPO. Chưa có nguồn xác nhận hạn thiệt hại |
| 67–73 | GitHub, arXiv, PAN, HF · correction retraction, revoked messages, source attribution evidence span, prompt over-refusal, CGA forecast, TriggerBench intervention | 6+5+6+6+5+6+2 | BEGIN, CGA xét lại dự báo. Chưa thấy nhật ký sửa tin |
| 74–78 | HF, web Nhật, Ấn, Việt · invoice text contradict, delivery transfer benign, 転送 fraud corpus, UPI Hinglish scam, scam_dialogues Vietnamese | 5+6+6+6+5 | InvoiceOCR-Synth, GPT4o Receipt, Seerie. Không thấy cặp gia đình |
| 79–85 | ModelScope, HF, bài · FraudRecon download, VishingArena, loss paired calls, deletion history, dialogue rationale, WhatsApp screenshot fake transaction | 3+6+6+6+6+6+6 | VishingArena, DIFrauD, nhắc lại ScamWeb |
| 86–94 | OWASP, HF, ACL, GitHub, Mendeley · indirect untrusted transcript, family emergency legitimate, before money transfer, message deletion, fraud rationale, proactive interruption | 6+6+6+5+6+6+6+6+6 | FraudAlign-MCS, PsyScam, ProEvent |
| 95–102 | ACL, an ninh, GitHub, HF, Zenodo, Mendeley · ProEvent dataset, early loss deadline, retraction, annotated spans, mismatch receipt, family legit, indirect injection | 6+6+6+1+6+4+6+6 | Domyn, VERITE, InjecAgent. Không có hạn thanh toán xác minh |
| 103–108 | HF, ACL, GitHub, Zenodo · ProEvent streaming, early warning dialogue, multimodal mismatch, ViScamDial, vishing lừa đảo Việt Nam | 1+5+5+2+6+0 | 436-4 trùng test. Chưa thấy ViScamDial mở rộng quyền |
| 109–116 | HF, arXiv, GitHub, ACL · receipt image mismatch, timely transfer, message edits, scam evidence spans, matched benign, proactive messaging, false positives, impersonation family | 6+1+6+6+6+6+6+6 | MWS, SurakshaDesk. Không có vết thu hồi tin |
| 117–121 | ACL, Kaggle, Zenodo, Mendeley, HF · evidence spans scammer turns, proactive intervention early timing, before payment ground truth loss | 5+0+6+6+6 | PASTABench đo tác nhân. Không thêm nguồn phù hợp cho mốc tiền và trích lượt |
| 122–127 | ACL, GitHub, arXiv, Zenodo, Kaggle · unsend earlier messages, receipt chat mismatch, injection false alarm messaging, legitimate money request hard negatives | 0+6+6+6+3+6 | AgentBreaker trên web. Không thêm bộ phù hợp cho sửa tin, gia đình, biên lai, cài lệnh trong chat |
| 128–132 | Hindi, trường Ấn, NII Nhật, ACL · फोन कॉल ठगी धोखाधड़ी बातचीत डेटासेट, 詐欺電話 音声データセット, Hindi vishing legitimate | 6+3+6+6+6 | Indian Financial SMS, kho hội thoại Nhật không có nhãn cần tìm |
| 133–138 | GitHub, Harvard, HF, Zenodo, ACL · VietAntiScamCall, O317PX romance scam, vi-fraud-bench, financial loss dialogue, matched Thai family payment | 1+3+4+0+5+6 | Bản gốc VietAntiScamCall, hồ sơ Harvard. Không thêm bộ có hạn thiệt hại hoặc đối chứng gia đình |

**Tra mục lục riêng.** Hugging Face (HF) trả các lượt tên kho dưới đây, tính cả trùng và kết quả không phù hợp, không cộng vào 724. GitHub tìm TeleAntiFraud có sáu kết quả. Mở thêm kho tác giả theo liên kết bài, kiểm thẻ, tệp, bản phát hành, quyền và siêu dữ liệu công khai.

| Từ khóa HF theo thứ tự | Số tên đã xem |
|---|---|
| fraud, scam, TeleAntiFraud, ChiFraud, ConScamBench | 15+15+1+0+0 |
| scam-conversation, scam_dialogue, voice-phishing, fraud-r1, memlens, conflictprobe, triggerbench, memoprobench | 7+8+5+1+3+1+2+0 |
| vishing, scam-call, telecom-fraud, phone-scam, scam-detection, fraud-dialogue, scamchat, scam-bench | 4+5+2+3+14+0+0+3 |

**Kaggle API công khai.** Xem 74 lượt tên bộ ở trang đầu, ngoài kết quả web. Với `scam call, scam dialogue, vishing, scam conversation, phone scam, fraud chat` đã xét lần lượt 20, 3, 8, 9, 5, 5. Với `bank scam dialogue, family scam, vietantiscamcall, fraud conversation, chat screenshot scam, upi scam dialogue` đã xét 1, 11, 1, 11, 0, 0. Chỉ tính một lần khi mở rộng cùng trang. Đọc chín thẻ, mở năm gói tổng hợp và lần sang nguồn gốc Việt, Harvard. Không coi giấy phép ghi ở bản gộp là giấy phép mọi nguồn con.

**Lần trích dẫn hai chiều.** Từ [TeleAntiFraud 2.0, bảng 1](https://arxiv.org/html/2609.18748) lần ngược đến 28k và Fraud-R1, từ 28k tìm các bài dùng lại như [StreamFraudNet, mục dữ liệu](https://arxiv.org/html/2609.20223) rồi kiểm cả BothBosu. Từ [ConScamBench](https://arxiv.org/html/2607.11707) lần về LoveFraud02 và các nguồn âm, tìm tiếp [ScamTrap](https://github.com/kalyanar/scamtrap-public) dùng lại LoveFraud02. Từ CGA 2018 qua dự báo tuần tự 2019 tới [đánh giá lại 2025](https://arxiv.org/abs/2507.19470). Từ PAN12 tới [PANC](https://early-sexual-predator-detection.gitlab.io/) rồi kiểm lại các nguồn đầu vào. Từ các bài ACL đã mở thêm phụ lục ScriptMind, MAD2, SentinelEdge và RealCall. Đây là lần theo tên và tài liệu tham khảo, không phải thống kê toàn bộ bài trích dẫn.

## Vì sao tạm dừng

Tiêu chí dừng cho từng khoảng thiếu là hai đường tra khác nguồn liên tiếp không thêm bộ **đáng đổi lựa chọn**, sau khi đã kiểm các đầu mối mới. Đây là đánh giá định tính, không chứng minh bộ đó không tồn tại.

| Khoảng thiếu | Các đường cuối và điểm còn mở |
|---|---|
| 1 và 7. Cặp cùng tình huống, giao dịch lành | 113, 116, 121, 126, 136–138 qua GitHub, bài, HF, Kaggle quay lại FraudRecon hoặc giao dịch dạng bảng. Còn kho cần quyền, đặc biệt các cuộc người nhà thật. |
| 2. Thời điểm | 110, 119–121 qua bài, hai kho dữ liệu và HF không có hai đồng hồ. ProEvent và PASTABench thay đổi cách kiểm cơ chế, không ghi nhận mất tài sản. |
| 3. Xét lại | 98, 111, 122 qua HF, GitHub, ACL không thêm vết sửa hoặc thu hồi tin có đáp án. |
| 4. Căn cứ | Sau SurakshaDesk ở 112, tra ACL 117 và kho dữ liệu 118 không thêm bộ có đoạn và lượt đúng cho cảnh báo lừa đảo. |
| 5. Ảnh và tiếng | 109, 123–124 qua HF, GitHub và bài không thêm cặp chat và chứng từ có kết cục. Các lượt 96, 113, 121 về cuộc gọi chưa vượt hai ứng viên tiếng Trung cần quyền. |
| 6. Tin cài lệnh | 115, 125, 127 qua GitHub, Zenodo và ACL chủ yếu là bảo vệ tác nhân web hoặc công cụ. Chưa thấy bộ kèm chấm đúng cảnh báo lừa đảo. |

**Độ chắc chắn.** Cao về số đếm trên các tệp đã mở và các lối tắt xác định được. Vừa về giá trị chuyển sang từng kỹ năng. Thấp hơn về độ phủ theo quốc gia và nhận định chưa có nguồn phù hợp. Chưa tìm toàn văn trong cơ sở trả phí, nhóm kín, dữ liệu ngân hàng, nhà mạng, công an, kho chỉ tìm được sau đăng nhập, hay toàn bộ mục lục bản địa. Kaggle chưa phân trang tiếp. Có tra chữ Trung, Hàn, Nhật, Việt, còn Ấn Độ chủ yếu qua tiếng Anh và một lượt bằng chữ Devanagari. Chưa rà hết các phương ngữ, kho phi học thuật, các bản sao hoặc mọi trích dẫn xuôi.

**Việc cần chủ dự án quyết nếu muốn đi sâu.** Ưu tiên quyền FraudRecon và bản đầy đủ TeleAntiFraud 2.0. Không cần xin ICFD chỉ để kiểm lại cùng tệp. Các cổng, điều khoản chưa rõ, nguồn cần liên hệ, mẫu người thật và xung đột giấy phép được ghi theo từng dòng trong danh mục. Chưa đánh giá lại người chấm, chạy bộ chấm gốc hay kiểm ảnh và tiếng toàn tập.
