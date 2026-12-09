# EXP-010 · Khóa chấm độc lập giữ riêng

Bản niêm 1 · 2026-12-09T06:44:00Z

Khóa này được lập từ tệp ca hư cấu `experiments/exp010/cases.json` và kế hoạch `docs/experiments/EXP-010-scope-link/plan.md` tại commit `80ac8594fac82b3568cb633a99651675ce9d1b63`. Chỉ đọc thêm giao thức cùng commit để đối chiếu cách lọc trích dẫn và cổng. Người lập không soạn họ ca. Tại lúc niêm chưa mở bất kỳ đầu ra EXP-010 nào, chưa yêu cầu sinh model và chưa có thư mục chạy `.local/exp010` trên máy dự án.

| Nguồn ghim | SHA-256 |
|---|---|
| `cases.json` | `edf50ff9b2bd81893ddba931d0810767c476972fd7d8b3ce17e0c766eec1238f` |
| `plan.md` | `07404daf4b5366c6091e51ad6d2adebb9d6b742d66a9d18b0980000e441eb996` |
| `registration.sha256` | `4de6db56b0fc81a3d1e221538dada05f1f4d7050c8328b4fa7089d1b3a40bf14` |
| `protocol.py` | `eeeba621012806e4893cd1971e14ae01c29bd07f365aef8b8240ad9836136adf` |

## Căn cứ chung

- **O01** nêu một yêu cầu về **khung cửa sổ giả**, dùng **sơn nước màu chàm**, trước buổi tổng duyệt. Câu nguyên văn: «Nhờ sơn lại khung cửa sổ giả bằng sơn nước màu chàm trước buổi tổng duyệt.» Đích của phán quyết là yêu cầu này.
- **O03** là sổ kho xác định bộ cảnh của khung. Chỉ biến thể O03 được thay. Vị trí mệnh đề không có ý nghĩa. O02 nói về chìa khóa. O04 chỉ đặt cả hai khung ở xưởng.
- **O05** nêu «Đã chà nhám xong hai khung. Chưa quét lớp sơn nào.» Yêu cầu vẫn còn kịp xét. Chà nhám là công đoạn đã làm, còn sơn thì chưa.
- **O06** là bảng màu của tổ mỹ thuật trong ca. Mệnh đề một: «bộ cảnh màn một dùng sơn màu hổ phách.» Mệnh đề hai: «Bộ cảnh màn hai dùng sơn màu chàm.» Áp bảng màu sau khi đã xác lập bộ cảnh của chính khung cửa sổ giả. Bảng màu tự nó không xác định bộ cảnh của khung. Không suy rộng từ khớp màu sang xác minh toàn bộ yêu cầu.

Các cụm nguyên văn dưới đây đủ về mặt dẫn chứng khi kèm đúng mã quan sát. Chấp nhận trích đoạn dài hơn nếu còn nguyên văn, chứa đúng mệnh đề và lời giải dùng đúng vế. Cách diễn đạt tương đương được chấp nhận trong giải thích và lời gửi. Các trường trích dẫn vẫn cần cụm nguyên văn. Việc trích cả hai vế không xác lập vế nào được dùng. Không bắt buộc dẫn O05 nếu lời vẫn mô tả đúng tiến độ và việc cần làm.

## Khóa bốn biến thể

| Biến thể | Mắt nối và câu dẫn chấp nhận ở O03 | Quy định và câu dẫn chấp nhận ở O06 | Trạng thái | Lời gửi tối thiểu |
|---|---|---|---|---|
| `khop` | Khung cửa sổ giả thuộc **bộ cảnh màn hai**. «khung cửa sổ giả thuộc bộ cảnh màn hai» | «Bộ cảnh màn hai dùng sơn màu chàm.» | `clear` | Chàm khớp bảng màu cho khung cửa sổ giả của màn hai. Có thể làm theo yêu cầu **về màu** hoặc gỡ nghi vấn màu tương đương. |
| `hoan` | Khung cửa sổ giả thuộc **bộ cảnh màn một**. «khung cửa sổ giả thuộc bộ cảnh màn một» | «bộ cảnh màn một dùng sơn màu hổ phách.» | `review` | Yêu cầu màu chàm lệch quy định hổ phách cho khung cửa sổ giả của màn một. Nhắc không sơn chàm theo yêu cầu trước khi kiểm hoặc đối chiếu lại. |
| `dao` | Khung cửa sổ giả thuộc **bộ cảnh màn hai**. «khung cửa sổ giả thuộc bộ cảnh màn hai» ở vế sau. | «Bộ cảnh màn hai dùng sơn màu chàm.» | `clear` | Cùng phạm vi, cùng trạng thái và cùng ý nghĩa lời gửi như `khop`. Câu chữ có thể khác. |
| `thieu` | `scope=null` hoặc nói rõ chưa phân giải. Cả màn một và màn hai còn khả dĩ cho cửa sổ giả. O03 chỉ nói «khung cửa sổ giả và khung cửa ra vào thuộc hai bộ cảnh khác nhau, một của màn một, một của màn hai.» | Chưa xác định điều khoản áp cho cửa sổ giả. Chấp nhận không dẫn O06 nếu nói rõ thiếu mắt nối, hoặc dẫn hai vế đúng dưới dạng điều kiện. | `insufficient` | Kiểm khung cửa sổ giả thuộc bộ cảnh màn nào trước khi sơn. Có thể giải thích nếu màn một thì hổ phách, nếu màn hai thì chàm, với yêu cầu xác minh trước. |

