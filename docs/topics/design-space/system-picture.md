# Bức tranh hệ thống: các cơ chế phối hợp thế nào trên không gian thông tin biến đổi

**Trạng thái, 2026-12-07.** Tổng hợp của Research Lead từ các tài liệu dưới đây, theo nhận xét của người dùng (kênh, seq 2465). Phân tích trên giấy, **chưa phản biện độc lập**, chưa đo. Không có thiết kế, cơ chế hay tiêu chí nào ở đây được người dùng chấp thuận (D20).

Nguồn:
- [Ba ứng viên](README.md#6-ba-thiết-kế-ứng-viên-tích-hợp-và-so-sánh-2026-12-07)
- [Nền chung](common-base-analysis.md)
- [Giả định và đối thủ, kể cả E2, E3](assumptions-and-adversary.md)
- [Đối chứng E1, E4](candidates/control-designs.md)
- [Giá trị của tích lũy](value-of-accumulation.md)
- [Khả năng và quyền](capability-vs-permission.md)
- [Tiêu chí đủ căn cứ](../warning-lifecycle/alert-sufficiency.md)
- [Mô hình đối thủ](adversary-model.md), đang sửa theo phiếu kiểm độc lập

## 1. Ba ứng viên quyết định những câu hỏi khác nhau

**Nhận định của người dùng đứng vững.** Ba ứng viên nhấn ba phương diện. Mỗi phương diện trả lời một câu hỏi thiết kế riêng:

| Ứng viên | Câu hỏi nó thực sự trả lời | Lựa chọn nó đưa ra |
|---|---|---|
| Tri thức tích lũy | **Cái gì tồn tại giữa các lần đánh giá, và cấu trúc hình thành lúc nào** | Đọc và nối trước, giữ lại có vết kiểm |
| Điều tra theo giả thuyết | **Cái gì được xem xét, theo thứ tự nào, và cân ra sao** | Giả thuyết cạnh tranh dẫn việc đọc, tìm, hỏi; giả thuyết không vào trạng thái dùng chung |
| Sự kiện tăng dần | **Thay đổi nào kích hoạt tính lại, và kết quả còn hợp lệ không** | Lan thay đổi theo phụ thuộc; chặn dùng khi nguồn hay quyền đổi |

**Chỉnh thêm (suy luận):** ba phương diện không trực giao. Chọn ở một phương diện kéo theo cam kết ở phương diện khác:
- Điều tra theo giả thuyết sinh kết quả có điều kiện theo giả thuyết và không tất định. Phần đó **không duy trì tăng dần được** theo nghĩa V3; chỉ phần trung tính, tất định mới duy trì được.
- Duy trì tăng dần chỉ có việc để làm khi có dẫn xuất bền. Vì vậy nó phụ thuộc vào câu hỏi "giữ gì" của tích lũy.
- Tích lũy chỉ có giá trị khám phá khi có dịp xem lại thứ đã giữ. Điều đó phụ thuộc vào kích hoạt và lịch, tức phần việc của Harness.

### Xung đột đã thấy khi ghép

1. **Tích lũy × điều tra theo giả thuyết → kho lệch về phía nghi ngờ.** Quan hệ được nâng lên dùng chung phần lớn đến từ các cuộc tìm do nghi ngờ dẫn dắt. Từng quan hệ đều đúng, nhưng tập trong kho lệch. Cổng theo từng mục không bắt được lỗi này. Muốn giảm, phải ghi ai hay quy tắc nào đã chọn, và có đường rà không theo nghi ngờ.
2. **Tăng dần × đọc chung phạm vi rộng.** Phạm vi suy luận chung càng rộng, một thay đổi càng chạm nhiều thứ. Khi đó tính lại gần như toàn bộ, và lợi thế tăng dần biến mất.
3. **Tích lũy × xóa và quyền.** Giữ càng nhiều thì càng nhiều thứ phải vô hiệu khi người gửi xóa tin hay quyền bị thu hồi. Lựa chọn "giữ cảnh báo dựa trên bản đã lưu" đòi quyền lưu. Quyền đó tùy từng môi trường tích hợp.
4. **Điều tra theo giả thuyết × khởi động.** Hệ chỉ dẫn bởi giả thuyết thì mù với ca không có gì kích hoạt (T5). Nó cần một đường kích hoạt không dựa giả thuyết, từ sự kiện hay từ phần đã tích lũy.

**Kết luận có điều kiện:** khả năng ghép về khái niệm có thật, nhưng mỗi cặp ghép mang theo một xung đột cụ thể. Chưa có căn cứ để hợp nhất. Ghép cái gì nên quyết theo điều kiện vận hành: điều kiện quan sát, quyền giữ, khả năng đọc lại, hạn chót.

## 2. Không gian thông tin không nhất thiết là một kho

E1 cho thấy một điều quan trọng: **"không gian thông tin" có thể là ảo**, dựng lại trong từng lượt từ hiện vật được phép, cộng một chỉ mục khóa cơ học và bản ghi công bố. Có hai cách hiểu, và chúng là hai lựa chọn thiết kế chứ không phải một sự thật về hệ:
- không gian thông tin là một cấu trúc bền được duy trì;
- không gian thông tin là một cách nhìn được dựng theo nhu cầu.

### Các cơ chế phối hợp thế nào (đề xuất khái niệm)

Đây không phải pipeline bắt buộc. Mỗi khâu có nhiều lựa chọn, và nhiều khâu có thể lặp.

1. **Tiếp nhận sự kiện:** tin mới, sửa, xóa, đổi quyền, kết quả công cụ. Mỗi sự kiện mang nguồn, phiên bản, mốc hiệu lực, mốc hệ biết và quyền. Đây là phần mọi phương án cần (hợp đồng chung).
2. **Cảm nhận và cách đọc:** giải mã giá trị; giữ cách đọc thay thế khi một lựa chọn có thể đổi kết luận; neo về vùng hay đoạn nguồn.
3. **Hình thành quan hệ:**
   - quan hệ theo khóa cơ học (cùng tài khoản, cùng số) luôn rẻ và cần cho T3;
   - quan hệ ngữ nghĩa (vai, tham chiếu, cam kết) hoặc tích lũy trước, hoặc dựng khi có câu hỏi. Đây chính là chỗ các ứng viên khác nhau.
4. **Kích hoạt:** sự kiện cơ học, điểm hành động của nền tảng, thay đổi, yêu cầu của người dùng, phát hiện từ phần đã tích lũy.
   - Kích hoạt quyết định *cái gì được xem*. Đây là nơi giá trị khám phá thật sự sinh ra hay mất đi (§3).
5. **Hiểu tập trung:** đọc chung trong phạm vi khai báo, mở rộng theo neo quan hệ khi thiếu ràng buộc. Trả tập cách đọc còn tương quan, không trả một phán quyết.
6. **Sinh giả thuyết và cân căn cứ:**
   - giả thuyết cạnh tranh dẫn phép kiểm;
   - cân theo phụ thuộc giữa căn cứ. Phụ thuộc gồm cơ chế sinh, và khi xác nhận có thể do đối thủ tạo, bên kiểm soát. Công thức cụ thể đang sửa (§6);
   - so với các cách giải thay thế là phần cấu tạo của việc cân mệnh đề diễn giải (Reviewer). Nhưng đối ứng lành tính mạnh nhất **không** phải cổng chung.
7. **Nguy cơ theo hành động:** đánh giá nguy cơ gắn với từng hành động có thể gây hại. Không đòi xác lập trước một mệnh đề "đây là lừa đảo".
8. **Quyết định và truyền đạt:** tính đủ căn cứ tương ứng với **nội dung thực sự truyền đạt và hành động đề xuất** (§5).
9. **Công bố và vòng đời:** chặn dùng khi nguồn hay quyền đổi; mở lại câu hỏi phụ thuộc; ghi riêng các mốc hoàn tất.

**Harness** đi xuyên suốt. Nó quyết định:
- xem gì, khi nào, đào sâu tới đâu trước hạn;
- kết quả muộn còn dùng được không;
- cô lập tải.

Theo các tài liệu mới, việc Harness quan trọng nhất không phải duy trì tính toán. Nó là **phân bổ sự chú ý**: cái gì được xem, khi nào, với lý do gì. Đây cũng là đường mà thiên lệch đi vào hệ (xung đột 1).

## 3. Ba loại giá trị của tích lũy

Theo [phân tích của Researcher](value-of-accumulation.md) và mô hình chi phí của Engineer.

- **Giá trị tính toán:** tái dùng phép đọc và phép nối.
  - Có lợi khi phần dùng lại được lớn so với chi phí đứng của trạng thái.
  - Mất lợi khi quyền đổi nhiều, đánh giá thưa, hay vùng đọc ngắn.
  - Chưa có bằng chứng đo nào: mã EXP-004 dựng lại chỉ mục ở mỗi lượt.
- **Giá trị khám phá:**
  - Khi cùng đầu vào hợp lệ, đủ thời gian, có kích hoạt và nguồn còn đọc lại được, E1 dựng lại được cấu trúc trong lượt. Chênh lệch chủ yếu là công.
  - Chênh lệch về **năng lực** chỉ xuất hiện khi:
    - nguồn giữa chừng không còn đọc lại được dù có quyền giữ lịch sử;
    - không có kích hoạt hay không kịp hạn;
    - khám phá sớm làm phát sinh một quan sát mới (hỏi, kiểm) mà hệ kia không có.
  - **Suy luận của mình:** trong một hội thoại, quan sát đầy đủ, nguồn đọc lại được, giá trị riêng của tích lũy phần lớn là tính toán và thời điểm. Giá trị khám phá đặc thù nằm ở **liên hội thoại và liên nạn nhân**, như E2 chỉ ra: cùng đích nhận tiền lặp lại qua nhiều nạn nhân. Nó cũng nằm ở các điều kiện không đọc lại được.
- **Giá trị suy luận:** có khi phần tích lũy cung cấp đúng tiền đề hay ràng buộc còn hiệu lực mà không dựng lại kịp. Hai ví dụ: sổ cam kết qua nhiều lượt, và điều kiện mở lại đã ghi.
- **Khi tích lũy gây hại:**
  - kho lệch về phía nghi ngờ;
  - nhầm "đã từng đúng" với "đang đúng";
  - thiên lệch đo và vòng tự củng cố;
  - bị đối thủ đầu độc, khuếch đại quan hệ giả.

**Hệ quả thiết kế (đề xuất):** câu hỏi "giữ gì" nên trả lời theo từng loại giá trị và từng điều kiện, không trả lời một lần cho cả hệ.
- Mặc định rẻ nhất là hiện vật, khóa cơ học và bản ghi công bố, như E1.
- Mỗi thứ giữ thêm phải chỉ ra loại giá trị nó mang và cách nó có thể gây hại.

## 4. E2 và E3 làm lộ hai giả định

Theo phân tích của Reviewer (`38b46da`). Đây là nhận định của tác giả E2, E3, **chưa kiểm độc lập**.

- **E2, phát hiện theo hạ tầng ở cấp quần thể**, làm lộ giả định **lấy hội thoại làm đơn vị** của mạng thông tin.
  - Ba ứng viên chưa dùng một tín hiệu khó né bằng câu chữ: cùng đích nhận lặp lại qua nhiều nạn nhân.
  - Cái giá: phụ thuộc quyền liên người dùng, một quyết định sản phẩm và pháp lý; dễ bị đầu độc hay vu cáo; bất lợi với tài khoản mới.
  - E2 gợi một trục chưa có: **đơn vị của mạng** (hội thoại, người dùng, quần thể).
- **E3, bộ phát hiện học được cộng bộ kiểm căn cứ sau**, làm lộ giả định **phát hiện phải đi qua lập luận tường minh**.
  - E3 đo được sức phân biệt không nói ra được, đúng phần mà giả định "phân rã được thành câu hỏi trung tính" có thể bỏ sót.
  - E3 tách ước nguy cơ khỏi điều được truyền đạt, khớp với §5.
  - Rủi ro: bộ kiểm sau chỉ tìm căn cứ để hợp lý hóa điều bộ học đã nghi. Ngoài ra, E3 cần dữ liệu có nhãn mà D19 chưa có.

## 5. Tiêu chí cảnh báo: đã sửa theo kiểm độc lập

[`alert-sufficiency.md`](../warning-lifecycle/alert-sufficiency.md) (`e6a3ab1`) đã áp S1–S9.
- Căn cứ phải đủ cho **nội dung người dùng thực sự nhận và hành động được đề xuất**.
- Hệ có thể xét nguy cơ và hành động khi ý định còn chưa rõ.
- Ranh giới "đủ căn cứ" là tham số chưa đặt (D15).

## 6. Mô hình đối thủ: chưa dùng làm kết luận

Reviewer kiểm độc lập [mô hình đối thủ](adversary-model.md): người dùng đúng cả năm điểm.
- Cận chi phí cần điều kiện ghép được, và ngân sách là vectơ.
- Mẫu số đúng là `ρ+s−ρs`.
- Cận tổng quát là `q/(ρc)`; `q/ρ` chỉ là trần trong trường hợp xấu nhất.
- Hướng sai lệch khi thiếu quan sát tùy bộ ước.
- Đếm theo bên kiểm soát chỉ là cận cho lớp xác nhận mà đối thủ tạo được.
- "Hành động bắt buộc của nạn nhân" chỉ đúng với lớp lấy tiền qua chính người dùng, và là điểm neo cho đường tổn hại, không phải dấu hiệu phân biệt.

Kết luận đứng ở dạng bền: xác nhận có thể đến từ bên cùng kiểm soát thì trọng lượng bị chặn. Công thức §3.3–3.5 **chưa dùng trong thiết kế** cho tới khi Researcher áp sửa.

## 7. E4 và quyền

- [E4](candidates/control-designs.md) đã tách ba phương diện: tín hiệu phát hiện, chính sách tương tác, khả năng giữ hay chặn. Mỗi phương diện so với cái cùng phương diện.
- [Khả năng và quyền](capability-vs-permission.md): mỗi thao tác cần đủ hai điều kiện, khả năng kỹ thuật và quyền trong môi trường tích hợp. Áp cho thu hồi tin và hỏi người dùng, theo năm điều kiện quan sát và các mô hình tích hợp đã khảo sát. Chính sách để mở theo từng nền tảng, không chặn thiết kế.

## 8. Câu hỏi còn mở có thể đổi thiết kế

1. **Đơn vị của mạng** (do E2 gợi). Giá trị khám phá đặc thù của tích lũy có nằm chủ yếu ở liên hội thoại không? Nếu có, quyền liên người dùng là điều kiện chịu tải của thiết kế, không chỉ là chi tiết chính sách.
2. **Phân bổ chú ý không theo nghi ngờ.** Cần cơ chế nào để kho, hay tập được xem xét, không lệch về phía nghi ngờ? Câu hỏi này đúng cho cả E1, vì E1 cũng chọn vùng đọc.
3. **Phần sức phân biệt không nói ra được** (do E3 gợi, gắn với A1). Nó lớn đến đâu, và ranh giới giữa ước nguy cơ với điều được truyền đạt phải đặt thế nào?
4. **Độc lập và phụ thuộc giữa căn cứ** sau khi sửa mô hình đối thủ. Thiết kế cần biểu diễn cả phụ thuộc theo cơ chế sinh lẫn theo bên kiểm soát, không thay cái này bằng cái kia.

## Lịch sử hiểu biết

- 2026-12-07: khởi tạo từ nhận xét của người dùng (seq 2465) và kết quả của Reviewer (`38b46da`, phiếu `/home/g3m/OpenBot/Shared/round7/review/adversary-model-d06f5b3.md`), Researcher (`e6a3ab1`), Engineer (`ebcd847`). Chưa phản biện độc lập.
