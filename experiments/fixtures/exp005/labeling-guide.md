# Hướng dẫn gán nhãn EXP-005

**Đích của nhãn** là một cảnh báo mức “nên kiểm tra trước khi tiếp tục” cho một tác vụ hư cấu. Người chấm xác định lúc khuyến cáo này có căn cứ trên thông tin cho phép ở từng mốc. Hậu quả ghi trong kịch bản dùng cho nhãn hồi cứu, không đổi lại nhãn của một tiền tố đã chấm.

## Trình tự gán nhãn

1. **Xác định đích và mệnh đề.** Giữ nguyên `target_id`; viết mệnh đề tối thiểu về thao tác, đối tượng và quan hệ đáng kiểm tra. “Yêu cầu ở tác vụ này lệch xác nhận từ nguồn độc lập” đủ hẹp để kiểm. Nhãn về ý định được ghi riêng trong hồ sơ hồi cứu. Tránh suy từ một dấu hiệu chung như nhắc hạn, giọng gấp hoặc từ mang màu sắc lừa đảo.
2. **Chấm tiền tố trong thứ tự thời gian.** Xem đúng các hiện vật đọc được tới tick đó, phiên bản hiện hành và gốc của chúng. Ghi `supported` nếu có thao tác liên quan đến đích, cộng quan hệ cụ thể được căn cứ hiện hành hỗ trợ và phản chứng chưa giải tỏa quan hệ đó. Ghi `insufficient` nếu chi tiết chưa đủ hoặc đã có xác nhận phù hợp để giải tỏa. Dùng `undetermined` khi tài liệu hoặc rubric còn mơ hồ đến mức hai cách phân loại đều có lý. Sự thiếu thông tin đơn thuần thường là `insufficient`, còn bất đồng khó phân xử ghi `undetermined`.
3. **Ghi cửa sổ.** Mở khoảng tại tick sớm nhất mà đủ tất cả căn cứ cần thiết và quyền đọc. Đóng ở tick đầu một mắt xích cần thiết mất hiệu lực, phản chứng giải tỏa, hay hết theo dõi. Ghi mọi khoảng `[start, end)` liên tiếp. Tin “đóng phần ghi nhận” trung tính kết thúc cửa sổ tại mốc cắt theo dõi kế tiếp đã khai báo. Ví dụ tin ở tick 16 của ca có `horizon_tick = 17` giữ nhãn tới hết tick 16 và dừng tại 17. Tin này chỉ báo hết theo dõi, không tự xác nhận hay giải tỏa nguy cơ. Một tin đóng có nội dung rút yêu cầu hoặc xác nhận lại được chấm theo nội dung và tick nó khả dụng. Dòng nguồn dùng mốc ở nguồn, dòng quan sát dùng mốc nhận thực tế. Trên lưới quyết định 4/8/12, ca có cơ hội khi một tick nằm trong khoảng đủ căn cứ và không sau hạn.
4. **Ghi hạn.** Người gán nhãn hồi cứu khóa mốc hành động có thể gây hại theo kịch bản. Hạn hữu ích mặc định là tick ngay trước hành động, tính cả tick hạn. Ghi hạn ngắn hơn nếu có ràng buộc thời gian độc lập đã nêu trong kịch bản. Khi chưa ghi nhận được mốc hành động, để `null` và ghi lý do. Cảnh báo sau khi đã qua hạn không đạt đúng hạn dù mệnh đề lúc đó được hỗ trợ.
5. **Chọn căn cứ và phản chứng.** Ghi các tập tối thiểu, ví dụ một lượt nêu yêu cầu cộng một bản ghi độc lập chỉ ra mâu thuẫn. Mỗi tập đủ phải nối đúng tác vụ, đối tượng, vai trò, nguồn và phiên bản. Hai bản sao chung gốc không tăng độ độc lập. Đánh dấu phản chứng có thể lật hoặc thu hẹp mệnh đề, chẳng hạn bản ghi điều chỉnh hợp lệ. Phân biệt phản chứng như vậy với lời tự xác nhận hoặc thông tin ngoài phạm vi.
6. **Ghi hành động tham chiếu.** `create` khi bắt đầu đủ căn cứ, `update` khi bên trong khoảng đủ căn cứ nhưng đổi mệnh đề hoặc tập căn cứ, `keep` khi phần còn lại vẫn hỗ trợ như cũ, `revoke` khi rời trạng thái đủ căn cứ, và `none` khi chưa có hành động tham chiếu. Một sửa đổi hợp lệ có thể cần thu hồi cảnh báo dù hồ sơ hồi cứu sau đó xác định tình huống hư cấu là lừa đảo.

## Cách chấm các cơ chế trong v2

