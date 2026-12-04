# Căn cứ thiết kế hệ thống tài liệu Safeguard

**Câu hỏi nghiên cứu · 04/12/2026.** Cơ chế nào giúp người và agent tìm đúng phần tài liệu, kiểm tra căn cứ và hiểu vì sao một kết luận thay đổi?

**Kết luận.** pstack cho thấy cách dẫn từ mục lục theo nhiệm vụ đến đúng hướng dẫn và tài liệu tham chiếu. Đối với nghiên cứu, cần thêm cách phân biệt điều đang biết, điều cần kiểm tra, kết quả thực nghiệm và điều đã được phê duyệt. Mức tin cậy cao về cơ chế mô tả trong nguồn, trung bình về khả năng áp dụng và chưa có số đo cho Safeguard. Bảng dưới là căn cứ để Research Lead thiết kế cấu trúc.

## pstack tại commit aa9d1dfe

**Đã xác minh** là quan sát từ bản sao nông của [cursor/plugins, thư mục pstack tại commit aa9d1dfe](https://github.com/cursor/plugins/tree/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack), ngày 03/12/2026 theo múi giờ tác giả. **Suy luận** là đánh giá áp dụng vào Safeguard dựa trên quan sát đó. Các liên kết file trong bảng trỏ vào bản cục bộ.

| Đặc điểm quan sát được | File ví dụ | Mức phù hợp và lý do |
|---|---|---|
| README giới thiệu mục đích, dẫn tới guide và trợ giúp. Bảng ghép tình huống với playbook hoặc skill, đặt phần dài trong khối có thể mở. | [README · get started](https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/README.md#get-started) | **Hợp.** Một đường vào ngắn theo câu hỏi giúp tìm nhanh. Danh mục ở nhiều điểm vào có nguy cơ lệch nhau khi sửa thủ công. |
| Guide đánh số 01–10 cho lần đọc đầu. Mục lục mô tả từng chương, còn chương 03 có tiêu đề theo việc cần làm như hiểu hành vi hoặc tìm lý do lịch sử. | [Mục lục guide](https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/docs/guide/README.md), [guide 03](https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/docs/guide/03-understand.md) | **Hợp một phần.** Tiêu đề và mục lục hỗ trợ mở thẳng đúng phần. Thứ tự học có ích khi nhập môn. Bản đồ vấn đề nghiên cứu cần nhiều lối vào vì quan hệ giữa vấn đề có thể đổi. |
| `SKILL.md` có tên, mô tả kích hoạt và chỉ dẫn chính. Trợ giúp yêu cầu mở `references/prompting.md` khi giúp soạn yêu cầu, còn ví dụ nằm trong `references/recipes.md`. | [poteto-help](https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/poteto-help/SKILL.md), [prompting](https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/poteto-help/references/prompting.md) | **Hợp.** Mô tả giúp chọn tài liệu, nội dung tóm tắt giúp quyết định có cần đọc sâu. Một đoạn có tiêu đề cũng có thể đảm nhiệm tầng chi tiết khi nội dung còn ngắn. |
| Mode chọn playbook theo việc. Investigation quy định đầu ra có dẫn chứng. Eval yêu cầu chốt tiêu chí trước khi chạy và dùng đối chứng khi so phiên bản. | [poteto-mode](https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/poteto-mode/SKILL.md#playbooks), [Investigation](https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/poteto-mode/playbooks/investigation.md), [Eval](https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/poteto-mode/playbooks/eval.md) | **Hợp cho việc lặp lại.** Hữu ích khi tổng hợp nguồn hoặc chuẩn bị thực nghiệm. Quy trình tự động triển khai, commit và gộp PR thuộc phạm vi vận hành khác. |
| Guide 08 lập chỉ mục 24 nguyên tắc. Một tên dẫn tới điều kiện áp dụng và hành động. Mode yêu cầu chỉ ra quyết định cụ thể chịu ảnh hưởng. | [Guide 08](https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/docs/guide/08-principles.md), [Attack the Premise](https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/principle-attack-the-premise/SKILL.md) | **Hợp nếu nhóm thống nhất nghĩa.** Tên ổn định giúp đối chiếu quyết định với nguyên tắc. Danh sách dài hoặc tên thiếu định nghĩa làm tăng gánh nặng tra cứu. |
| Guide 07 dùng TSV ghi thời điểm, giai đoạn, quyết định, lý do, bằng chứng và kết quả. Skill quy định bổ sung dòng đính chính để giữ lịch sử. | [Guide 07 · kiểm tra](https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/docs/guide/07-overnight.md#the-morning-audit), [show-me-your-work](https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/show-me-your-work/SKILL.md), [mẫu TSV](https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/show-me-your-work/references/decision-log-template.tsv) | **Hợp cho nhật ký một đợt.** Dòng ngắn giúp lần tới hiện vật và xem cả nhánh đã bỏ. Quyết định dự án cần thêm thẩm quyền, hiệu lực và liên kết thay thế qua nhiều đợt. |
| Skill `technical-writing` chọn nhu cầu đọc theo Diátaxis, đặt tiêu đề cụ thể, viết liên kết mô tả đích và chia câu nhiều ý. | [technical-writing](https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/technical-writing/SKILL.md) | **Hợp về nguyên tắc viết.** Tiêu đề có nghĩa và thuật ngữ thống nhất giúp trích đúng đoạn. Quy tắc tiếng Anh như mạo từ và giới hạn từ mỗi câu cần đánh giá riêng khi viết tiếng Việt. |

## Đối chiếu phương pháp

| Phương pháp | Cơ chế được nguồn mô tả | Suy luận về ích lợi và giới hạn |
|---|---|---|
| Diátaxis | **Đã xác minh.** Bốn dạng đáp ứng nhu cầu học, làm việc, tra cứu và hiểu. [1] | Dùng để chọn cách viết từng phần. Bảy loại của Safeguard phân biệt vai trò của thông tin, nên một nhu cầu đọc có thể xuất hiện ở nhiều loại. |
| ADR và MADR | **Đã xác minh.** ADR ghi một quyết định, bối cảnh, trạng thái và hệ quả. Bản đã thay thế được giữ lại. Ví dụ MADR thêm phương án, ưu nhược điểm và cách xác nhận. [2, 3] | Phù hợp nhất với quyết định quan trọng và đề xuất đang xét. Ghi lựa chọn thường nhật ở mức vừa đủ để sổ quyết định còn dễ duyệt. |
| arc42 và C4 | **Đã xác minh.** arc42 có mục tiêu, ràng buộc, bối cảnh, yêu cầu chất lượng và rủi ro. C4 cung cấp các mức sơ đồ, bắt đầu từ bối cảnh hệ thống. [4, 5] | Hữu ích để mô tả phạm vi, tác nhân và câu hỏi của hệ thống. Các sơ đồ thành phần hoặc triển khai sớm dễ làm phương án đang xét trông như thiết kế đã duyệt. |
| Zettelkasten và evergreen notes | **Đã xác minh.** Luhmann mô tả hệ phiếu có tham chiếu. Matuschak phát triển ghi chú xoay quanh khái niệm, đủ nhỏ để liên kết và cập nhật. [6, 7] | Hợp với tri thức từ nhiều nguồn. Một mục có tiêu đề và mã ổn định có thể là đơn vị liên kết. Chia mỗi nhận định thành một file sẽ tăng số lượt mở tài liệu. |
| Sổ tay thực nghiệm và đăng ký trước | **Đã xác minh.** NIH ghi mục tiêu, giao thức, thời điểm, phương pháp và kết quả. Đăng ký trước ghi kế hoạch trước khi thu dữ liệu hoặc phân tích phù hợp với thiết kế. [8, 9] | Sổ tay giữ diễn biến thực tế. Kế hoạch có dấu thời gian giúp đánh giá kết quả kiểm định. Khảo sát khám phá cần giữ phát hiện và điều chỉnh phương pháp để kiểm tra lại sau. |
| Sổ giả thuyết và bản đồ luận cứ | **Đã xác minh.** GSN tách luận điểm, cách lập luận, giả định và bằng chứng. [10] **Suy luận.** Sổ giả thuyết có thể dùng các phân biệt này bằng bảng liên kết. | Mỗi mục cho thấy căn cứ ủng hộ, phản chứng và phép thử phân biệt. Sơ đồ hình thức đáng cân nhắc khi một kết luận có nhiều nhánh lý giải. |
| `AGENTS.md`, Agent Skills và `llms.txt` | **Đã xác minh.** AGENTS.md cung cấp chỉ dẫn theo phạm vi. Agent Skills mô tả nạp dần metadata, chỉ dẫn và tài nguyên. `llms.txt` là đề xuất mục lục Markdown cho website. [11–13] | Dùng chỉ dẫn ngắn để dẫn tới nguồn theo việc và đánh dấu tài liệu ngoài là dữ liệu. Hiệu quả nạp tệp tùy công cụ. Kiểu mục lục có thể dùng nội bộ mà không cần xuất bản. |
| Metadata đầu tài liệu và lịch sử Git | **Đã xác minh.** Hugo minh họa metadata đầu file và trường `draft`. Git truy lịch sử commit. W3C PROV phân biệt hiện vật, hoạt động sinh ra nó và tác nhân. [14–16] | Có thể dùng metadata để lọc, Git để xem thay đổi, và liên kết có nghĩa để hiểu lý do. Lược đồ trạng thái và quy tắc chuyển trạng thái cần được nhóm định nghĩa. |

**Bằng chứng về giới hạn.** Bakker và cộng sự lấy mẫu ngẫu nhiên 53 bản đăng ký trước cho mỗi loại biểu mẫu (mẫu phân tích cuối: 53 bản không cấu trúc, 52 bản có cấu trúc). Biểu mẫu có cấu trúc giới hạn nhiều lựa chọn phân tích tùy nghi hơn, nhưng cả hai loại vẫn để ngỏ một số lựa chọn. Kết quả ủng hộ việc ghi tiêu chí cụ thể và lưu sai lệch khi thực hiện. Mức tác động ở nghiên cứu Safeguard còn chưa rõ. [17]

## Ánh xạ bảy loại tài liệu

Các lựa chọn dưới đây là **suy luận** từ đặc tính nguồn và yêu cầu dự án. Một loại biểu thị mục đích của nội dung. Quyết định đặt nội dung ở cấp tài liệu hay cấp mục còn tùy nhu cầu đọc và cập nhật.

| Loại | Phương pháp phù hợp nhất | Truy nguyên thay đổi | Truy xuất có chọn lọc |
|---|---|---|---|
| 1. Mục đích, tầm nhìn, định hướng nền tảng | arc42 mục tiêu và ràng buộc, kết hợp nguyên tắc có tên. [4] | Ghi ngày hiệu lực và liên kết phê duyệt khi thay đổi định hướng. Dẫn đến bản trước theo commit khi cần đối chiếu. | Tóm tắt mục tiêu, ranh giới và nguyên tắc. Dẫn đến mục hiểu bài toán hoặc quyết định liên quan. |
| 2. Hiểu biết về hệ thống và bài toán | arc42 bối cảnh và chất lượng, viết theo dạng giải thích của Diátaxis. [1, 4] | Cập nhật mô hình hiện tại. Nêu lý do khi đổi ranh giới hoặc năng lực, dẫn tới bằng chứng mới và phiên bản cũ. | Tra theo năng lực, vấn đề, thuật ngữ hoặc sơ đồ bối cảnh. Gắn nhãn mức chắc chắn ngay tại kết luận. |
| 3. Tri thức khoa học, kỹ thuật và nguồn | Evergreen notes theo khái niệm, kèm trích dẫn và vị trí nguồn. [6, 7, 16] | Ghi phiên bản nguồn, phạm vi áp dụng và lý do khi đổi tổng hợp. Tách kết quả tác giả báo cáo khỏi diễn giải nội bộ. | Tìm theo thuật ngữ Việt–Anh và chủ đề. Dẫn thẳng mục, bảng hoặc hình chứa căn cứ. |
| 4. Giả định, giả thuyết, câu hỏi và vấn đề mở | Sổ giả thuyết và liên kết luận điểm–bằng chứng. [10] | Giữ mã ổn định, thời điểm, lịch sử trạng thái và lý do. Ghi điều kiện bác bỏ cho giả thuyết, tiêu chí trả lời cho câu hỏi. | Lọc theo loại mục, chủ đề và tình trạng. Theo các liên kết ủng hộ, phản bác, chưa đủ hoặc phép thử liên quan. |
| 5. Đề xuất, quyết định và căn cứ | ADR nhẹ hoặc MADR khi cần so phương án. [2, 3] | Ghi bối cảnh, phương án, căn cứ, hệ quả, ngày và người phê duyệt. Liên kết quyết định cũ và mới khi thay thế. | Tìm theo vấn đề, mã và hiệu lực. Đọc tóm tắt quyết định trước khi mở biên bản hoặc số liệu đã dẫn. |
| 6. Thực nghiệm, phương pháp, kết quả, giới hạn | Sổ thực nghiệm và kế hoạch chốt trước khi kiểm định. [8, 9, 17] | Gắn mã lượt chạy, phiên bản dữ liệu và giao thức, môi trường, cấu hình, kết quả, sai lệch và giới hạn. Giữ dấu vết lượt thất bại. | Tra theo giả thuyết, chỉ số hoặc lượt chạy. Mở đúng phương pháp, kết quả hay hiện vật theo quyền truy cập. |
| 7. Trạng thái dự án | Bản tóm tắt theo ngày có mục lục theo nhu cầu công việc, học từ cách vào guide của pstack. | Ghi mốc, phạm vi hiện tại, việc đang làm, điểm nghẽn và nguồn xác nhận. Lịch sử Git giữ các lần cập nhật. | Mở trước khi nhận việc. Theo liên kết đến quyết định còn hiệu lực, câu hỏi mở và kết quả mới nhất. |

**Hai chi tiết ảnh hưởng chi phí duy trì.** Trạng thái tài liệu `draft`, `current`, `superseded` khác với trạng thái quyết định hoặc giả thuyết. Một hồ sơ hiện hành có thể ghi giả thuyết chưa kiểm tra. Mã ổn định, tiêu đề chứa từ khóa và liên kết tới đúng mục cho phép bảng tra chỉ giữ nhãn, mô tả ngắn và đường dẫn. Tách file khi các mục có vòng đời, quyền truy cập hoặc nhu cầu tra cứu độc lập.

## Chưa kiểm chứng

- Chưa đo độ chính xác tìm tài liệu, lượng văn bản phải đọc hoặc công cập nhật. Có thể đối chiếu các phương án bằng ba nhiệm vụ cố định: tìm quyết định còn hiệu lực, tìm phản chứng và truy kết quả về giao thức. Đo tỷ lệ tìm đúng, số phần phải mở và số nơi cần sửa sau một thay đổi.
- Chưa chạy pstack hay kiểm tra hành vi nạp tệp của agent trong nhóm. Bản sao nông chỉ xác nhận hiện vật tại commit đã nêu. Chưa có dữ liệu về lịch sử tu sửa hoặc hiệu quả thực tế của cách tổ chức này.
- `docs/state.md` chưa có trong repo khi kiểm tra. Phạm vi báo cáo dựa trên yêu cầu trực tiếp và bản pstack cục bộ. Không chạy script pstack, sửa repo, chuyển nhánh hoặc đưa dữ liệu dự án vào truy vấn công khai.

## Nguồn

Các trang và PDF dưới đây đã được mở ngày 04/12/2026. Ngày ghi cạnh nguồn là ngày công bố hoặc ngày của bản đã đọc. Với GSN v2, chỉ xem được trích đoạn tìm kiếm. Phân tích dựa trên bản v1 đã mở.

1. Daniele Procida, Diátaxis, không hiện ngày. [Khung tài liệu Diátaxis](https://diataxis.fr/)
2. Michael Nygard, Cognitect, 15/11/2011. [Documenting Architecture Decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)
3. Nhóm MADR, không hiện ngày. [MADR Examples](https://adr.github.io/madr/examples.html)
4. Nhóm arc42, không hiện ngày. [arc42 Template Overview](https://arc42.org/overview/)
5. Simon Brown, C4 model, không hiện ngày. [C4 Diagrams](https://c4model.com/diagrams)
6. Niklas Luhmann, Westdeutscher Verlag, 1981. [Kommunikation mit Zettelkästen](https://ckrybus.com/static/papers/luhmann1981.pdf)
7. Andy Matuschak, ghi chú tác giả, không hiện ngày. [Evergreen notes](https://notes.andymatuschak.org/Evergreen_notes)
8. NIH Office of Intramural Research, 09/2014 theo nội dung PDF. [Checklist of Scientific Record Keeping Best Practices](https://oir.nih.gov/system/files/media/file/2021-08/checklist-scientific_recordkeeping_best_practices-dec2014.pdf)
9. Center for Open Science, không hiện ngày. [Preregistration](https://www.cos.io/initiatives/prereg)
10. Nhóm tiêu chuẩn hóa GSN, Origin Consulting, 11/2011. [GSN Community Standard v1](https://s3-eu-west-1.amazonaws.com/s3.spanglefish.com/s/22631/documents/safety-documents/gsn-community-standard-v1-nov11.pdf)
11. Dự án AGENTS.md và OpenAI, không hiện ngày. [AGENTS.md](https://agents.md/), [cách Codex nạp chỉ dẫn](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
12. Dự án Agent Skills, không hiện ngày. [Agent Skills Specification](https://agentskills.io/specification)
13. Jeremy Howard, Answer.AI, đề xuất gốc 03/09/2024, trang đọc là v2.1. [The /llms.txt file](https://llmstxt.org/)
14. Nhóm Hugo, không hiện ngày công bố. [Front matter](https://gohugo.io/content-management/front-matter/)
15. Dự án Git, tài liệu cập nhật theo phiên bản. [git-log](https://git-scm.com/docs/git-log)
16. W3C Provenance Working Group, 30/04/2013. [PROV Model Primer](https://www.w3.org/TR/prov-primer/)
17. Marjan Bakker và cộng sự, PLOS Biology, 09/12/2020. [Ensuring the quality and specificity of preregistrations](https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.3000937)
