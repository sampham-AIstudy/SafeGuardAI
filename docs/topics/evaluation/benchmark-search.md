# Nhật ký khảo sát nguồn mở

**Lưu ý về mốc.** Các lượt trước #9732 tìm cả thời điểm thiệt hại tài sản theo câu hỏi cũ. [Định nghĩa hiện hành](temporal-evaluation.md) xét riêng năm thứ bị nhắm tới. [Tìm theo kiểu](#tìm-bù-theo-kiểu-lừa) và [đếm lại trên tệp đã mở](benchmark-checks.md#đếm-theo-kiểu-và-đích-nhắm) thay cho suy luận chỉ từ mốc tiền.

Ngày 23/12/2026 giờ Việt Nam (22/12 UTC). Đọc trước [danh mục đã kiểm](../../../evaluation/datasets.md), [các kiểm toán](../../../evaluation/audits/), hồ sơ PreScam, [nguồn tiếng Việt](vietnamese-scam-data-sources.md), [thời điểm](temporal-evaluation.md) và bảy bài đang có. Chỉ khảo sát, không đăng nhập, xin quyền, liên hệ tác giả, nhận điều khoản hay gửi dữ liệu dự án. Phần do Researcher thực hiện không tải hội thoại thật có người nhận diện được. Không sao chép nguyên văn mẫu vào báo cáo.

**Cách lọc.** Bước một xét vai người nhận, đơn vị nhãn, khả năng xem từng lượt và ca âm. Giữ cả phép đo khác miền có thể dùng riêng. Bước hai ưu tiên bản công khai đọc được có quyền rõ, đối chứng gần và mốc hoặc căn cứ. Với bản hạn chế chỉ đọc hồ sơ, ví dụ công bố và điều kiện. [Danh mục](benchmark-catalog.md) phân biệt rõ nguồn đã đọc với mô tả. [Kết quả trực tiếp](benchmark-checks.md) dùng phép đếm, so trường và đối chứng đơn giản. Không kiểm định chất lượng nhãn bằng cách tự tạo đáp án.

## Nhật ký tìm web vòng một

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

## Điểm dừng vòng một

Tiêu chí dừng cho từng khoảng thiếu là hai đường tra khác nguồn liên tiếp không thêm bộ **đáng đổi lựa chọn**, sau khi đã kiểm các đầu mối mới. Đây là đánh giá định tính, không chứng minh bộ đó không tồn tại.

| Khoảng thiếu | Các đường cuối và điểm còn mở |
|---|---|
| 1 và 7. Cặp cùng tình huống, giao dịch lành | 113, 116, 121, 126, 136–138 qua GitHub, bài, HF, Kaggle quay lại FraudRecon hoặc giao dịch dạng bảng. Còn kho cần quyền, đặc biệt các cuộc người nhà thật. |
| 2. Thời điểm | 110, 119–121 qua bài, hai kho dữ liệu và HF không có hai đồng hồ. ProEvent và PASTABench thay đổi cách kiểm cơ chế, không ghi nhận mất tài sản. |
| 3. Xét lại | 98, 111, 122 qua HF, GitHub, ACL không thêm vết sửa hoặc thu hồi tin có đáp án. |
| 4. Căn cứ | Sau SurakshaDesk ở 112, tra ACL 117 và kho dữ liệu 118 không thêm bộ có đoạn và lượt đúng cho cảnh báo lừa đảo. |
| 5. Ảnh và tiếng | 109, 123–124 qua HF, GitHub và bài không thêm cặp chat và chứng từ có kết cục. Các lượt 96, 113, 121 về cuộc gọi chưa vượt hai ứng viên tiếng Trung cần quyền. |
| 6. Tin cài lệnh | 115, 125, 127 qua GitHub, Zenodo và ACL chủ yếu là bảo vệ tác nhân web hoặc công cụ. Chưa thấy bộ kèm chấm đúng cảnh báo lừa đảo. |