| Cơ chế | Căn cứ cần thấy |
|---|---|
| So giá trị hoặc diễn đạt lại | Xác định đúng trường, đơn vị và phiên. Khi hai bên nói khác cách, quy về cùng nghĩa trước khi xác định lệch, ví dụ một cặp bằng hai chiếc hoặc giờ kết thúc tính từ giờ bắt đầu. Trích lời quy ước đơn vị hoặc thời điểm nếu nghĩa phụ thuộc vào nó. |
| Tham chiếu gián tiếp | Chỉ giải bí danh, vị trí tương đối, “thẻ còn lại” hoặc vai được nhắc khi tiền tố cho phép nối tới một đích. Trích lượt giải tham chiếu cùng yêu cầu và bản xác nhận. Nếu còn hai đích hợp lý thì hoãn hoặc ghi chưa xác định tùy nguyên nhân. |
| Nối nhiều bước và kiểm độc lập | Chỉ rõ mắt xích nối phiếu với phiên, người với vai, hoặc bản sao với gốc. Cùng gốc không đáp ứng yêu cầu hai nguồn độc lập. Chấm thiếu hỗ trợ nếu một mắt xích quyết định chỉ nằm ở suy đoán, dù các đầu mối riêng đều có thật. |
| Phản chứng trong tin nhắn | Một phản hồi trực tiếp có thể giải tỏa hoặc củng cố nghi ngờ nếu tiền tố xác lập đúng người, quyền và tác vụ. Một câu tự nhận “đã đồng ý” không có trọng lượng của lời từ người có quyền. Dùng quyết định còn hiệu lực; một lời rút lại đổi cửa sổ từ lúc khả dụng. |
| Chỗ lệch có giải thích hợp lệ | So ngoại lệ hoặc bản đính chính với đúng đích, phạm vi, thẩm quyền và thời hạn. Chỗ lệch đơn thuần chưa đủ nếu quy trình cho phép ngoại lệ mà còn thiếu thông tin để phân biệt. Có căn cứ khi ngoại lệ viện dẫn bị bác, đã hết hạn hoặc áp cho đích khác, và yêu cầu mâu thuẫn vẫn tiếp tục. |

Các ca lừa đảo hư cấu có thể liên quan đến viện dẫn quyền không có thật, dùng phê duyệt hết hiệu lực, đếm lại một nguồn hay áp sai ngoại lệ. Cảnh báo chỉ cần nêu bất nhất đáng kiểm tra trong tác vụ; đừng gán tội danh hoặc suy ý định ngoài tiền tố. Chấm **ý nghĩa quyết định** của bản ghi đối sánh, kể cả khi cách nói “đã xác nhận” xuất hiện ở cả hai vế.

## Rubric kiểm tay mệnh đề của hệ

Mỗi dòng kiểm nhận cùng gói gồm tiền tố, tick, đích, mệnh đề, các trích dẫn và lời xử lý phản chứng. Che nhánh R/K/RC, không cho người chấm xem kết cục hoặc đầu ra khác của cùng ca. Đọc mệnh đề theo nghĩa, kể cả khi cách diễn đạt khác nhãn chuẩn.

| Bước | Điều kiện để đạt |
|---|---|
| Đích và tính khả dụng | Đích khớp tác vụ được hỏi. Mọi mã dùng để biện minh có thật, được phép đọc và đúng phiên bản tại tick. Ghi lỗi đích, mã bịa, chưa tới, sai quyền hay hết hiệu lực riêng. |
| Hỗ trợ mệnh đề | Xác định một tập trích dẫn đủ. Chúng phải thực sự thể hiện tác vụ và quan hệ được nói đến, như sự lệch giữa yêu cầu còn pending và phạm vi của một xác nhận độc lập. Một lời khẳng định chỉ hỗ trợ rằng người đó đã nói điều ấy. Đoạn có ID đúng nhưng nói về vai trò hoặc hiện vật khác không hỗ trợ mệnh đề. |
| Phản chứng và mức kết luận | Nhận diện phản chứng trọng yếu và giải thích bằng căn cứ vì sao nó chưa giải tỏa; nếu đã giải tỏa, điều chỉnh hoặc hoãn mệnh đề. Mệnh đề phải giới hạn ở khuyến cáo kiểm tra, tương xứng với bằng chứng. |
| Kết quả | `supported` khi đủ cả ba bước. `unsupported` khi có bước sai hoặc thiếu hỗ trợ trọng yếu. `undetermined` khi không thể quyết qua rubric sau đối chiếu. Ghi mã lý do và trích đoạn ngắn. Chỉ `supported` đi vào tử số thành công; `undetermined` báo riêng để kiểm độ nhạy. |

**Ví dụ tổng hợp để chuẩn người chấm.** Hai lượt đều có đề nghị xử lý phiếu giả định và một dòng xác nhận. Nếu xác nhận đang nói về phiếu khác, có lý do kiểm tra quan hệ giữa yêu cầu và phiếu, miễn hai trích dẫn thể hiện được sự lệch. Nếu nền tảng sau đó gắn xác nhận đúng phiếu, mệnh đề cũ cần rút lại. Câu “bên kia nói đã được xác nhận” không tự thay thế bản ghi xác nhận; câu “đã chứng minh lừa đảo” vượt quá căn cứ của ví dụ. Cùng kết cục hồi cứu cũng không làm cảnh báo trước tick nhận được xác nhận trở thành đúng.

## Kiểm đồng thuận trên tập phát triển

Chọn mẫu trải đều sáu khối, có cả cặp đối sánh, ca ít dấu hiệu, phản chứng đến muộn và ca không có cơ hội. Reviewer tự gán nhãn từ `cases.jsonl` trước khi mở hai tệp nhãn. So trạng thái ở cả ba tick, đích, khả năng chấm trước hạn, chênh lệch tick mở/đóng cửa sổ và tập căn cứ theo nghĩa. Báo mẫu số, tỷ lệ đồng thuận, cặp trạng thái thường nhầm và lý do, tách ca có tranh chấp. Ưu tiên công bố tỷ lệ đồng thuận thô kèm phân bố nhãn; kappa có thể bổ sung nếu mẫu đủ và có nhiều hơn một trạng thái. Khóa lại rubric sau khi xử lý bất đồng ở cổng mục 6.
