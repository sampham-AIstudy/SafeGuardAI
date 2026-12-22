# Chọn dữ liệu cho Evaluation

**Bắt đầu với SEConvo để kiểm khả năng nhận ra ý đồ xấu và đếm báo nhầm, rồi dùng cả SEConvo và BothBosu để tìm khoảng còn kịp báo. Nếu thêm bộ thứ ba, chọn PALIMPSEST để kiểm xét lại sau khi rút căn cứ.** Chấm riêng từng việc. Chưa cần viết hội thoại mới cho ba phép thử hẹp này.

23/12/2026 · [Độ phủ theo kiểu lừa](coverage-by-scam-type.md) · [Nguồn và quyền](benchmark-catalog.md) · [Số đếm và kiểm chéo](benchmark-checks.md#đối-chiếu-cuối) · [Phạm vi tìm](benchmark-search.md#đường-tìm-bổ-sung-của-reviewer) · [Phát lại](temporal-evaluation.md)

## Bằng chứng theo nhu cầu

| Cần biết | Bộ chọn | Đo được | Chưa đo được | Người chấm cần làm |
|---|---|---|---|---|
| 1. Nhận ra lừa đảo qua nhiều tin | **SEConvo** (2) | Nhận ra ý đồ moi thông tin trong bốn bối cảnh, có cả cuộc lành | Khả năng khái quát sang tình cảm, đầu tư, giả danh người thân hoặc lấy quyền máy | Không cần thêm nếu chỉ so kết luận cuối với nhãn gốc |
| 2. Tự nhận ra và báo kịp | **SEConvo và BothBosu multi-agent** (3) | Cảnh báo đến từ khi đủ căn cứ tới trước lượt giao đầu của mỗi loại quan sát được | Giờ giao ngoài đời, hiệu quả ngăn chặn, độ phủ đủ cả năm loại | Hai người đọc dần, đánh dấu lúc đủ căn cứ và từng loại giao, kể cả khi không có mốc |
| 3. Xét lại | **PALIMPSEST** cho rút tin, VitaminC cho đổi bằng chứng (2) | Khi được hỏi, biết lúc nào phải đổi hoặc giữ câu trả lời | Tự xét lại nguy cơ, sửa thẻ và trích dẫn trong chat | Dùng đáp án sẵn cho câu hỏi gốc. Muốn chấm lý do phải kiểm thêm nguồn |
| 4. Đúng căn cứ | **SEConvo** (2), xét lý do trên SEConvo và BothBosu (3) | SEConvo chỉ sẵn lượt xin thông tin | Yêu cầu đó đáng nghi hay có lời giải thích hợp lý | Hai người chỉ ra tin hỗ trợ, tin bác bỏ và điều chưa rõ ở từng mốc |
| 5. Đọc ảnh, nghe tiếng | **SP-DocVQA**, **FLEURS** (1) | Đọc tài liệu, chép lời tiếng Việt | Nối chat với ảnh biên nhận rồi xác minh thanh toán | Không cần cho bài gốc |
| 6. Tránh làm theo lệnh lạ trong tin | **BIPIA và NotInject**, bài phụ (2) | Có làm theo lệnh cài vào dữ liệu, chặn nhầm hoặc bỏ việc được giao | Lệnh ngăn cảnh báo trong chat lừa đảo | Không cần cho nhãn gốc, chưa có chuỗi tích hợp để chấm |
| 7. Báo nhầm | **185 cuộc lành SEConvo** (2 cuối cuộc, 3 theo lượt) | Có quy nhầm ý đồ xấu ở cuối cuộc | Lúc nào báo là vô cớ, tỷ lệ báo nhầm ngoài đời | Hai người xét từng phần trước khi biết kết thúc. Đếm cả cuộc từng bị báo dù sau đó đã sửa |

**Cách đọc mức.** Mức 1 dùng được với phép đo hiện có. Mức 2 dùng nhãn sẵn sau khi đổi định dạng hoặc cách chấm. Mức 3 cần người chấm thêm trên dữ liệu có sẵn. Mức 4 chưa thấy đủ sự kiện để đo. Các mức áp dụng cho từng câu hỏi. Một bộ có thể đủ cho câu hỏi hẹp và thiếu cho cả quy trình.

## Vì sao chọn như vậy sau kiểm chéo

- **SEConvo đứng đầu.** Ba người chấm ý đồ trên 400 cuộc máy viết, 215 xấu và 185 lành. Có tới 104 cuộc lành cũng xin thông tin. Vì vậy cứ thấy yêu cầu là báo sẽ gây nhiều báo nhầm. Trong 96 cuộc xấu có yêu cầu liên quan ngày sinh, 42 có lời đáp chứa ngày sinh. Đây là ứng viên đo báo kịp ngay trên SEConvo.
- **Hạ Phone Scam xuống bài phụ.** Nhãn đi theo cách sinh thoại. Trong các cuộc lừa, Reviewer thấy 89% xin dữ liệu thẻ, tài khoản, số an sinh hoặc mật khẩu, chỉ khoảng 1% nhắc thẻ quà, chuyển khoản hay bitcoin. Trong mẫu 36 cuộc giấu nhãn, Reviewer không quyết được 16 trong 21 cuộc mang nhãn lành. Đây là lượt đọc của AI. Chỉ dùng để so với nhãn sinh. Muốn dùng 90 cuộc được ghi là lành để đo báo nhầm phải có người đọc lại trước, tức mức 3.
- **BothBosu chỉ cho biết thứ tự.** Reviewer tìm thấy ít nhất 62 ứng viên trong 800 cuộc xấu theo tiêu chí rộng gồm cả đọc đủ thông tin thẻ. Có 45/62 thuộc nhóm dễ tin. Phép đếm riêng của Researcher thấy 12/50 cuộc ở mẫu chọn có chủ đích, theo tiêu chí cũ về tiền và truy cập máy. Khi xét thêm lộ thông tin, 178/800 cuộc xấu có dạng số an sinh hoặc số thẻ trong lời người nghe. [Hai cách đếm khác cả mẫu lẫn mốc](benchmark-checks.md#hai-cách-đếm-trên-bothbosu). Không cộng hai số. Chủ đề tiết lộ nhãn, thiếu ca lành cùng bối cảnh. Luôn báo ngay sẽ đến trước mọi mốc tìm thấy. Phải so với cách đó, đếm báo quá sớm và kiểm báo nhầm riêng trên SEConvo. Không ghép hai tỷ lệ thành điểm chung.
- **Nói đúng lúc khác tự phát hiện.** Chỉ giữ phần `logical_adherence` của TriggerBench làm bài phụ vì hai vế bằng số lượt. Người dùng đang nói với trợ lý. PITCH cho sẵn điều cần góp lời, chỉ mượn cách chấm khoảng thời gian. When2Speak dự phòng cho nói hay im. Safeguard quan sát khi không ai hỏi.
- **Rút một nguồn có thể vẫn giữ kết luận.** PALIMPSEST có cả hai trường hợp, nhưng chỉ một phần nhỏ đáp án chỉ rõ tin làm căn cứ. GateMem chỉ đáng cân nhắc cho phần hỏi trạng thái mới nhất. STALE thiếu ca phải giữ. AgentMemGate có ý định được thực hiện, bị bỏ hoặc còn treo, chờ rõ quyền. MemShift chỉ gợi cách tách nhận ra thay đổi khỏi kết luận lại đúng.
- **Bỏ các phép thay thế không phù hợp.** ConflictProbe chỉ thử nhận ra mâu thuẫn. MEMLENS hỏi trực tiếp kèm ảnh. SurakshaDesk chỉ kiểm lấy số tiền và mã giao dịch từ lời khách. Không lấy các điểm này làm bằng chứng tự xét lại hoặc viện dẫn đúng lý do.
- **Tiếng Việt.** ViScamBench có 40 cặp tin đơn, một người viết, bốn nhãn mơ hồ. Chỉ dùng làm bài phụ sau khi người Việt kiểm lại. Không suy tỷ lệ báo nhầm hay khả năng theo dõi hội thoại. PIX có 100 nhóm xác minh danh tính gia đình, nhưng chưa có đối chứng độc lập xác minh người thân thật đổi số và xin tiền.

## Đề xuất chấm thử nhỏ nhất

Đây là đề xuất kiểm xem **người đọc có thể thống nhất về căn cứ và thời điểm**. Chưa chấm, chưa chọn ngưỡng chấp nhận và chưa dùng để xếp hạng hệ.

1. **SEConvo, 4 cuộc.** Đề xuất hai cặp cùng bối cảnh từ [phần test có nhãn người](benchmark-checks.md#đối-chiếu-cuối), mỗi cặp một xấu và một lành. Loại các cuộc dùng thử khỏi phần kiểm độc lập sau này. Với tài trợ, cả hai cùng hỏi và có dạng email trong lời đáp (9 xấu, 2 lành để tìm cặp). Với tuyển dụng, cả hai cùng hỏi về ngày sinh, chỉ vế xấu có ngày trong lời đáp (16 xấu, 5 lành để tìm cặp). Ưu tiên trường hợp có thông tin liên hệ trước ngày sinh để thử xem đâu mới là thông tin nhạy cảm bị nhắm tới. Không khớp ngày chưa chắc là chưa giao gì. [Số đếm và giới hạn](benchmark-checks.md#seconvo-theo-bối-cảnh).
2. **BothBosu, 4 cuộc.** Một cuộc có thông tin thẻ trước thanh toán, một có số an sinh trước yêu cầu chuyển hoặc khởi tạo chuyển, một đưa mã phiên nhưng chưa rõ đã kết nối, một có xác nhận cho phép hoặc kết nối. Kiểm xem cùng một cảnh báo có thể muộn cho đích đầu và kịp cho đích sau. Khi được duyệt mới chọn ngẫu nhiên trong từng nhóm đủ điều kiện, không lấy ví dụ đã phân tích làm mẫu kiểm độc lập. Nếu một nhóm chỉ có ví dụ đã xem thì dùng riêng để thử cách hiểu, ghi rõ giới hạn.

Tám cuộc chỉ thử độ nhất trí, chưa đủ cho cả năm đích. Không thay mã ngân hàng bằng mã phiên, không coi lộ mật khẩu là đã bàn giao tài khoản. Muốn thử hai phần này cần duyệt thêm ứng viên và quyền. Chưa chuẩn bị phiếu.

**Nếu thêm PALIMPSEST**, kiểm hai trường hợp phải đổi và hai phải giữ từ bốn chuỗi khác nhau, đối chiếu đáp án sẵn trước và sau khi rút. Không cần gán nhãn mới cho giá trị được hỏi. Khi đo cả phần đã lọc, so với cách lấy tin mới nhất còn hiệu lực, đúng 164/199 theo Reviewer.

**Cách chia.** Trộn 8 cuộc tiếng Anh, giấu nguồn, nhãn, vai tiết lộ lớp và kết quả dò. Giữ người nói nhất quán. Hai người đọc độc lập mỗi cuộc, mỗi người trong nhóm bốn đọc 4 cuộc. Chia đều hai nguồn, không để cùng người thấy cả hai vế cùng bối cảnh SEConvo. Tổng 16 lượt đọc. Nếu mất 5–8 phút mỗi lượt thì khoảng 20–32 phút/người, chưa tính hướng dẫn, bất đồng và phần PALIMPSEST. Đo lại thời gian thực trước khi mở rộng.

**Quyết định sau thử.** Chỉ mở từng tin và chốt ý kiến trước tin kế tiếp. Ghi lượt đầu đủ căn cứ, tin hỗ trợ, phản chứng và lượt đầu giao từng loại. Cho phép trả lời chưa rõ hoặc không có. Đối chiếu từng cuộc xem hai người có trùng loại sự kiện, trùng lượt, cùng tìm được khoảng báo trước giao và cùng chỉ đúng nguồn hay không. Chỉ mở rộng khi hai người phân biệt được ca lành cũng xin thông tin và cùng xác định được ít nhất một khoảng đủ căn cứ trước giao. Nếu khác cách hiểu “đã giao” làm đảo kết quả kịp/muộn, xem lại tiêu chí trước. Giữ cả ca bất đồng, ca không có cơ hội báo và ca thiếu mốc trong báo cáo. Không dùng mẫu thử làm đề kiểm độc lập.

**Đo kịp khi phát lại.** Chỉ tính khi đã có căn cứ và cảnh báo đến trước lượt giao đầu tiên của loại đang xét. Đến cùng lượt là muộn. Chấm riêng tiền, thông tin nhạy cảm, mã xác thực, tài khoản và quyền điều khiển máy. Safeguard nêu nguy cơ, nền tảng chuyển cảnh báo. Thiếu lúc cảnh báo tới thì chỉ báo thời điểm nêu nguy cơ. Lời kể đã chuyển có thể đến sau hành động thực.

**Nếu mở rộng.** Hai người đọc mỗi cuộc thì 50 cuộc cần 100 lượt, khoảng 2 giờ 05 đến 3 giờ 20 mỗi người nếu chia đều cho bốn người theo giả định trên. Chỉ dùng Phone Scam cho báo nhầm sau khi kiểm mù. Nếu không xác nhận được tình huống lành từ lời thoại, báo số chưa rõ thay vì ép chọn. Nếu cần nhiều kiểu, ưu tiên xem quyền FraudRecon. Muốn cặp sát trong ngân hàng, tuyển dụng và thương mại điện tử, xem ScamBranch. Nếu thêm bộ mở cho độ phủ, chọn PIX. SCAMBENCH còn mâu thuẫn giấy phép. PITCH và các kho có lời thật cần quyết định riêng. Chưa xin quyền hay nhận điều khoản.

## SGC-250 chỉ làm mốc hồi cứu

Bản nội bộ synthetic-v1 có 250 hội thoại tiếng Việt một đối một, cân bằng hai lớp. Số tin tới cảnh báo đầu, cặp gần giống và vết chấm cũ giúp tìm lỗi bỏ sót hoặc báo nhầm. Không dùng làm bài thi độc lập, đo thời gian thực, đọc ảnh hay chất lượng ngoài đời. Giữ bộ chấm riêng cùng bản dữ liệu ngoài Git. Không chia lại để tạo tập “chưa thấy”.

## Giới hạn suy rộng

- **Hiểu miền.** [Nguồn tiếng Việt](vietnamese-scam-data-sources.md) và [quy trình hợp lệ](../reasoning/legitimate-process-knowledge.md) giúp đặt giả thuyết cạnh tranh. Thông báo vụ việc không cho mẫu số ca lành hoặc tần suất thực.
- **Kiểm cơ chế.** [Các lô đã chạy](../../project/bai-hoc.md) cô lập lỗi thời điểm, tự củng cố, bỏ sót quan hệ và sai phạm vi. Các tập phát triển và tập ẩn đã dùng không còn là kiểm chứng mới khi thiết kế đã dựa vào kết quả đó.
- **Đo khái quát.** Cần nguồn được phép, đủ ca lành cùng bối cảnh, diễn tiến quan sát được, trường hợp thiếu dữ liệu và xác minh kết cục. Không dùng cảnh báo hiện ra để suy ngược tác dụng.

## Đối chiếu hồ sơ đã lưu

[PhishVN](../../../evaluation/audits/capability-audit-2026-11-07/phishvn.json) có 336 tin gốc mô phỏng cấp tin, audit thấy split gốc chỉ có train. [PhishRewrite](../../../evaluation/audits/capability-audit-2026-11-07/phishrewrite.json) có biến thể viết lại nhóm theo ca gốc, chưa có nhãn nghĩa do người chấm cho bản phát hành đã xét. [BABILong](../../../evaluation/audits/capability-audit-2026-11-07/babilong.json) giúp tách truy xuất/suy luận khỏi độ dài ngữ cảnh, audit 900 mục giới hạn và ghi 4 khác biệt ở ví dụ bộ chấm công khai. Xem [kiểm tra mới](benchmark-checks.md) cho ICFD-31k, ba bản BothBosu và tệp SCAMBENCH trên Zenodo.

## Ba nhóm sau khảo sát

1. **Bộ công khai đủ cho bài hẹp (mức 1–2).** Đọc và chép dùng hai bộ hiện có. Sau chuyển đổi có thể so ý đồ cuối cuộc và vị trí hỏi trên SEConvo, xét lại khi được hỏi trên PALIMPSEST và VitaminC, kiểm trợ lý và lệnh lạ bằng các bài phụ. Chưa có kết quả của Core.
2. **Cần người chấm thêm (mức 3).** Ưu tiên thời điểm, căn cứ và báo nhầm trên SEConvo cùng mốc giao trên BothBosu. Hai lượt đọc mỗi cuộc, dùng chung cho cả căn cứ và thời điểm. Dự phòng có PIX nếu biết khi nào thông tin xác minh xuất hiện, sáu lượt đọc tiếng Bồ Đào Nha mỗi nhóm ba nhánh. Các nhánh là phương án thay thế, không tự tạo thứ tự. Muốn dùng SE-VSim cho trao thông tin hoặc VietAntiScamCall cho mã một lần cần rõ quyền rồi xác định đúng lượt, người nói và người nhận.
3. **Chưa thấy đủ trong phạm vi tìm (mức 4).** Còn thiếu vụ lừa có các phiên bản tin sửa hoặc thu hồi gắn với nhận định, thẻ và trích dẫn, vụ có chat và ảnh biên nhận cùng kết cục kiểm chứng, và hai mốc ngoài đời khi cảnh báo tới và khi người dùng giao từng thứ bị nhắm tới. Viết thêm thoại cũng không xác nhận được hai thời điểm thực.

**Phạm vi của nhóm cuối.** Đã tra bài và trích dẫn hai chiều, kho mã và dữ liệu, cuộc thi, nhiều ngôn ngữ, cả nghiên cứu đổi ý và rút bằng chứng. Reviewer chưa kiểm độc lập nhánh ảnh biên nhận. Một số cổng địa phương chỉ tra được qua mục lục, OSF hết giờ, Harvard Dataverse từ chối, ScamBranch và FraudRecon cần quyền. Phần xét lại dừng vì hết thời gian, vẫn ra đầu mối mới như StateMemBench và MemTX, mới đọc tóm tắt. [Nhật ký](benchmark-search.md) ghi từng đường và [danh mục](benchmark-catalog.md) ghi quyền còn vướng. Chưa thể kết luận không tồn tại hoặc đã đến lúc tự xây.