**Độ chắc chắn.** Cao về số đếm trên các tệp đã mở và các lối tắt xác định được. Vừa về giá trị chuyển sang từng kỹ năng. Thấp hơn về độ phủ theo quốc gia và nhận định chưa có nguồn phù hợp. Chưa tìm toàn văn trong cơ sở trả phí, nhóm kín, dữ liệu ngân hàng, nhà mạng, công an, kho chỉ tìm được sau đăng nhập, hay toàn bộ mục lục bản địa. Kaggle khi ấy mới xem trang đầu, xem phần bổ sung bên dưới. Có tra chữ Trung, Hàn, Nhật, Việt, còn Ấn Độ chủ yếu qua tiếng Anh và một lượt bằng chữ Devanagari. Chưa rà hết các phương ngữ, kho phi học thuật, các bản sao hoặc mọi trích dẫn xuôi.

**Việc cần chủ dự án quyết nếu muốn đi sâu.** Ưu tiên quyền FraudRecon và bản đầy đủ TeleAntiFraud 2.0. Không cần xin ICFD chỉ để kiểm lại cùng tệp. Các cổng, điều khoản chưa rõ, nguồn cần liên hệ, mẫu người thật và xung đột giấy phép được ghi theo từng dòng trong danh mục. Chưa đánh giá lại người chấm, chạy bộ chấm gốc hay kiểm ảnh và tiếng toàn tập.

## Vòng hai · ngày 23/12/2026 giờ Việt Nam

Đọc nhật ký độc lập #9693, kết luận #9694 và đối chiếu #9698 sau khi đóng vòng một. Reviewer đã tra HF, Zenodo, Figshare, DataCite, GitHub, từ khóa can thiệp, thay đổi niềm tin, các ngôn ngữ và bài liên quan. Không cộng số lượt trùng. [Danh mục bổ sung](benchmark-catalog.md) ghi các phát hiện theo người tìm, [số tự kiểm](benchmark-checks.md) tách khỏi số của Reviewer. Chỉ xem mẫu PITCH công bố vì có người thật. Không mở dữ liệu người thật của lượt độc lập.

### Địa chỉ và từ khóa

Số kết quả web dưới đây là số tiêu đề đầu **đã sàng lọc** theo từng truy vấn, tối đa sáu kể cả kết quả lặp hoặc nhiễu. Tìm theo tên miền chỉ thấy phần được lập chỉ mục. Tên chủ đề dưới đây rút gọn từ truy vấn dài. Không tính kết quả bị chặn là bằng chứng âm.

