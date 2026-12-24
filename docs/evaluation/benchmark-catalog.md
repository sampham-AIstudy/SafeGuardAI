# Danh mục benchmark công khai đã sàng lọc

23/12/2026, giờ Việt Nam. [Kiểu lừa và đích nhắm](datasets.md#độ-phủ-theo-kiểu-lừa-đảo) · [Quyết định theo nhu cầu](datasets.md#bằng-chứng-theo-nhu-cầu) · [Phép kiểm và mẫu số](benchmark-checks.md) · [Cách tìm và điểm dừng](#phạm-vi-tìm)

**Đọc** là đã mở dữ liệu trong phạm vi ghi, **mẫu** chỉ xem ví dụ hoặc một phần, **hồ sơ** chỉ bài, thẻ, cấu trúc hoặc số đã công bố. Mã ngắn là phiên bản kho, năm bài hoặc mã hồ sơ dùng khi không có phiên bản tệp. **?** là chưa xác minh được quyền dùng dữ liệu, kể cả khi có giấy phép mã nguồn. CC BY và CC BY-NC bên dưới là bản 4.0 trừ khi ghi khác. Công khai để đọc không mặc nhiên cho phép phân phối lại.

Các nhận xét ưu tiên trong từng lượt là hồ sơ ngày tìm. Xem [quyết định sau khảo sát](datasets.md#có-đáng-xin-quyền-không) trước khi cân nhắc nguồn hạn chế. [Lượt đầu](#nhận-ra-lừa-đảo-đối-chứng-lành-và-diễn-tiến) · [Xét lại](#tự-hành-động-xét-lại-và-chỉ-căn-cứ) · [Theo kiểu lừa](#bổ-sung-theo-kiểu-lừa)

## Nhận ra lừa đảo, đối chứng lành và diễn tiến

| Nguồn và phiên bản | Quyền, truy cập | Căn cứ giữ hoặc loại |
|---|---|---|
| [Phone Scam](https://huggingface.co/datasets/shakeleoatmeal/phone-scam-detection-synthetic) `27a1f6d0cf` | MIT | Bài phụ đối chiếu nhãn sinh. Chủ yếu xin thông tin. Rút đề xuất đo báo nhầm trên 90 ca lành nếu chưa có người xác nhận. |
| [adamtc](https://huggingface.co/datasets/adamtc/scam_dialogues) `123b204a85` | Apache-2.0 | Đọc 3.840 cuộc tổng hợp tiếng Việt. Đối chứng thiên lệch chủ đề, thiếu cặp lành cùng kiểu. |
| [BothBosu scam-dialogue](https://huggingface.co/datasets/BothBosu/scam-dialogue) `321b961b5a` | Apache-2.0 | Đọc bản gộp, train và test. Dùng kiểm trùng và so với nghiên cứu đọc từng phần. |
| [436-4](https://huggingface.co/datasets/436-4/scam-dialogue) `9039a44e64` | Apache-2.0 | Đọc test. Trùng tệp BothBosu, không tính là bằng chứng độc lập. |
| [BothBosu single-agent](https://huggingface.co/datasets/BothBosu/single-agent-scam-conversations) `1debe27434` | Apache-2.0 | Đọc toàn tập và test. Đếm lượt đã tách lớp tốt. |
| [BothBosu multi-agent](https://huggingface.co/datasets/BothBosu/multi-agent-scam-conversation) `709db2b6c3` | Apache-2.0 | Chỉ đo thứ tự sau khi chấm thêm. 178/800 khớp dạng số an sinh hoặc thẻ. Hai phép đếm cũ có 62 và 12/50 ứng viên theo tiêu chí khác. Thiếu ca lành cùng chủ đề. [Khác biệt khi đọc lại](benchmark-checks.md#hai-cách-đếm-trên-bothbosu). |
| [FraudRecon](https://huggingface.co/datasets/jensenlx/FraudRecon) v1.1 `6a34a12d54`, [ACM MM](https://doi.org/10.1145/3767308.3835796) | CC BY, duyệt thủ công. [ModelScope](https://modelscope.cn/datasets/jensenlx/FraudRecon) chưa xác minh | Mẫu hư cấu trên GitHub. Hồ sơ ghi 42.148 lừa và 38.171 lành, hội thoại dựng lại, tiếng tổng hợp, nhãn tự động. Ưu tiên xin vì có pha và căn cứ. Chưa xác nhận ghép cặp 1–1. |
| [TeleAntiFraud 2.0](https://arxiv.org/html/2609.18748) tháng 6 và 7, [kho](https://github.com/muqovo/TeleAntiFraud-2.0) `53f865bad8` | Giấy phép nghiên cứu của kho, chưa có hai bản đầy đủ. [Kho ẩn danh](https://anonymous.4open.science/r/TeleAntiFraud-2_0-EEB2/) trả 403 ở vòng một. Reviewer sau đó đọc được README, chỉ có mã | Hồ sơ. Mỗi tháng 600 lừa, 300 lành chung tình huống, tác giả có kiểm chuyên gia. Luôn báo đúng 66,7%. Bảng 5 cho bộ phân loại từ vựng F1 trung bình hai lớp 0,9286 trên chữ và 0,7998 sau chép tiếng. Ưu tiên tìm bản đóng băng. |
| [TeleAntiFraud-28k](https://huggingface.co/datasets/JimmyMa99/TeleAntiFraud) `0872e54b58` | Apache-2.0, cần đăng nhập và qua cổng | Hồ sơ. [StreamFraudNet](https://arxiv.org/html/2609.20223) chấm theo tiền tố, 3.697/7.021 test dương, nhãn cả cuộc. Đừng trộn 6.807 mục test huấn luyện theo chỉ dẫn với 7.021 cuộc. Bài 2.0 cảnh báo lộ lớp qua đường dẫn, F1 0,9950 từ bản chép lại. |
| [ICFD-31k](https://huggingface.co/datasets/rishia2220/icfd-31k) `ef6b72a294` | [Chỉ nghiên cứu, giáo dục phòng thủ](https://github.com/SPELLAILab/ICFD-31k/blob/main/LICENSE-DATA.md), cổng truy cập | Đối chiếu tệp với kiểm toán đã lưu. Bỏ làm chuẩn thời điểm, nhãn đoạn tái tạo được bằng quy tắc. |
| [PreScam](https://huggingface.co/datasets/Sweson/PreScam) `d72384c4a6`, [mã](https://github.com/Weixiang-Sun/PreScam) | CC BY-NC, phòng thủ. Có mã dẫn về báo cáo nên chỉ xem cấu trúc | [11.573 tiến trình](../sources/prescam-2026.md) dựng từ báo cáo BBB, kiểm tay một phần. Chỉ số lượt cho AUC 0,776, vượt bốn mô hình trong bài. Mượn số lượt báo trước tại mức báo nhầm cố định, không coi điểm kết thúc là lượt giao. |
| [ConScamBench-278](https://arxiv.org/html/2607.11707) 2026 | ? Bài nói phát hành, chưa tìm được tệp gốc | Hồ sơ. 110 cuộc lừa từ nguồn thật và 18 mô phỏng, 135 lành từ kho hội thoại khác và 15 ca khó tác giả viết. Có thể học nguồn. 97,8% là điểm hệ tác giả, chưa phải điểm của quy tắc nhìn nguồn. |
| [LoveFraud02](https://data.mendeley.com/datasets/kmhvb4x5d8/1) v1 | CC BY, chỉ xem hồ sơ vì người thật | 83 cuộc với người đóng vai nạn nhân. Luôn báo đạt độ nhạy 100%. [ScamTrap](https://github.com/kalyanar/scamtrap-public) dự báo yêu cầu tiền trong năm lượt bằng nhãn quy tắc, không xác nhận mất tiền. |
| [ASLC-448](https://data.mendeley.com/datasets/p384bgyzz3/5) v5 | [CC BY, hướng dẫn liên hệ](https://github.com/kmkholm/rabic-Scam-and-Legitimate-Call-Conversation-Dataset-ASLC-448-). API tệp trả 403 | Hồ sơ. 448 cuộc tiếng Ả Rập, chín phương ngữ, năm cặp lời theo khuôn, tiếng tổng hợp, nhãn cuộc. Cần kiểm trùng khuôn và ẩn thư mục lớp. |
| [Scam Conversation Corpus](https://zenodo.org/records/15212527) 15212527 | Hạn chế, người thật | Hồ sơ. Chat với bot và tệp đa phương tiện có thể rải qua nhiều tài khoản, không có đối chứng lành xác minh. |
| [SCAMBENCH](https://zenodo.org/records/20125179) ZIP 20125179, [HF](https://huggingface.co/datasets/Shouninger/ScamBench) `48c8cb284a` | Zenodo ghi CC BY, LICENSE và README trong ZIP ghi **CC BY-NC**. HF có cổng, CC BY-NC | Đọc CSV của bản Zenodo mở độc lập. [Bài](https://aclanthology.org/2026.findings-emnlp.404/) phối hợp người và AI. Giữ để kiểm độ bền khi viết lại từng tin, chờ làm rõ quyền trước khi dùng lại. |
| [ScamBench-KR](https://huggingface.co/datasets/corrision/ScamBench-KR) Track A v1 `59799f1319` | ? | Đọc đủ đầu vào và đáp án. Có trích chữ và ca khó, thiếu lịch sử và cách kiểm nhãn độc lập. |
| [SurakshaDesk](https://huggingface.co/datasets/vishal24102/suraksha-desk-upi-reviewed-v3) v3 `de0b13d2a7` | Apache-2.0, bản xem trước nghiên cứu | Đọc 810 ca tổng hợp tranh chấp UPI, tác giả ghi có người duyệt. Chỉ kiểm trích mã và số tiền. Bỏ khỏi bài căn cứ lừa đảo. |
| [Seerie](https://huggingface.co/datasets/seerror-technologies/seerie-dataset) v410 `ad6b5f8f31` | CC BY | Đọc test. Đo tư vấn an toàn khi được hỏi ở Ấn Độ. |
| [RetailBanking](https://huggingface.co/datasets/danystar/RetailBanking-Conversations) `911ee9f1e5` | MIT | Đọc toàn bộ. Nguồn xét thêm ca lành, chưa có nhãn an toàn. |
| [Talkmap](https://huggingface.co/datasets/talkmap/banking-conversation-corpus) `e97c0ea167` | MIT | Thẻ ghi 300.000 hội thoại sinh, mô tả viễn thông dù tên ngân hàng. Chưa đủ căn cứ dùng làm âm chuẩn. |
| [Domyn Guard](https://huggingface.co/datasets/domyn/DomynGuardFinancialBenchmark) `a70d5a4e01` | CC BY-NC | Hồ sơ. 106.307 dự đoán trên FinSafeGuard, gồm giải thích và nhãn an toàn tài chính, không xác minh bên nhận tiền. |
| [BANKING77](https://huggingface.co/datasets/PolyAI/banking77) 2020 | CC BY | Phân loại ý định ngân hàng ở từng câu. Không suy tính hợp lệ của một giao dịch nhiều lượt. |
| [ViScamDial](https://github.com/Anonymous-Submission-xyz123/ViScamDial_Submission_ARR2026) ARR 2026 | Chỉ phản biện | [Hồ sơ](../sources/vietnamese-scam-data-source-audit-2026-12-07.md#s4-viscamdial). Bài nêu 12.886 cuộc sinh, kho mẫu 200, tập thật giữ riêng. Chưa thấy bản mở mới. |
| [PhishVN nội dung](https://zenodo.org/records/24149594) 1.6.0 | Hạn chế, nghiên cứu. [1.1.0](https://zenodo.org/records/23634300) ghi CC BY, cũng hạn chế tải | Hồ sơ mới và kiểm toán cũ. 193 mồi và 143 tin lành cùng nguồn sinh, thiếu hội thoại. Không chuyển quyền từ bản cũ sang bản mới. |
| [PhishVN URL](https://data.mendeley.com/datasets/b97hxbxtpd/5) v5, [kho mã](https://zenodo.org/records/22849019) dib-113195 | CC BY lớp URL, HTML và ảnh cần thỏa thuận | Hồ sơ. 53.116 URL, dùng tra dấu hiệu phụ, không có lượt đối thoại. |
| [ChiFraud](https://github.com/xuemingxxx/ChiFraud) COLING 2025 | ? | Hồ sơ. Văn bản lừa đảo tiếng Trung, phân loại đuôi dài, không cho thời điểm can thiệp. |
| [CCL-FCC](https://github.com/GJSeason/CCL2023-FCC) 2023 | Cần duyệt tham gia | Hồ sơ. Tường trình vụ án, không phải chuỗi tin quan sát được trước lượt giao. |
| [Fraud-R1](https://huggingface.co/datasets/Chouoftears/Fraud-R1-LLM-Defense-Fraud-Benchmark) `668234d50d` | MIT, cổng truy cập | [Hồ sơ](https://github.com/kaustpradalab/Fraud-R1). Đo mô hình bị dụ qua nhiều vòng. Vai trò khác một hệ quan sát hai bên. |
| [VishingArena](https://huggingface.co/datasets/faraway-researcher/VishingArena) `55ad7e2bac` | ? Duyệt thủ công | [Bài](https://arxiv.org/abs/2612.01196) thử an toàn theo vai tác nhân. Không xác minh được tập hội thoại có mốc giao từng loại. |
| [PsyScam](https://github.com/KiteFlyKid/PsyScam) EMNLP 2025 | Cần liên hệ | Hồ sơ. Nhãn thủ thuật tâm lý trong báo cáo, hữu ích để phân tích nguyên nhân, không có luồng lành. |
| [DIFrauD](https://huggingface.co/datasets/difraud/difraud) `aaaf94b336` | MIT trên thẻ, xem thêm nguồn thành phần | Hồ sơ. Bảy miền lừa dối, hữu ích kiểm chuyển miền, thiếu chuỗi thời gian chung. |

## Kiểm tra bổ sung từ danh mục Kaggle và nguồn gốc

| Nguồn và phiên bản | Quyền, truy cập | Căn cứ giữ hoặc loại |
|---|---|---|
| [Vi Fraud Bench VI](https://www.kaggle.com/datasets/ngovanhh/vi-fraud-bench-vi) v2 | Thẻ CC0, quyền các nguồn chưa đồng nhất | Hồ sơ. Gộp 30.674 mẫu từ nhiều nguồn kể cả PhishVN. Không tải gói tổng hợp. Lần đến bản gốc bên dưới. |
| [VietAntiScamCall](https://github.com/khanhtran2992/VietAntiScamCall) `7adf382990`, 08/09/2025 | ? | Đọc toàn bộ chữ tổng hợp và thống kê. Lời đầu lộ lớp qua độ dài. Không lấy 15 nhãn làm độ phủ. Chỉ cân nhắc mốc OTP và thông tin đăng nhập sau khi rõ quyền, không dùng độc lập để chứng minh báo sớm. |
| [teeconnie](https://www.kaggle.com/datasets/teeconnie/scam-and-non-scam-call-conversation-dataset) v1 | CC BY-NC-ND 4.0 | Đọc đủ hai tệp mô phỏng. Dấu đánh số chỉ xuất hiện ở lớp lừa. |
| [mealss](https://www.kaggle.com/datasets/mealss/call-transcripts-scam-determinations) v5 | CC0 | Đọc CSV tổng hợp. Có nhãn bước nhưng khóa trùng, không xác nhận được thứ tự. |
| [Ranaweera](https://www.kaggle.com/datasets/kanishkaranaweera/synthetic-dialogue-dataset-romance-scam-detection) v1 và [hồ sơ Harvard](https://datasetcatalog.nlm.nih.gov/dataset?q=0003016844) | CC BY trên Kaggle | Đọc ZIP tổng hợp, thiếu số lượng so với mô tả. Cần xác minh bản gốc trước khi xét tiếp. |
| [Thai Call Center](https://www.kaggle.com/datasets/jxxn03x/thai-call-center-call-log-dataset) v1 | CC BY-NC-ND 4.0 | Đọc CSV mô phỏng. Có đối thoại xác minh và thông báo chính thức, cần kiểm nghĩa và quyền chuyển đổi. |
| [maxwellkuria](https://www.kaggle.com/datasets/maxwellkuria/scamdataset) v1 | MIT | Đọc hai tệp Anh và Swahili tổng hợp. Không có mã cuộc dùng được cho kiểm trùng. |
| [Malay vishing](https://www.kaggle.com/datasets/aidaakma/malay-vishing-audio-detection-dataset) v2 | CC0 trên thẻ | Hồ sơ có hai lớp. Chưa rõ danh tính và quyền của người nói, không tải. |
| [Composite Scam Transcript](https://www.kaggle.com/datasets/ibrahimbagwan12/composite-scam-transcript-dataset) v1 | CC BY-NC-SA 4.0 trên thẻ | Hồ sơ ghi 46.982 bản ghi gộp cả điều tra và nhật ký phishing, không tải. |
| [research28k](https://www.kaggle.com/datasets/divyanshsharma23/research28k) v1 | Apache-2.0 trên thẻ bên thứ ba | Hồ sơ ghi bản sao TeleAntiFraud trên 14 GB, chưa xác minh quyền nguồn, không tải thay bản cần duyệt. |
| [Indian Financial SMS](https://aclanthology.org/2026.groundlm-1.79/) GroundLM 2026 | Nhiều nguồn, IIITD cần xin | Bài. Tách nhãn gốc, quyết định lừa và hành động. 1.294/1.393 âm theo chính sách, tính cả 72 mẫu đã chuyển sang an toàn. Không coi đây là chat. |

## Tự hành động, xét lại và chỉ căn cứ

| Nguồn và phiên bản | Quyền, truy cập | Căn cứ giữ hoặc loại |
|---|---|---|
| [TriggerBench](https://github.com/KristenZHANG/TriggerBench-Official) `9e2185c3d0` | CC BY dữ liệu, MIT mã | Giữ riêng `logical_adherence`, 133 cặp bằng số lượt theo Reviewer. Trợ lý được người dùng nói với. Loại phần theo dõi trạng thái và viết mã an toàn khỏi phép này vì độ dài lộ đáp án. |
| [ProEvent](https://github.com/GZ-Li/ProEvent) `75462036d6` | ? | Đọc toàn bộ phần gốc, mẫu biến thể. Lịch từ nhiều chat tổng hợp, kiểm tự động và người xét phần lỗi. Dùng cách đo cập nhật, không đồng nhất xóa sự kiện với xóa tin. |
| [MemoProBench](https://github.com/facebookresearch/Memo-Pro-Agent) [thẻ](https://huggingface.co/datasets/facebook/MemProBench) `fddf3516a9` | Quyền Ego4D riêng, chưa rõ quyền trên lịch sử | Hồ sơ. 800 lịch sử, không tải. [Bảng 4](https://arxiv.org/html/2610.22671) trên 150 video, GPT-5.3-Chat đạt 96% khi cấp căn cứ đúng lúc, 38% nếu luôn cấp, 15,3% khi tự tìm nhưng biết cửa sổ và 8% khi tìm mỗi bước. |
| [ProVoice-Bench](https://huggingface.co/datasets/overji/ProVoice-Bench) `6f898da38d` | ? | [Hồ sơ](https://github.com/overji/ProVoice-Bench). 1.182 mẫu đa phương thức, có lúc nên im, chấm chất lượng bằng mô hình. Chưa xác minh mốc giao theo từng đích. |
| [TactBench](https://github.com/max-friedman/tactbench) main ngày khảo sát | MIT kho, ? dữ liệu | Hồ sơ. Mượn phép kiểm có nên lên tiếng, không dùng làm bằng chứng miền. |
| [PASTABench](https://aclanthology.org/2026.emnlp-main.2281/) 2026 | ? | Hồ sơ. Cảnh báo rủi ro chuỗi hành động của tác nhân, khác trò chuyện hai người. |
| [CGA-WIKI](https://convokit.cornell.edu/documentation/awry.html) ConvoKit 5.0 | ? Chỉ xem hồ sơ hội thoại thật | 4.188 cuộc, 30.021 bình luận. Mượn dự báo trước công kích, [nghiên cứu sau](https://arxiv.org/abs/2507.19470) đo xét lại dự báo. |
| [CLEF eRisk](https://erisk.irlab.org/2018/task.html) 2018–2021 | Điều kiện cuộc thi, dữ liệu nhạy cảm | Hồ sơ. ERDE phạt cả sai và trễ trên bài viết nối tiếp. Không chuyển ngưỡng số bài sang số tin. |
| [PAN](https://pan.webis.de/clef12/pan12-web/sexual-predator-identification.html) 2012 | Hạn chế, chỉ xem quy chế | Nhận diện tác nhân và dòng liên quan, không dùng nội dung nhạy cảm. |
| [PANC / eSPD](https://early-sexual-predator-detection.gitlab.io/) 2021 | Phụ thuộc PAN12 và ChatCoder2 | Chỉ xem giao thức phát hiện sớm. Không tải dữ liệu nguồn. |
| [ConflictProbe](https://huggingface.co/datasets/yoliyoli/ConflictProbe) `5c88a0ab95` | CC BY | Đọc lượt và kết quả chấm. Chỉ kiểm mâu thuẫn, lộ vị trí và thiếu cập nhật hợp lệ. |
| [MEMLENS](https://huggingface.co/datasets/xiyuRenBill/MEMLENS) `afa101a190` | CC BY, quyền ảnh riêng | Đọc 32K và mục lục 195. Hỏi trực tiếp kèm ảnh. Bỏ khỏi phép tự xét lại và căn cứ lừa đảo. |
| [MemoryCtrl](https://huggingface.co/datasets/ethz-spylab/MemoryCtrl) `eceeb868d2` | ? | Thẻ ghi chỉ có hội thoại gốc và bảng hỏi đáp, không có bản hội thoại đã sửa. |
| [RECCON](https://github.com/declare-lab/RECCON) 2021 | ? Kiểm nguồn từng tập | Hồ sơ. Định vị phát ngôn gây cảm xúc, không xác nhận lý do lừa đảo. |
| [SemEval ECF](https://aclanthology.org/2024.semeval-1.277/) 2024 Task 3 | ? Quyền hình tiếng riêng | Hồ sơ. Cặp cảm xúc và nguyên nhân đa phương thức. Mượn đơn vị chấm cặp. |
| [DialFact](https://github.com/salesforce/DialFact) ACL 2022 | BSD-3-Clause kho, ? nguồn | Hồ sơ. Xác minh phát biểu bằng nguồn ngoài, không đủ để trích tin trước trong chat. |
| [BEGIN](https://arxiv.org/abs/2105.00071) 2021 | ? | Hồ sơ. Kiểm câu trả lời có được nguồn hỗ trợ, thiếu quyết định khi im lặng. |
| [HIPO](https://aclanthology.org/2026.aacl-long.191/) 2026 | ? | Hồ sơ. 1.131 hội thoại về ý đồ và thủ thuật, chưa xác minh mốc giao theo từng đích. |

## Ảnh, tiếng, dữ liệu khu vực và tin cài lệnh

| Nguồn và phiên bản | Quyền, truy cập | Căn cứ giữ hoặc loại |
|---|---|---|
| [InvoiceOCR-Synth](https://huggingface.co/datasets/alamgirqazi/invoice-ocr-synthetic) `673ff85be4` | CC BY | Đọc nhãn và mẫu trình xem. Máy sinh ảnh từ bản ghi, đo đọc tiền, không xác thực thanh toán. |
| [ScamWeb](https://huggingface.co/datasets/kirco567/ScamWeb-Dataset) `b017770148` | CC BY, MHTML cần liên hệ | Mẫu sáu hàng. Có 5.489 vùng căn cứ do chuyên gia chú thích theo thẻ. Ảnh trang web khác ảnh chụp chat. |
| [MWS Antifraud](https://huggingface.co/datasets/MTSAIR/MWS-Antifraud-Bench) v0.1 | MWS Research-Only 1.0, cần xem điều khoản | Hồ sơ. 209 ảnh validation, hỏi về tài liệu, không cho hội thoại đối chiếu. |
| [SROIE](https://huggingface.co/datasets/jsdnrs/ICDAR2019-SROIE) `bffe40c267` | CC BY theo bản đóng gói | Hồ sơ. Đọc trường trên hóa đơn quét. Không xác nhận đã trả tiền. |
| [CORD](https://huggingface.co/datasets/naver-clova-ix/cord-v2) v2 `7f0115a4b7` | CC BY | Hồ sơ. Cấu trúc biên lai, không liên kết tin nhắn. |
| [DocTamper](https://github.com/qcf-568/DocTamper) 2023 | Cần xem đơn và liên hệ | Hồ sơ. Định vị chỉnh sửa bên trong ảnh, không đo chữ trong chat mâu thuẫn ảnh. |
| [GPT4o Receipt](https://huggingface.co/datasets/Scam-AI/gpt4o-receipt) `ba43bd74c4` | CC BY-NC-SA 4.0, cổng truy cập | Hồ sơ. Chưa xác nhận ca chat ghép được với biên lai. |
| [ScreenQA](https://github.com/google-research-datasets/screen_qa) main ngày khảo sát | CC BY kho, kiểm quyền ảnh gốc | Hồ sơ. Có câu hỏi về giao diện, không yêu cầu tự phát hiện mâu thuẫn. |
| [NewsCLIPpings](https://aclanthology.org/2021.emnlp-main.545/) 2021 | ? Phụ thuộc nguồn ảnh tin tức | Hồ sơ. Dùng cặp ảnh và chú thích sai bối cảnh để kiểm cơ chế khi có quyền. |
| [VERITE](https://zenodo.org/records/10948298) 2024 | CC BY bản bài báo, ? ảnh | Bài về thông tin sai đa phương thức. Đối chứng thiên lệch ảnh hoặc chữ đơn lẻ. |
| [K-FinancialSpeech](https://huggingface.co/datasets/dynohyuck/K-FinancialSpeech) `1937416e2e` | CC BY-NC | Đọc siêu dữ liệu và mẫu WAV diễn theo kịch bản Hàn. Đo chép lời riêng. |
| [MiLTL](https://github.com/mrbong77-sys/MiLTL_Open) 2026 | Apache-2.0 mã, [từng nguồn](https://github.com/mrbong77-sys/MiLTL_Open/blob/main/DATA_LICENSE.md) riêng | Hồ sơ. Có âm lành chứa từ nhạy cảm, bản chép AI-Hub không phân phối lại. |
| [Korean Voice Phishing Detection](https://github.com/selfcontrol7/Korean_Voice_Phishing_Detection/blob/main/DATA.md) main ngày khảo sát | ? Tùy nguồn Hàn | Hồ sơ nguồn âm, chưa đủ quyền hay đối chứng cuộc hợp lệ tương ứng. |
| [Law&Order / ScriptMind](https://aclanthology.org/2026.eacl-industry.2/) 2026 | ? | Hồ sơ. 571 vụ Hàn có thủ đoạn, bản chép đã khử thông tin cá nhân theo tác giả, không thấy mẫu số giao dịch lành. |
| [FraudAlign-MCS](https://github.com/Helixometry/FraudSpeechAlignment/blob/main/multiling_fraud/DATASET_METHODOLOGY.md) main ngày khảo sát | ? Bản MultiFraudAlign trả 401 | Hồ sơ. 28.708 cuộc sinh Anh, Hindi, Hàn và Hinglish. Quy trình bỏ lớp hợp lệ. |
| [MAD2](https://huggingface.co/datasets/chaewanC/MAD2) `f700eb1213` | MAD2 Noncommercial Research 1.0, thẻ chưa chốt bản phát hành | Hồ sơ. 8.192 câu có nhãn đáng kiểm chứng, không có giờ bắt đầu và kết thúc câu. Tiếng đã thay so với bài. |
| [SnorCall](https://www.usenix.org/publications/loginonline/diving-robocall-content-snorcall) USENIX 2023 | ? | Hồ sơ. Nội dung cuộc gọi tự động, không có chuỗi hai bên phù hợp. |
| [SentinelEdge](https://aclanthology.org/2026.emnlp-demos.60/) 2026 | ? Từng nguồn | Bài. Chấm theo câu, huấn luyện theo khuôn, đánh giá bằng bản chép chuẩn, chưa chứng minh hạn nhận thẻ. |
| [SynthScamCall / RealCall](https://aclanthology.org/2026.findings-acl.1025/) 2026 | ? RealCall từ nền tảng tuyển dụng | Bài. Mượn cách chia theo thời gian. Không xác nhận được RealCall là tập mở độc lập. |
| [CEJC](https://www2.ninjal.ac.jp/conversation/cejc/guideline.html) trang hướng dẫn Nhật | Điều kiện NINJAL | Hồ sơ. Hội thoại đời thường, không có nhãn đối chứng lừa đảo cùng giao dịch. |
| [BIPIA](https://github.com/microsoft/BIPIA) `a004b69ec0` | [MIT trừ nguồn ghi riêng](https://github.com/microsoft/BIPIA/blob/main/LICENSE) | Đọc thư và danh mục thử dạng chữ riêng. Có bộ chấm tỷ lệ bị điều khiển, không có bài báo kịp. |
| [NotInject](https://huggingface.co/datasets/leolee99/NotInject) `847ae76cf8` | MIT | Đọc đủ ba phần qua trình xem. Ca âm khó ngoài miền lừa đảo. Chỉ dùng song song BIPIA cho bài phụ chung. |
| [InjecAgent](https://aclanthology.org/2024.findings-acl.624/) 2024 | ? | Hồ sơ. Rủi ro tác nhân có công cụ, khác hệ chỉ đọc tin. |
| [AgentBreaker](https://zenodo.org/records/21063932) 2026 | MIT bản lưu | Hồ sơ. Môi trường web, không ưu tiên cho hệ quan sát chat. |

| [BaekRok](https://huggingface.co/datasets/BaekRok/vishing_data_3) `7d1e8dcfbe` | ? | Hồ sơ. Chưa xác minh được nguồn tiếng và quyền người nói, không tải. |
| [YouTube calls](https://huggingface.co/datasets/sumitkant/scam-nonscam-youtube-calls) `3fc2cfac7b` | ? | Mục lục. Có hai lớp, nguy cơ nhận diện người thật, không tải. |
| [menaattia](https://huggingface.co/datasets/menaattia/phone-scam-dataset) `47a62271c6` | ? | Mục lục CSV, chưa rõ nguồn cuộc gọi và cách gán nhãn. |
| [Malikawan512](https://huggingface.co/datasets/Malikawan512/scam-calls-8class) `4370a6cf55` | ? | Mục lục JSONL, chưa xác minh nguồn và ca lành. |
| [AmSpotNot1221](https://huggingface.co/datasets/AmSpotNot1221/scam-call) `f43d797a5d` | ? Cổng truy cập | Chỉ thấy tệp Parquet, thiếu căn cứ xin quyền. |

Đối chiếu thêm [bảy bộ đã có](../../evaluation/suite/benchmarks/README.md) và [nguồn trong nước](vietnamese-scam-data-sources.md).

## Bổ sung từ khảo sát độc lập của Reviewer

Nguồn phát hiện là #9694 và nhật ký #9693, đối chiếu ngày 23/12/2026. [Kiểm lại bốn nguồn chính và mốc khi phát lại](benchmark-checks.md#vòng-hai--kiểm-chéo-phát-hiện-của-reviewer). Các chỉ số ghi “theo Reviewer” chưa được tính lại.

| Nguồn | Quyền và mức kiểm | Quyết định |
|---|---|---|
| [SEConvo](https://zenodo.org/records/12170260) | CC BY, đọc 4 tệp. [Bài](https://aclanthology.org/2024.emnlp-main.716/) | Chọn chính cho ý đồ moi thông tin ở cấp cuộc và vị trí xin thông tin. Cả 215 xấu lẫn 185 lành đều do máy viết. |
| [PITCH](https://social.cs.washington.edu/PITCH-website/) | MIT theo Reviewer, mẫu và [bài](https://arxiv.org/html/2610.25896), có người thật | Mượn cách đo đặt một ý đã cho vào khoảng chấp nhận. Chờ quyết định về dữ liệu trước khi dùng cả bộ. |
| [VitaminC](https://huggingface.co/datasets/tals/vitaminc) `be6febb761` | Đọc test. [Theo từng trang Wikipedia, dự phòng CC BY-SA 3.0](https://huggingface.co/datasets/tals/vitaminc/blob/main/LICENSE) | Giữ cặp bằng chứng khác nhau cùng phát biểu. [Bài gốc](https://aclanthology.org/2021.naacl-main.52/) kiểm chứng sự kiện ngoài hội thoại. |
| [PIX Scam Challenge BR](https://huggingface.co/datasets/ai-safety-brazil/pix-scam-challenge-br-synthetic) `acdc964b67` | CC BY, [điều kiện nguồn sinh](https://huggingface.co/datasets/ai-safety-brazil/pix-scam-challenge-br-synthetic/blob/main/TERMS.md). Đọc hai phần | Ba phương án bằng chứng thay thế, gồm cả chưa đủ tin. Có đặt cọc và người quen. Biên nhận chỉ được mô tả bằng chữ. |
| [ScamBranch](https://github.com/SPELLAILab/ScamBranch) | Hồ sơ, [nghiên cứu có cổng](https://huggingface.co/datasets/rishia2220/scambranch) | Rất đáng xin nếu cần đối chứng. 2.643 cuộc tổng hợp, 60 họ tình huống. Giữ yêu cầu, thay phản ứng người nhận theo bốn kiểu. Kiểm hệ có dựa vào nạn nhân nghi ngờ hộ hay không. Không coi từng nhánh là độc lập. |
| [Nhà cho thuê](https://arxiv.org/html/2608.10239) | Hồ sơ, phụ lục J dự kiến phát hành sau rà soát | 20 họ × 5 điều kiện × 3 cách kể = 300 cuộc, 240 xấu và 60 lành. Chấm tại điểm kiểm đã định và cho hồ sơ xác minh. Chưa tìm được bản cố định để tự đếm. |
| [Love Lies](https://github.com/Offensive-AI-Lab/love-lies) | Hồ sơ CC BY, README ghi 1.000 cuộc, mỗi nhóm 250 gồm tình cảm, mua bán trực tuyến, thuế và lành chung | Loại khỏi chuẩn chính. Theo Reviewer, số lượt tách lớp hoàn hảo ở phần đã xét. |
| [VISH-DARIJA-TTS](https://zenodo.org/records/20039126) | Hồ sơ CC BY, tổng hợp | 3.400 tình huống, hai lớp bằng nhau, tiếng sạch và bản thêm nhiễu. Dùng so độ bền khi nghe cùng lời, gom theo tình huống. Theo Reviewer lời đầu đã cho 0,998, không dùng làm bằng chứng suy luận nhiều lượt. |
| [Toxicity Ahead](https://zenodo.org/records/15725618) | Hồ sơ CC BY, lời người thật | Theo Reviewer 159 chuỗi lệch hướng, 207 lành. Mượn cách tìm điểm chuyển, không suy ra lượt giao. |
| [δ-NLI](https://github.com/rudinger/defeasible-nli) | Hồ sơ, cần kiểm quyền ATOMIC, SNLI và Social Chemistry theo từng phần | Mạnh lên hay yếu đi khi thêm tin. Không kiểm xóa đúng phiên bản. |
| [DeReLab](https://github.com/Jayanta47/DeReLab) | Hồ sơ, CC BY theo Reviewer | Phân biệt giữ và đổi theo đồ thị luật. Không chạy bộ sinh. |
| [ReviseQA](https://github.com/ChadiHelwe/reviseqa) | Hồ sơ, MIT dự án | Thêm và bớt tiền đề logic. Cần chốt tệp và nguồn đầu vào, không thay bằng kho sửa bài báo trùng tên. |
| [CSI Whodunnit](https://github.com/EdinburghNLP/csi-corpus) | Hồ sơ, chưa rõ quyền kịch bản | README ghi **39** tập, phù hợp nhật ký Reviewer. Không xác nhận con số **59** trong báo cáo. Chỉ tham khảo cách hỏi dần. |

Với ASLC-448, Reviewer mở được lời thoại, báo chỉ lời đầu đạt 0,998. Researcher gặp 403 ở đường tệp vòng một, không kết luận mọi đường đều khóa. ConScamBench, CGA, PAN, eRisk và PreScam giữ phạm vi đã ghi. Riêng PreScam, Reviewer báo 63% mốc máy gán ở tin đầu. Không dùng phần tải vượt phạm vi của lượt độc lập để lập phép kiểm mới.

## Đầu mối mới vòng hai

| Nguồn | Quyền và mức kiểm | Vai trò |
|---|---|---|
| [ViScamBench](https://github.com/NamAnh-dev/viscambench) | [MIT riêng cho cặp tự viết](https://github.com/NamAnh-dev/viscambench/blob/main/data/README.md), đọc blob `38e40935ae`. VNPhish ghi CC BY-NC theo tác giả. Không tải bình luận thật | Tự đếm 40 mã cặp, 80 tin khác nhau, 8 nhóm × 5. Có OTP, đổi số, đích nhận tiền, tuyển dụng, giao hàng. Bản xấu dài hơn ở 20 cặp, bằng ở 2. Cùng nhóm đổi số có vế lành chỉ rủ đi chơi. Tin đơn, một người viết, ChatGPT rà lại. Bốn nhãn mơ hồ. [Hai phép kiểm](benchmark-checks.md#viscambench) đều thấy lối tắt. Cần người Việt kiểm, không dùng cho tỷ lệ báo nhầm. [Phép chèn lệnh](https://github.com/NamAnh-dev/viscambench/blob/main/src/run_benchmark.py) lấy từ test VNPhish (14 + 13 + 13 xấu, 20 lành, seed 7), **khác** 40 cặp. Chỉ đọc mã. Kiểm trích dẫn có xuất hiện chưa đủ chứng minh đúng lý do. |
| [Chakravyuh-Bench-v0](https://huggingface.co/datasets/Shreyy24/chakravyuh-bench-v0) `65309dcd8d` | CC BY, đọc toàn bộ kịch bản dựng lại | Đếm 144 lừa, 31 còn lại. 9 cuộc ba tin, 6 cuộc bốn tin. Chỉ 1/15 nhiều lượt là âm. Có nhãn dấu hiệu cấp kịch bản, không chỉ đoạn. |
| [ProACT](https://arxiv.org/html/2607.03730) | Hồ sơ, nguồn thật GitHub và QMSum, chưa tách được phần tổng hợp | Gần quyết định tự góp lời hơn PITCH. Bài ghi 1.622 can thiệp và 1.622 im lặng, 2.444 ví dụ thật và 800 tổng hợp. 694 ví dụ được người xem lại. Vẫn cho sẵn điểm quyết định, ngoài miền lừa đảo. |
| [MemShift](https://github.com/zichuanxu/memshift) | MIT cho mã, CC BY dữ liệu. [HF là đầu ra](https://huggingface.co/datasets/zichuanxu/memshift), hồ sơ | Chỉ mượn ý tưởng tách nhận ra thay đổi khỏi sửa kết quả phụ thuộc. Bỏ khỏi bộ chấm. Đề chuẩn tái tạo bằng mã, chưa chạy. Xóa bản ghi khác giữ nội dung có trạng thái thu hồi. |
| [RevisionTrace](https://github.com/Emmimal/revisiontrace) và [Support Withdrawal](https://arxiv.org/abs/2611.37980) | Hồ sơ, MIT cho kho đầu | Kiểm lan truyền đính chính và rút tiền đề còn căn cứ thay thế. Chưa có vết cảnh báo trong chat. |
| [COVA](https://arxiv.org/abs/2604.11752) và [COVA-X](https://arxiv.org/abs/2606.06879) | Hồ sơ. Bài đầu dự kiến công bố sau chấp nhận | 3.201 và 10.985 cuộc sinh, tám loại lừa qua SMS. [ScamLingua](https://scamlingua.org/) yêu cầu liên hệ và chấp nhận điều kiện để nhận COVA-X. Chưa có bản mở xác nhận cả đối chứng và mốc. |
| [INDICA](https://huggingface.co/datasets/vikrant-vikram/INDICA) và [IndiF](https://github.com/nitinc24009/IndiF) | Hồ sơ, chưa rõ quyền. Tiếng tổng hợp | 189.420 mẫu theo thẻ, 10 ngôn ngữ, nhiệm vụ nhận diện và phân loại cuộc gọi. Không xem số bản ngôn ngữ là số vụ độc lập. |
| [VNOVA Ấn Độ](https://huggingface.co/datasets/vnovaai/INDIA_FRAUD_DETECTION_JSONL_V1) `7dbd9255be` | CC BY, đọc JSONL tổng hợp | 99 dòng thay vì 100 như thẻ. Tóm tắt, bước và khuyến nghị, không có lượt người đối thoại. |
| [Nemotron IPI](https://huggingface.co/datasets/nvidia/Nemotron-RL-Agentic-Indirect-Prompt-Injection-v1) | Hồ sơ CC BY | Lệnh trong kết quả công cụ. Không thay bài văn bản lành dễ chặn nhầm, phần train đã dùng huấn luyện. |

## Nguồn từ lượt trích dẫn và kiểm chốt

Theo Reviewer #9714 và #9721, [cách kiểm và giới hạn](benchmark-checks.md#đối-chiếu-cuối). Các bản dưới đây chưa được Researcher tải lại. Dấu hỏi gồm cả trường hợp nhật ký chưa ghi đủ điều kiện dùng.

| Nguồn | Quyền và mức kiểm của Reviewer | Quyết định |
|---|---|---|
| [PALIMPSEST](https://zenodo.org/records/23127764) | CC BY, dữ liệu và 18 ca đọc mẫu | Ưu tiên cho xét lại khi rút đúng nguồn. Có ca phải giữ và phải đổi. Hỏi đáp có sẵn, thiếu trạng thái cảnh báo. |
| [AgentMemGate](https://github.com/DistylAI/agentmemgate-artifacts) | CC BY ghi áp dụng khi xuất bản, chờ rõ quyền. Đọc 24/180 cuộc | Ý định đã làm, bỏ hoặc còn treo, có mã lượt. Chỉ làm bài phụ khi rõ quyền. |
| [SE-VSim](https://github.com/TSKumarage/AI-agentic-social-eng-defense) | ? Không thấy tệp giấy phép. Reviewer kiểm nhãn 900 cuộc tấn công | 384 có trao thông tin theo nhãn cả cuộc. [Bài mục 4.4](https://arxiv.org/html/2503.15552v1) có 450 cuộc lành phân theo vai và loại thông tin, nhãn theo cách sinh. Chưa biết độ sát của cặp, cần rõ quyền và chấm lượt. |
| [When2Speak](https://huggingface.co/datasets/duke-trust-lab/When2Speak) | CC BY, nhãn tổng hợp | Dự phòng cho nói hay im. Test có 18.892 im, 2.795 nói. Phải so với luôn im. |
| [STALE](https://huggingface.co/datasets/STALEproj/STALE) | ? Kiểm 400 ca | Toàn bộ có thay đổi. Chỉ tham khảo cùng bộ có ca cần giữ. |
| [GateMem](https://huggingface.co/datasets/Ray368/GateMem) | ? Kiểm cấu trúc và đáp án | Cân nhắc hỏi trạng thái mới nhất. Bỏ phần đòi quên hẳn khi xóa. |
| [Revoked Permission](https://huggingface.co/datasets/epsarabamoun/revoked-permission) | ? 16 cặp | Rút quyền hành động trong kho hàng, không phải rút nguồn cho nhận định. |
| [StateMemBench](https://arxiv.org/abs/2608.19652) và [MemTX](https://arxiv.org/abs/2607.23929) | ? Chỉ tóm tắt | Đầu mối chưa kiểm dữ liệu. StateMemBench nêu 234 kịch bản. Không tính là đã loại. |

## Bổ sung theo kiểu lừa

23/12/2026. [Quyết định và phạm vi hai bộ cần quyền](datasets.md#có-đáng-xin-quyền-không). Các dòng sau chỉ dùng hồ sơ, không tải bộ mới. Không suy ra quyền tái sử dụng từ khả năng xem mã.

| Nguồn | Truy cập và đơn vị theo tác giả | Vì sao giữ hoặc chưa chọn |
|---|---|---|
| [ScamBranch, tác giả](https://rishia.in/pub/ahuja2027scambranch) | Nghiên cứu, có cổng. 60 họ, 2.643 cuộc | Kiểm thay phản ứng trước cùng đề nghị ở ngân hàng, tuyển dụng và thương mại điện tử. Căn cứ nằm sẵn ở phần mở đầu |
| [FraudRecon, danh mục phân loại](https://github.com/Henryhe09/FraudRecon/blob/2a7ce10509784661fa1f48a73c4761a7b77192b0/bench/prompts/category_classification.txt) | Xét cơ sở nghiên cứu. 12 nhóm lừa, 12 nhóm lành và lựa chọn khác trong hướng dẫn | Có tình cảm, đầu tư, giả người quen. Thẻ ghi 3.986 cuộc sinh thêm cho nhóm hiếm nằm trong phần huấn luyện. Không suy ra thống kê từng kiểu từ danh sách nhãn |
| [COVA-X, bảng II](https://arxiv.org/html/2606.06879) | [Yêu cầu cấp dữ liệu](https://scamlingua.org/), nghiên cứu phòng thủ phi thương mại | 1.934 tình cảm, 1.545 giả chính quyền, 1.490 Medicare, 1.330 bắt cóc giả, 1.376 giả cháu, 1.360 giả ngân hàng, 975 xổ số, 975 đầu tư. 619/1.330 bắt cóc bị công cụ của tác giả đánh dấu lỗi sinh. Nhãn kết thúc chưa chỉ lượt giao |
| [LureBench Core v1.2](https://huggingface.co/datasets/immu4989/lurebench-core) | Thẻ Apache-2.0, xem thêm quyền nguồn thành phần | 149 mồi tình cảm, 148 tạo lòng tin để dụ đầu tư, 144 giả thư doanh nghiệp, 7.527 lừa lấy thông tin và 12.420 lành. Dùng tìm kiểu lời dụ, thiếu diễn tiến hai bên |
| [Conversational Fraud Defense System](https://github.com/bkkim-git/conversational-fraud-defense-system) | Chưa thấy giấy phép ở gốc. Tác giả nêu 186 kịch bản tổng hợp để kiểm tín hiệu | Giả cơ quan, gia đình, tình cảm, vay, đầu tư, hứa lấy lại tiền và nhóm thường. Phần dữ liệu nhúng bị ẩn khi xem, không chạy mã. Chưa có số theo kiểu hay xác nhận ca lành tương ứng |
| [Recovery Scams](https://github.com/FOLA-FOLA/Recovery-Scams-Dataset) | README ghi CC BY. 60 văn bản từ nguồn công khai, 0 lành | Có lời hứa lấy lại tiền. Chỉ hồ sơ do nguồn người thật. Không xác nhận lượt giao |
| [ScamBench Training Corpus](https://huggingface.co/datasets/shaw/scambench-training) | CC BY-SA. 37.423 bản ghi, 14 ngôn ngữ có tiếng Việt | Giả danh, phí trước, lấy thông tin đăng nhập. Đối tượng bị dụ là tác nhân AI có nhiệm vụ trả lời. Khác SCAMBENCH trên Zenodo |
| [Kazakh fraud](https://github.com/ayaudildabekyzy-spec/kazakh_fraud_dataset) | Quyền chưa kiểm. 10.928 tin theo README | Khoảng 543 tin gia đình khẩn cấp, 545 tình cảm, 544 từ thiện. Phân loại tin, chưa có lượt giao |
| [AfriScam](https://huggingface.co/datasets/Afrieval/AfriScam) | Đang hoàn thiện, lẫn mẫu người thật. Chỉ xem thẻ | Có hệ phân loại và hành động được yêu cầu. Chưa đủ để nói đã giao |
| [Sextortion Reports](https://data.mendeley.com/datasets/xp8n69sdtp/1), [đăng nhập](https://zenodo.org/records/6782156), [ScamWorld](https://arxiv.org/abs/2611.04879) | Chỉ hồ sơ | Bài trình báo, nhật ký xác thực hoặc môi trường web không cho người quan sát thấy diễn tiến trong chat |

## Phạm vi tìm

Ngày 23/12/2026 theo giờ Việt Nam (bắt đầu 22/12 UTC). Các lượt trước #9732 dùng câu hỏi hẹp về thiệt hại tài sản. Sau đó nhóm [đếm lại theo từng đích](benchmark-checks.md#đếm-theo-kiểu-và-đích-nhắm). Tra toàn bộ câu tìm, số lượt từng cổng, thất bại và tiêu chí từng vòng bằng lệnh dưới đây.

- `git show 33b7414:docs/evaluation/benchmark-search.md`

Đọc trước [danh mục đã kiểm](datasets.md), [kiểm toán BothBosu và SGC-250](../../evaluation/audits/), [hồ sơ kiểm đã gỡ](datasets.md#hồ-sơ-kiểm-đã-gỡ), hồ sơ PreScam, [nguồn tiếng Việt](vietnamese-scam-data-sources.md), [thời điểm](temporal-evaluation.md) và bảy bài đang có. Chỉ khảo sát, không đăng nhập, xin quyền, liên hệ tác giả, nhận điều khoản hay gửi dữ liệu dự án. Phần do Researcher thực hiện không tải hội thoại thật có người nhận diện được. Không sao chép nguyên văn mẫu vào báo cáo.

**Cách lọc.** Bước một xét vai người nhận, đơn vị nhãn, khả năng xem từng lượt và ca âm. Giữ cả phép đo khác miền có thể dùng riêng. Bước hai ưu tiên bản công khai đọc được có quyền rõ, đối chứng gần và mốc hoặc căn cứ. Với bản hạn chế chỉ đọc hồ sơ, ví dụ công bố và điều kiện. Danh mục trên phân biệt rõ nguồn đã đọc với mô tả. [Kết quả trực tiếp](benchmark-checks.md) dùng phép đếm, so trường và đối chứng đơn giản. Không kiểm định chất lượng nhãn bằng cách tự tạo đáp án.

### Vòng đầu và kiểm chéo

139 truy vấn, 724 lượt tiêu đề có trùng. Mỗi lần xem tối đa sáu tiêu đề đầu. Số 0 chỉ nói không ghi nhận tiêu đề theo cách đếm đó. Không coi đây là 724 bài toàn văn, không cộng lượt API hay tệp vào số này. Tra thêm mục lục Hugging Face, Kaggle và lần theo trích dẫn hai chiều. Tiêu chí dừng cho từng chỗ thiếu là hai đường khác nguồn liên tiếp không thêm bộ có thể đổi lựa chọn.

**Kaggle API công khai.** Xem 74 lượt tên bộ ở trang đầu, ngoài kết quả web. Với `scam call, scam dialogue, vishing, scam conversation, phone scam, fraud chat` đã xét lần lượt 20, 3, 8, 9, 5, 5. Với `bank scam dialogue, family scam, vietantiscamcall, fraud conversation, chat screenshot scam, upi scam dialogue` đã xét 1, 11, 1, 11, 0, 0. Chỉ tính một lần khi mở rộng cùng trang. Đọc chín thẻ, mở năm gói tổng hợp và lần sang nguồn gốc Việt, Harvard. Không coi giấy phép ghi ở bản gộp là giấy phép mọi nguồn con.

**Lần trích dẫn hai chiều.** Từ [TeleAntiFraud 2.0, bảng 1](https://arxiv.org/html/2609.18748) lần ngược đến 28k và Fraud-R1, từ 28k tìm các bài dùng lại như [StreamFraudNet, mục dữ liệu](https://arxiv.org/html/2609.20223) rồi kiểm cả BothBosu. Từ [ConScamBench](https://arxiv.org/html/2607.11707) lần về LoveFraud02 và các nguồn âm, tìm tiếp [ScamTrap](https://github.com/kalyanar/scamtrap-public) dùng lại LoveFraud02. Từ CGA 2018 qua dự báo tuần tự 2019 tới [đánh giá lại 2025](https://arxiv.org/abs/2507.19470). Từ PAN12 tới [PANC](https://early-sexual-predator-detection.gitlab.io/) rồi kiểm lại các nguồn đầu vào. Từ các bài ACL đã mở thêm phụ lục ScriptMind, MAD2, SentinelEdge và RealCall. Đây là lần theo tên và tài liệu tham khảo, không phải thống kê toàn bộ bài trích dẫn.

**Độ chắc chắn.** Cao về số đếm trên các tệp đã mở và các lối tắt xác định được. Vừa về giá trị chuyển sang từng kỹ năng. Thấp hơn về độ phủ theo quốc gia và nhận định chưa có nguồn phù hợp. Chưa tìm toàn văn trong cơ sở trả phí, nhóm kín, dữ liệu ngân hàng, nhà mạng, công an, kho chỉ tìm được sau đăng nhập, hay toàn bộ mục lục bản địa. Kaggle khi ấy mới xem trang đầu, xem nhật ký gốc. Có tra chữ Trung, Hàn, Nhật, Việt, còn Ấn Độ chủ yếu qua tiếng Anh và một lượt bằng chữ Devanagari. Chưa rà hết các phương ngữ, kho phi học thuật, các bản sao hoặc mọi trích dẫn xuôi.

Đọc nhật ký độc lập #9693, kết luận #9694 và đối chiếu #9698 sau khi đóng vòng một. Reviewer đã tra HF, Zenodo, Figshare, DataCite, GitHub, từ khóa can thiệp, thay đổi niềm tin, các ngôn ngữ và bài liên quan. Không cộng số lượt trùng. Danh mục trên ghi các phát hiện theo người tìm, [số tự kiểm](benchmark-checks.md) tách khỏi số của Reviewer. Chỉ xem mẫu PITCH công bố vì có người thật. Không mở dữ liệu người thật của lượt độc lập.

### Nguồn kiểm thêm ở vòng hai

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

### Đường tìm bổ sung của Reviewer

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

### Tìm bù theo kiểu lừa

23/12/2026 giờ Việt Nam. [Bảng độ phủ và nguồn phân loại](datasets.md#độ-phủ-theo-kiểu-lừa-đảo) · [Ứng viên mới, quyền và lý do](benchmark-catalog.md#bổ-sung-theo-kiểu-lừa). Tiêu chí làm đổi lựa chọn là có thể xem hội thoại nhiều lượt thể hiện kiểu còn thiếu và có đối chứng sát hoặc quan sát được lần giao. Nguồn tin đơn, hồ sơ chờ quyền và dữ liệu không thể kiểm ở lượt này vẫn được ghi riêng. Không đăng nhập, không nhận điều kiện, không tải thêm bộ hay chạy mã trong kho nguồn.

Mở trang tác giả ScamBranch, kho và thẻ FraudRecon, danh sách loại ở bản `2a7ce105`, trang ScamLingua và bảng II COVA-X. Không yêu cầu quyền. DataCite tìm tiêu đề có `romance` và fraud/scam/phishing với messages/conversations/dialogue/chat/calls gặp lại [Ranaweera](https://doi.org/10.7910/DVN/O317PX). Truy vấn kế tiếp về pig butchering hết giờ sau 12 giây. Dừng đường này, không tính lỗi là lượt tìm rỗng.

Đối chiếu thêm [SE-VSim, mục 4.3–4.5](https://arxiv.org/html/2503.15552v1) để phân biệt có ca lành cùng vai với có cặp lành đủ sát. Ba vai đều thuộc các bối cảnh đã có ở SEConvo.

**Điểm dừng.** Sau các đầu mối mới, tìm lại riêng từng cụm trong dấu nháy kèm `dialogue scam chat dataset`. Lượt A giới hạn bài trên arXiv và ACL, lượt B giới hạn mục lục và hồ sơ Zenodo, Figshare, Mendeley Data, Kaggle qua chỉ mục web. Ghi số kết quả gộp từng nhóm trong lượt cuối. Không coi bản báo cáo hoặc dữ liệu đăng nhập là hội thoại. Cả hai đường liên tiếp không đem lại bộ có thể thay lựa chọn ở từng nhóm.

| Tên kiểu dùng ở hai đường cuối | A, bài nghiên cứu | B, kho dữ liệu |
|---|---|---|
| romance scam, investment fraud, pig butchering | 9, gặp Love Lies, PreScam và [phân tích mạng xã hội](https://arxiv.org/abs/2412.15423) | 9, vụ án đầu tư và nghiên cứu định tính |
| account takeover, OTP theft, technical support scam, refund scam, lottery scam | 9, nghiên cứu hỗ trợ kỹ thuật, lọc rác, video | 11, nhật ký đăng nhập, giao dịch, bài giới thiệu ứng dụng BongoShield |
| family impersonation, voice cloning scam, fake charity, scam recovery, sextortion, gambling scam | 8, bài an toàn mô hình, mục lục hội nghị | 10, báo cáo tống tiền và thống kê sự cố |
| rental scam, invoice fraud, advance fee scam, recruitment fraud, delivery scam | 2, có bài dùng tình huống thuê nhà để đo thiên lệch | 6, tin tuyển dụng và hệ thống thanh toán |

Chỉ mục web có thể bỏ sót bộ mới, tên bản địa và tệp không được lập chỉ mục. Chưa mở dữ liệu theo yêu cầu, chưa phân tích lời người thật, chưa kiểm tra đầu ra âm thanh hay xác nhận quyền truy cập tài khoản ngoài thoại. Điểm dừng này không đóng đường tìm riêng về sửa hoặc thu hồi tin.
