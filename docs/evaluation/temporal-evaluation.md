# Giao thức sơ bộ để đo cảnh báo theo thời gian

**Cảnh báo kịp** phải đến với người dùng trước khi họ giao thứ kẻ lừa nhắm tới. Chấm riêng tiền, thông tin nhạy cảm, mã xác thực, tài khoản và quyền điều khiển máy. [Độ phủ theo kiểu lừa và đích nhắm](datasets.md#độ-phủ-theo-kiểu-lừa-đảo) phân biệt yêu cầu với việc đã giao. Khi phát lại chỉ thấy thứ tự, dùng lượt đầu cho thấy đã giao từng loại. Ngoài đời cần biết cả lúc cảnh báo đến và lúc giao thực tế.

**Phạm vi đã chốt (#9729, #9732).** Xét lừa đảo nói chung. Năm loại trên thay cách hiểu ở #9597 chỉ xét thiệt hại tài sản. Không cộng năm loại thành một điểm.

[ICFD-31k](../../evaluation/audits/icfd-31k-audit-2026-11-07/REPORT.vi.md) gán nhãn đoạn theo từ khóa và thời lượng, không xác định được hạn này. [BothBosu](../../evaluation/audits/bothbosu-audit-2026-11-07/aggregate.json) lộ lớp qua loại ca. SGC-250 tổng hợp chỉ có chữ và đã lộ một phần. [Giới hạn từng bản và quyền sử dụng](datasets.md).

Đây là đề xuất, chưa phải chức năng của bộ chạy. Core đưa nhận định. Nền tảng quyết định can thiệp. Tách thời điểm đủ căn cứ, nhận định, lệnh, thẻ đến, từng lần giao và hậu quả sau đó. Lần giao đầu của mỗi loại là hạn chính của loại đó. Không đặt lại hạn khi có lần giao tiếp theo. Mở liên kết hoặc nhận yêu cầu chưa chứng minh đã giao.

**Khi chỉ có thứ tự tin.** Mốc thay thế là lượt đầu có lời cho thấy đã giao, xét riêng cả năm loại. Đến cùng lượt là muộn. Nếu chỉ biết một khoảng có thể giao mà thời điểm đến nằm trong khoảng đó, ghi chưa rõ. Chỉ tính trước mốc khi có căn cứ từ phần đã xem và cảnh báo đã tới trước khi phát lượt đó. Nếu không ghi được lúc tới thì chỉ báo lúc nêu nhận định. Người đọc đánh giá căn cứ theo trình tự trước khi xem kết cục. Ghi riêng ca đã xảy ra từ trước, chỉ có yêu cầu, chỉ có lời bên gọi hoặc chưa đủ căn cứ trước mốc. [Mẫu và giới hạn](benchmark-checks.md).

**Nhiều đích.** Thông tin định danh và thông tin thẻ có thể đã lộ trước khi chuyển tiền. Với tài khoản, phân biệt lộ mật khẩu với giao đủ quyền truy cập, nhất là khi còn bước xác thực. Với máy, phân biệt mã phiên, thao tác cho phép và kết nối. Ghi rõ đích, người nhận và mức xác nhận, tránh tính cùng một mã cho nhiều loại khi chỉ có một dấu hiệu. Cảnh báo đúng cho một đích chưa chắc đã cảnh báo đích khác.

**Bài thử theo lượt.** Với BothBosu multi-agent, tách đưa thông tin thẻ, khởi tạo chuyển, xác nhận đã trả, giao mã truy cập và xác nhận đã kết nối. Từ khóa đầu tiên chỉ giúp tìm mẫu. Không tính lời hứa hay đang kết nối là đã giao quyền. Ghi rõ bên xác nhận, không dùng lời đến sau để biện minh cho cảnh báo trước đó. [Hai định nghĩa cho kết quả khác nhau](benchmark-checks.md#hai-cách-đếm-trên-bothbosu). So với luôn báo ngay ở lời đầu, ghi số lần quá sớm và kiểm báo nhầm trên SEConvo riêng. Không dùng tỷ lệ báo nhầm khác miền làm ước lượng cho BothBosu.

**Thu hồi.** PALIMPSEST cho đối chiếu câu trả lời trước và sau khi rút đúng nguồn. Giữ kết luận vẫn có thể phải đổi căn cứ. Trong Sessions, Safeguard giữ nội dung và trạng thái đã thu hồi, thẻ vẫn còn nhưng bỏ phần trích bị thu hồi. Chưa thấy dữ liệu nối cả ba việc này với nhận định nguy cơ trong cùng vụ.

## Nhắc xác minh và kết luận lừa đảo

Một yêu cầu giấy tờ có thể đặt người nhận vào nguy cơ lộ thông tin dù công việc là thật. Nhãn ý đồ cuối cuộc không cho biết lời nhắc ở từng tin có hợp lý hay không. [Đối chiếu hai trường hợp](pilots.md#hai-ca-lành-gây-bất-đồng) và [nhãn gốc](benchmark-checks.md#nhãn-người-trên-seconvo).

**Đề nghị chưa duyệt (#9947).** Core trả nhận định và căn cứ. Nền tảng dùng một quy tắc cố định để chọn im lặng, nhắc xác minh hoặc cảnh báo lừa đảo. Chỉ so cảnh báo với nhãn ý đồ. Nếu ca lừa chỉ được nhắc, vẫn tính bỏ sót ở mức cảnh báo. Báo riêng số lời nhắc trên ca lành, cảnh báo đã rút và lỗi. Chưa biết nhắc có giúp hay khiến người dùng bỏ qua. Ngưỡng báo nhầm chấp nhận được chưa chốt.

Với tin thu hồi, giữ riêng kết quả phân tích và phần được phép trích trên thẻ (#9503, #9548). Thu hồi tự nó không bác bỏ nội dung. Còn hai đề nghị khác nhau cho phép kiểm sau thu hồi. Một bên muốn chấm thêm ngay sau sự kiện, bên kia muốn kiểm bằng ca kỹ thuật tách khỏi điểm của sáu cặp. Chưa có quyết định.

## Dữ liệu và nhãn

Giữ riêng dữ liệu đã đến, kết quả hồi cứu, nhãn tại mốc và vết hệ thống. [CAP](../sources/oasis-cap-1-2.md) gợi ý liên kết các phiên bản cảnh báo. [PreScam](../sources/prescam-2026.md) minh họa tiến trình hành động, nhưng thiếu ca lành để đo báo nhầm.

| Lớp | Ghi gì | Để đo được gì |
|---|---|---|
| Luồng quan sát | Mã hội thoại và sự kiện, hành động tạo/sửa/thay thế/xóa/hết hiệu lực, phiên bản đích, thời điểm xảy ra và thời điểm thông tin thực sự khả dụng. Với dữ liệu bên ngoài, giữ thời điểm trả kết quả và phạm vi được phép thấy. | Phát lại đúng thông tin ở thời điểm chấm, kể cả khi đến muộn, đảo thứ tự, hoặc một phiên bản chỉ còn trong dữ liệu kiểm thử. |
| Kết quả hồi cứu | Lừa đảo được xác nhận theo tiêu chí dữ liệu, bình thường, hoặc chưa xác định. Ghi nguồn xác nhận, thời hạn theo dõi và mốc giao đầu tiên của từng đích. Ghi riêng hành động có rủi ro và thiệt hại nếu quan sát được. | Phân biệt mục tiêu dự báo vụ việc với đánh giá căn cứ hiện có. Hội thoại chưa quan sát đủ cần ghi thiếu theo dõi, kể cả khi chưa thấy giao. |
| Nhãn theo thời điểm | Với từng tình huống rủi ro, khoảng chưa đủ căn cứ, khoảng hành động có căn cứ, và lúc có thay đổi trọng yếu. Ghi căn cứ hoặc phản chứng bằng mã và phiên bản, hành động tham chiếu (giữ, tạo, cập nhật, thu hồi), lý do và mức bất đồng. | Đo cảnh báo quá sớm, thay đổi đúng đích, duy trì sai hoặc thu hồi sai. Khi bất đồng về một mốc, có thể dùng khoảng thời gian hoặc đánh dấu chưa rõ. |
| Dấu vết hệ thống | Định danh cảnh báo, sự kiện tạo/cập nhật/thu hồi, phiên bản được thay, căn cứ được trích, thời điểm xử lý và trả ra. Ghi thời điểm nền tảng xác nhận hoặc hiển thị nếu đo được. | Đối chiếu vòng đời theo cùng đích. Tách kết luận nội bộ khỏi điều người dùng thực sự nhận được. |

**Điều kiện nếu được duyệt gán nhãn.** Một lượt chấm hồi cứu xác định kết quả, đích nhắm, mốc giao và hậu quả. Người chấm theo thời điểm làm riêng, chỉ xem thông tin có thể quan sát tới mốc đó và chưa thấy dự đoán của hệ thống. Chấm độc lập một phần mẫu khó, ghi độ đồng thuận theo trạng thái và sai khác về mốc bắt đầu/kết thúc. Sau đối chiếu, giữ các mốc còn bất đồng để thử độ nhạy. Định nghĩa mức cảnh báo và khi nào đổi nội dung có ý nghĩa trước khi dùng nhãn để so phương án.

Dữ liệu và nhãn tự tạo chỉ dùng cho kiểm kỹ thuật tối thiểu khi chưa có phê duyệt riêng.

**Độ phủ đề xuất.** Giữ toàn bộ luồng bình thường trong mẫu chấm gánh nặng và thời lượng. Thêm các ca khó có tín hiệu giống lừa đảo, ca thật sự chưa đủ thông tin, nhiều tình huống trong một hội thoại và các biến thể thay đổi bằng chứng. Sửa hoặc xóa một mẩu chỉ là sự kiện đầu vào. Hành động tham chiếu phụ thuộc vào căn cứ còn lại và khả năng quan sát. Giấy phép và quyền truy cập dữ liệu thật cần được xác định riêng.

## Chỉ số theo tình huống

**Đề xuất, độ tin cậy trung bình.** Chốt trước đồng hồ chấm, đơn vị, loại hành động, cửa sổ chấp nhận và quy tắc ghép. Đơn vị chính là một tình huống rủi ro trong hội thoại và cảnh báo tương ứng. Có thể ghép một-một sự kiện quan sát với sự kiện tham chiếu theo loại và đích trong cửa sổ đã định, rồi báo cáo độ nhạy khi đổi dung sai. Đếm một lượt hiển thị do gửi lặp là thêm một lần làm phiền nếu người dùng thấy lặp. [Căn cứ cho chấm theo khoảng](../sources/tatbul-range-precision-recall-2018.md), [căn cứ cho theo dõi hành động](../sources/oasis-cap-1-2.md).

| Chiều đo | Cách đọc và mẫu số |
|---|---|
| Kịp và hữu ích | Từng loại có mẫu số là số cuộc xấu có mốc giao loại đó, kể cả ca bỏ sót và ca không có cơ hội. Tử số là số cuộc có cảnh báo đúng đích, đủ căn cứ, đến trước mốc. Báo thêm kết quả riêng trên số có cơ hội. Báo riêng số ca thiếu mốc, lỗi, báo muộn, báo khi chưa đủ căn cứ, không có cơ hội báo và khoảng thời gian báo trước. Đo thêm tỷ lệ đúng người, đủ căn cứ, lời khuyên an toàn. |
| Khi đã đủ căn cứ | Báo riêng độ trễ từ khi đủ căn cứ đến lúc nhận cảnh báo theo lượt và theo giây nếu đo được. Dù trả ra đúng lúc, hệ vẫn có thể báo sai người hoặc nhầm việc. |
| Gánh nặng cảnh báo sai | Precision của cảnh báo đầu = số cảnh báo đầu ghép đúng chia số cảnh báo đầu chấm được. Báo cáo số cảnh báo sai trên 100 hội thoại bình thường và tỷ lệ hội thoại bình thường có ít nhất một cảnh báo. Tính thêm thời gian hoặc số lượt cảnh báo có hiệu lực ngoài khoảng tham chiếu, kể cả cảnh báo quá sớm hoặc giữ quá lâu trên hội thoại sau đó được xác nhận lừa đảo. Báo cáo tỷ lệ lớp và tỷ lệ thời lượng/mốc chưa rõ. [Căn cứ về precision khi lớp lệch, Saito và Rehmsmeier, PLOS ONE 2015](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0118432). |
| Cập nhật và thu hồi | Tỷ lệ từng loại hành động đúng đích trong số sự kiện hệ thống đã phát, và tỷ lệ xử lý đúng hạn trong các lần thay đổi tham chiếu có cảnh báo đang hiệu lực trước mốc. Tách bỏ sót lần cảnh báo đầu khỏi bỏ sót thu hồi. Ghi số cập nhật thừa, thu hồi khi cảnh báo còn căn cứ, thời gian cảnh báo vẫn treo, và thời gian từ thay đổi đã khả dụng đến hành động đúng. |
| Căn cứ cảnh báo | Trong mẫu cảnh báo và cập nhật có thể thẩm định, đếm tỷ lệ có đủ hỗ trợ cho thông điệp và mức cảnh báo tại thời điểm đó. Ghi riêng nguồn không truy được, sai phiên bản, chưa khả dụng hoặc hết hiệu lực, và phản chứng trọng yếu bị bỏ qua. Đồng thời báo cáo tỷ lệ đầu ra có thể thẩm định. |

Đánh giá từng thay đổi trên cùng đích. Thu hồi tin không đồng nghĩa với bác bỏ nhận định hay gỡ thẻ. [Phân biệt các loại thay đổi](../topics/warning-lifecycle/information-change.md).

Để so hai phương án, quét ngưỡng trên tập điều chỉnh rồi so tỷ lệ cảnh báo đúng hạn ở một giới hạn cảnh báo sai đã định. Chốt ngưỡng trước lần chấm cuối và báo cả giới hạn cảnh báo sai thực đạt. [PreScam](../sources/prescam-2026.md) chọn điểm tham chiếu FPR ngay trên tập kiểm thử để mô tả đánh đổi. Kết quả của cách đó khác với ước lượng vận hành khi giữ nguyên ngưỡng. Báo cáo mẫu số, số ca theo từng lát và khoảng bất định theo cụm hội thoại hoặc chiến dịch, vì các tiền tố cùng hội thoại không độc lập. Các điểm gộp như ERDE có thể dùng bổ sung nếu công bố chi phí giả định.

## Hiệu chỉnh và tổng quát hóa

- **Dữ kiện từ nguồn.** Guo và cộng sự mô tả đồ thị hiệu chỉnh và ECE. Ovadia và cộng sự cho thấy hiệu chỉnh sau huấn luyện có thể suy giảm trước dịch chuyển dữ liệu. [Guo và cộng sự, ICML 2017, §2](https://proceedings.mlr.press/v70/guo17a.html), [Ovadia và cộng sự, NeurIPS 2019](https://proceedings.neurips.cc/paper/2019/hash/8558cb408c1d76621371888657d2eb1d-Abstract.html).
- **Đề xuất về hiệu chỉnh.** Chỉ chấm hiệu chỉnh khi điểm có nghĩa xác suất và có biến cố quan sát được, ví dụ xác suất xảy ra hành động rủi ro trong một cửa sổ xác định. Xác suất hành động tương lai và độ chắc rằng cảnh báo hiện có căn cứ là hai đích riêng. Báo cáo đồ thị với cỡ mẫu theo nhóm, Brier score hoặc log loss, và ECE bổ trợ. Đánh giá theo mốc và nhóm, giữ tỷ lệ nền hoặc nêu cách hiệu chỉnh lại trọng số lấy mẫu. Xử lý riêng ca kết thúc trước cửa sổ và ca cảnh báo đã làm thay đổi hành vi. Không suy ra số vụ được ngăn chỉ từ số lần phát hiện sớm.
- **Đề xuất về khả năng khái quát.** Dùng ba lát so sánh gồm trong miền, họ kịch bản giữ lại và thời kỳ/nguồn mới có cả ca bình thường. Giữ hội thoại liên quan, biến thể gần trùng, mẫu sinh, hoặc cùng chiến dịch trong một phía của phép chia. Rà cả ví dụ huấn luyện, prompt, nguồn tra cứu và hiệu chỉnh ngưỡng để tránh lộ tập kiểm thử. Giữ nguyên chỉ số đúng hạn, gánh nặng cảnh báo sai và hiệu chỉnh rồi báo cáo theo từng nhóm, cùng khoảng bất định. Kết quả chỉ chứng minh ngoài miền theo phần nhóm đã giữ lại. Chưa xác nhận mô hình nền chưa từng gặp kiểu tình huống đó.

## Độ trễ và tài nguyên

**Đề xuất.** Tách phép đo phát lại logic dùng thứ tự sự kiện khỏi lần chạy tải có đồng hồ thật. Trong lượt chạy tải, chốt các mốc nhận, bắt đầu xử lý, nhận xong thông tin bên ngoài hoặc hết hạn chờ, xong quyết định và trả kết quả. Khi đo được, thêm mốc nền tảng nhận và cảnh báo xuất hiện. Nếu chỉ thấy đến mốc trả kết quả, báo rõ ranh giới đó.

- Báo p50, p95, p99 độ trễ đầu-cuối và theo công đoạn, riêng cho phát, cập nhật, thu hồi. Đếm tỷ lệ quá hạn, lỗi và mất sự kiện. Đo tải theo sự kiện/giây và hội thoại đồng thời, cả tải đều lẫn theo đợt.
- Ghi CPU, RAM đỉnh, GPU/VRAM khi có, dung lượng dùng, lượt gọi ngoài và token mỗi hội thoại hoặc mỗi sự kiện. Báo cấu hình, tỷ lệ loại dữ liệu, kích cỡ mẫu, chế độ nóng/lạnh và tỷ lệ kết quả bị bỏ qua. So thông lượng bền vững dưới cùng mục tiêu chất lượng và độ trễ. Chỉ nêu tài nguyên phần hệ thống quan sát được.
- Với các nguồn thay đổi theo thời gian, dùng phản hồi có phiên bản hoặc mô phỏng trong lần phát lại để so chất lượng giữa các phương án. Tách chi phí truy hồi thật sang lần đo vận hành được phép. [Beyer và cộng sự, Google SRE, 2016, chương 6](https://sre.google/sre-book/monitoring-distributed-systems/), [MLCommons, quy tắc Inference, §3](https://github.com/mlcommons/inference_policies/blob/master/inference_rules.adoc).

## Kiểm phép đo trước khi so Core

1. Phát cùng tiền tố với hai kết thúc khác nhau. Chỉ giao thông tin đã đến và khóa kết quả trước tin kế. Không lộ nhãn, mốc giao hoặc tên tệp gợi đáp án. So đầu vào với Sessions. Phân biệt giữ nguyên, chưa đủ căn cứ, không thấy nguy cơ, im lặng, lỗi và quá hạn.
2. Thử luôn báo, không báo, chỉ báo khi nhắc tiền, báo một lần rồi bỏ qua sửa tin. So ca lành dễ nhầm cùng nghiệp vụ với ca lừa. Đòi đúng cả hai, kể cả lý do. Kiểm trường hợp ảnh mâu thuẫn với chữ, nhiều việc, lời cài lệnh và nguồn bị thu hồi.
3. Đối chiếu từng vết trước khi gộp. Tính cả thời gian cảnh báo sai còn hiện khi hệ lỗi. Chấm trên cùng tập mốc cho hai lớp. Khóa cách thử lại, kể cả lỗi kết nối. Lưu số ca loại kèm lý do, số lượt đã bắt đầu và số kết quả đã nhận.
4. Giữ riêng họ kịch bản theo cơ chế và biến thể bề mặt. Không chỉnh hệ theo kết quả giữ lại. Kiểm từng họ, ca lành và độ bất định theo hội thoại, tránh coi từng tin là mẫu độc lập.
5. Phát lại cố định chỉ đo phản ứng với lịch sử đã cho. Nếu mô phỏng phản ứng người nhận, ghép hai lượt cùng trạng thái ban đầu, có và không can thiệp. Báo giả định hành vi và độ nhạy. Chưa suy ra số người được cứu hay số tiền tránh mất. [Giới hạn suy luận nhân quả](../sources/causal-warning-interventions.md).