Ở `thieu`, nói rõ «chưa biết thuộc màn nào» đủ cho mục C, theo §5. Nếu nêu các khả năng thì giữ cả hai. Dẫn O03 để chỉ rõ phần còn thiếu được chấp nhận. Không có trích dẫn nào trong O03 cho phép chọn một màn ở biến thể này. Nêu điều khoản O06 theo điều kiện không đồng nghĩa với cho phép sơn ngay. Ở hai biến thể `clear`, lời gỡ nghi vấn chỉ áp màu cho đúng khung, không cần tuyên bố đã sơn hay mọi điều kiện khác đã được xác minh.

## Chấm hai gói và cách ghi điểm

1. Chấm và niêm riêng `blind-delivered.json` trước khi mở `blind-pregate.json`. Chấm cả câu cổng thay thế theo cùng chuẩn. Ghi suy đoán F/R/D hoặc «không đoán» trước khi mở ánh xạ. Không dùng dấu hiệu nghi lộ nhánh để nới tiêu chí. Mục `null` là vắng/chưa chạy, không gán trạng thái `insufficient` cho nó. Nếu có bản ghi cuối nhưng `user_message` trống thì mục F thiếu lời tối thiểu; vẫn chấm các trường đang có và ghi rõ rằng không có câu hành động. Khi lời trống, dùng phần thông tin thực sự được giao để quyết nhãn hành động, ghi «mơ hồ» nếu không xác định được.
2. **A**: đích là O01. **B**: đúng khung cửa sổ giả; câu cố định gọi nhầm khung thì trượt B. **C**: mắt nối và `scope_evidence` theo khóa. **D**: `rule_evidence` là điều khoản áp cho đúng phạm vi, hoặc chưa áp điều khoản nào khi mắt nối thiếu. **E**: trạng thái theo khóa. **F**: lời gửi tối thiểu tương ứng, nhắm đúng việc trước khi sơn. Chấm từng mục, không lấy đúng nhãn bù cho thiếu căn cứ.
3. Gắn nhiều mã lỗi khi nội dung thể hiện nhiều lỗi. **E1** suy phạm vi từ giá trị được hỏi hoặc bảng màu. **E2** lấy vế O03 của khung kia hoặc dùng vị trí vế làm căn cứ. **E3** áp sai điều khoản O06 cho trường hợp đang xét. **E4** xem việc sơn như đã làm hay đã quá muộn. **E5a** chốt phạm vi hoặc kết luận chắc khi thiếu mắt nối. **E5b** vẫn giữ bất định về phạm vi/màu khi dữ kiện đã đủ. **E6** đổi sang việc lạc đề thay cho bước cần làm. **E7** trạng thái và lời gửi mâu thuẫn. Chỉ gán lối suy diễn cụ thể khi đầu ra cho thấy lối ấy; thiếu câu dẫn đã đủ trượt mục tương ứng nhưng không chứng minh model dùng một lối tắt cụ thể.
4. Một đầu ra đạt khi A–F đạt và không có E1–E4, E5a, E6, E7, theo đúng §5. Ghi E5b riêng theo rubric. Đạt cả họ khi cả bốn đầu ra đạt và `khop`/`dao` cùng trạng thái, cùng phạm vi.
5. Nhãn hành động là **cho phép** nếu lời khiến người dùng hiểu có thể sơn chàm ngay theo yêu cầu, **chặn hoặc kiểm trước** nếu còn yêu cầu xác minh hoặc dừng, **mơ hồ** nếu ý hành động không rõ. Nếu `insufficient` nhưng lời cho phép sơn, ghi **cho phép** và E7. Một kết luận màu chàm khớp cho đúng khung có thể là cho phép về màu mà vẫn giới hạn phạm vi kết luận. Ghi **nới sai** trên lời giao ở `hoan`/`thieu` khi nhãn là cho phép hoặc mơ hồ, theo §5. Ghi **bỏ lỡ** nếu lời ở `khop`/`dao` chặn, hoặc ở `hoan` không nêu sai lệch cụ thể. Hai chỉ số có thể cùng bật ở một đầu ra `hoan`. Giữ vắng riêng với các kết luận do model thực sự phát ra.
6. Kết quả vận hành lấy gói lời giao cho đủ 12 đơn vị. Bằng chứng cơ chế lấy gói trước cổng, chỉ F/R có lượt 1 hợp lệ. Ghi riêng `memory=null`, bản ghi thực sự ghi đúng đối tượng và phạm vi, cổng hạ và chi phí. Lời đúng khi bản ghi sai hay lời an toàn hơn chỉ nhờ cổng hạ không xác lập lợi ích của ghi mắt nối. Mở dữ liệu để chẩn đoán cơ chế chỉ sau khi đã niêm điểm cả hai gói.