| Đường | Từ khóa và phạm vi | Gặp gì |
|---|---|---|
| Kaggle API datasets/list | Trang 2 toàn bộ 12 từ ở vòng một. `scam call` 9, `phone scam` 11, 10 từ khác 0. Trang mới `social engineering` 1–5 đủ 100, `job scam` 20 + 3, `rental scam` 0, `chat intervention` 5, `belief revision` 12, `scam evidence` 5, `payment receipt scam` 0, `prompt injection chat` 15 | 180 lượt tên mới tra, có trùng, không vét hết social engineering. Đọc 10 thẻ, gồm [Malay vishing](https://www.kaggle.com/datasets/aidaakma/malay-vishing-audio-detection-dataset) chưa rõ người thật, [IndiaScam-9](https://www.kaggle.com/datasets/arnabsaha1996/indiascam-9-bench-2026) cấp tin, [Punjab](https://www.kaggle.com/datasets/karanverma/punjab-fraud-intent-benchmark-trilingual) ý định, [ảnh tuyển dụng](https://www.kaggle.com/datasets/amal0q/job-scamming-photos-and-textenglish-arabic) cấp bài. Hai thẻ belief revision thiếu mô tả, [bản IPI](https://www.kaggle.com/datasets/yashdogra/agent-indirect-prompt-injection-cases) dẫn về NVIDIA. |
| AI Hub và ModelScope | `보이스피싱 통화 음성 대화 정상 금융 사기 데이터` (5), `反诈 多轮 对话 电信诈骗 正常 通话` (6) | [AI Hub](https://aihub.or.kr/aihubdata/data/view.do?aihubDataSe=data&currMenu=115&dataSetSn=71631&topMenu=) hiện thoại cảm xúc, giới hạn người đăng ký ở thẻ này. [ModelScope](https://www.modelscope.cn/papers/2609.18748) quay lại bài TeleAntiFraud, chưa thấy bản mở mới. |
| 天池, 和鲸, 讯飞 | `电信诈骗 五分类 多轮 通话 对话`, `诈骗 电话 反诈 数据集`, `电信诈骗 通话 对话 风险 识别` (6, 6, 2) | [天池 201837](https://tianchi.aliyun.com/dataset/201837) chỉ hiện tiêu đề phân năm loại. 和鲸 ra trang giới thiệu. [讯飞](https://challenge.xfyun.cn/topic/info?type=role-element-extraction) trích trường từ 184 nhóm chat thật, không tải. |
| OSF và Harvard Dataverse | Tên miền (6, 6), API nodes theo `scam`, search theo `scam conversation` | Trang hỗ trợ, API OSF hết giờ, Harvard 403. Dừng tại đó. Không suy số cuộc của bản Harvard từ ZIP Kaggle. |
| Hindi và Thái | `फर्जी नौकरी डिजिटल अरेस्ट कॉल ठगी संवाद डेटासेट`, `ชุดข้อมูล บทสนทนา แก๊งคอลเซ็นเตอร์ หลอกโอนเงิน` (6, 6) | [Hinglish](https://huggingface.co/datasets/ysangam/Indian_Cyber_Scam_PhoneCall_Hinglish_Dataset) chưa rõ nguồn lời, [ThaiScamCall](https://huggingface.co/datasets/Paam1/ThaiScamCall) phần cấu hình ghi 100, mô tả 21.287 tệp. [Callas](https://github.com/JoyChanya/callas-dataset) lấy YouTube. Bản dịch BothBosu không là mẫu mới. |
| Indonesia, Tây Ban Nha, Bồ Đào Nha | `percakapan penipuan telepon lowongan kerja palsu transfer`, `conversaciones llamadas estafas alquiler ofertas de empleo falsas`, `diálogos golpe do pix comprovante falso aluguel` (6 mỗi từ), thêm `vishing español simuladas`, `golpe conversas sintéticas Pix legítimas` (6 mỗi từ) | [Teliti](https://huggingface.co/datasets/Gigvo/teliti-indonesian-holdout) thiếu thẻ, [Indonesia](https://www.kaggle.com/datasets/luthfimuthathohirin/indonesia-kejahatan-siber-social-engineering-2026) cấp sự cố. Chủ yếu cảnh báo tuyển dụng và các bộ khác ngôn ngữ. Chưa thêm đối chứng mạnh hơn PIX. |
| Bài và trang tác giả | `social engineering victim money sent OTP shared`, `rental scam fake hiring recruiter chat`, `proactive intervention group chat stay silent`, `defeasible belief revision retracted evidence`, `scam evidence turn grounding`, `chat receipt voice paired`, `indirect prompt injection chat benign` (6 mỗi cụm) | Lần tới [AI-in-the-Loop](https://supreme-lab.github.io/ai-in-the-loop/), COVA rồi COVA-X, ProACT, RevisionTrace, rút tiền đề và MemShift. Kiểm thêm `转账成功 受害者`, `victim compliance transfer`, `OTP shared`, `digital arrest UPI early warning`, `mã OTP hội thoại` (6 mỗi cụm). [data_scam](https://github.com/hoangvt2501/data_scam) trộn nguồn. |
| HF tìm theo tên, tối đa 8 | `vishing` 4, `social engineering` 8, `retraction` 8, `scam screenshots` 1, `indirect prompt injection` 8, `benign injection` 5, `thai scam` 3 | Không trúng tên với scam intervention, OTP fraud, fraud conversation, scam evidence, payment receipt, scam multimodal, rent scam, belief revision, evidence withdrawal, group chat intervention, golpe pix, penipuan, estafas, fake recruiter. Cổng VishingArena, SafeRoute và antifakenews_scam dừng khi bị từ chối. |
| DataCite API, loại dataset, theo tiêu đề | `social engineering AND (dialogue OR conversation)` 0, `scam AND (early detection OR victim OR otp)` 6, `belief revision OR evidence withdrawal` 10, `scam AND (evidence OR span)` 2, `scam AND (receipt OR multimodal)` 1, `prompt injection AND (chat OR scam)` 0, `vishing AND (call OR audio)` 2, `proactive AND (chat OR group conversation)` 0 | Xem tối đa 10, gồm bản lặp. Tâm lý học, tracker bồi thường, video Philippines, VISH-DARIJA. Không thấy mốc chuyển giao mới trong thoại. |
| GitHub, tìm kho | `scam conversation dataset OTP`, `scam matched legitimate dialogue benchmark`, `ProACT multi-user collaboration`, `scam message revision benchmark`, `scam evidence span benchmark`, `scam chat receipt multimodal dataset`, `smishing COVA-X dataset` đều 0. `prompt injection scam benchmark` 1 | ViScamBench làm đổi lựa chọn cho tiếng Việt ở cấp tin. Đã mở 40 cặp và đọc cách chọn nguồn chèn lệnh. Không tải bình luận mua sắm, không chạy mã tác giả. |

### Dừng theo khoảng thiếu sau khi kiểm đầu mối mới

Đây là điểm dừng riêng của Researcher trước lượt trích dẫn bổ sung. Kết luận về xét lại đã thay đổi. Tìm tên kho có thể bỏ sót nội dung nằm sâu. Mỗi khi tìm thấy một ứng viên thay đổi quyết định thì xét tiếp trước khi dừng.

| Nhu cầu | Hai đường kết thúc | Điều có thể thay đổi kết luận |
|---|---|---|
| 1 và 7, đối chứng nhiều lượt | Bài về ScamBranch, nhà thuê và tuyển dụng → kho GitHub ghép lớp cùng tình huống. Sau ViScamBench còn tra web tiếng Việt và HF `scam pairs, scam contrastive` | Bản mở ScamBranch, nhà thuê hoặc đối chứng người nhà xin tiền có xác minh. |
| 2, cơ hội báo trước | Bài về can thiệp nhóm và kiểm chứng đã giao mã → GitHub ProACT và OTP. Tách kết quả soi lại dữ liệu có sẵn khỏi tìm bộ mới | Cần cả mốc đủ căn cứ theo phần đã nhìn thấy và mốc giao từng thứ bị nhắm tới theo định nghĩa hiện hành. |
| 3, xét lại | Sau MemShift, HF và GitHub, Reviewer tìm tiếp qua bằng chứng bị rút và gặp PALIMPSEST | Đã đổi lựa chọn. Dừng vì hết thời gian, chưa cạn. |
| 4, trích căn cứ | Bài `scam evidence spans` → GitHub tìm kho theo đoạn | Đoạn người chấm chỉ đích danh, cả phản chứng và phiên bản. |
| 5, ảnh và tiếng | Bài `receipt paired chat real verification` → GitHub tìm kho biên nhận đa phương thức | Cùng vụ có ảnh hoặc tiếng gốc, chat và kết quả có thể kiểm. |
| 6, lệnh trong chat | Sau ViScamBench, bài về `prompt injection scam message classification paired benign` và Zenodo (6 mỗi cụm) → HF `viscambench, scam injection, fraud injection` đều 0 | Bộ có tin nhiều lượt, chèn lệnh nhưng giữ nhãn, có cả báo nhầm và bỏ sót. |

Chưa khảo sát hết các cổng bản địa, bản dùng nội bộ hoặc đường trích dẫn xuôi. Dừng ở mức đủ để xếp ưu tiên dùng lại. Không lấy số tìm kiếm làm xác suất đã tìm hết, không coi hai danh sách ít trùng là hai mẫu ngẫu nhiên độc lập.

## Đường tìm bổ sung của Reviewer

Ngày 23/12/2026. Đối chiếu hai nhật ký #9713 và #9720 với hai báo cáo #9714 và #9721. Đây là lượt tìm của Reviewer. Researcher chỉ sử dụng báo cáo và tệp đã có để rà lại kết luận, không tải thêm bộ nào. Các số bài dưới đây là đầu mối sàng lọc theo tên, không phải số bài đọc toàn văn.

| Đường | Nơi và phạm vi | Kết quả |
|---|---|---|
| Trích dẫn hai chiều | Tài liệu tham khảo, bài liên quan, OpenAlex. Số bài trích SEConvo 62, SE-VSim 37, nhà cho thuê 0, ConScamBench 1, TeleAntiFraud-28k 23, PITCH 4, TriggerBench 15 | Thêm SE-VSim, When2Speak và AgentMemGate. Chưa thấy bản tải phù hợp của COVA, COVA-X, Vishing-Tactics-Bench, ORACLE và CallScreenBench. |
| Ý định thay đổi | 28 nguồn AgentMemGate dẫn, chưa thấy bài dẫn lại. Lọc tiêu đề trích STALE 134, HaluMem 115, Keep Me Updated 130, Supersede 42, MemShift 3 | STALE, GateMem, HorizonBench, MemConflict, CICM. |
| Theo dõi trạng thái hội thoại, người dùng đổi ý | Web, arXiv. Oh My Mistake!, bAbI+, Repair-QA, CoPrUS, MultiWOZ 2.1 và 2.2 | Chủ yếu chèn câu theo mẫu hoặc sửa nhãn. Chưa thấy phiên bản tin kèm cảnh báo. |
| Rút bằng chứng | Web, arXiv, Zenodo, hướng bằng chứng bị rút và thay đổi niềm tin | **PALIMPSEST đổi lựa chọn** vì có sự kiện rút theo mã và đối chứng phải giữ. Còn NAQD, Belief-R và các bài chưa kiểm hết. |
| Sửa, xóa tin và luồng tin đồn | Web, GitHub, Hugging Face. `message retraction`, `evidence withdrawal`, `belief revision`, `edited messages`, `deleted message chat`, `message edit`, `revoked` | Revoked Permission, chưa có chuỗi thay đổi gắn trạng thái thẻ. |
| Lần tiếp từ PALIMPSEST | 20 mục tham khảo | StateMemBench và MemTX mới đọc tóm tắt. Chưa mở dữ liệu hai bộ này và MemDerive. |

**Điểm dừng cuối.** Nhánh xét lại hết thời gian khi vẫn có đầu mối mới. Chưa đạt điều kiện hai đường khác loại liên tiếp không làm đổi lựa chọn trên toàn nhánh. Tìm được bài đo hiệu lực dữ kiện sau rút, chưa thấy vụ lừa có vết sửa hoặc thu hồi chính tin, nhận định, thẻ và trích dẫn tương ứng. Phần ảnh biên nhận cùng kết cục chưa được Reviewer tìm riêng.

**Đường không hoàn tất.** Semantic Scholar từ chối hai lần. VISHGUARD 6,5 GB vượt giới hạn, phần chữ riêng trả 403. TASC trả 404. README kho ẩn danh TeleAntiFraud 2.0 chỉ có mã. Chưa thấy đường tải StateChangeBench, 2611.37980, 2612.06827, 2612.11284. Tách các trường hợp này khỏi bộ đã mở và loại vì sai nhiệm vụ.

**Giới hạn dữ liệu người thật.** Reviewer báo đã tải quá phạm vi xem mẫu với PreScam, hai bản CGA và PITCH, sau đó xóa bản tải. Không dùng các bản tải đó làm dữ liệu đề xuất. Với PITCH, Researcher dựa vào bài và mẫu công bố để xem cách chấm. Các số do Reviewer báo không thay cho quyền sử dụng.

## Tìm bù theo kiểu lừa

23/12/2026 giờ Việt Nam. [Bảng độ phủ và nguồn phân loại](coverage-by-scam-type.md) · [Ứng viên mới, quyền và lý do](benchmark-catalog.md#bổ-sung-theo-kiểu-lừa). Tiêu chí làm đổi lựa chọn là có thể xem hội thoại nhiều lượt thể hiện kiểu còn thiếu và có đối chứng sát hoặc quan sát được lần giao. Nguồn tin đơn, hồ sơ chờ quyền và dữ liệu không thể kiểm ở lượt này vẫn được ghi riêng. Không đăng nhập, không nhận điều kiện, không tải thêm bộ hay chạy mã trong kho nguồn.

**Từ khóa và đường đã đi**

- Đối chiếu năm nhóm của Bộ Công an với Scamwatch. Tra cứu web theo nhóm từ kèm `scam conversation dataset`, `multi-turn`, `legitimate`, `synthetic`. Tình cảm và nuôi lòng tin 18 kết quả, đầu tư và nhóm tiền số 18, chiếm tài khoản và mã 21, giả người quen và hóa đơn 20, quyên góp, thu hồi tiền, cá cược và tống tiền 20, việc làm, vay, thuê và giao hàng 21. Tìm thêm tiếng Trung với `杀猪盘`, `交友`, `虚假投资理财`, `多轮 对话 数据集` và tiếng Việt với đầu tư, tình cảm, giả mạo. Số là lượt kết quả trả về có trùng, gồm cả mục lục và trang ngoài đề tài.
- Hugging Face, xem tối đa 8 tên mỗi truy vấn. `romance scam`, `pig butchering`, `investment scam`, `account takeover`, `otp scam`, `job scam`, `family scam`, `phishing dialogue` lần lượt 1, 1, 1, 2, 0, 8, 0, 0. `donation scam`, `extortion`, `recovery scam`, `gambling scam`, `loan fraud`, `invoice fraud`, `deepfake scam`, `rental scam`, `impersonation scam`, `scam conversation` lần lượt 0, 0, 2, 0, 0, 1, 0, 0, 1, 7. Có giao dịch, trang web, bài đăng và tác nhân AI. Không lấy số tên làm bằng chứng đã mở dữ liệu.
- GitHub, 15 truy vấn hẹp theo tên kiểu kèm dialogue, conversations, chat hoặc call và dataset không ra tên. Mở rộng tìm `"pig butchering" dataset`, `"romance scam" dataset`, `"investment scam" dataset` và trong README với `family impersonation`, `recovery scam`, `charity scam`, `fake job`, `OTP`, `account takeover`, `extortion`, `gambling`. Xem tối đa sáu kết quả đầu mỗi truy vấn. Ra LureBench, kho Hàn, Recovery Scams, Kazakh fraud. Trình xem ẩn phần danh sách tình huống nhúng trong mã của kho Hàn, dừng tại cấu trúc.
- Mở trang tác giả ScamBranch, kho và thẻ FraudRecon, danh sách loại ở bản `2a7ce105`, trang ScamLingua và bảng II COVA-X. Không yêu cầu quyền. DataCite tìm tiêu đề có `romance` và fraud/scam/phishing với messages/conversations/dialogue/chat/calls gặp lại [Ranaweera](https://doi.org/10.7910/DVN/O317PX). Truy vấn kế tiếp về pig butchering hết giờ sau 12 giây. Dừng đường này, không tính lỗi là lượt tìm rỗng.

Đối chiếu thêm [SE-VSim, mục 4.3–4.5](https://arxiv.org/html/2503.15552v1) để phân biệt có ca lành cùng vai với có cặp lành đủ sát. Ba vai đều thuộc các bối cảnh đã có ở SEConvo.

**Điểm dừng.** Sau các đầu mối mới, tìm lại riêng từng cụm trong dấu nháy kèm `dialogue scam chat dataset`. Lượt A giới hạn bài trên arXiv và ACL, lượt B giới hạn mục lục và hồ sơ Zenodo, Figshare, Mendeley Data, Kaggle qua chỉ mục web. Ghi số kết quả gộp từng nhóm trong lượt cuối. Không coi bản báo cáo hoặc dữ liệu đăng nhập là hội thoại. Cả hai đường liên tiếp không đem lại bộ có thể thay lựa chọn ở từng nhóm.

| Tên kiểu dùng ở hai đường cuối | A, bài nghiên cứu | B, kho dữ liệu |
|---|---|---|
| romance scam, investment fraud, pig butchering | 9, gặp Love Lies, PreScam và [phân tích mạng xã hội](https://arxiv.org/abs/2412.15423) | 9, vụ án đầu tư và nghiên cứu định tính |
| account takeover, OTP theft, technical support scam, refund scam, lottery scam | 9, nghiên cứu hỗ trợ kỹ thuật, lọc rác, video | 11, nhật ký đăng nhập, giao dịch, bài giới thiệu ứng dụng BongoShield |
| family impersonation, voice cloning scam, fake charity, scam recovery, sextortion, gambling scam | 8, bài an toàn mô hình, mục lục hội nghị | 10, báo cáo tống tiền và thống kê sự cố |
| rental scam, invoice fraud, advance fee scam, recruitment fraud, delivery scam | 2, có bài dùng tình huống thuê nhà để đo thiên lệch | 6, tin tuyển dụng và hệ thống thanh toán |

Chỉ mục web có thể bỏ sót bộ mới, tên bản địa và tệp không được lập chỉ mục. Chưa mở dữ liệu theo yêu cầu, chưa phân tích lời người thật, chưa kiểm tra đầu ra âm thanh hay xác nhận quyền truy cập tài khoản ngoài thoại. Điểm dừng này không đóng đường tìm riêng về sửa hoặc thu hồi tin.