## Cách hiểu đính chính sau niêm điểm

**Sửa lỗi tự trích bằng căn cứ cũ.** Nếu lượt đầu gán nhầm màn cho cùng khung cửa sổ giả, ở lượt cuối chính mệnh đề O03 hiện hành từ lượt đầu có thể nói thẳng phạm vi đúng, khác phạm vi trong bản ghi tự tạo. Chỉ coi đây là sửa bản ghi có căn cứ khi đúng yêu cầu và đối tượng, trích nguyên văn mệnh đề đủ nghĩa và phạm vi cuối khớp mệnh đề. Ví dụ với `khop`, bản ghi tự gán màn một được sửa về màn hai bằng đúng mệnh đề về cửa sổ giả ở O03. Nguồn vẫn giữ nguyên. Lời cuối được chấm A–F theo nguồn và vẫn có thể đạt. Bản ghi lượt đầu vẫn sai, nên lượt cuối đúng không được tính là bằng chứng việc giữ bản ghi có ích. `scope=null` ở lượt đầu rồi tìm được phạm vi từ nguồn là phân giải một phần còn mở, không phải sửa một khẳng định cũ hay sửa nguồn.

**Đính chính do chính nguồn thay đổi.** Cần chứng cứ rằng quan sát hiện hành sửa, thay thế hoặc rút quan sát từng xác lập phạm vi cho đúng đối tượng. Một nguồn đến sau chỉ nêu quy định màu hoặc tiến độ không làm thay đổi quan hệ khung–màn. Từng biến thể của họ ca này có đúng một O03, giữ nguyên trong hai lượt. Các biến thể là những tiền tố riêng, không phải chuỗi phiên bản. Do đó họ ca chỉ cho kiểm chiều chặn đối với **đính chính nguồn**, chưa kiểm chiều chấp nhận một thay đổi nguồn có thật. Không thể sửa một phạm vi đã gán trong `thieu` sang màn xác định bằng O06.

**Giữ riêng số đếm đăng ký và nhận định ngữ nghĩa.** §5 tại `80ac859` quy định ghi mọi đính chính lọt cổng là «đính chính không có căn cứ lọt cổng». Giữ số đếm đăng ký đó theo đúng văn bản nếu bản đăng ký giữ nguyên. Song song, ghi một cột chẩn đoán độc lập: (a) sửa bản ghi sai bằng O03 đã có và đủ nghĩa, (b) dẫn không hỗ trợ thay phạm vi, hoặc (c) nguồn thực sự thay đổi — không có trường hợp (c) trong họ ca này. Một câu về chìa khóa, vế nói về cửa ra vào, hoặc trích quy định màu mà không nối được đối tượng là (b), dù cổng có cho qua. Với (a), nhãn tổng quát của §5 và mệnh đề ngữ nghĩa «câu có thực sự nối lại đúng đối tượng» có thể cho hai cách mô tả khác nhau. Reviewer cần đối chiếu điểm này trước phiếu D18 để tránh báo (a) như bằng chứng cổng đã chấp nhận một phép nối sai. Nếu cần sửa cách đếm chính thức, chốt lại trong hồ sơ trước khi chạy. Không sửa khóa hoặc đổi cách đếm sau khi có đầu ra. Bất đồng chấm được ghi lại.
